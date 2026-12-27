import { createRoot } from "react-dom/client";
import type { ReactNode } from "react";
import { useId, useState } from "react";
import {
  Activity, ArrowDownToLine, ArrowRight, BookOpen, ChartNoAxesCombined, ChevronDown,
  Database, FlaskConical, Layers3, LayoutDashboard, Menu, Network, ShieldCheck,
  TriangleAlert, Waypoints, X,
} from "lucide-react";
import {
  agreement, distinct, median, number, passes, useEvidence,
} from "./data";
import type { Catalog, DiagnosticRun, Diagnostics, Document, Evidence, Ledger, Performance, Row, Rows } from "./data";
import { enabled, useJob } from "./execution";
import type { Capabilities, Operation, Original } from "./execution";
import "./styles.css";

const pages = [
  { path: "/", title: "Overview", icon: LayoutDashboard },
  { path: "/predict", title: "Prediction & explanations", icon: Network },
  { path: "/datasets", title: "Dataset explorer", icon: Database },
  { path: "/performance", title: "Model performance", icon: ChartNoAxesCombined },
  { path: "/shap", title: "SHAP explorer", icon: Layers3 },
  { path: "/lime", title: "LIME explorer", icon: Waypoints },
  { path: "/stability", title: "Explanation stability", icon: Activity },
  { path: "/diagnostics", title: "Phase 6 diagnostics", icon: FlaskConical },
  { path: "/reports", title: "Research reports", icon: ArrowDownToLine },
  { path: "/methodology", title: "About & methodology", icon: BookOpen },
];
const page = pages.find(({ path }) => path === window.location.pathname) ?? pages[0];
const labels = { train: "Training", val: "Validation", test: "Test" };
const phases = [
  ["Phase 4R", "Corrected paired SHAP", "Retrospective pilot"],
  ["Phase 5", "Exploratory stability analysis", "Revision 2"],
  ["Phase 6", "Original-flow explainability", "Development evidence"],
  ["Phase 10B", "Permutation SHAP", "Qualified for the CIC-IDS2017 MLP"],
  ["Phase 10C", "Anchor-weighted empirical LIME", "Qualified for the CIC-IDS2017 MLP"],
  ["Phase 10E", "TreeSHAP for the study models", "Qualified for one XGBoost model per dataset"],
  ["Phase 10F", "Instability study repeated on Windows", "Same conclusions"],
];
const study = [
  { model: "XGBoost, seed 0", evaded: 3256, gain: "+0.013 (-0.024 to +0.053)" },
  { model: "XGBoost, seed 1", evaded: 2940, gain: "-0.001 (-0.040 to +0.031)" },
  { model: "XGBoost, seed 2", evaded: 3514, gain: "+0.014 (-0.034 to +0.057)" },
  { model: "MLP, seed 0", evaded: 1073, gain: "0.000 (-0.001 to 0.000)" },
  { model: "MLP, seed 1", evaded: 1237, gain: "0.000 (-0.001 to +0.002)" },
  { model: "MLP, seed 2", evaded: 890, gain: "0.000 (-0.001 to +0.001)" },
];

function Card({ title, children, aside }: { title: string; children: ReactNode; aside?: ReactNode }) {
  return <section className="card"><header><h2>{title}</h2>{aside}</header>{children}</section>;
}

function Badge({ children, warning = false }: { children: ReactNode; warning?: boolean }) {
  return <span className={`badge ${warning ? "warning" : ""}`}>{children}</span>;
}

function Notice({ children }: { children: ReactNode }) {
  return <div className="notice"><TriangleAlert size={17} aria-hidden="true" /><div>{children}</div></div>;
}

function State({ error }: { error?: string }) {
  return error ? <Notice>{error}</Notice> : <div className="state" role="status">Loading local evidence…</div>;
}

function Provenance({ item }: { item: Evidence }) {
  return <details className="provenance"><summary><ShieldCheck size={15} /> Evidence provenance</summary>
    <p>{item.experiment} · {item.dataset} · {item.model} · {item.evidence}</p>
    <p>{item.limitation}</p><p>Source <code>{item.source_commit}</code></p>
    <p>SHA-256 <code>{item.sha256}</code></p></details>;
}

function Stats({ items }: { items: [string, ReactNode, string][] }) {
  return <div className="stats">{items.map(([label, value, note]) =>
    <section className="stat" key={label}><span>{label}</span><strong>{value}</strong><small>{note}</small></section>)}</div>;
}

function Bars({ items, signed = false }: { items: [string, number][]; signed?: boolean }) {
  const max = Math.max(1e-12, ...items.map(([, value]) => Math.abs(value)));
  if (!items.length) return <div className="state">No measurements are available.</div>;
  return <div className="bars">{items.map(([name, value]) => <div className="bar-row" key={name}>
    <span title={name}>{name}</span><div className={`track ${signed ? "signed" : ""}`} aria-hidden="true">
      <i className={value < 0 ? "negative" : ""} style={{ width: `${Math.abs(value) / max * (signed ? 50 : 100)}%` }} />
    </div><b>{number(value, 5)}</b></div>)}</div>;
}

