// E2E test template (improvement #102; repaired 2026-12-06 Phase 1:
// page.setOffline was never a real Playwright API -- it is
// context.setOffline -- and the suite had no playwright.config.mjs to give
// it a baseURL, so it could only ever fail. Local gate; see ci.yml for why
// this does not run on GitHub.)
import { test, expect } from "@playwright/test";

test("homepage loads and shows fleet status", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("h1")).toContainText("Gale");
  await expect(page.locator("#main")).toBeVisible();
  // Check performance: first contentful paint < 1s
  const fcp = await page.evaluate(() => {
    const entries = performance.getEntriesByType("paint");
    return entries.find(e => e.name === "first-contentful-paint");
  });
  expect(fcp).toBeDefined();
  expect(fcp.startTime).toBeLessThan(1000);
});

test("command palette opens with Ctrl+K", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Control+k");
  await expect(page.locator("dialog#palette")).toBeVisible();
});

test("offline fallback works", async ({ page, context }) => {
  await page.goto("/");
  // First load registers the service worker; reload once (still online) so
  // it ACTIVATES and controls the page, otherwise the offline reload below
  // has no precache to fall back on and the test measures a race, not SW.
  await page.reload();
  await page.waitForFunction(() => !!navigator.serviceWorker?.controller, null, { timeout: 10_000 });
  await context.setOffline(true);
  await page.reload();
  await expect(page.locator("main")).toContainText("Gale");
  await context.setOffline(false);
});