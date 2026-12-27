import { createRoot } from "react-dom/client";
import type { PointerEvent, ReactNode } from "react";
import { useCallback, useEffect, useId, useMemo, useRef, useState } from "react";
import { ChevronDown, Menu, X } from "lucide-react";
import {
  agreement, distinct, median, number, passes, useEvidence,
} from "./data";
import type { Catalog, DiagnosticRun, Diagnostics, Document, Evidence, Ledger, Performance, Row, Rows } from "./data";
import { enabled, useJob, usePool } from "./execution";
import type { Capabilities, Explanation, Job, Operation } from "./execution";
import "./styles.css";

const pages = [
  { path: "/", title: "Overview", group: "Study" },
  { path: "/stability", title: "Explanation stability", group: "Study" },
  { path: "/performance", title: "Model performance", group: "Study" },
  { path: "/datasets", title: "Dataset explorer", group: "Study" },
  { path: "/predict", title: "Prediction & explanations", group: "Try the models" },
  { path: "/shap", title: "SHAP explorer", group: "Earlier trials" },
  { path: "/lime", title: "LIME explorer", group: "Earlier trials" },
  { path: "/diagnostics", title: "Phase 6 diagnostics", group: "Earlier trials" },
  { path: "/reports", title: "Research reports", group: "Reference" },
  { path: "/methodology", title: "About & methodology", group: "Reference" },
];
const page = pages.find(({ path }) => path === window.location.pathname) ?? pages[0];
document.title = `${page.title} | Evasight`;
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
const models = ["XGBoost, seed 0", "XGBoost, seed 1", "XGBoost, seed 2", "MLP, seed 0", "MLP, seed 1", "MLP, seed 2"];
// Evaded flows, gain in AUC and the ends of its 95% interval, from Tables 2, 3 and 4 of the paper.
const steps = [
  { name: "First analysis", finding: "At first, instability seemed to help all three XGBoost models.",
    note: "Threshold 0.5, every flow treated as independent. Only XGBoost is shown for this step.",
    rows: [[1530, 0.033, 0.029, 0.038], [1285, 0.027, 0.023, 0.031], [1646, 0.049, 0.044, 0.054]] },
  { name: "Near-copies together", finding: "Most of the gain went away once near-identical flows were kept together.",
    note: "Threshold 0.5. Absolute SHAP distance, which also carries the size of the explanation, is left out in this step.",
    rows: [[1530, 0.011, -0.012, 0.032], [1285, 0.008, -0.014, 0.028], [1646, 0.029, 0.004, 0.058]] },
  { name: "Stricter threshold", finding: "Explanation instability gave no clear gain over the model score in any of the six models.",
    note: "Main measure. Threshold set for a 1% false-positive rate on validation data. For XGBoost, a gain of up to about 0.05 cannot be ruled out.",
    rows: [[3256, 0.013, -0.024, 0.053], [2940, -0.001, -0.040, 0.031], [3514, 0.014, -0.034, 0.057],
      [1073, 0, -0.001, 0], [1237, 0, -0.001, 0.002], [890, 0, -0.001, 0.001]] },
];
const groupNames: Record<string, string> = {
  evaded: "Evaded", changed_non_evaded: "Changed, still detected", unchanged: "Could not be changed",
};
const groupName = (value: unknown) => groupNames[String(value)] ?? String(value);
const signed = (value: number) => `${value > 0 ? "+" : value < 0 ? "\u2212" : ""}${Math.abs(value).toFixed(3)}`;
const at = (value: number) => `${50 + value / 0.06 * 50}%`;

function Card({ title, children, aside }: { title: string; children: ReactNode; aside?: ReactNode }) {
  return <section className="card"><header><h2>{title}</h2>{aside}</header>{children}</section>;
}

function Badge({ children, warning = false }: { children: ReactNode; warning?: boolean }) {
  return <span className={`badge ${warning ? "warning" : ""}`}>{children}</span>;
}

function Notice({ children }: { children: ReactNode }) {
  return <div className="notice">{children}</div>;
}

function State({ error }: { error?: string }) {
  return error ? <Notice>{error}</Notice> : <div className="state" role="status">Loading local evidence…</div>;
}

function Provenance({ item }: { item: Evidence }) {
  return <details className="provenance"><summary>Evidence provenance</summary>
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
      {value !== 0 && <i className={value < 0 ? "negative" : ""} style={{ width: `${Math.abs(value) / max * (signed ? 50 : 100)}%` }} />}
    </div><b>{number(value, 5)}</b></div>)}</div>;
}