function Table({ items, columns }: { items: Row[]; columns: [string, string][] }) {
  if (!items.length) return <div className="state">No records match this selection.</div>;
  return <div className="table-wrap"><table><thead><tr>{columns.map(([id, name]) =>
    <th scope="col" key={id}>{name}</th>)}</tr></thead><tbody>
    {items.map((row, index) => <tr key={index}>{columns.map(([id]) =>
      <td key={id}>{number(row[id], 5)}</td>)}</tr>)}</tbody></table></div>;
}

function Select({ label, value, onChange, children }: {
  label: string; value: string; onChange: (value: string) => void; children: ReactNode;
}) {
  const id = useId();
  return <div className="select"><label htmlFor={id}>{label}</label><span className="select-field">
    <select id={id} value={value} onChange={(event) => onChange(event.target.value)}>{children}</select>
    <ChevronDown size={14} aria-hidden="true" /></span></div>;
}

function MainResult() {
  return <Card title="Main result" aside={<Badge>UNSW-NB15</Badge>}>
    <p><strong>Explanation instability gave no clear gain over the model score in any of the six models.</strong></p>
    <Table items={study} columns={[
      ["model", "Model"], ["evaded", "Evaded flows"], ["gain", "Gain in AUC (95% interval)"]]} />
    <p className="muted">Evaded against benign flows, with the threshold set for a 1% false-positive rate on validation
      data and near-identical flows kept together. For XGBoost, a gain of up to about 0.05 cannot be ruled out.
      Source: results/instability and Table 4 of the paper.</p>
  </Card>;
}

function Overview({ catalog }: { catalog: Catalog }) {
  const diagnostic = useEvidence<Document<Diagnostics>>("/api/results/diagnostics");
  const ledger = useEvidence<Document<Ledger>>("/api/results/ledger");
  const capabilities = useEvidence<Capabilities>("/api/local/capabilities");
  const methods = capabilities.value?.methods;
  const results = diagnostic.value?.data.methods;
  const residual = results && median(distinct(results.shap.records).map((record) => Math.abs(record.residual ?? NaN)));
  const quality = results && distinct(results.lime.records).filter((record) => passes(record, "lime")).length;
  return <>
    <section className="hero">
      <div className="hero-copy"><Badge><FlaskConical size={14} /> Read-only workspace</Badge>
        <h1>Intrusion detection<br /><em>Research evidence</em></h1>
        <p>Explore archived intrusion-classification results, attribution diagnostics and the limits behind each finding.</p>
        <div className="actions"><a className="button primary" href="/diagnostics">Explore Phase 6 <ArrowRight size={16} /></a>
          <a className="button secondary" href="/reports">Research reports</a></div>
      </div>
      <div className="hero-data">
        <div className="hero-data-head"><Activity size={18} /><strong>Explanation methods now</strong><span>CURRENT</span></div>
        {methods ? <>
          <div className="hero-measure"><span>SHAP · Phase 10B</span><Badge warning={methods.shap !== "qualified"}>{methods.shap}</Badge></div>
          <div className="hero-measure"><span>LIME · Phase 10C</span><Badge warning={methods.lime !== "qualified"}>{methods.lime}</Badge></div>
        </> : <State error={capabilities.error} />}
        <small>CIC-IDS2017 MLP · registered original flows only</small>
        <div className="hero-data-head historical"><FlaskConical size={18} /><strong>Earlier explanation trial</strong><span>HISTORICAL · PHASE 6</span></div>
        {results ? <>
          <div className="hero-measure"><span>SHAP median absolute residual</span><b>{number(residual, 4)}</b></div>
          <div className="hero-measure"><span>LIME joint quality passes</span><b>{quality} / {distinct(results.lime.records).length}</b></div>
          <div className="hero-measure"><span>Development originals</span><b>{results.shap.registry.development_ids.length}</b></div>
        </> : <State error={diagnostic.error} />}
        <small>Earlier SHAP and LIME settings on original validation flows. Kept as recorded.</small>
      </div>
    </section>
    <MainResult />
    <Stats items={[
      ["Dataset snapshots", catalog.datasets.length, "Processed research splits"],
      ["Checkpoint records", catalog.models.length, "MLP and XGBoost families"],
      ["Verified local artifacts", Object.values(catalog.artifacts).filter((item) => item.state === "verified").length,
        "Content verified against registry"],
      ["Prior-use exclusions", ledger.value ? number(ledger.value.data.counts.union) : "—", "Conservative Phase 6B ledger"],
    ]} />
    <div className="grid overview-grid">
      <Card title="Dataset coverage" aside={<a className="text-link" href="/datasets">Explore datasets <ArrowRight size={14} /></a>}>
        <p className="muted">Recorded test partition sizes</p>
        <Bars items={catalog.datasets.map(({ name, partitions }) => [name, partitions.test.rows])} />
      </Card>
      <Card title="Experiment record" aside={<Badge>Read-only</Badge>}>
        <div className="timeline">{phases.map(([phase, title, status]) => <div key={phase}>
          <span>{phase}</span><div><strong>{title}</strong><small>{status}</small></div></div>)}</div>
        <p className="muted">Phase 6 final research regression · 171 passed. <a className="text-link"
          href="/api/documents/reproducibility">Reproducibility record <ArrowRight size={14} /></a></p>
      </Card>
    </div>
    <Notice>Phase 6 is exploratory development evidence. Zero archived pairs qualified for independent paired validation.
      Operational evasion detection remains unvalidated.</Notice>
  </>;
}

