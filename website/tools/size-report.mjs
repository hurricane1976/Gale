#!/usr/bin/env node
// Bundle size analysis and gate (improvement #104; repaired 2026-12-06 P1:
// the npm script wrote dist/meta.json while this read dist/metafile.json,
// so the gate had never actually run. build.mjs now emits dist/metafile.json.)
import { readFileSync, existsSync } from "node:fs";

if (!existsSync("dist/metafile.json")) {
  console.error("dist/metafile.json missing -- run `npm run build` first");
  process.exit(1);
}
const meta = JSON.parse(readFileSync("dist/metafile.json", "utf-8"));
const totals = {};
let mapBytes = 0;

for (const [file, info] of Object.entries(meta.outputs)) {
  // Source maps ship alongside the bundle but are never loaded at runtime;
  // the gate measures what the browser parses. Maps are reported separately.
  if (file.endsWith(".map")) { mapBytes += info.bytes; continue; }
  // metafile keys are cwd-relative ("dist/chunks/..."); show bundle-relative.
  // (info.size does not exist in esbuild's metafile -- it is info.bytes;
  // the old reporter summed undefineds and printed NaN KB forever.)
  const name = file.replace(/^dist\//, "");
  totals[name] = (totals[name] || 0) + info.bytes;
}

const sorted = Object.entries(totals)
  .map(([name, size]) => ({ name, size, human: `${(size / 1024).toFixed(1)} KB` }))
  .sort((a, b) => b.size - a.size);

console.log("\n=== Bundle Size Report ===");
let total = 0;
for (const entry of sorted) {
  console.log(`  ${entry.name.padEnd(40)} ${entry.human.padStart(10)}`);
  total += entry.size;
}
console.log(`  ${"TOTAL".padEnd(40)} ${(total / 1024).toFixed(1)} KB`);
if (mapBytes) console.log(`  (source maps, not gated: ${(mapBytes / 1024).toFixed(1)} KB)`);

// Size gate: total ungzipped < 520 KB. History: 496.7 KB at Phase 1 close
// (2026-12-06, gate set deliberately tight: "any feature that busts this
// should be a conversation about the budget"). Phase 3 conversation,
// resolved 2026-12-06 (§6d): signals v2 + chart-kit extraction landed at
// 499.95 KB -- 47 bytes of headroom -- and the phase's platform-API work
// (view-transition polish, OffscreenCanvas particle worker, galaxy WebGPU
// path) legitimately adds bundle bytes. Budget raised 500 -> 520 KB with
// this comment as the record; the NEXT bump is a conversation again.
const GATE_LIMIT = 520 * 1024;
if (total > GATE_LIMIT) {
  console.error(`\n❌ Bundle size GATE FAILED: ${(total / 1024).toFixed(1)} KB > ${GATE_LIMIT / 1024} KB limit`);
  process.exit(1);
}
console.log(`\n✅ Bundle size gate passed: ${(total / 1024).toFixed(1)} KB < ${GATE_LIMIT / 1024} KB`);
