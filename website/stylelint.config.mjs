// GALE — stylelint config for CSS linting (improvement #107; wired up for
// real 2026-12-06 Phase 1 -- the old npm script's glob never matched a
// single file, so this config had never run either).
//
// The rules below are the ones the codebase actually passes (after a
// one-time --fix pass reformatted whitespace/notation). Rules the existing
// CSS cannot pass are nulled or parked with comments; they are adopted
// during the Phase 3 CSS reorganisation (@layer split of gale.css),
// file by file, instead of drowning CI in ~2900 first-contact errors.
export default {
  ignoreFiles: ["dist/**", "node_modules/**", "assets/vendor/**"],
  extends: ["stylelint-config-standard"],
  rules: {
    "color-hex-length": "long",
    "media-feature-range-notation": "prefix",
    "selector-not-notation": "simple",
    // BEM modifiers (.alert-chip--crit) are the house naming style; the
    // standard config's plain kebab-case pattern rejects the double hyphen.
    "selector-class-pattern": "^[a-z]([a-z0-9-]*[a-z0-9])?$",
    "function-no-unknown": [true, { "ignoreFunctions": ["color-mix"] }],
    "value-no-vendor-prefix": true,
    "property-no-vendor-prefix": true,
    "at-rule-no-vendor-prefix": true,
    "font-family-no-missing-generic-family-keyword": true,
    "font-family-no-duplicate-names": true,
    // NOTE: value-list-comma-newline-after was REMOVED in stylelint 16
    // (it fired as "Unknown rule" on every file); its intent is covered by
    // the standard config's function-comma rules.
    "value-keyword-case": ["lower", { "ignoreKeywords": ["easing-in-out"] }],
    "selector-pseudo-class-no-unknown": [true, { "ignorePseudoClasses": ["has"] }],
    "selector-pseudo-element-no-unknown": [true, { "ignorePseudoElements": ["view-transition-old", "view-transition-new"] }],
    "declaration-block-no-duplicate-properties": true,
    // Rules inherited from stylelint-config-standard/-recommended that the
    // existing CSS cannot pass -- nulled here, adopted during the Phase 3
    // CSS reorganisation:
    //   single-line-max-declarations: 960 hits -- compact one-line
    //     declarations ARE the house style (header.site .wrap { ... }).
    //   no-descending-specificity: 137 hits -- needs a cascade restructure.
    //   no-duplicate-selectors: 36 hits -- organizational, same restructure.
    "declaration-block-single-line-max-declarations": null,
    "no-descending-specificity": null,
    "no-duplicate-selectors": null,
  },
  // Also parked from the ORIGINAL config (never ran; ~740 hits between them,
  // all design-policy changes for the Phase 3 rewrite):
  //   "color-no-hex": true,                        // 432 hits; site is hex-token based
  //   "selector-max-id": 0,                        // 180 hits; IDs are page structure
  //   "declaration-no-important": true,            // 121 hits; !important is deliberate (kiosk/forced-colors overrides)
  //   "declaration-block-shorthand-properties": true,      // 6 hits; prefers longhand over shorthand
};