function Table({ items, columns }: { items: Row[]; columns: [string, string][] }) {
  if (!items.length) return <div className="state">No records match this selection.</div>;
  return <div className="table-wrap"><table><thead><tr>{columns.map(([id, name]) =>
    <th scope="col" key={id}>{name}</th>)}</tr></thead><tbody>
    {items.map((row, index) => <tr key={index}>{columns.map(([id]) =>
      <td key={id} className={typeof row[id] === "number" ? "n" : undefined}>{number(row[id], 5)}</td>)}</tr>)}</tbody></table></div>;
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
  const [step, setStep] = useState(2);
  const { finding, note, rows } = steps[step];
  return <Card title="Main result" aside={<span className="muted">UNSW-NB15, evaded against benign flows</span>}>
    <div className="steps" role="group" aria-label="Step of the analysis">{steps.map(({ name }, i) =>
      <button key={name} aria-pressed={i === step} onClick={() => setStep(i)}>{i + 1}. {name}</button>)}</div>
    <p className="finding" aria-live="polite">{finding}</p>
    <div className="table-wrap"><table className="numbers"><thead><tr><th scope="col">Model</th>
      <th scope="col" className="num">Evaded flows</th><th scope="col" className="num">Gain in AUC</th>
      <th scope="col">95% interval</th><th scope="col" className="plot">No gain is the line at 0</th></tr></thead>
      <tbody>{models.map((model, i) => {
        const [evaded, gain, low, high] = rows[i] ?? [null, 0, 0, 0];
        const shown = evaded !== null;
        return <tr key={model} className={shown ? "" : "absent"}><td>{model}</td>
          <td className="num">{shown ? number(evaded) : "\u2013"}</td><td className="num">{shown ? signed(gain) : "\u2013"}</td>
          <td>{shown ? `${signed(low)} to ${signed(high)}` : "not shown"}</td>
          <td className="plot"><div className={`interval ${low > 0 ? "above" : ""}`} aria-hidden="true">
            <i style={{ left: at(low), right: `calc(100% - ${at(high)})` }} /><b style={{ left: at(gain) }} /></div></td></tr>;
      })}</tbody>
      <tfoot><tr><td colSpan={4} /><td className="plot"><div className="axis" aria-hidden="true">
        {[-0.05, 0, 0.05].map((tick) => <span key={tick} style={{ left: at(tick) }}>{tick ? signed(tick).slice(0, 5) : "0"}</span>)}
      </div></td></tr></tfoot></table></div>
    <p className="muted">{note} Source: Table {step + 2} of the paper.</p>
  </Card>;
}

const budgets = [0, 0.1, 0.25, 0.5, 1];
const sent = [[0, 0], [0.8, 3], [2.1, 2], [2.9, 4], [4.2, 0], [5, 3]];
const replies = [0, 5, 4, 6, 0, 4];
type View = { yaw: number; target: number; pitch: number; row: number };
type Block = { x: number; z: number; parts: [number, number, number[]][] };

type Range = [number, number];

// Fits a box of the given size into the canvas at every angle and returns its projection.
function openScene(canvas: HTMLCanvasElement, view: View, [x0, x1]: Range, [y0, y1]: Range, [z0, z1]: Range) {
  const context = canvas.getContext("2d");
  const { clientWidth: width, clientHeight: height } = canvas;
  if (!context || !width) return null;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  context.scale(ratio, ratio);
  context.textBaseline = "middle";
  context.textAlign = "center";
  const [sinY, cosY, sinP, cosP] = [Math.sin(view.yaw), Math.cos(view.yaw), Math.sin(view.pitch), Math.cos(view.pitch)];
  const project = (x: number, y: number, z: number) => {
    const away = z * cosY - x * sinY;
    const depth = 30 + away * cosP - y * sinP;
    return [(x * cosY + z * sinY) / depth, (y * cosP + away * sinP) / depth, depth];
  };
  const corners = [x0, x1].flatMap((x) => [y0, y1].flatMap((y) => [z0, z1].map((z) => project(x, y, z))));
  const [xs, ys] = [corners.map(([x]) => x), corners.map(([, y]) => y)];
  const [left, right, low, high] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const zoom = Math.min((width - 16) / (right - left), (height - 20) / (high - low));
  const place = (x: number, y: number, z: number) => {
    const [across, up, depth] = project(x, y, z);
    return [width / 2 + (across - (left + right) / 2) * zoom, height / 2 - (up - (low + high) / 2) * zoom, depth];
  };
  const line = (from: number[], to: number[], color: string) => {
    context.beginPath();
    context.moveTo(from[0], from[1]);
    context.lineTo(to[0], to[1]);
    context.strokeStyle = color;
    context.stroke();
  };
  const text = (value: string, [x, y]: number[], color: string, strong = false) => {
    context.font = `${strong ? "600 " : ""}12.5px system-ui, sans-serif`;
    context.fillStyle = color;
    const room = context.measureText(value).width / 2 + 2;
    context.fillText(value, Math.min(width - room, Math.max(room, x)), y);
  };
  return { context, place, line, text, sinY, cosY };
}

