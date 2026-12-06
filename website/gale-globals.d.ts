/* gale-globals.d.ts -- ambient declarations for globals the codebase uses
   that TypeScript's bundled DOM lib does not know yet, plus the UMD global
   from the Leaflet <script> tag. Every entry here corresponds to an existing
   runtime guard (`typeof scheduler !== "undefined"`, `typeof fetchLater ===
   "function"`, ...) or a load-order-guaranteed classic script, so these
   declarations document reality -- they do not relax any check.
   (checkJs migration path, review Q4 / Phase 3, 2026-12-06.) */

/* scheduler.postTask -- priority-aware scheduling (Chrome 94+, Safari none) */
declare const scheduler:
  | { postTask: (fn: () => void | Promise<void>, opts?: { priority?: string; signal?: AbortSignal }) => Promise<void> }
  | undefined;

/* fetchLater -- the fledge/Attribution Reporting API (rum.js beacon path) */
declare function fetchLater(url: string | URL, opts?: { priority?: string }): Promise<unknown>;

/* WebGPU constants used by glsky.js (guarded by navigator.gpu presence) */
declare const GPUBufferUsage: Record<string, number>;

/* Service-worker-side push event (sw.js) */
declare class PushEvent extends Event {
  readonly data: string | null;
}

/* Leaflet UMD global -- weather.html loads assets/vendor/leaflet/leaflet.js
   as a classic defer script before the module runs */
declare const L: any;
