#!/usr/bin/env node
/* dev.mjs -- local dev server (review Phase 3: dev server/HMR-lite).
 *
 *   npm run dev   ->  http://127.0.0.1:8091
 *
 * Serves the website source tree (the same files nginx serves; HTML refs
 * dist/main.js unhashed, which esbuild --watch rebuilds on save) and adds
 * the one thing `npm run watch` never had: automatic browser reload.
 *
 * How it works: esbuild watch runs as a child process; any rebuild touching
 * dist/ (or any source .js/.css/.html) debounces into an SSE "change" event
 * pushed to connected browsers, whose injected reload snippet calls
 * location.reload(). No websockets, no HMR runtime, no new dependencies --
 * an MPA with full reloads is honest here; per-island HMR would mean
 * rearchitecting the shared chunk boundary for a homelab dashboard.
 *
 * The reload snippet is injected only into text/html responses and only
 * when GALE_DEV_RELOAD != 0. It is NOT covered by the production CSP hash
 * gate: the dev server sends no CSP headers at all (nginx owns that in
 * prod), and the injection is server-side, never in the source tree.
 */
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, watch } from "node:fs";
import { extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL(".", import.meta.url));
// 8091 is taken by an nginx vhost on this box; default to 8099, override with
// GALE_DEV_PORT. Bound to loopback only -- this is a dev tool, never public.
const PORT = Number(process.env.GALE_DEV_PORT || 8099);

const MIME = {
  ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
  ".json": "application/json", ".jsonl": "application/jsonl", ".map": "application/json",
  ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp",
  ".ico": "image/x-icon", ".woff2": "font/woff2", ".woff": "font/woff",
  ".txt": "text/plain; charset=utf-8", ".xml": "application/xml", ".webmanifest": "application/manifest+json",
  ".br": "application/brotli", ".gz": "application/gzip",
};

/* ---- change bus: debounce filesystem events into SSE broadcasts ---- */
const clients = new Set();
let pendingTimer = null;
function broadcast(what) {
  if (pendingTimer) clearTimeout(pendingTimer);
  pendingTimer = setTimeout(() => {
    pendingTimer = null;
    const msg = `data: ${JSON.stringify({ at: Date.now(), what })}\n\n`;
    for (const res of clients) { try { res.write(msg); } catch { clients.delete(res); } }
    if (clients.size) console.log(`dev: reload signal sent to ${clients.size} client(s)`);
  }, 120);
}

const WATCH_DIRS = ["dist", "tools/fixtures"];
mkdirSync(join(root, "dist"), { recursive: true }); // esbuild watch creates it; watch(2) needs it to exist first
for (const d of WATCH_DIRS) {
  const p = join(root, d);
  if (!existsSync(p)) continue;
  watch(p, { recursive: false }, (_e, file) => {
    const name = String(file || "");
    if (name.endsWith(".map")) return; // sourcemaps never need a reload
    broadcast(`${d}/${name}`);
  });
}
// source files at the root (js/css/html) -- esbuild watch already reports
// rebuilds, but HTML/CSS edits need no rebuild and must still reload
watch(root, () => broadcast("source"));

/* ---- esbuild watch child ---- */
const child = spawn(process.execPath, [join(root, "build.mjs"), "--watch"], {
  cwd: root, stdio: "inherit",
});
child.on("exit", (code) => { process.exit(code ?? 0); });
// take the watch child down with us (otherwise Ctrl-C / kill orphans it)
for (const sig of ["SIGINT", "SIGTERM", "exit"]) {
  process.on(sig, () => { try { child.kill(); } catch { /* already gone */ } });
}

/* ---- static server ---- */
const RELOAD_SNIPPET = process.env.GALE_DEV_RELOAD === "0" ? "" :
  `<script>/* gale dev reload (injected by dev.mjs, never in the source tree) */
(function(){var es=new EventSource("/__dev_events");es.onmessage=function(){location.reload()};
addEventListener("pagehide",function(){es.close()});})();</script>`;

createServer((req, res) => {
  const url = new URL(req.url, `http://localhost:${PORT}`);
  // Inert service worker in dev: the real sw.js would precache the PRODUCTION
  // build and serve stale assets against the live source tree. An empty
  // worker registers cleanly (no console noise) and caches nothing.
  if (url.pathname === "/sw.js") {
    res.writeHead(200, { "Content-Type": "text/javascript; charset=utf-8", "Cache-Control": "no-store" })
      .end("/* gale dev: inert service worker -- see dev.mjs */\n");
    return;
  }
  if (url.pathname === "/__dev_events") {
    res.writeHead(200, { "Content-Type": "text/event-stream", "Cache-Control": "no-store", Connection: "keep-alive" });
    res.write("data: {\"hello\":true}\n\n");
    clients.add(res);
    req.on("close", () => clients.delete(res));
    return;
  }
  let path = normalize(url.pathname).replace(/^(\.\.[/\\])+/, "");
  if (path === "/" || path === "") path = "/index.html";
  let file = join(root, path);
  if (!file.startsWith(root)) { res.writeHead(403).end("forbidden"); return; }
  // dev-only entry resolution: the source HTML refs dist/main.js (stable);
  // the deploy rewriter swaps in the hashed name. esbuild --watch does NOT
  // write the manifest (build.mjs only does it in one-shot mode), so the
  // dev server resolves the stable name itself: newest dist/<name>-*.js
  // match. Correct across rebuilds even when a shared-chunk edit rotates
  // the hash (old hashed files linger in watch mode; newest wins).
  if (!existsSync(file) && path.startsWith("/dist/")) {
    const stable = path.slice("/dist/".length);
    const base = stable.replace(/\.js$/, "");
    let best = null;
    try {
      for (const name of readdirSync(join(root, "dist"))) {
        if (!name.startsWith(`${base}-`) || !name.endsWith(".js")) continue;
        const cand = join(root, "dist", name);
        const mt = statSync(cand).mtimeMs;
        if (!best || mt > best.mt) best = { file: cand, mt };
      }
    } catch { /* dist missing -> 404 below */ }
    if (best) file = best.file;
  }
  if (existsSync(file) && statSync(file).isDirectory()) file = join(file, "index.html");
  if (!existsSync(file)) {
    // extensionless page URLs (/status -> status.html), like the prod nginx try_files
    if (existsSync(file + ".html")) file += ".html";
    else { res.writeHead(404, { "Content-Type": "text/plain" }).end("404 — gale dev"); return; }
  }
  const type = MIME[extname(file)] || "application/octet-stream";
  const body = readFileSync(file);
  const headers = { "Content-Type": type, "Cache-Control": "no-store" };
  if (type.startsWith("text/html") && RELOAD_SNIPPET) {
    const html = body.toString("utf8").replace("</body>", `${RELOAD_SNIPPET}</body>`);
    res.writeHead(200, headers).end(html);
    return;
  }
  res.writeHead(200, headers).end(body);
}).listen(PORT, "127.0.0.1", () => {
  console.log(`gale dev: http://127.0.0.1:${PORT} (esbuild --watch + auto-reload; Ctrl-C to stop)`);
});