function Scene({ draw, goal = 0, label, onHover }: {
  draw: (canvas: HTMLCanvasElement, view: View) => void; goal?: number; label: string;
  onHover?: (canvas: HTMLCanvasElement, view: View, x: number, y: number) => void;
}) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const view = useRef<View>({ yaw: 0.1, target: -0.5, pitch: 0.5, row: 0 });
  useEffect(() => {
    const node = canvas.current;
    if (!node) return;
    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let frame = 0;
    const tick = () => {
      const now = view.current;
      const [turn, move] = [now.target - now.yaw, goal - now.row];
      const done = still || Math.abs(turn) + Math.abs(move) < 0.004;
      now.yaw += done ? turn : turn * 0.07;
      now.row += done ? move : move * 0.14;
      draw(node, now);
      frame = done ? 0 : requestAnimationFrame(tick);
    };
    const observer = new ResizeObserver(() => draw(node, view.current));
    observer.observe(node);
    frame = requestAnimationFrame(tick);
    return () => { cancelAnimationFrame(frame); observer.disconnect(); };
  }, [draw, goal]);
  function move(event: PointerEvent<HTMLCanvasElement>) {
    const node = event.currentTarget;
    const now = view.current;
    if (!node.hasPointerCapture(event.pointerId)) {
      onHover?.(node, now, event.nativeEvent.offsetX, event.nativeEvent.offsetY);
      return;
    }
    now.yaw = now.target = Math.max(-1.2, Math.min(1.2, now.yaw + event.movementX * 0.008));
    now.pitch = Math.max(0.2, Math.min(1.15, now.pitch + event.movementY * 0.006));
    draw(node, now);
  }
  return <canvas ref={canvas} role="img" aria-label={label} onPointerMove={move}
    onPointerDown={(event) => event.currentTarget.setPointerCapture(event.pointerId)} />;
}

// Example flow in three dimensions: time, packet size and attack budget.
function drawFlow(canvas: HTMLCanvasElement, view: View) {
  const scene = openScene(canvas, view, [-6.9, 5.9], [0, 2.6], [-5.3, 4.5]);
  if (!scene) return;
  const { context, place, line, text, sinY, cosY } = scene;
  const shape = (points: number[][], fill: string) => {
    context.beginPath();
    points.forEach(([x, y]) => context.lineTo(x, y));
    context.closePath();
    context.fillStyle = context.strokeStyle = fill;
    context.fill();
    context.stroke();
  };
  const tone = (color: number[], light: number) => `rgb(${color.map((c) => Math.min(255, Math.round(c * light))).join(" ")})`;
  const depthOf = (row: number) => (row - 2) * 1.75;
  context.lineWidth = 0.7;
  shape([[-5.9, -4.5], [5.9, -4.5], [5.9, 4.5], [-5.9, 4.5]].map(([x, z]) => place(x, 0, z)), "#1c3355");
  const blocks: (Block & { strength: number })[] = [];
  budgets.forEach((budget, row) => {
    const z = depthOf(row);
    const strength = 0.2 + 0.8 * Math.max(0, 1 - Math.abs(row - view.row));
    line(place(-5.7, 0, z), place(5.7, 0, z), "#3a5479");
    sent.forEach(([time, size], i) => {
      const x = (time + i * budget) * 1.03 - 5.3;
      const own = 0.16 + size * 0.42;
      const added = size ? budget * 0.84 : 0;
      blocks.push({ x, z, strength, parts: [[0, own, [94, 154, 230]], [own, own + added, [226, 104, 72]]] });
      blocks.push({ x: x + 0.42, z, strength, parts: [[0, 0.16 + replies[i] * 0.42, [158, 172, 190]]] });
    });
  });
  const half = 0.17;
  blocks.sort((a, b) => place(b.x, 0, b.z)[2] - place(a.x, 0, a.z)[2]);
  for (const { x, z, parts, strength } of blocks) for (const [low, high, color] of parts) {
    if (high <= low) continue;
    context.globalAlpha = strength;
    const corner = (dx: number, y: number, dz: number) => place(x + dx * half, y, z + dz * half);
    const front = cosY > 0 ? -1 : 1;
    const side = sinY > 0 ? 1 : -1;
    shape([corner(side, low, -1), corner(side, low, 1), corner(side, high, 1), corner(side, high, -1)], tone(color, 0.74));
    shape([corner(-1, low, front), corner(1, low, front), corner(1, high, front), corner(-1, high, front)], tone(color, 1));
    shape([corner(-1, high, -1), corner(1, high, -1), corner(1, high, 1), corner(-1, high, 1)], tone(color, 1.28));
  }
  context.globalAlpha = 1;
  budgets.forEach((budget, row) => {
    const chosen = Math.abs(row - view.row) < 0.5;
    text(String(budget), place(-6.3, 0, depthOf(row)), chosen ? "#ffffff" : "#b4c3d8", chosen);
  });
  text("Time", place(0.6, 0, -5), "#b4c3d8");
  text("Budget", place(-6.3, 0, -4.6), "#b4c3d8");
}