function Datasets({ catalog }: { catalog: Catalog }) {
  const [selected, setSelected] = useState(catalog.datasets[0].id);
  const [split, setSplit] = useState("test");
  const dataset = catalog.datasets.find(({ id }) => id === selected) ?? catalog.datasets[0];
  const partition = dataset.partitions[split];
  const counts = Object.entries(partition.categories).sort(([, a], [, b]) => b - a);
  return <>
    <div className="filters">
      <Select label="Dataset" value={selected} onChange={setSelected}>{catalog.datasets.map(({ id, name }) =>
        <option value={id} key={id}>{name}</option>)}</Select>
      <Select label="Partition" value={split} onChange={setSplit}>{Object.entries(labels).map(([key, label]) =>
        <option value={key} key={key}>{label}</option>)}</Select>
    </div>
    <Stats items={Object.entries(dataset.partitions).map(([key, value]) =>
      [labels[key as keyof typeof labels], number(value.rows), "Processed rows"])} />
    <div className="grid">
      <Card title="Label distribution" aside={<Badge>{dataset.evidence}</Badge>}><Bars items={counts} /></Card>
      <Card title="Schema and provenance">
        <p>{dataset.limitation}</p><p>{dataset.features.length} processed features, followed by binary label and category metadata.</p>
        <details><summary>Ordered features</summary><div className="feature-list">{dataset.features.join(", ")}</div></details>
        <p className="muted">Selected partition SHA-256</p><code>{partition.sha256}</code>
      </Card>
    </div>
  </>;
}

function PerformancePage({ catalog }: { catalog: Catalog }) {
  const performance = useEvidence<Document<Performance>>("/api/results/performance");
  const [score, setScore] = useState("isotonic_calibrated");
  const [offset, setOffset] = useState(0);
  const predictions = useEvidence<Rows>(`/api/predictions?limit=10&offset=${offset}`);
  const metric = performance.value?.data.recomputed_metrics[score];
  return <>
    <Card title="CIC-IDS2017 full MLP" aside={<Badge>Reported historical</Badge>}>
      <Select label="Score" value={score} onChange={setScore}><option value="isotonic_calibrated">Isotonic calibrated</option>
        <option value="raw">Raw probability</option></Select>
      {metric ? <Stats items={[["ROC-AUC", number(metric.roc_auc, 5), "Recorded test partition"],
        ["PR-AUC", number(metric.pr_auc, 5), "Recorded test partition"],
        ["Brier score", number(metric.brier_score, 5), "Probability error"],
        ["Benign FPR", number(metric.benign_false_positive_rate_at_0_5, 6), "At threshold 0.50"]]} />
        : <State error={performance.error} />}
      {performance.value && <><p className="muted">Expected calibration error {number(metric?.ece, 6)} · {number(performance.value.data.test_rows)} test rows</p>
        <Provenance item={performance.value.artifact} /></>}
    </Card>
    <Card title="Archived predictions" aside={<Badge>Saved scores</Badge>}>
      {predictions.value ? <><Table items={predictions.value.rows} columns={[
        ["position", "Test position"], ["category", "Recorded label"], ["raw", "Raw"], ["calibrated", "Calibrated"]]} />
      <div className="pagination"><button disabled={!offset} onClick={() => setOffset(offset - 10)}>Previous</button>
        <span>{number(offset + 1)}–{number(Math.min(offset + 10, predictions.value.total))} of {number(predictions.value.total)}</span>
        <button disabled={offset + 10 >= predictions.value.total} onClick={() => setOffset(offset + 10)}>Next</button></div>
      <Provenance item={predictions.value.artifact} /></> : <State error={predictions.error} />}
    </Card>
    <Card title="Checkpoint registry"><Table items={catalog.models.map((item) => ({ ...item }))} columns={[
      ["dataset", "Dataset"], ["family", "Model"], ["checkpoint", "Checkpoint"], ["calibration", "Calibration"], ["sha256", "SHA-256"]]} />
      <p className="muted">No verified confusion matrix or comparative benchmark is registered for the other configurations.</p>
    </Card>
  </>;
}

function qualityRows(runs: DiagnosticRun[], method: "shap" | "lime") {
  return distinct(runs).map((record) => ({
    index: record.index + 1, seed: record.seed,
    residual: record.residual ?? null, heldout: record.heldout_r2 ?? null,
    fitted: record.fitted_r2 ?? null, anchor: record.anchor_error ?? null,
    status: passes(record, method) ? "Within development threshold" : "Flagged",
  }));
}

