/**
 * Dewiride Analytics bootstrap for julifendezortiz.github.io.
 *
 * Copy the exact site-specific tracking code from:
 * Dewiride Analytics → julifendezortiz.github.io → Your tracking code.
 * Set TRACKING_ID below to the site ID shown in that snippet.
 * Do not guess or reuse IDs from another property.
 */
(() => {
  "use strict";

  const TRACKING_ID = "";

  if (!TRACKING_ID) return;

  // Avoid installing the same tracker twice when shared scripts are reused.
  if (document.querySelector("script[data-dewiride-tracking]")) return;

  const script = document.createElement("script");
  script.async = true;
  script.src = "https://cdn.dewiride.com/analytics.js";
  script.dataset.dewirideTracking = TRACKING_ID;
  document.head.appendChild(script);
})();
