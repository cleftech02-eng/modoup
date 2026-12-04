/**
 * Runtime configuration.
 *
 * The API origin is resolved in this order:
 *   1. `window.MODO_ENV.API_URL`, written by scripts/build-env.mjs from the
 *      MODO_API_URL environment variable on Vercel (or any host).
 *   2. A `?api=` query override, useful for pointing a demo at a local backend.
 *   3. The deployed Render backend.
 *
 * Nothing secret belongs here: the browser only ever talks to the public API.
 */

const env = window.MODO_ENV || {};

function queryOverride() {
  const value = new URLSearchParams(window.location.search).get("api");

  return value ? value : "";
}

// When the page is served from a production host (such as Vercel) but the
// baked-in API origin still points at localhost (a stale build or a missing
// MODO_API_URL), fall back to the deployed backend instead of trying to reach
// the user's own machine.
function resolveApiUrl() {
  const candidate = queryOverride() || env.API_URL || "https://modoup-1.onrender.com";

  const isProductionHost =
    window.location.hostname.endsWith("vercel.app") ||
    window.location.hostname === "modoup.vercel.app";

  if (isProductionHost && /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?\/?$/i.test(candidate)) {
    return "https://modoup-1.onrender.com";
  }

  return candidate;
}

export const API_BASE = resolveApiUrl().replace(/\/+$/, "");

/** Request timeout in milliseconds, so a cold backend cannot hang the UI. */
export const REQUEST_TIMEOUT = 30000;

/** Where the frontend serves its pages from, used to build redirect links. */
export const APP_ORIGIN = window.location.origin + window.location.pathname.replace(/[^/]*$/, "");
