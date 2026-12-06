#!/usr/bin/env node
/* typecheck.mjs -- tsc wrapper with a per-file error-count ratchet.
 *
 * The codebase is untyped JS; Q4 (review 2026-12-06) decided checkJs FIRST,
 * incremental .ts migration later. checkJs on day one produces a large
 * baseline of type noise (property access on HTMLElement, missing new-API
 * types, UMD globals -- most of it already documented in gale-globals.d.ts).
 * A raw `tsc` gate would either be ignored or demand a 700-error cleanup
 * nobody agreed to; a ratchet makes the gate real: the count may go DOWN
 * (update the baseline), never UP.
 *
 * Usage:
 *   node tools/typecheck.mjs           # gate: fail if any file regressed
 *   node tools/typecheck.mjs --update  # rewrite baseline after real progress
 *
 * The incremental migration path (when a file is converted to .ts):
 *   git mv file.js file.ts && fix its errors to zero && remove it from the
 *   baseline. esbuild compiles .ts entries natively; build.mjs entries and
 *   sw.js SHELL_ASSETS names must follow the extension.
 */
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const baselinePath = join(root, "tools", "typecheck-baseline.json");
const update = process.argv.includes("--update");

let out = "";
try {
  out = execFileSync(join(root, "node_modules", ".bin", "tsc"), ["-p", "tsconfig.json"], {
    cwd: root, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"],
  });
} catch (e) {
  out = `${e.stdout || ""}${e.stderr || ""}`;
}

const counts = new Map();
for (const line of out.split("\n")) {
  const m = line.match(/^([^(]+)\(\d+,\d+\): error (TS\d+):/);
  if (!m) continue;
  const key = `${m[1]}`;
  counts.set(key, (counts.get(key) || 0) + 1);
}
const total = [...counts.values()].reduce((a, b) => a + b, 0);

if (update) {
  writeFileSync(baselinePath, `${JSON.stringify(Object.fromEntries([...counts].sort()), null, 1)}\n`);
  console.info(`typecheck: baseline updated (${total} errors across ${counts.size} files)`);
  process.exit(0);
}

let baseline = {};
try { baseline = JSON.parse(readFileSync(baselinePath, "utf8")); } catch {
  console.error("typecheck: no baseline found -- run `node tools/typecheck.mjs --update` once, then commit it");
  process.exit(1);
}

let regressions = 0;
for (const [file, n] of counts) {
  const was = baseline[file] ?? 0;
  if (n > was) {
    regressions += n - was;
    console.error(`typecheck REGRESSION: ${file}: ${was} -> ${n} (+${n - was})`);
  }
}
for (const file of Object.keys(baseline)) {
  const now = counts.get(file) ?? 0;
  if (now < baseline[file]) {
    console.info(`typecheck: ${file} improved ${baseline[file]} -> ${now} -- run --update to bank it`);
  }
}
if (regressions) {
  console.error(`typecheck: ${regressions} new error(s) -- fix them, or if intentional, convert the file to .ts / annotate it`);
  process.exit(1);
}
console.info(`typecheck: OK (${total} baseline errors across ${counts.size} files, no regressions)`);