function Explorer({ method }: { method: "shap" | "lime" }) {
  const result = useEvidence<Document<Diagnostics>>("/api/results/diagnostics");
  const global = useEvidence<Rows>("/api/tables/global?limit=100");
  const [index, setIndex] = useState("0");
  const [seed, setSeed] = useState("42");
  const [configuration, setConfiguration] = useState("continuous");
  if (!result.value) return <State error={result.error} />;
  const { data, artifact } = result.value;
  const block = data.methods[method];
  const runs = block.records.filter((record) => method === "shap" || record.discretize === (configuration === "discretized"));
  const selected = runs.find((record) => record.index === Number(index) && record.seed === Number(seed));
  const repeated = runs.filter((record) => record.index === Number(index) && record.seed === 42);
  const replay = repeated.length === 2 && JSON.stringify(repeated[0].weights) === JSON.stringify(repeated[1].weights);
  const comparison = agreement(repeated[0]?.weights ?? null,
    runs.find((record) => record.index === Number(index) && record.seed === 43)?.weights ?? null);
  const items = selected?.weights?.map((weight, i): [string, number] => [block.registry.features[i], weight])
    .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 12) ?? [];
  const modelHash = Object.entries(block.registry.inputs).find(([name]) => name.endsWith(".pt"))?.[1];
  const columns: [string, string][] = method === "shap"
    ? [["index", "Original"], ["seed", "Seed"], ["residual", "Signed residual"], ["status", "Quality"]]
    : [["index", "Original"], ["seed", "Seed"], ["fitted", "Fitted R²"], ["heldout", "Held-out R²"],
      ["anchor", "Anchor error"], ["status", "Quality"]];
  return <>
    <Notice>{method === "lime" ? "Neither tested LIME setting passed the joint development quality criteria."
      : "Frozen MLP results from six development originals. A residual above 0.02 probability units is flagged."}</Notice>
    <div className="filters">
      <Select label="Original flow" value={index} onChange={setIndex}>{block.registry.development_ids.map((id, i) =>
        <option key={id} value={i}>{id} · {block.registry.labels[i] ? "Malicious" : "Benign"}</option>)}</Select>
      <Select label="Seed" value={seed} onChange={setSeed}><option>42</option><option>43</option></Select>
      {method === "lime" && <Select label="Representation" value={configuration} onChange={setConfiguration}>
        <option value="continuous">Continuous</option><option value="discretized">Discretized</option></Select>}
    </div>
    <div className="grid">
      <Card title={method === "shap" ? "Signed SHAP attributions" : "Signed local surrogate weights"}
        aside={selected && <Badge warning={!passes(selected, method)}>{passes(selected, method) ? "Within threshold" : "Flagged"}</Badge>}>
        <p className="muted">Top 12 absolute weights · left of center denotes negative values</p><Bars items={items} signed /></Card>
      <Card title="Explanation context">
        <p>Raw positive-class probability · {block.registry.features.length} ordered model features.</p>
        <p>Seed 42 replay {replay ? "matched exactly" : "unavailable"} for the selected original.</p>
        <p>Seeds 42 and 43 · rank correlation {number(comparison.rank)} · top-10 overlap {number(comparison.overlap)}</p>
        <p>Reference: {block.registry.background_ids.length} training rows from the first 4,096 positions.</p>
        <p className="muted">Model SHA-256</p><code>{modelHash}</code><Provenance item={artifact} />
      </Card>
    </div>
    <Card title="Quality by original and seed"><Table items={qualityRows(runs, method)} columns={columns} /></Card>
    {method === "shap" && <Card title="Historical global attribution" aside={<Badge>Reported historical</Badge>}>
      {global.value ? <><Bars items={global.value.rows.filter((row) => typeof row.mean_absolute_shap === "number")
        .map((row): [string, number] => [String(row.feature), Number(row.mean_absolute_shap)])
        .sort((a, b) => b[1] - a[1]).slice(0, 12)} /><Provenance item={global.value.artifact} /></> : <State error={global.error} />}
    </Card>}
  </>;
}

