import { expect, test } from "@playwright/test";
import type { APIRequestContext, Page } from "@playwright/test";
import { mkdir } from "node:fs/promises";

const screens = [
  ["/", "Intrusion detection", "overview"],
  ["/predict", "Prediction & explanations", "prediction"],
  ["/datasets", "Dataset explorer", "datasets"],
  ["/performance", "Model performance", "performance"],
  ["/shap", "SHAP explorer", "shap"],
  ["/lime", "LIME explorer", "lime"],
  ["/stability", "Explanation stability", "stability"],
  ["/diagnostics", "Phase 6 diagnostics", "diagnostics"],
  ["/reports", "Research reports", "reports"],
  ["/methodology", "About & methodology", "methodology"],
];

test("render and capture all research pages without browser errors", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(`${message.location().url} ${message.text()}`);
  });
  await mkdir("test-results/screenshots", { recursive: true });
  for (const [path, title, name] of screens) {
    await page.goto(path);
    await expect(page.getByRole("heading", { name: new RegExp(title), level: 1 })).toBeVisible();
    await expect(page.getByText("Loading local evidence…")).toHaveCount(0);
    await page.screenshot({ path: `test-results/screenshots/${name}.png`, fullPage: true });
  }
  expect(errors).toEqual([]);
});

test("guarded prediction, qualified SHAP, qualified empirical LIME and cancellation", async ({ page, request }) => {
  test.setTimeout(60000);
  await page.goto("/predict");
  await page.getByLabel("Dataset", { exact: true }).selectOption("unsw");
  await expect(page.getByRole("button", { name: "Generate prediction" })).toBeDisabled();
  await page.getByLabel("Dataset", { exact: true }).selectOption("cic2017");
  const pool = await (await request.get("/api/local/originals")).json();
  const original = pool.rows[0];
  await page.getByRole("searchbox").fill(String(original.position));
  await page.getByLabel("Original record").selectOption(String(original.position));
  const responses = (operation: string) => page.waitForResponse((response) =>
    response.url().endsWith("/api/local/jobs") && response.request().method() === "POST"
    && response.request().postDataJSON().operation === operation);
  const prediction = responses("predict");
  await page.getByRole("button", { name: "Generate prediction" }).click();
  const accepted = await prediction;
  expect(accepted.status()).toBe(202);
  const initial = await accepted.json();
  await expect(page.getByRole("heading", { name: `Prediction for test position ${original.position}` })).toBeVisible({ timeout: 30000 });
  const result = await (await request.get(`/api/local/jobs/${initial.id}`)).json();
  const reference = await (await request.get(`/api/predictions?offset=${original.position}&limit=1`)).json();
  expect(result.result.raw).toBeCloseTo(reference.rows[0].raw, 6);
  expect(result.result.calibrated).toBeCloseTo(reference.rows[0].calibrated, 6);
  expect(await page.getByRole("meter", { name: "Calibrated probability" }).getAttribute("value"))
    .toBe(String(result.result.calibrated));
  const download = page.waitForEvent("download");
  await page.getByRole("link", { name: "Export JSON report" }).click();
  expect((await download).suggestedFilename()).toContain(initial.id);
  const limeAccepted = responses("lime");
  await page.getByRole("button", { name: "Request LIME" }).click();
  const limeJob = await (await limeAccepted).json();
  await expect(page.getByRole("heading", { name: "LIME explanation" })).toBeVisible({ timeout: 30000 });
  await expect(page.getByText(/Anchor-weighted empirical LIME.*raw positive-class probability/)).toBeVisible();
  await expect(page.getByText(/LIME · raw .* · held-out weighted R² .* · anchor error .* · anchor fitting weight 25%/)).toBeVisible();
  const limeResponse = await request.get("/api/local/jobs/" + limeJob.id + "/report");
  expect(limeResponse.ok()).toBeTruthy();
  const limeReport = await limeResponse.json();
  const lime = limeReport.result.explanation;
  expect(lime).toMatchObject({ algorithm: "anchor-weighted-empirical-lime", output: "raw_probability", setting: 0.25 });
  expect(lime.explained_probability).toBeCloseTo(limeReport.result.raw, 7);
  expect(lime.weights).toHaveLength(79);
  expect(lime.state).toBe(lime.quality_pass ? "qualified" : "unreliable");
  expect(lime.quality_pass).toBe(lime.heldout_r2 !== null && lime.heldout_r2 >= 0.5 && lime.anchor_error <= 0.05);
  await expect(page.getByText(lime.quality_pass ? "Within per-result thresholds" : /Unreliable.*quality gate failed/))
    .toBeVisible();
  const limeDownload = page.waitForEvent("download");
  await page.getByRole("link", { name: "Export JSON report" }).click();
  expect((await limeDownload).suggestedFilename()).toContain(limeJob.id);
  expect(limeReport.result.wall_seconds).toBeLessThan(30);
  expect(limeReport.result.peak_working_set_bytes).toBeLessThan(2 * 1024 ** 3);
  console.log(JSON.stringify({
    limeWallSeconds: limeReport.result.wall_seconds,
    limePeakWorkingSetBytes: limeReport.result.peak_working_set_bytes,
  }));
  await page.screenshot({
    path: "test-results/screenshots/prediction-lime.png", fullPage: true,
    mask: [page.locator("table")],
  });
  await page.getByRole("button", { name: "Request LIME" }).click();
  await page.getByRole("button", { name: "Cancel job" }).click();
  await expect(page.getByText("Job cancelled.")).toBeVisible({ timeout: 30000 });
  const shapAccepted = responses("shap");
  await page.getByRole("button", { name: "Request SHAP" }).click();
  const shapJob = await (await shapAccepted).json();
  await expect(page.getByRole("heading", { name: "SHAP explanation" })).toBeVisible({ timeout: 30000 });
  await expect(page.getByText(/Permutation SHAP/)).toBeVisible();
  await expect(page.getByText("Within per-result thresholds")).toBeVisible();
  const shapResponse = await request.get("/api/local/jobs/" + shapJob.id + "/report");
  expect(shapResponse.ok()).toBeTruthy();
  const shapReport = await shapResponse.json();
  expect(shapReport.result.explanation).toMatchObject({
    algorithm: "permutation", output: "raw_probability", quality_pass: true, state: "qualified", setting: 16,
  });
  expect(shapReport.result.explanation.explained_probability).toBe(shapReport.result.raw);
  expect(shapReport.result.explanation.weights).toHaveLength(79);
  expect(shapReport.result.wall_seconds).toBeLessThan(30);
  expect(shapReport.result.peak_working_set_bytes).toBeLessThan(2 * 1024 ** 3);
  console.log(JSON.stringify({
    shapWallSeconds: shapReport.result.wall_seconds,
    shapPeakWorkingSetBytes: shapReport.result.peak_working_set_bytes,
  }));
  await page.screenshot({
    path: "test-results/screenshots/prediction-shap.png", fullPage: true,
    mask: [page.locator("table")],
  });
  await page.getByRole("button", { name: "Request SHAP" }).click();
  await page.getByRole("button", { name: "Cancel job" }).click();
  await expect(page.getByText("Job cancelled.")).toBeVisible({ timeout: 30000 });
});

