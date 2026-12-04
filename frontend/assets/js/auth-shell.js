/**
 * Shared chrome for the authentication pages: the dark storytelling panel and
 * the "already signed in?" redirect. Every auth page uses this so the design
 * is defined once.
 */

import { loadUser } from "./auth.js";
import { BRAND_MARK, icon } from "./ui.js";

const TILES = [
  { icon: "chart", position: "a" },
  { icon: "users", position: "b" },
  { icon: "code", position: "c" },
  { icon: "trophy", position: "d" },
];

export function mountAuthStory({ highlight = "next move.", text }) {
  const host = document.querySelector("[data-auth-story]");

  if (!host) return;

  host.innerHTML = `
    <a class="auth-brand" href="index.html">
      ${BRAND_MARK}
      <span>Modo Up</span>
    </a>

    <h1 class="auth-story__title">
      Make your<br><span>${highlight}</span>
    </h1>

    <p class="auth-story__text">${text}</p>

    <div class="auth-orbit" aria-hidden="true">
      <div class="auth-orbit__glow"></div>
      <img class="auth-orbit__hero" src="assets/img/hero-m.png" alt="" width="442" height="363" />
      ${TILES.map(
        (tile) =>
          `<span class="auth-orbit__tile auth-orbit__tile--${tile.position}">${icon(tile.icon)}</span>`,
      ).join("")}
    </div>

    <div class="auth-words">
      <span>Learn</span><span>Connect</span><span>Compete</span><span>Grow</span>
    </div>
  `;
}

/**
 * Send an already-authenticated visitor to the dashboard so the login screen
 * is never shown to someone who has a session.
 */
export async function redirectIfSignedIn() {
  try {
    const user = await loadUser();

    if (user) {
      window.location.replace("dashboard.html");

      return true;
    }
  } catch {
    // A backend that is unreachable must not block the form from rendering.
  }

  return false;
}

/** Small helper: pick the page to return to after a successful sign-in. */
export function safeNext(fallback = "dashboard.html") {
  const next = new URLSearchParams(window.location.search).get("next");

  if (!next) return fallback;

  // Only same-origin, page-relative targets are allowed (no open redirects).
  if (/^[a-z0-9._-]+\.html(\?.*)?$/i.test(next)) return next;

  return fallback;
}