function AttackFigure() {
  const [index, setIndex] = useState(4);
  const budget = budgets[index];
  return <figure className="attack">
    <Scene draw={drawFlow} goal={index} label="Example flow at five attack budgets. Packets grow and spread out as the budget rises." />
    <label>Attack budget <input type="range" min={0} max={4} value={index} aria-valuetext={`${budget} times the mean`}
      onChange={(event) => setIndex(Number(event.target.value))} /><output>{budget}</output></label>
    <figcaption><span className="key own">Attacker</span><span className="key added">Padding</span><span className="key reply">Server</span>
      {budget ? ` Each packet with data grows by up to ${budget} times the mean payload, and each gap by up to ${budget} times the mean gap.`
        : " The original flow, before any padding or delay."} Drag to rotate. Example flow, not measured data.</figcaption>
  </figure>;
}

const groupColors: Record<string, string> = { evaded: "#b2422a", changed_non_evaded: "#1d4f91", unchanged: "#8791a0" };
function pilotScene(canvas: HTMLCanvasElement, view: View, rows: Row[]) {
  const scene = openScene(canvas, view, [-8.2, 5.4], [0, 4.6], [-6.2, 4.4]);
  if (!scene) return null;
  const top = Math.max(1e-6, ...rows.map((row) => Number(row.maad)));
  const wide = Math.max(1e-6, ...rows.map((row) => Number(row.relative_l1)));
  const points = rows.map((row) => {
    const [x, z] = [Number(row.clean_threshold_margin) * 20 - 5, Number(row.relative_l1) / wide * 8 - 4];
    return { row, foot: scene.place(x, 0, z), head: scene.place(x, Number(row.maad) / top * 4, z) };
  }).sort((a, b) => b.foot[2] - a.foot[2]);
  return { ...scene, points, top, wide };
}

function PilotPlot({ rows }: { rows: Row[] }) {
  const [picked, setPicked] = useState<Row | null>(null);
  const draw = useCallback((canvas: HTMLCanvasElement, view: View) => {
    const scene = pilotScene(canvas, view, rows);
    if (!scene) return;
    const { context, place, line, text, points, top, wide } = scene;
    context.beginPath();
    [[-5, -4], [5, -4], [5, 4], [-5, 4]].forEach(([x, z]) => { const [a, b] = place(x, 0, z); context.lineTo(a, b); });
    context.closePath();
    context.fillStyle = "#e9eef4";
    context.fill();
    for (const step of [0, 1, 2, 3, 4, 5]) {
      line(place(step * 2 - 5, 0, -4), place(step * 2 - 5, 0, 4), "#c5ced9");
      text(String(step / 10), place(step * 2 - 5, 0, -4.6), "#59626d");
    }
    for (const step of [0, 0.5, 1]) {
      line(place(-5, 0, step * 8 - 4), place(5, 0, step * 8 - 4), "#c5ced9");
      text(number(step * wide, 2), place(-5.6, 0, step * 8 - 4), "#59626d");
    }
    line(place(-5, 0, 4), place(-5, 4, 4), "#8791a0");
    text(number(top, 4), place(-5, 4.4, 4), "#59626d");
    for (const { row, foot, head } of points) {
      const color = groupColors[String(row.group)] ?? "#59626d";
      line(foot, head, color);
      const shade = context.createRadialGradient(head[0] - 2, head[1] - 2, 1, head[0], head[1], 7);
      shade.addColorStop(0, "#ffffff");
      shade.addColorStop(0.45, color);
      context.beginPath();
      context.arc(head[0], head[1], row === picked ? 8.5 : 6, 0, Math.PI * 2);
      context.fillStyle = shade;
      context.fill();
    }
    text("Start above threshold", place(0, 0, -5.9), "#1c2127");
    text("Relative L1", place(-7.3, 0, 0), "#1c2127");
    text("MAAD", place(-5, 4.4, 4).map((value, i) => i === 1 ? value - 15 : value), "#1c2127");
  }, [rows, picked]);
  function hover(canvas: HTMLCanvasElement, view: View, x: number, y: number) {
    const near = pilotScene(canvas, view, rows)?.points.map(({ row, head }) => ({ row, far: Math.hypot(head[0] - x, head[1] - y) }))
      .sort((a, b) => a.far - b.far)[0];
    draw(canvas, view);
    setPicked(near && near.far < 14 ? near.row : null);
  }
  return <figure className="pilot">
    <Scene draw={draw} onHover={hover} label="The pilot flows by starting distance from the threshold, relative L1 and MAAD. Exact values are in the table below." />
    <figcaption>{Object.entries(groupNames).map(([id, name]) => <span className={`key ${id}`} key={id}>{name}</span>)}
      <p aria-live="polite">{picked ? `Test row ${number(picked.test_row_index)}, ${picked.attack_category}: started ${number(picked.clean_threshold_margin, 3)} above the threshold, MAAD ${number(picked.maad, 5)}, relative L1 ${number(picked.relative_l1, 3)}.`
        : "Drag to rotate. Point at a flow to read its values."}</p></figcaption>
  </figure>;
}

