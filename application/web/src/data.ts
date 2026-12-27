import { useEffect, useState } from "react";

export type Scalar = string | number | boolean | null;
export type Row = Record<string, Scalar>;
export type Evidence = {
  id: string; sha256: string; dataset: string; model: string; experiment: string;
  source_commit: string; evidence: string; fields: string[]; limitation: string; state: string;
};
export type Partition = { rows: number; sha256: string; categories: Record<string, number> };
export type Dataset = {
  id: string; name: string; partitions: Record<string, Partition>;
  features: string[]; limitation: string; evidence: string;
};
export type Model = {
  dataset: string; family: string; checkpoint: string; sha256: string;
  calibration: string; evidence: string;
};
export type Catalog = { version: number; datasets: Dataset[]; models: Model[]; artifacts: Record<string, Evidence> };
export type Rows = { artifact: Evidence; total: number; rows: Row[] };
export type Document<T> = { artifact: Evidence; data: T };
export type DiagnosticRun = {
  index: number; seed: number; weights: number[] | null; residual?: number | null;
  heldout_r2?: number | null; fitted_r2?: number; anchor_error?: number; discretize?: boolean;
};
export type DiagnosticBlock = {
  registry: { features: string[]; labels: number[]; development_ids: number[]; background_ids: number[];
    inputs: Record<string, string> };
  records: DiagnosticRun[]; wall_seconds_including_imports: number;
  peak_working_set_bytes: number; compute_seconds: number;
};
export type Diagnostics = { methods: { shap: DiagnosticBlock; lime: DiagnosticBlock } };
export type Performance = {
  recomputed_metrics: Record<string, Row>; checkpoint_sha256: string;
  preprocessor_sha256: string; partition: string; test_rows: number;
};
export type Ledger = { counts: Record<string, number>; limitations: string[] };

export function reachable(error: unknown) {
  return error instanceof TypeError ? "Failed to fetch. Check that Evasight is still running in the terminal." : (error as Error).message;
}

// With keep, the last value stays on screen while the next one loads.
export function useEvidence<T>(url: string, keep = false) {
  const [request, setRequest] = useState<{ url: string; value?: T; error?: string }>({ url });
  useEffect(() => {
    const controller = new AbortController();
    void fetch(url, { signal: controller.signal }).then(async (response) => {
      if (response.status === 404) throw new Error("The required local evidence file is missing.");
      if (response.status === 409) throw new Error("The evidence file failed checksum verification.");
      if (!response.ok) throw new Error(`The local service returned HTTP ${response.status}.`);
      const value: T = await response.json();
      setRequest({ url, value });
    }).catch((error: Error) => {
      if (!controller.signal.aborted) setRequest({ url, error: reachable(error) });
    });
    return () => controller.abort();
  }, [url]);
  return request.url === url ? request : { url, value: keep ? request.value : undefined, error: undefined };
}

export function number(value: Scalar | undefined, digits = 3) {
  if (value === null || value === undefined) return "—";
  return typeof value === "number"
    ? new Intl.NumberFormat("en", { maximumFractionDigits: digits }).format(value)
    : String(value);
}

export function median(values: Array<number | null | undefined>): number | null {
  const sorted = values.filter((value): value is number => typeof value === "number" && Number.isFinite(value))
    .sort((a, b) => a - b);
  if (!sorted.length) return null;
  const middle = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

export function distinct(records: DiagnosticRun[]) {
  const seen = new Set<string>();
  return records.filter((record) => {
    const key = `${record.index}:${record.seed}:${record.discretize}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

export function passes(record: DiagnosticRun, method: "shap" | "lime") {
  return method === "shap"
    ? typeof record.residual === "number" && Math.abs(record.residual) <= 0.02
    : typeof record.heldout_r2 === "number" && record.heldout_r2 >= 0.5
      && typeof record.anchor_error === "number" && record.anchor_error <= 0.05;
}

function order(weights: number[]) {
  return weights.map((_, index) => index).sort((a, b) => Math.abs(weights[b]) - Math.abs(weights[a]));
}

function ranks(weights: number[]) {
  const sorted = order(weights);
  const result: number[] = [];
  let start = 0;
  while (start < sorted.length) {
    let stop = start + 1;
    while (stop < sorted.length && Math.abs(weights[sorted[stop]]) === Math.abs(weights[sorted[start]])) stop++;
    for (let i = start; i < stop; i++) result[sorted[i]] = (start + stop - 1) / 2;
    start = stop;
  }
  return result;
}

export function agreement(left: number[] | null, right: number[] | null) {
  if (!left?.length || !right || left.length !== right.length) return { rank: null, overlap: null };
  const top = order(left).slice(0, 10);
  const other = order(right).slice(0, 10);
  const common = top.filter((index) => other.includes(index)).length;
  const l = ranks(left);
  const r = ranks(right);
  const mean = (left.length - 1) / 2;
  const dot = l.reduce((sum, item, index) => sum + (item - mean) * (r[index] - mean), 0);
  const norm = (values: number[]) => values.reduce((sum, item) => sum + (item - mean) ** 2, 0);
  const variance = Math.sqrt(norm(l) * norm(r));
  return { rank: variance ? dot / variance : null,
    overlap: left.some(Boolean) && right.some(Boolean) ? common / (top.length + other.length - common) : null };
}