function Stability() {
  const [budget, setBudget] = useState("1");
  const [group, setGroup] = useState("all");
  const data = useEvidence<Rows>(`/api/tables/observations?budget=${budget}&limit=100`);
  const summary = useEvidence<Rows>(`/api/tables/group-summary?budget=${budget}&limit=100`);
  const groups = summary.value?.rows.filter((row) => row.metric === "maad") ?? [];
  const groupValues = (name: string) => data.value?.rows
    .filter((row) => row.group === name && typeof row.maad === "number").map((row) => Number(row.maad)) ?? [];
  const crossing = groupValues("evaded");
  const retained = groupValues("changed_non_evaded");
  const pairCount = crossing.length * retained.length;
  const delta = pairCount ? crossing.flatMap((a) => retained.map((b) => Math.sign(a - b)))
    .reduce((total, value) => total + value, 0) / pairCount : null;
  return <>
    <Notice>Pilot only: 24 flows from CIC-IDS2017. The larger study found no clear gain from explanation instability.
      See the main result on the <a className="text-link" href="/">Overview page</a>.</Notice>
    <Notice>Retrospective Phase 4R and Phase 5 evidence. Group differences are confounded by capture, category and original score margin.</Notice>
    <div className="filters"><Select label="Archived sensitivity condition" value={budget} onChange={(value) => { setBudget(value); setGroup("all"); }}>
      {["0.1", "0.25", "0.5", "1"].map((value) => <option key={value}>{value}</option>)}</Select>
      <Select label="Observation group" value={group} onChange={setGroup}><option value="all">All groups</option>
        {groups.map((row) => <option key={String(row.group)}>{String(row.group)}</option>)}</Select></div>
    <div className="grid">
      <Card title="Median MAAD by group">{summary.value ? <Bars items={groups.flatMap((row): [string, number][] =>
        typeof row.median === "number" ? [[`${row.group} (n=${row.n})`, row.median]] : [])} /> : <State error={summary.error} />}</Card>
      <Card title="Group counts">{summary.value ? <Table items={groups} columns={[
        ["group", "Group"], ["n", "Originals"], ["q1", "Q1"], ["median", "Median MAAD"], ["q3", "Q3"]]} /> : <State error={summary.error} />}</Card>
    </div>
    {budget === "1" && pairCount > 0 && <Card title="Retrospective contrast at ε 1.00">
      <Stats items={[
        ["Crossing median MAAD", number(median(crossing), 6), `${crossing.length} original flows`],
        ["Changed, still detected", number(median(retained), 6), `${retained.length} original flows`],
        ["Cliff’s delta", number(delta), `${pairCount} descriptive comparisons`],
      ]}/>
      <p>The crossing group had lower rank similarity and higher top-20 overlap. The metrics capture different aspects of attribution change.</p>
    </Card>}
    <Card title="Archived observation stability">{data.value ? <><Table
      items={data.value.rows.filter((row) => group === "all" || row.group === group)} columns={[
      ["test_row_index", "Test row"], ["attack_category", "Category"], ["group", "Group"], ["maad", "MAAD"],
      ["relative_l1", "Relative L1"], ["spearman", "Spearman"], ["top20_jaccard", "Top-20 overlap"],
      ["clean_threshold_margin", "Clean margin"], ["matched_seed_maad_min", "Seed min"], ["matched_seed_maad_max", "Seed max"]]} />
      <Provenance item={data.value.artifact} /></> : <State error={data.error} />}</Card>
  </>;
}

function DiagnosticsPage() {
  const result = useEvidence<Document<Diagnostics>>("/api/results/diagnostics");
  const ledger = useEvidence<Document<Ledger>>("/api/results/ledger");
  const methods = result.value?.data.methods;
  const lime = methods && distinct(methods.lime.records);
  const cross = methods && [false, true].map((discretize) => {
    const matches = distinct(methods.lime.records).filter((record) => record.discretize === discretize)
      .map((record) => {
        const shap = methods.shap.records.find((other) => record.index === other.index && record.seed === other.seed);
        return { ...agreement(shap?.weights ?? null, record.weights), qualified: shap && passes(shap, "shap") && passes(record, "lime") };
      });
    return { representation: discretize ? "Discretized" : "Continuous", rank: median(matches.map((item) => item.rank)),
      overlap: median(matches.map((item) => item.overlap)), qualified: matches.filter((item) => item.qualified).length };
  });
  return <>
    <Notice>Development diagnostics are available. Confirmatory paired evaluation and operational detector validation remain blocked.</Notice>
    {ledger.value ? <Stats items={[
      ["Excluded positions", number(ledger.value.data.counts.union), "Conservative prior-use union"],
      ["Historically bound", number(ledger.value.data.counts.verified), "Checksum-verified prior use"],
      ["Remaining upper bound", number(ledger.value.data.counts.remaining_upper_bound), "Before further qualification"],
      ["Eligible archived pairs", "0", "Phase 6B qualification"],
    ]} /> : <State error={ledger.error} />}
    <div className="grid">
      <Card title="Guarded benchmark">
        {methods ? <Table items={Object.entries(methods).map(([method, record]) => ({
          method: method.toUpperCase(), calls: record.records.length, seconds: record.wall_seconds_including_imports,
          memory: record.peak_working_set_bytes / 1024 ** 2,
        }))} columns={[["method", "Method"], ["calls", "Calls"], ["seconds", "Wall seconds"], ["memory", "Peak MiB"]]} />
          : <State error={result.error} />}
        {result.value && <Provenance item={result.value.artifact} />}
      </Card>
      <Card title="Held-out local fidelity">
        {lime ? <Table items={[false, true].map((discretize) => {
          const records = lime.filter((r) => r.discretize === discretize);
          return { configuration: discretize ? "Discretized" : "Continuous", median: median(records.map((r) => r.heldout_r2)),
            anchor: median(records.map((r) => r.anchor_error)), passes: records.filter((r) => passes(r, "lime")).length };
        })} columns={[["configuration", "LIME representation"], ["median", "Median R²"], ["anchor", "Median anchor error"],
          ["passes", "Passes"]]} /> : <State error={result.error} />}
      </Card>
    </div>
    <Card title="Cross-method rank agreement" aside={<Badge warning>Unqualified outputs</Badge>}>
      {cross ? <Table items={cross} columns={[["representation", "LIME representation"], ["rank", "Median rank correlation"],
        ["overlap", "Median top-10 overlap"], ["qualified", "Jointly quality-qualified"]]} /> : <State error={result.error} />}
    </Card>
    <div className="grid">
      <Card title="Capture linkage"><p>265,313 test positions had exactly one interim match. 8,819 had multiple matches.
        Exact session and timestamp identity remain unresolved.</p><a className="text-link" href="/api/documents/qualification">Qualification report <ArrowRight size={14}/></a>
        {ledger.value && <Provenance item={ledger.value.artifact} />}</Card>
      <Card title="Research decisions"><ul className="decision-list"><li><Badge>Completed</Badge> Guarded development diagnostics</li>
        <li><Badge warning>Inconclusive</Badge> Generalizable surrogate fidelity</li><li><Badge warning>Blocked</Badge> Independent paired validation</li>
        <li><Badge warning>Blocked</Badge> Operational incremental value</li></ul>
        <a className="text-link" href="/api/documents/datasets">Alternative dataset audit <ArrowRight size={14}/></a></Card>
    </div>
  </>;
}