function Overview({ catalog }: { catalog: Catalog }) {
  const diagnostic = useEvidence<Document<Diagnostics>>("/api/results/diagnostics");
  const capabilities = useEvidence<Capabilities>("/api/local/capabilities");
  const methods = capabilities.value?.methods;
  const results = diagnostic.value?.data.methods;
  const residual = results && median(distinct(results.shap.records).map((record) => Math.abs(record.residual ?? NaN)));
  const quality = results && distinct(results.lime.records).filter((record) => passes(record, "lime")).length;
  return <>
    <section className="intro"><div>
      <h1>Intrusion detection: does an unstable explanation reveal evasion?</h1>
      <p className="lead">An attacker can pad or delay packets until a detector stops raising an alert. We tested whether the
        explanation of such a flow gives it away, using three public datasets.</p>
      <p>At the full budget and a strict alert threshold, 19% to 23% of detected attacks got past XGBoost on UNSW-NB15,
        and 6% to 9% got past the neural networks.</p>
      <div className="actions"><a className="button primary" href="/predict">Try a prediction</a>
        <a className="button" href="/methodology">About the study</a></div></div>
      <AttackFigure />
    </section>
    <MainResult />
    <div className="grid overview-grid">
      <Card title="Datasets" aside={<a href="/datasets">Explore datasets</a>}>
        <Table items={catalog.datasets.map(({ name, partitions }) => ({ name, train: partitions.train.rows,
          val: partitions.val.rows, test: partitions.test.rows }))} columns={[
          ["name", "Dataset"], ["train", "Training flows"], ["val", "Validation"], ["test", "Test"]]} />
      </Card>
      <Card title="Explanation methods">
        <div className="hero-data">
          <div className="hero-data-head"><strong>In use now</strong><span>CIC-IDS2017 MLP</span></div>
          {methods ? <>
            <div className="hero-measure"><span>SHAP · Phase 10B</span><Badge warning={methods.shap !== "qualified"}>{methods.shap}</Badge></div>
            <div className="hero-measure"><span>LIME · Phase 10C</span><Badge warning={methods.lime !== "qualified"}>{methods.lime}</Badge></div>
          </> : <State error={capabilities.error} />}
          <div className="hero-data-head historical"><strong>Earlier trial</strong><span>Historical · Phase 6</span></div>
          {results ? <>
            <div className="hero-measure"><span>SHAP median absolute residual</span><b>{number(residual, 4)}</b></div>
            <div className="hero-measure"><span>LIME joint quality passes</span><b>{quality} / {distinct(results.lime.records).length}</b></div>
            <div className="hero-measure"><span>Development originals</span><b>{results.shap.registry.development_ids.length}</b></div>
          </> : <State error={diagnostic.error} />}
          <small>The earlier settings were tested on validation flows and are kept as recorded.</small>
        </div>
      </Card>
    </div>
    <Card title="Experiment record" aside={<a target="_blank" rel="noopener" href="/api/documents/reproducibility">Reproducibility record</a>}>
      <div className="timeline">{phases.map(([phase, title, status]) => <div key={phase}>
        <span>{phase}</span><div><strong>{title}</strong><small>{status}</small></div></div>)}</div>
    </Card>
    <Notice>Operational evasion detection remains unvalidated. All results come from public testbed data, and the changes
      were made to flow features, not to real packets.</Notice>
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
  const predictions = useEvidence<Rows>(`/api/predictions?limit=10&offset=${offset}`, true);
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
      <div className="pagination"><label>Go to position <input type="number" min={0} max={predictions.value.total - 1} value={offset}
        onChange={(event) => setOffset(Math.max(0, Math.min(predictions.value!.total - 1, Math.floor(Number(event.target.value)) || 0)))} /></label>
        <button disabled={!offset} onClick={() => setOffset(Math.max(0, offset - 10))}>Previous</button>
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
  const observations = data.value?.rows;
  const shown = useMemo(() => observations?.filter((row) => group === "all" || row.group === group) ?? [], [observations, group]);
  const crossing = groupValues("evaded");
  const retained = groupValues("changed_non_evaded");
  const pairCount = crossing.length * retained.length;
  const delta = pairCount ? crossing.flatMap((a) => retained.map((b) => Math.sign(a - b)))
    .reduce((total, value) => total + value, 0) / pairCount : null;
  return <>
    <Notice>Pilot only: 24 flows from CIC-IDS2017. The larger study found no clear gain from explanation instability.
      See the main result on the <a href="/">Overview page</a>.</Notice>
    <Notice>Retrospective Phase 4R and Phase 5 evidence. Group differences are confounded by capture, category and original score margin.</Notice>
    <div className="filters"><Select label="Archived sensitivity condition" value={budget} onChange={(value) => { setBudget(value); setGroup("all"); }}>
      {["0.1", "0.25", "0.5", "1"].map((value) => <option key={value}>{value}</option>)}</Select>
      <Select label="Observation group" value={group} onChange={setGroup}><option value="all">All groups</option>
        {groups.map((row) => <option key={String(row.group)} value={String(row.group)}>{groupName(row.group)}</option>)}</Select></div>
    <div className="grid">
      <Card title="Median MAAD by group">{summary.value ? <Bars items={groups.flatMap((row): [string, number][] =>
        typeof row.median === "number" ? [[`${groupName(row.group)} (n=${row.n})`, row.median]] : [])} /> : <State error={summary.error} />}</Card>
      <Card title="Group counts">{summary.value ? <Table items={groups.map((row) => ({ ...row, group: groupName(row.group) }))} columns={[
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
    {budget !== "1" && <p className="muted">The comparison of evaded and still detected flows is shown for condition 1 only.</p>}
    {data.value && <Card title="The pilot flows in three measurements">
      {budget === "1" && <p>Among the flows that changed, the ones that evaded had started closest to the threshold. That
        alone can explain why their explanations moved more.</p>}<PilotPlot key={`${budget} ${group}`} rows={shown} /></Card>}
    <Card title="Archived observation stability">{data.value ? <><Table
      items={shown
        .map((row) => ({ ...row, group: groupName(row.group) }))} columns={[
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
        Exact session and timestamp identity remain unresolved.</p><a target="_blank" rel="noopener" href="/api/documents/qualification">Qualification report</a>
        {ledger.value && <Provenance item={ledger.value.artifact} />}</Card>
      <Card title="Research decisions"><ul className="decision-list"><li><Badge>Completed</Badge> Guarded development diagnostics</li>
        <li><Badge warning>Inconclusive</Badge> Generalizable surrogate fidelity</li><li><Badge warning>Blocked</Badge> Independent paired validation</li>
        <li><Badge warning>Blocked</Badge> Operational incremental value</li></ul>
        <a target="_blank" rel="noopener" href="/api/documents/datasets">Alternative dataset audit</a></Card>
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
      Download CSV</a></Card>)}</div>
    <Card title="Evidence inventory"><Table items={Object.values(catalog.artifacts).map((item) => ({
      id: item.id, experiment: item.experiment, evidence: item.evidence, state: item.state, sha256: item.sha256,
    }))} columns={[["id", "Artifact"], ["experiment", "Experiment"], ["evidence", "Evidence scope"],
      ["state", "Local state"], ["sha256", "SHA-256"]]} /></Card>
  </>;
}

function Methodology() {
  return <div className="grid">
    <Card title="Research scope"><p>Evasight examines how attribution methods explain network-flow intrusion classifiers.
      SHAP and LIME support different interpretations. Quality thresholds and evidence provenance
      accompany the archived values.</p><Notice>Local execution uses qualified original records. Experimental explanation quality
      and operational detector validation are separate research questions.</Notice></Card>
    <Card title="Authors and repository"><p>Sharath D T and Likhith S J</p><p>Manuscript status: complete draft, not yet submitted.</p>
      <a href="https://github.com/LIKITHSJ/evasight">Repository</a></Card>
    <Card title="Research documents"><ul className="links">
      {[["paper", "Paper, complete draft"], ["manuscript", "Earlier working manuscript"], ["protocol", "Original-flow protocol"], ["quality", "Explanation quality results"],
        ["reproducibility", "Reproducibility record"], ["readiness", "Application readiness"]].map(([id, title]) =>
        <li key={id}><a target="_blank" rel="noopener" href={`/api/documents/${id}`}>{title}</a></li>)}</ul></Card>
  </div>;
}

function probability(value: number) {
  if (value < 1 && value > 0.9999995) return "> 0.999999";
  if (value > 0 && value < 0.0000005) return "< 0.000001";
  return number(value, 6);
}

function strongest(explanation: Explanation): [string, number][] {
  return (explanation.weights?.map((weight, i): [string, number] => [explanation.features[i], weight]) ?? [])
    .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 12);
}

// The page keeps the result, so the file can be saved after the service has discarded the job.
function ReportLink({ job, children }: { job: Job; children: ReactNode }) {
  const file = useMemo(() => `data:application/json;charset=utf-8,${encodeURIComponent(JSON.stringify(job, null, 2))}`, [job]);
  return <a className="button" href={file} download={`evasight-${job.id}.json`}>{children}</a>;
}

function Comparison({ jobs }: { jobs: Job[] }) {
  const [first, second] = jobs.map((job) => ({ job, name: job.result!.explanation!.method.toUpperCase(),
    items: strongest(job.result!.explanation!) }));
  const common = first.items.filter(([feature]) => second.items.some(([other]) => other === feature)).length;
  return <Card title="SHAP and LIME compared" aside={<ReportLink job={first.job}>Save {first.name} report</ReportLink>}>
    <p>{common} of the 12 strongest features appear in both lists{common ? ", shown in bold" : ""}. The two methods answer different
      questions, so compare which features appear and not the size of the numbers.</p>
    <div className="grid">{[first, second].map(({ name, items }, side) => <ol className="ranking" key={name} aria-label={`${name} ranking`}>
      <li className="head">{name}</li>
      {items.map(([feature, weight]) => {
        const shared = (side ? first : second).items.some(([other]) => other === feature);
        return <li key={feature} className={shared ? "shared" : ""}><span>{feature}</span><b>{number(weight, 4)}</b></li>;
      })}</ol>)}</div>
  </Card>;
}

function Prediction({ catalog }: { catalog: Catalog }) {
  const capabilities = useEvidence<Capabilities>("/api/local/capabilities");
  const [dataset, setDataset] = useState("cic2017");
  const [model, setModel] = useState("cic2017-full-mlp");
  const [q, setQ] = useState("");
  const [selected, setSelected] = useState("");
  const models = capabilities.value?.models.filter((item) => item.dataset === dataset) ?? [];
  const activeModel = models.find((item) => item.id === model) ?? models[0];
  const pool = usePool(activeModel?.state === "qualified" ? activeModel.id : undefined);
  const jobs = useJob();
  if (!capabilities.value) return <State error={capabilities.error} />;
  const records = pool.rows ?? [];
  const token = q.trim().toLowerCase();
  const exact = records.filter((item) => item.category.toLowerCase() === token);
  const matches = exact.length ? exact
    : records.filter((item) => item.category.toLowerCase().includes(token) || String(item.position).includes(token));
  const counts = new Map<string, number>();
  records.forEach(({ category }) => counts.set(category, (counts.get(category) ?? 0) + 1));
  const record = records.find((item) => String(item.position) === selected);
  const methods = activeModel?.methods;
  const nameOf = (id?: string) => {
    const found = capabilities.value?.models.find((item) => item.id === (id ?? "cic2017-full-mlp"));
    return found ? `${catalog.datasets.find((item) => item.id === found.dataset)?.name} · ${found.label}` : "";
  };
  const latest: Job | undefined = jobs.done.slice(-1)[0];
  const result = latest?.result;
  const explanation = result?.explanation;
  const same = jobs.done.filter((item) => item.result?.explanation && item.result.model === result?.model
    && item.result.original.position === result?.original.position);
  const other: Job | undefined = explanation && same.filter((item) => item.result?.explanation?.method !== explanation.method).slice(-1)[0];
  const stale = result && (result.original.position !== record?.position || (result.model ?? "cic2017-full-mlp") !== activeModel?.id);
  const items = explanation ? strongest(explanation) : [];
  function choose(nextDataset: string, nextModel: string) {
    setDataset(nextDataset);
    setModel(nextModel);
    setQ("");
    setSelected("");
  }
  function run(operation: Operation) {
    if (activeModel && record) void jobs.submit(activeModel.id, record.position, operation);
  }
  return <>
    <Notice>Local original-flow research. The dataset label and the model prediction are shown separately.
      Experimental explanations carry per-result quality flags.</Notice>
    <div className="grid">
      <Card title="1. Choose a record" aside={<Badge>Offline</Badge>}>
        <div className="filters">
          <Select label="Dataset" value={dataset} onChange={(value) => choose(value, "")}>
            {catalog.datasets.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
          </Select>
          <Select label="Model" value={activeModel?.id ?? ""} onChange={(value) => choose(dataset, value)}>
            {([["Ready to run", true], ["Listed only, cannot run", false]] as const).map(([name, ready]) => {
              const group = models.filter((item) => (item.state === "qualified") === ready);
              return group.length > 0 && <optgroup label={name} key={name}>
                {group.map((item) => <option key={item.id} value={item.id}>{item.label}</option>)}</optgroup>;
            })}
          </Select>
        </div>
        {activeModel && <p><Badge warning={activeModel.state !== "qualified"}>{activeModel.state}</Badge> {activeModel.reason}</p>}
        {activeModel?.warning && <Notice>{activeModel.warning}</Notice>}
        {activeModel?.state === "qualified" && (pool.rows ? <>
          <label className="search">Search by type or test position
            <input type="search" value={q} maxLength={48} placeholder="For example, DoS or 101286"
              onChange={(event) => setQ(event.target.value)} /></label>
          <div className="types" role="group" aria-label="Types of traffic">
            <button aria-pressed={!token} onClick={() => setQ("")}>All ({records.length})</button>
            {[...counts].map(([category, count]) => <button key={category} aria-pressed={token === category.toLowerCase()}
              onClick={() => setQ(category)}>{category} ({count})</button>)}
          </div>
          {matches.length ? <RecordList matches={matches} total={records.length} selected={selected} onChange={setSelected} />
            : <p role="status">No record matches “{q.trim()}”. These {records.length} records contain only the types listed above.</p>}
          {pool.missing > 0 && <p className="muted">{pool.missing} more records cannot be listed here.</p>}
        </> : <State error={pool.error} />)}
      </Card>
      <Card title="2. Run the model">
        <p role="status">{record ? <>Chosen: <strong>{record.position}, {record.category}</strong></>
          : activeModel?.state === "qualified" ? "Choose a record from the list first." : "This model cannot be run. Choose another one."}</p>
        <div className="actions">
          <button className="primary" disabled={!record || jobs.busy || !enabled(methods?.predict)} onClick={() => run("predict")}>Generate prediction</button>
          <button disabled={!record || jobs.busy || !enabled(methods?.shap)} onClick={() => run("shap")}>Request SHAP</button>
          <button disabled={!record || jobs.busy || !enabled(methods?.lime)} onClick={() => run("lime")}>Request LIME</button>
        </div>
        <p>SHAP <Badge warning={methods?.shap !== "qualified"}>{methods?.shap ?? "disabled"}</Badge>{" "}
          LIME <Badge warning={methods?.lime !== "qualified"}>{methods?.lime ?? "disabled"}</Badge></p>
        {activeModel?.state === "qualified" && !enabled(methods?.lime) && <p className="muted">LIME was not qualified for this model.</p>}
        <p className="muted">One job runs at a time and stops after {capabilities.value.job_timeout_seconds} seconds.
          SHAP and LIME also make the prediction. Run both on one record to compare them.</p>
        {jobs.busy && <div role="status" className="actions">
          <span>{jobs.job?.status === "cancelling" ? "Cancelling worker…" : "Computing in a guarded worker…"}</span>
          <button disabled={!jobs.active || jobs.job?.status === "cancelling"} onClick={() => void jobs.cancel()}>Cancel job</button>
        </div>}
        {jobs.error && <Notice>{jobs.error}</Notice>}
        {jobs.job && ["cancelled", "failed", "timed-out"].includes(jobs.job.status) &&
          <Notice>{jobs.job.detail ?? "Job cancelled."}</Notice>}
      </Card>
    </div>
    {stale && <Notice>The result below belongs to an earlier choice: record {result.original.position}, {nameOf(result.model)}.
      {record ? " Run the model to see the record you have chosen now." : ""}</Notice>}
    {latest && result && <Card title={`Prediction for test position ${result.original.position}`}
      aside={<ReportLink job={latest}>Export JSON report</ReportLink>}>
      <p>Model: {nameOf(result.model)}</p>
      {result.warning && <Notice>{result.warning}</Notice>}
      <Stats items={[
        ["Model decision", result.prediction ? "Malicious" : "Benign", "Calibrated decision"],
        ["Dataset reference", result.original.label ? "Malicious" : "Benign", result.original.category],
        ["Raw probability", probability(result.raw), "Before calibration"],
        ["Calibrated probability", probability(result.calibrated), `Malicious from ${number(result.threshold, 2)}`],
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
    {latest && other && <Comparison jobs={[other, latest]} />}
  </>;
}

function RecordList({ matches, total, selected, onChange }: {
  matches: { position: number; category: string }[]; total: number; selected: string; onChange: (value: string) => void;
}) {
  const id = useId();
  return <div className="records"><label htmlFor={id}>Original record</label>
    <select id={id} size={8} value={selected} onChange={(event) => onChange(event.target.value)}>
      {matches.map((item) => <option value={item.position} key={item.position}>{item.position} · {item.category}</option>)}
    </select>
    <small>{matches.length === total ? `All ${total} records are listed. Scroll the list to see more.` : `${matches.length} of ${total} records`}</small></div>;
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
      <a className="brand" href="/">Evasight<small>Explainable intrusion detection</small></a>
      <nav aria-label="Primary">{[...new Set(pages.map(({ group }) => group))].map((group) =>
        <div className="nav-group" key={group}><span>{group}</span>{pages.filter((item) => item.group === group)
          .map(({ path, title }) => <a href={path} key={path}
            aria-current={page.path === path ? "page" : undefined}>{title}</a>)}</div>)}</nav>
      <div className="sidebar-footer">Runs on this computer only. Recorded results cannot be edited here.</div>
    </aside>
    {open && <button className="scrim" aria-label="Close navigation" onClick={() => setOpen(false)} />}
    <div className="workspace">
      <header className="topbar">
        <button className="mobile-toggle" aria-label={open ? "Close navigation" : "Open navigation"} aria-expanded={open}
          aria-controls="site-navigation" onClick={() => setOpen(!open)}>{open ? <X size={21} /> : <Menu size={21} />}</button>
        <strong>{page.title}</strong>
      </header>
      <main id="main">
        {page.path !== "/" && <div className="page-title"><h1>{page.title}</h1></div>}
        {content}
        <footer>Evasight, a study of explainable network intrusion detection by Sharath D T and Likhith S J</footer>
      </main>
    </div>
  </div>;
}

createRoot(document.getElementById("root")!).render(<App />);
