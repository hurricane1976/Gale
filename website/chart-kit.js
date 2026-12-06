/* chart-kit.js -- shared static-chart primitives (Phase 3 chart-kit
   extraction, review 2026-12-06 §6c deferral).

   Before: drilldown.js and hosts.js each carried a near-identical 400x64
   sparkline builder (same viewBox, pad, max-normalization, NaN->0 guard),
   differing only in how color arrives (inline CSS var vs. class hooks
   styled in fleet-tidal.css) and in the end-dot. The animated
   <gale-sparkline> element and the crosshair chartTooltip live in
   shared.js; this kit is for the STATIC string builders page modules
   compose into innerHTML. New static chart primitives belong here, not
   copy-pasted per page. */

/**
 * Horizontal gridlines + right-aligned y-axis tick labels -- the block five
 * page charts hand-rolled identically (review R3, 2026-12-06: cost trend,
 * ollama VRAM/latency, observability cost bars). Same coordinate formula
 * everywhere: y(v) = h - pad.b - (v / max) * (h - pad.t - pad.b).
 * @param {object} opts
 * @param {number} opts.w
 * @param {number} opts.h
 * @param {{t:number,r:number,b:number,l:number}} opts.pad
 * @param {number} opts.max top-of-scale value
 * @param {(v:number)=>string} opts.format tick label (escape inside if needed)
 * @param {number[]} [opts.steps] fractions of max to label (default [0,0.5,1])
 * @param {string} [opts.gridClass] class for the <line> (CSS-styled)
 * @param {string} [opts.lineStroke] inline stroke attr (instead of class)
 * @param {string} [opts.tickClass] class for the <text>
 * @param {number} [opts.tickDx] label x offset from pad.l (default -6)
 * @returns {string} gridlines + tick labels, in scale order
 */
export function gridAndTicks(opts) {
  const {
    w, h, pad, max, format,
    steps = [0, 0.5, 1],
    gridClass = "", lineStroke = "", tickClass = "", tickDx = -6,
  } = opts;
  const yOf = (v) => (h - pad.b - (v / max) * (h - pad.t - pad.b)).toFixed(1);
  return steps.map((f) => {
    const y = yOf(max * f);
    return `<line x1="${pad.l}" y1="${y}" x2="${w - pad.r}" y2="${y}"` +
      `${gridClass ? ` class="${gridClass}"` : ""}${lineStroke ? ` stroke="${lineStroke}"` : ""}/>` +
      `<text x="${pad.l + tickDx}" y="${+y + 4}" text-anchor="end"` +
      `${tickClass ? ` class="${tickClass}"` : ""}>${format(max * f)}</text>`;
  }).join("");
}

/**
 * Build a static SVG sparkline string.
 * @param {number[]} vals series values (non-finite entries render as 0)
 * @param {object} [opts]
 * @param {number} [opts.w=400] viewBox width
 * @param {number} [opts.h=64] viewBox height
 * @param {number} [opts.pad=4] viewBox padding
 * @param {boolean} [opts.dot=false] draw an end-dot circle
 * @param {number} [opts.dotR=3] end-dot radius
 * @param {string} [opts.empty=""] HTML returned when vals is empty
 * @param {string} [opts.svgClass=""] svg class hook (styled elsewhere)
 * @param {string} [opts.areaClass=""] area polygon class hook
 * @param {string} [opts.lineClass=""] polyline class hook
 * @param {string} [opts.dotClass=""] end-dot class hook
 * @param {string} [opts.stroke=""] inline stroke paint (any CSS color value)
 * @param {string} [opts.fill=""] inline fill paint (any CSS color value)
 * @param {number} [opts.fillOpacity=0] opacity attr on the area
 * @param {number} [opts.strokeWidth=2] polyline stroke width
 * @returns {string} SVG string (or opts.empty when there is no data)
 */
export function staticSparkline(vals, opts = {}) {
  const {
    w = 400, h = 64, pad = 4,
    dot = false, dotR = 3, empty = "",
    svgClass = "", areaClass = "", lineClass = "", dotClass = "",
    stroke = "", fill = "",
    fillOpacity = 0, strokeWidth = 2,
  } = opts;
  if (!vals || !vals.length) return empty;
  vals = vals.map((v) => (Number.isFinite(v) ? v : 0));
  const max = Math.max(...vals, 1);
  const n = vals.length;
  const step = (w - pad * 2) / Math.max(n - 1, 1);
  const pts = vals.map((v, i) => [
    pad + i * step,
    h - pad - (v / max) * (h - pad * 2),
  ]);
  const line = pts.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
  const area = `${pad},${h - pad} ${line} ${w - pad},${h - pad}`;
  const cls = (c) => (c ? ` class="${c}"` : "");
  const last = pts[pts.length - 1];
  return `<svg${cls(svgClass)} viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" aria-hidden="true">` +
    `<polygon points="${area}"${cls(areaClass)}${fill ? ` fill="${fill}"${fillOpacity ? ` opacity="${fillOpacity}"` : ""}` : ""}/>` +
    `<polyline points="${line}"${cls(lineClass)} fill="none"${stroke ? ` stroke="${stroke}"` : ""} stroke-width="${strokeWidth}"/>` +
    `${dot ? `<circle${cls(dotClass)} cx="${last[0].toFixed(1)}" cy="${last[1].toFixed(1)}" r="${dotR}"/>` : ""}` +
    `</svg>`;
}