function Reports({ catalog }: { catalog: Catalog }) {
  const exports = [
    ["Dataset partitions", "datasets", "Category counts and split fingerprints"],
    ["Model registry", "models", "Checkpoint identifiers and calibration provenance"],
    ["Retrospective stability", "stability", "Group summaries and exploratory limitations"],
    ["Development quality", "quality", "Phase 6 per-run diagnostics and provenance"],
  ];
  return <><div className="grid">{exports.map(([title, id, description]) => <Card title={title} key={id}>
    <p>{description}</p><a className="button secondary" href={`/api/reports/${id}.csv`} download>
      <ArrowDownToLine size={16}/> Download CSV</a></Card>)}</div>
    <Card title="Evidence inventory"><Table items={Object.values(catalog.artifacts).map((item) => ({
      id: item.id, experiment: item.experiment, evidence: item.evidence, state: item.state, sha256: item.sha256,
    }))} columns={[["id", "Artifact"], ["experiment", "Experiment"], ["evidence", "Evidence scope"],
      ["state", "Local state"], ["sha256", "SHA-256"]]} /></Card>
  </>;
}

function Methodology() {
  return <div className="grid">
    <Card title="Research scope"><p>Evasight examines how attribution methods explain network-flow intrusion classifiers.
      Expected-gradients SHAP and tabular LIME support different interpretations. Quality thresholds and evidence provenance
      accompany the archived values.</p><Notice>Local execution uses qualified original records. Experimental explanation quality
      and operational detector validation are separate research questions.</Notice></Card>
    <Card title="Authors and repository"><p>Sharath D T and Likhith</p><p>Manuscript status: working draft.</p>
      <a className="text-link" href="https://github.com/LIKITHSJ/evasight">Repository <ArrowRight size={14} /></a></Card>
    <Card title="Research documents"><ul className="links">
      {[["manuscript", "Working manuscript"], ["protocol", "Original-flow protocol"], ["quality", "Explanation quality results"],
        ["reproducibility", "Reproducibility record"], ["readiness", "Application readiness"]].map(([id, title]) =>
        <li key={id}><a href={`/api/documents/${id}`}>{title} <ArrowRight size={15} /></a></li>)}</ul></Card>
  </div>;
}

