/**
 * Runtime configuration.
 *
 * The API origin is resolved in this order:
 *   1. A `?api=` query override, persisted in sessionStorage so it survives
 *      page navigation during local development.
 *   2. `window.MODO_ENV.API_URL`, written by scripts/build-env.mjs from the
 *      MODO_API_URL environment variable on Vercel (or any host).
 *   3. A local default of http://127.0.0.1:8000 when running on localhost.
 *   4. The deployed Render backend for production hosts.
 *
 * Nothing secret belongs here: the browser only ever talks to the public API.
 */

const env = window.MODO_ENV || {};

const OVERRIDE_KEY = "modo_api_override";

function isLocalHost() {
  return (
    window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1"
  );
}

// Overrides are a local-development convenience only. They are never honoured
// on a production host, even if a stale sessionStorage value or query string
// is present, so a visitor cannot redirect API traffic to another origin.
function storedOverride() {
  if (!isLocalHost()) {
    // Drop any stale development override so it can never leak into a
    // production session, even after a previous local override was saved.
    try {
      sessionStorage.removeItem(OVERRIDE_KEY);
    } catch (error) {
      // Ignore storage failures.
    }
    return "";
  }
  try {
    return sessionStorage.getItem(OVERRIDE_KEY) || "";
  } catch (error) {
    return "";
  }
}

function queryOverride() {
  if (!isLocalHost()) {
    try {
      sessionStorage.removeItem(OVERRIDE_KEY);
    } catch (error) {
      // Ignore storage failures.
    }
    return "";
  }

  const value = new URLSearchParams(window.location.search).get("api");

  if (value) {
    try {
      sessionStorage.setItem(OVERRIDE_KEY, value);
    } catch (error) {
      // Ignore storage failures and still use the override for this page.
    }
    return value;
  }

  return storedOverride();
}

// Any host that is not the local development host is treated as a deployment
// (Vercel or a custom domain). On such a host a localhost API origin is never
// used, even if it leaked in through a stale build, a stale sessionStorage
// value or a query string, so traffic always reaches the deployed backend.
function isProductionHost() {
  return !isLocalHost();
}

// When the page is served from a production host (such as Vercel) but the
// baked-in API origin still points at localhost (a stale build or a missing
// MODO_API_URL), fall back to the deployed backend instead of trying to reach
// the user's own machine. A local override never escapes to production.
function resolveApiUrl() {
  const productionHost = isProductionHost();

  const override = queryOverride();
  if (override) {
    if (productionHost && /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?\/?$/i.test(override)) {
      return "https://modoup-1.onrender.com";
    }
    // Overrides are a local-development convenience and must never be honoured
    // on a deployed host, even when they do not point at localhost.
    if (productionHost) {
      return "https://modoup-1.onrender.com";
    }
    return override;
  }

  const baked = (env.API_URL || "").trim();
  if (baked) {
    if (productionHost && /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?\/?$/i.test(baked)) {
      return "https://modoup-1.onrender.com";
    }
    if (productionHost) {
      return baked;
    }
    // In local development a baked localhost origin is still honoured.
    return baked;
  }

  if (isLocalHost()) {
    return "http://127.0.0.1:8000";
  }

  return "https://modoup-1.onrender.com";
}

export const API_BASE = resolveApiUrl().replace(/\/+$/, "");

/** Request timeout in milliseconds, so a cold backend cannot hang the UI. */
export const REQUEST_TIMEOUT = 30000;

/** Where the frontend serves its pages from, used to build redirect links. */
export const APP_ORIGIN = window.location.origin + window.location.pathname.replace(/[^/]*$/, "");
