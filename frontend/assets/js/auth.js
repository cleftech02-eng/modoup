/**
 * Session handling.
 *
 * "Remember me" decides where the token lives:
 *   - checked  -> localStorage  (survives a browser restart)
 *   - unchecked-> sessionStorage (cleared when the tab closes)
 * The token is never placed in a cookie or a URL, and the backend can revoke it
 * on logout, so a copied token stops working immediately.
 */

import { authApi, setAuthToken, setUnauthorizedHandler } from "./api.js";

const TOKEN_KEY = "modoup.token";
const REMEMBER_KEY = "modoup.remember";

let cachedUser = null;

export function readToken() {
  try {
    return (
      window.localStorage.getItem(TOKEN_KEY) ||
      window.sessionStorage.getItem(TOKEN_KEY)
    );
  } catch {
    return null;
  }
}

export function saveToken(token, remember) {
  clearToken();

  const store = remember ? window.localStorage : window.sessionStorage;

  store.setItem(TOKEN_KEY, token);
  window.localStorage.setItem(REMEMBER_KEY, remember ? "true" : "false");
  setAuthToken(token);
}

export function clearToken() {
  try {
    window.localStorage.removeItem(TOKEN_KEY);
    window.sessionStorage.removeItem(TOKEN_KEY);
  } catch {
    /* storage can be blocked; the in-memory token is still cleared below */
  }

  setAuthToken(null);
  cachedUser = null;
}

export function isRemembered() {
  return window.localStorage.getItem(REMEMBER_KEY) === "true";
}

/** Current user from the backend, cached for the lifetime of the page. */
export async function loadUser({ force = false } = {}) {
  if (cachedUser && !force) return cachedUser;

  const token = readToken();

  if (!token) return null;

  setAuthToken(token);

  try {
    cachedUser = await authApi.me();

    return cachedUser;
  } catch (error) {
    if (error.status === 401) {
      clearToken();

      return null;
    }

    throw error;
  }
}

/**
 * Guard an app page. Unauthenticated visitors are sent to the login screen
 * with a `next` parameter so they land where they were going.
 */
export async function requireUser() {
  const user = await loadUser();

  if (user) return user;

  const next = window.location.pathname.split("/").pop() + window.location.search;

  window.location.replace(
    `login.html?next=${encodeURIComponent(next)}`,
  );

  return null;
}

export async function login(identifier, password, remember) {
  const token = await authApi.login(identifier.trim(), password);

  saveToken(token.access_token, remember);

  const user = await loadUser({ force: true });

  return user;
}

export async function loginWithGoogle(idToken, remember) {
  const result = await authApi.loginWithGoogle(idToken);

  saveToken(result.access_token, remember);

  return loadUser({ force: true });
}

export async function signup({ fullName, username, email, password }) {
  const payload = {
    full_name: fullName.trim(),
    password,
  };

  const trimmedEmail = (email || "").trim();

  if (trimmedEmail) {
    payload.email = trimmedEmail.toLowerCase();
  }

  if (username && String(username).trim()) {
    payload.username = String(username).trim().toLowerCase();
  }

  return authApi.signup(payload);
}

export async function logout() {
  try {
    await authApi.logout();
  } catch {
    // A revoked or expired token is already useless; local cleanup still runs.
  }

  clearToken();

  window.location.replace("login.html?signedOut=1");
}

/** Any 401 from a protected endpoint ends the session once, consistently. */
setUnauthorizedHandler(() => {
  clearToken();

  const next = window.location.pathname.split("/").pop() + window.location.search;

  window.location.replace(`login.html?expired=1&next=${encodeURIComponent(next)}`);
});

/** Restore the token into the API client for pages that call it directly. */
export function restore() {
  const token = readToken();

  if (token) setAuthToken(token);

  return token;
}