function Prediction({ catalog }: { catalog: Catalog }) {
  const capabilities = useEvidence<Capabilities>("/api/local/capabilities");
  const [dataset, setDataset] = useState("cic2017");
  const [model, setModel] = useState("cic2017-full-mlp");
  const [q, setQ] = useState("");
  const [offset, setOffset] = useState(0);
  const [selected, setSelected] = useState("");
  const models = capabilities.value?.models.filter((item) => item.dataset === dataset) ?? [];
  const activeModel = models.find((item) => item.id === model) ?? models[0];
  const originals = useEvidence<{ rows: Original[]; total: number }>(
    `/api/local/originals?q=${encodeURIComponent(q)}&offset=${offset}&limit=8&model=${models.some((item) => item.state === "qualified" && item.id === activeModel?.id) ? activeModel?.id : "cic2017-full-mlp"}`,
  );
  const jobs = useJob();
  const result = jobs.job?.result;
  const explanation = result?.explanation;
  const record = originals.value?.rows.find((item) => String(item.position) === selected);
  const methods = activeModel?.methods;
  const resultModel = capabilities.value?.models.find((item) => item.id === (result?.model ?? "cic2017-full-mlp"));
  const items: [string, number][] = explanation?.weights?.map(
    (weight, i): [string, number] => [explanation.features[i], weight],
  ).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 12) ?? [];
  if (!capabilities.value) return <State error={capabilities.error} />;
  function run(operation: Operation) {
    if (activeModel && record) void jobs.submit(activeModel.id, record.position, operation);
  }
  return <>
    <Notice>Local original-flow research. The dataset label and the model prediction are shown separately.
      Experimental explanations carry per-result quality flags.</Notice>
    <div className="grid">
      <Card title="Model and original" aside={<Badge>Offline</Badge>}>
        <div className="filters">
          <Select label="Dataset" value={dataset} onChange={(value) => { setDataset(value); setModel(""); setOffset(0); setSelected(""); }}>
            {catalog.datasets.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
          </Select>
          <Select label="Model" value={activeModel?.id ?? ""} onChange={(value) => { setModel(value); setOffset(0); setSelected(""); }}>
            {models.map((item) => <option key={item.id} value={item.id}>{item.label}</option>)}
          </Select>
        </div>
        {activeModel && <p><Badge warning={activeModel.state !== "qualified"}>{activeModel.state}</Badge> {activeModel.reason}</p>}
        {activeModel?.warning && <Notice>{activeModel.warning}</Notice>}
        {activeModel?.state === "qualified" && <>
          <label className="select search">Search qualified originals
            <input type="search" value={q} maxLength={48} placeholder="Test position or category"
              onChange={(event) => { setQ(event.target.value); setOffset(0); setSelected(""); }} /></label>
          {originals.value ? <>
            {originals.value.total ? <Select label="Original record" value={selected} onChange={setSelected}>
              <option value="">Select a test position</option>
              {originals.value.rows.map((item) => <option value={item.position} key={item.position}>
                {item.position} · {item.category}</option>)}
            </Select> : <p>No qualified records match the search.</p>}
            <div className="pagination">
              <button disabled={offset === 0} onClick={() => { setOffset(offset - 8); setSelected(""); }}>Previous</button>
              <span>{originals.value.total} matches</span>
              <button disabled={offset + 8 >= originals.value.total} onClick={() => { setOffset(offset + 8); setSelected(""); }}>Next</button>
            </div>
          </> : <State error={originals.error}/>}
        </>}
      </Card>
      <Card title="Execute">
        <div className="actions">
          <button disabled={!record || jobs.busy || !enabled(methods?.predict)} onClick={() => run("predict")}>Generate prediction</button>
          <button disabled={!record || jobs.busy || !enabled(methods?.shap)} onClick={() => run("shap")}>Request SHAP</button>
          <button disabled={!record || jobs.busy || !enabled(methods?.lime)} onClick={() => run("lime")}>Request LIME</button>
        </div>
        <p>SHAP <Badge warning={methods?.shap !== "qualified"}>{methods?.shap ?? "disabled"}</Badge>{" "}
          LIME <Badge warning={methods?.lime !== "qualified"}>{methods?.lime ?? "disabled"}</Badge></p>
        <p className="muted">One guarded local job at a time, with a {capabilities.value.job_timeout_seconds}-second deadline.</p>
        {jobs.busy && <div role="status" className="actions">
          <span>{jobs.job?.status === "cancelling" ? "Cancelling worker…" : "Computing in a guarded worker…"}</span>
          <button disabled={!jobs.active || jobs.job?.status === "cancelling"} onClick={() => void jobs.cancel()}>Cancel job</button>
        </div>}
        {jobs.error && <Notice>{jobs.error}</Notice>}
        {jobs.job && ["cancelled", "failed", "timed-out"].includes(jobs.job.status) &&
          <Notice>{jobs.job.detail ?? "Job cancelled."}</Notice>}
      </Card>
    </div>
    {result && <Card title={`Prediction for test position ${result.original.position}`}
      aside={<a className="button secondary" href={`/api/local/jobs/${jobs.job?.id}/report`} download>Export JSON report</a>}>
      {resultModel && <p>Model: {catalog.datasets.find((item) => item.id === resultModel.dataset)?.name} · {resultModel.label}</p>}
      {result.warning && <Notice>{result.warning}</Notice>}
      <Stats items={[
        ["Model decision", result.prediction ? "Malicious" : "Benign", "Calibrated decision"],
        ["Dataset reference", result.original.label ? "Malicious" : "Benign", result.original.category],
        ["Raw probability", number(result.raw, 6), "Sigmoid of model logit"],
        ["Calibrated probability", number(result.calibrated, 6), `Threshold ≥ ${number(result.threshold, 2)}`],
      ]} />
      <div className="grid">{([["Raw", result.raw], ["Calibrated", result.calibrated]] as const)
        .map(([title, value]) => <div key={title}><p>{title} probability</p>
          <meter aria-label={`${title} probability`} min={0} max={1} value={value}>{value}</meter></div>)}</div>
      <details className="provenance"><summary>Model and input provenance</summary>
        {Object.entries(result.provenance).map(([key, sha]) => <p key={key}>{key} SHA-256 <code>{sha}</code></p>)}
        <p>Worker wall time {number(result.wall_seconds, 2)} s · peak {number(result.peak_working_set_bytes / 1024 ** 2, 1)} MiB</p>
      </details>
    </Card>}
    {explanation && <Card title={`${explanation.method.toUpperCase()} explanation`}
      aside={<Badge warning={!explanation.quality_pass || explanation.state !== "qualified"}>
        {explanation.quality_pass ? "Within per-result thresholds" : "Unreliable · quality gate failed"}</Badge>}>
      {explanation.state === "experimental" && <Notice>Experimental configuration. This setting did not qualify across the diagnostic cohort.</Notice>}
      {explanation.caution && <Notice>{explanation.caution}</Notice>}
      {explanation.algorithm === "tree" ? <>
        <p>Exact TreeSHAP · log-odds output {number(explanation.explained_output, 4)} · base value
          {" "}{number(explanation.base_value, 4)} · completeness residual {number(explanation.residual, 6)}</p>
        <p>Positive weights push towards malicious, negative towards benign. These weights are in log-odds before
          calibration, not probability. Do not compare their size with SHAP weights of the Full MLP.</p>
      </> : <><p>Raw explained output {number(explanation.explained_probability, 6)} · seed {explanation.seed} ·
        computation {number(explanation.compute_seconds, 3)} s</p>
      {explanation.method === "shap" ? <p>{explanation.algorithm === "permutation" ? "Permutation SHAP · " : ""}
        Expected raw output {number(explanation.base_value, 6)} · completeness residual
        {" "}{number(explanation.residual, 6)} · {explanation.setting}
        {explanation.algorithm === "permutation" ? " antithetic permutation budget" : " integration draws"}</p>
        : <p>Anchor-weighted empirical LIME · raw positive-class probability ·
          held-out weighted R² {number(explanation.heldout_r2)} · anchor error
          {" "}{number(explanation.anchor_error, 5)} · anchor fitting weight {number((explanation.setting ?? 0) * 100, 0)}%</p>}</>}
      <p className="muted">The quality label checks this explanation on its own. It does not mean that SHAP and LIME agree.</p>
      <Bars signed items={items} />
      <Table items={items.map(([feature, weight]) => ({ feature, weight,
        value: explanation.values[explanation.features.indexOf(feature)] }))} columns={[
        ["feature", "Feature"], ["value", "Original value"], ["weight", "Signed weight"],
      ]} />
      {explanation.background && <details className="provenance"><summary>Training reference</summary>
        <p>{explanation.background.count} train-only rows · SHA-256 <code>{explanation.background.train_sha256}</code></p>
      </details>}
    </Card>}
  </>;
}