test("the record list explains an empty search and keeps earlier results apart", async ({ page }) => {
  await page.goto("/predict");
  await expect(page.getByText("Choose a record from the list first.")).toBeVisible();
  await page.getByRole("searchbox").fill("web");
  await expect(page.getByText(/No record matches/)).toBeVisible();
  await page.getByRole("button", { name: /^All/ }).click();
  const list = page.getByLabel("Original record");
  const positions = await list.locator("option").evaluateAll((options) => options.map((option) => (option as HTMLOptionElement).value));
  expect(positions.length).toBeGreaterThan(8);
  await list.selectOption(positions[0]);
  await page.getByRole("button", { name: "Generate prediction" }).click();
  await expect(page.getByRole("heading", { name: `Prediction for test position ${positions[0]}` })).toBeVisible({ timeout: 30000 });
  await list.selectOption(positions[9]);
  await expect(page.getByText(/belongs to an earlier choice/)).toBeVisible();
});

test("values, filters, pagination and CSV export agree with the API", async ({ page, request }) => {
  await page.goto("/datasets");
  await page.getByLabel("Dataset", { exact: true }).selectOption("unsw");
  await expect(page.getByText("52,640", { exact: true })).toBeVisible();
  await page.goto("/performance");
  const result = await (await request.get("/api/results/performance")).json();
  const auc = Number(result.data.recomputed_metrics.isotonic_calibrated.roc_auc).toFixed(5);
  await expect(page.getByText(auc, { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Next" }).click();
  await expect(page.getByText("11–20 of 274,132")).toBeVisible();
  await page.goto("/lime");
  await expect(page.getByText(/Neither tested LIME setting passed/)).toBeVisible();
  await page.getByLabel("Representation").selectOption("discretized");
  await expect(page.getByRole("heading", { name: "Signed local surrogate weights" })).toBeVisible();
  await page.goto("/stability");
  await page.getByLabel("Archived sensitivity condition").selectOption("0.1");
  await expect(page.getByRole("heading", { name: "Group counts" })).toBeVisible();
  await page.goto("/reports");
  const downloadPromise = page.waitForEvent("download");
  await page.getByRole("link", { name: "Download CSV" }).first().click();
  expect((await downloadPromise).suggestedFilename()).toBe("evasight-datasets.csv");
});

test("overview separates current qualification from the historical trial", async ({ page, request }) => {
  const { methods } = await (await request.get("/api/local/capabilities")).json();
  await page.goto("/");
  const panel = page.locator(".hero-data");
  for (const [label, method] of [["SHAP · Phase 10B", "shap"], ["LIME · Phase 10C", "lime"]]) {
    await expect(panel.locator(".hero-measure", { hasText: label })).toContainText(methods[method]);
  }
  await expect(panel.getByText("HISTORICAL · PHASE 6")).toBeVisible();
  await expect(panel.locator(".hero-measure", { hasText: "LIME joint quality passes" })).toContainText("0 / 24");
  await expect(page.getByText("Operational evasion detection remains unvalidated.")).toBeVisible();
});

test("overview shows a method that is not qualified", async ({ page, request }) => {
  const capabilities = await (await request.get("/api/local/capabilities")).json();
  capabilities.methods.lime = "disabled";
  await page.route("**/api/local/capabilities", (route) => route.fulfill({ json: capabilities }));
  await page.goto("/");
  const lime = page.locator(".hero-measure", { hasText: "LIME · Phase 10C" });
  await expect(lime.locator(".badge.warning")).toHaveText("disabled");
});

test("mobile navigation and missing evidence state", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.route("**/api/results/diagnostics", (route) => route.fulfill({
    status: 404, contentType: "application/json", body: '{"detail":"missing"}',
  }));
  await page.goto("/");
  await expect(page.getByText("The required local evidence file is missing.")).toBeVisible();
  await page.getByRole("button", { name: "Open navigation" }).click();
  await page.getByRole("link", { name: "Dataset explorer" }).click();
  await expect(page.getByRole("heading", { name: "Dataset explorer", level: 1 })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  await page.screenshot({ path: "test-results/screenshots/mobile-datasets.png", fullPage: true });
});

async function choose(page: Page, request: APIRequestContext) {
  const { rows } = await (await request.get("/api/local/originals")).json();
  await page.goto("/predict");
  await page.getByLabel("Original record").selectOption(String(rows[0].position));
  return page.getByRole("button", { name: "Generate prediction" });
}

const id = "00000000-0000-4000-8000-000000000001";
for (const [status, detail] of [
  ["failed", "Worker failed an input, integrity or resource check. See the local log."],
  ["timed-out", "The worker exceeded its wall-clock deadline"],
]) {
  test(`a ${status} job shows its reason and can be retried`, async ({ page, request }) => {
    const run = await choose(page, request);
    await page.route("**/api/local/jobs", (route) => route.fulfill({ status: 202, json: { id, status: "running" } }));
    await page.route(`**/api/local/jobs/${id}`, (route) => route.fulfill({ json: { id, status, result: null, detail } }));
    await run.click();
    await expect(page.getByText(detail)).toBeVisible();
    await expect(page.getByRole("link", { name: "Export JSON report" })).toHaveCount(0);
    await page.unrouteAll();
    await expect(run).toBeEnabled();
    await run.click();
    await expect(page.getByRole("heading", { name: /^Prediction for test position/ })).toBeVisible({ timeout: 30000 });
    await expect(page.getByText(detail)).toHaveCount(0);
  });
}

test("a job lost by a restarted service does not lock the page", async ({ page, request }) => {
  const run = await choose(page, request);
  await page.route("**/api/local/jobs", (route) => route.fulfill({ status: 202, json: { id, status: "running" } }));
  await run.click();
  await expect(page.getByText("Job not found or expired")).toBeVisible();
  await expect(run).toBeEnabled();
  await expect(page.getByText("Computing in a guarded worker…")).toHaveCount(0);
});

test("a busy service and an unreachable service are reported", async ({ page, request }) => {
  const run = await choose(page, request);
  await page.route("**/api/local/jobs", (route) => route.fulfill({ status: 429, json: { detail: "The local worker is busy" } }));
  await run.click();
  await expect(page.getByText("The local worker is busy")).toBeVisible();
  await expect(run).toBeEnabled();
  await page.unrouteAll();
  await page.route("**/api/local/jobs", (route) => route.abort());
  await run.click();
  await expect(page.getByText("Failed to fetch")).toBeVisible();
  await expect(run).toBeEnabled();
});

test("altered evidence is refused on screen", async ({ page }) => {
  await page.route("**/api/results/diagnostics", (route) => route.fulfill({ status: 409, json: { detail: "integrity-failed" } }));
  await page.goto("/diagnostics");
  await expect(page.getByText("The evidence file failed checksum verification.").first()).toBeVisible();
});

test("an unqualified model cannot be run", async ({ page, request }) => {
  const capabilities = await (await request.get("/api/local/capabilities")).json();
  capabilities.models[0].state = "incompatible";
  capabilities.models[0].reason = "Installed ML packages differ from the qualification environment";
  await page.route("**/api/local/capabilities", (route) => route.fulfill({ json: capabilities }));
  await page.goto("/predict");
  await expect(page.getByText(capabilities.models[0].reason)).toBeVisible();
  await expect(page.getByLabel("Original record")).toHaveCount(0);
  for (const name of ["Generate prediction", "Request SHAP", "Request LIME"]) {
    await expect(page.getByRole("button", { name })).toBeDisabled();
  }
});

for (const [dataset, id] of [["cic2017", "cic2017-xgb-study"], ["cic2018", "cic2018-xgb-study"], ["unsw", "unsw-xgb-study"]]) {
  test(`${id} predicts, explains with SHAP and keeps LIME locked`, async ({ page, request }) => {
    const { rows } = await (await request.get(`/api/local/originals?model=${id}`)).json();
    await page.goto("/predict");
    await page.getByLabel("Dataset", { exact: true }).selectOption(dataset);
    await page.getByLabel("Model", { exact: true }).selectOption(id);
    await page.getByLabel("Original record").selectOption(String(rows[0].position));
    await expect(page.getByText(/High false-alarm rate/)).toHaveCount(dataset === "unsw" ? 1 : 0);
    await expect(page.getByRole("button", { name: "Request LIME" })).toBeDisabled();
    await page.getByRole("button", { name: "Generate prediction" }).click();
    await expect(page.getByRole("heading", { name: `Prediction for test position ${rows[0].position}` }))
      .toBeVisible({ timeout: 30000 });
    await expect(page.getByText(/^Model: .*XGBoost \(instability study\)$/)).toBeVisible();
    await expect(page.getByText(/High false-alarm rate/)).toHaveCount(dataset === "unsw" ? 2 : 0);
    await page.getByRole("button", { name: "Request SHAP" }).click();
    await expect(page.getByRole("heading", { name: "SHAP explanation" })).toBeVisible({ timeout: 30000 });
    await expect(page.getByText(/^Exact TreeSHAP · log-odds output/)).toBeVisible();
    await expect(page.getByText(/Do not compare their size with SHAP weights of the Full MLP/)).toBeVisible();
    await expect(page.getByText(/Use this ranking with care/)).toHaveCount(dataset === "unsw" ? 1 : 0);
    await expect(page.getByText("Within per-result thresholds")).toBeVisible();
    await page.screenshot({ path: `test-results/screenshots/${id}.png`, fullPage: true });
    // Another model must not inherit the selected record.
    await page.getByLabel("Dataset", { exact: true }).selectOption(dataset === "unsw" ? "cic2018" : "unsw");
    await expect(page.getByRole("button", { name: "Generate prediction" })).toBeDisabled();
  });
}
