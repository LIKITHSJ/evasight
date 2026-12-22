import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./browser",
  workers: 1,
  use: {
    ...devices["Desktop Edge"],
    channel: "msedge",
    baseURL: process.env.EVASIGHT_URL ?? "http://127.0.0.1:8765",
    viewport: { width: 1440, height: 1000 },
  },
});
