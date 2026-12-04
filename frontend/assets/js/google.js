/**
 * Google Identity Services integration.
 *
 * The backend owns the OAuth client id (a public value) and verifies every ID
 * token itself - issuer, audience, expiry and verified email - before it issues
 * a MODO UP token. The browser never sees a client secret and no profile data
 * from Google is trusted until `/auth/google` accepts it.
 */

import { authApi } from "./api.js";
import { loginWithGoogle } from "./auth.js";

const GIS_SRC = "https://accounts.google.com/gsi/client";
let loader = null;

function loadGis() {
  if (window.google && window.google.accounts) return Promise.resolve();

  if (!loader) {
    loader = new Promise((resolve, reject) => {
      const script = document.createElement("script");

      script.src = GIS_SRC;
      script.async = true;
      script.defer = true;
      script.onload = () => resolve();
      script.onerror = () => reject(new Error("Google sign-in could not load."));

      document.head.appendChild(script);
    });
  }

  return loader;
}

/**
 * Replace a placeholder element with Google's official button.
 *
 * Returns false when the backend has no client id configured (the caller then
 * keeps the button disabled and explains why) so no fake flow is ever shown.
 */
export async function mountGoogleButton({ slot, remember = false, onSignedIn, onError }) {
  if (!slot) return false;

  let clientId = "";

  try {
    const result = await authApi.googleClientId();
    clientId = (result && result.client_id) || "";
  } catch {
    clientId = "";
  }

  if (!clientId) {
    slot.innerHTML = `
      <button class="google-button" type="button" disabled>
        Continue with Google
      </button>
      <p class="auth-note">Google sign-in is not configured on the server yet.</p>
    `;

    return false;
  }

  try {
    await loadGis();
  } catch {
    slot.innerHTML = `
      <button class="google-button" type="button" disabled>
        Continue with Google
      </button>
      <p class="auth-note">Google sign-in is unavailable right now. Use email and password.</p>
    `;

    return false;
  }

  window.google.accounts.id.initialize({
    client_id: clientId,
    ux_mode: "popup",
    auto_select: false,
    callback: async (response) => {
      if (!response || !response.credential) return;

      try {
        const user = await loginWithGoogle(response.credential, remember);

        if (onSignedIn) onSignedIn(user);
      } catch (error) {
        if (onError) onError(error);
      }
    },
  });

  slot.innerHTML = "";

  window.google.accounts.id.renderButton(slot, {
    theme: "filled_black",
    size: "large",
    shape: "pill",
    text: "continue_with",
    logo_alignment: "left",
    width: Math.min(slot.clientWidth || 348, 400),
  });

  return true;
}
