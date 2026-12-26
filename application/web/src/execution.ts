import { useEffect, useState } from "react";
import { reachable } from "./data";

export type Operation = "predict" | "shap" | "lime";
export type Original = { position: number; label: number; category: string };
export type Capabilities = {
  models: {
    id: string; dataset: string; label: string; state: string; reason: string;
    methods: Record<Operation, string>; warning: string | null;
  }[];
  methods: Record<Operation, string>;
  max_jobs: number;
  job_timeout_seconds: number;
};
export type Explanation = {
  method: "shap" | "lime"; state: string; features: string[]; values: number[];
  weights: number[] | null; quality_pass: boolean; explained_probability: number;
  seed?: number; setting?: number; explained_output?: number; caution?: string | null; base_value?: number; residual?: number;
  algorithm?: string; output?: string; qualification_sha256?: string;
  fitted_r2?: number; heldout_r2?: number | null; anchor_error?: number;
  background?: { count: number; train_sha256: string }; compute_seconds: number;
};
type Result = {
  model?: string; warning?: string | null; original: Original; raw: number; calibrated: number; threshold: number; prediction: number;
  provenance: Record<string, string>; wall_seconds: number; peak_working_set_bytes: number;
  explanation?: Explanation;
};
export type Job = { id: string; status: string; result: Result | null; detail: string | null };

async function readJob(url: string, options?: RequestInit): Promise<Job> {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Local request failed.");
  return data;
}

export function enabled(state: string | undefined) {
  return state === "qualified" || state === "experimental";
}

// Reads every record of a model. The service sends at most 16 at a time and starts no later than record 32.
export function usePool(model?: string) {
  const [pool, setPool] = useState<{ model?: string; rows?: Original[]; missing: number; error?: string }>({ missing: 0 });
  useEffect(() => {
    if (!model) return;
    const controller = new AbortController();
    async function load() {
      const rows: Original[] = [];
      let total = 0;
      for (const offset of [0, 16, 32]) {
        const response = await fetch(`/api/local/originals?model=${model}&limit=16&offset=${offset}`, { signal: controller.signal });
        if (!response.ok) throw new Error(`The local service returned HTTP ${response.status}.`);
        const page: { rows: Original[]; total: number } = await response.json();
        rows.push(...page.rows);
        total = page.total;
        if (rows.length >= total) break;
      }
      setPool({ model, rows, missing: total - rows.length });
    }
    load().catch((error: unknown) => {
      if (!controller.signal.aborted) setPool({ model, missing: 0, error: reachable(error) });
    });
    return () => controller.abort();
  }, [model]);
  return pool.model === model ? pool : { missing: 0, rows: undefined, error: undefined };
}

export function useJob() {
  const [job, setJob] = useState<Job>();
  const [done, setDone] = useState<Job[]>([]);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const active = job?.status === "running" || job?.status === "cancelling";
  const id = active ? job.id : undefined;
  useEffect(() => {
    if (!id) return;
    const controller = new AbortController();
    let poll: ReturnType<typeof setTimeout>;
    let misses = 0;
    async function refresh() {
      try {
        const value = await readJob(`/api/local/jobs/${id}`, { signal: controller.signal });
        if (controller.signal.aborted) return;
        misses = 0;
        setJob(value);
        if (value.status === "complete" && value.result) setDone((all) => [...all.slice(-11), value]);
        if (value.status === "running" || value.status === "cancelling") poll = setTimeout(refresh, 250);
      } catch (error) {
        if (controller.signal.aborted) return;
        // A short interruption does not end the job, so ask again before giving up.
        if (error instanceof TypeError && ++misses < 6) {
          poll = setTimeout(refresh, 500);
          return;
        }
        // The job can no longer be followed, so release the page for a retry.
        setError(reachable(error));
        setJob(undefined);
      }
    }
    poll = setTimeout(refresh, 200);
    return () => { controller.abort(); clearTimeout(poll); };
  }, [id]);

  async function submit(model: string, position: number, operation: Operation) {
    setSubmitting(true);
    setError("");
    setJob(undefined);
    try {
      setJob(await readJob("/api/local/jobs", {
        method: "POST", headers: { "Content-Type": "application/json", "X-Evasight-Local": "1" },
        body: JSON.stringify({ model, position, operation }),
      }));
    } catch (error) {
      setError(reachable(error));
    } finally {
      setSubmitting(false);
    }
  }

  async function cancel() {
    if (!active || !job) return;
    try {
      const updated = await readJob(`/api/local/jobs/${job.id}`, {
        method: "DELETE", headers: { "X-Evasight-Local": "1" },
      });
      // A job that finished first is picked up by the next poll.
      setJob((current) => current?.status === "running" && updated.status === "cancelling" ? updated : current);
    } catch (error) {
      setError(reachable(error));
    }
  }
  return { job, done, error, submit, cancel, active, busy: active || submitting };
}
