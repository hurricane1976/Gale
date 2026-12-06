// GALE e2e config (added 2026-12-06 Phase 1). The old setup pointed at a
// "playwright" key inside package.json -- a key Playwright has never read;
// it wants this file. The site is only reachable from the tailnet/home LAN,
// so e2e is a LOCAL gate (never CI); both the base URL and the browser
// binary are env-overridable.
import { defineConfig } from "@playwright/test";

const executablePath = process.env.GALE_CHROME || "/usr/bin/chromium-browser";

export default defineConfig({
  testDir: "./tools/e2e",
  timeout: 30_000,
  expect: { timeout: 5_000 },
  use: {
    baseURL: process.env.GALE_E2E_BASE || "http://100.66.39.59:8090",
    launchOptions: {
      executablePath,
      args: ["--headless=new", "--no-sandbox", "--disable-dev-shm-usage"],
    },
  },
});