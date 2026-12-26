import { useEffect, useState } from "react";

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
type Explanation = {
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
type Job = { id: string; status: string; result: Result | null; detail: string | null };

async function readJob(url: string, options?: RequestInit): Promise<Job> {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Local request failed.");
  return data;
}

export function enabled(state: string | undefined) {
  return state === "qualified" || state === "experimental";
}

export function useJob() {
  const [job, setJob] = useState<Job>();
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const active = job?.status === "running" || job?.status === "cancelling";
  const id = active ? job.id : undefined;
  useEffect(() => {
    if (!id) return;
    const controller = new AbortController();
    let poll: ReturnType<typeof setTimeout>;
    async function refresh() {
      try {
        const value = await readJob(`/api/local/jobs/${id}`, { signal: controller.signal });
        if (controller.signal.aborted) return;
        setJob(value);
        if (value.status === "running" || value.status === "cancelling") poll = setTimeout(refresh, 250);
      } catch (error) {
        if (controller.signal.aborted) return;
        // The job can no longer be followed, so release the page for a retry.
        setError((error as Error).message);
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
      setError((error as Error).message);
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
      setJob((current) => current?.status === "running" ? updated : current);
    } catch (error) {
      setError((error as Error).message);
    }
  }
  return { job, error, submit, cancel, active, busy: active || submitting };
}