function App() {
  const evidence = useEvidence<Catalog>("/api/catalog");
  const [open, setOpen] = useState(false);
  let content: ReactNode = <State error={evidence.error} />;
  const catalog = evidence.value;
  if (catalog) {
    switch (page.path) {
      case "/": content = <Overview catalog={catalog} />; break;
      case "/predict": content = <Prediction catalog={catalog} />; break;
      case "/datasets": content = <Datasets catalog={catalog} />; break;
      case "/performance": content = <PerformancePage catalog={catalog} />; break;
      case "/shap": content = <Explorer method="shap" />; break;
      case "/lime": content = <Explorer method="lime" />; break;
      case "/stability": content = <Stability />; break;
      case "/diagnostics": content = <DiagnosticsPage />; break;
      case "/reports": content = <Reports catalog={catalog} />; break;
      case "/methodology": content = <Methodology />; break;
    }
  }
  return <div className="shell">
    <a className="skip" href="#main">Skip to content</a>
    <aside className={`sidebar ${open ? "open" : ""}`} id="site-navigation">
      <a className="brand" href="/"><span><Network size={21} /></span><div>Evasight<small>RESEARCH WORKSPACE</small></div></a>
      <nav aria-label="Primary">{pages.map(({ path, title, icon: Icon }) =>
        <a href={path} key={path} aria-current={page.path === path ? "page" : undefined}>
          <Icon size={18} aria-hidden="true" />{title}</a>)}</nav>
      <div className="sidebar-footer"><ShieldCheck size={16} /><div>Local research mode<small>Read-only evidence</small></div></div>
    </aside>
    {open && <button className="scrim" aria-label="Close navigation" onClick={() => setOpen(false)} />}
    <div className="workspace">
      <header className="topbar">
        <button className="mobile-toggle" aria-label={open ? "Close navigation" : "Open navigation"} aria-expanded={open}
          aria-controls="site-navigation" onClick={() => setOpen(!open)}>{open ? <X size={21} /> : <Menu size={21} />}</button>
        <div><span>Workspace</span><b>/</b><strong>{page.title}</strong></div>
        <span className="top-status"><i /> Local evidence</span>
      </header>
      <main id="main">
        {page.path !== "/" && <div className="page-title"><h1>{page.title}</h1></div>}
        {content}
        <footer>Evasight · Explainable Network Intrusion Detection Research</footer>
      </main>
    </div>
  </div>;
}

createRoot(document.getElementById("root")!).render(<App />);
