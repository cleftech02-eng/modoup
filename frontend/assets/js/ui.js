/**
 * Shared UI helpers: icon set, application shell, toasts, formatting and
 * small form utilities. Keeping these in one module is what lets twelve pages
 * share one implementation of the sidebar, header and feedback patterns.
 */

import { API_BASE } from "./config.js";

/* ------------------------------------------------------------------ icons */

const ICON_PATHS = {
  home: '<path d="M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z"/>',
  globe:
    '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.3 3.6 5.3 3.6 8.5S14.4 18.2 12 20.5c-2.4-2.3-3.6-5.3-3.6-8.5S9.6 5.8 12 3.5z"/>',
  clipboard:
    '<rect x="6" y="4.5" width="12" height="16" rx="2.5"/><path d="M9.5 4.5V3.6c0-.6.5-1.1 1.1-1.1h2.8c.6 0 1.1.5 1.1 1.1v.9"/><path d="m9 12 2 2 4-4"/>',
  gear:
    '<circle cx="12" cy="12" r="3.2"/><path d="M19.4 15a1.7 1.7 0 0 0 .34 1.87l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.7 1.7 0 0 0-1.87-.34 1.7 1.7 0 0 0-1 1.56V21a2 2 0 1 1-4 0v-.09a1.7 1.7 0 0 0-1.11-1.56 1.7 1.7 0 0 0-1.87.34l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.7 1.7 0 0 0 4.6 15a1.7 1.7 0 0 0-1.56-1H3a2 2 0 1 1 0-4h.09A1.7 1.7 0 0 0 4.65 8.9a1.7 1.7 0 0 0-.34-1.87l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.7 1.7 0 0 0 9 4.55h.09A1.7 1.7 0 0 0 10.1 3V3a2 2 0 1 1 4 0v.09A1.7 1.7 0 0 0 15.1 4.6a1.7 1.7 0 0 0 1.87-.34l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.7 1.7 0 0 0 19.45 9v.09a1.7 1.7 0 0 0 1.46 1.01H21a2 2 0 1 1 0 4h-.09a1.7 1.7 0 0 0-1.51 1z"/>',
  bell:
    '<path d="M18 9a6 6 0 1 0-12 0c0 4.5-2 5.5-2 5.5h16S18 13.5 18 9"/><path d="M10.3 18.5a2 2 0 0 0 3.4 0"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/>',
  arrowRight: '<path d="M4 12h15M13 6l6 6-6 6"/>',
  arrowLeft: '<path d="M20 12H5M11 18l-6-6 6-6"/>',
  book:
    '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H19v16H6.5A2.5 2.5 0 0 0 4 21.5z"/><path d="M4 5.5v16"/>',
  lock:
    '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7"/>',
  play: '<path d="M8 5.5v13l11-6.5z"/>',
  code: '<path d="M8 7 3 12l5 5M16 7l5 5-5 5M14 4l-4 16"/>',
  chart: '<path d="M4 20V11M10 20V4M16 20v-7M22 20H2"/>',
  trophy:
    '<path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M7 6H4c0 3.5 1.8 4.6 3.6 5M17 6h3c0 3.5-1.8 4.6-3.6 5M12 14v3.5M8 21h8"/>',
  sparkles:
    '<path d="M12 3.2 13.6 8 18.4 9.6 13.6 11.2 12 16l-1.6-4.8L5.6 9.6 10.4 8z"/><path d="M18 15.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',
  clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4.5 21c0-4 3.5-6 7.5-6s7.5 2 7.5 6"/>',
  users:
    '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 3-5.5 6.5-5.5s6.5 1.9 6.5 5.5"/><circle cx="17" cy="9" r="2.6"/><path d="M16 14.5c3 0 5.5 1.5 5.5 5"/>',
  mail:
    '<rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="m3.8 7 8.2 6 8.2-6"/>',
  key:
    '<circle cx="8" cy="12" r="4"/><path d="M12 12h9M17 12v3M20 12v2.5"/>',
  eye:
    '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
  eyeOff:
    '<path d="M9.9 5.7A9.6 9.6 0 0 1 12 5.5c6 0 9.5 6.5 9.5 6.5a17 17 0 0 1-3 3.7M6.3 7.4A16.6 16.6 0 0 0 2.5 12S6 18.5 12 18.5a9.7 9.7 0 0 0 4.4-1M3 3l18 18"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>',
  chevronRight: '<path d="m9 5 7 7-7 7"/>',
  compass:
    '<circle cx="12" cy="12" r="8.5"/><path d="m15.5 8.5-2 5.5-5.5 2 2-5.5z"/>',
  target: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1"/>',
  video: '<rect x="3" y="6" width="12.5" height="12" rx="2.5"/><path d="m15.5 12 5.5-3.5v11L15.5 16z"/>',
  image:
    '<rect x="3" y="4.5" width="18" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.6"/><path d="m4 17 5-4.5 3.5 3 3-2.5L20 17"/>',
  help: '<circle cx="12" cy="12" r="8.5"/><path d="M9.6 9.2a2.5 2.5 0 1 1 3.6 2.3c-.8.5-.9 1-.9 1.7"/><path d="M12 16.6h.01"/>',
  star: '<path d="m12 4 2.4 5 5.6.8-4 3.9 1 5.5L12 16.6 7 19.2l1-5.5-4-3.9L9.6 9z"/>',
  flame:
    '<path d="M12 3s5 4.5 5 9a5 5 0 0 1-10 0c0-2 1-3.5 2-4.5 0 1.5.7 2.5 1.6 2.5.9 0 1.4-.8 1.4-2C12 6.5 12 4.5 12 3z"/>',
  logout: '<path d="M15 4h3.5A1.5 1.5 0 0 1 20 5.5v13a1.5 1.5 0 0 1-1.5 1.5H15"/><path d="M10 8l-4 4 4 4M6 12h9"/>',
  refresh:
    '<path d="M20 12a8 8 0 1 1-2.6-5.9M20 4v5h-5"/>',
  reward:
    '<circle cx="12" cy="9" r="5.5"/><path d="m8.5 13.5-1.5 7 5-2.5 5 2.5-1.5-7"/>',
  edit: '<path d="M4 20h4l10-10-4-4L4 16z"/><path d="m14 6 4 4"/>',
  shield: '<path d="M12 3 5 6v5.5c0 4.4 3 7.9 7 9.5 4-1.6 7-5.1 7-9.5V6z"/><path d="m9 11.8 2.2 2.2L15.4 10"/>',
  database:
    '<ellipse cx="12" cy="6" rx="7.5" ry="3"/><path d="M4.5 6v6c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3V6"/><path d="M4.5 12v6c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-6"/>',
  palette:
    '<path d="M12 3.5a8.5 8.5 0 1 0 0 17c1.4 0 2-.9 2-1.9 0-1.5 1-2.1 2.4-2.1H18a3.5 3.5 0 0 0 3.5-3.5C21.5 7.4 17.3 3.5 12 3.5z"/><circle cx="8.5" cy="10" r="1.1" fill="currentColor" stroke="none"/><circle cx="12" cy="7.6" r="1.1" fill="currentColor" stroke="none"/><circle cx="15.6" cy="9.6" r="1.1" fill="currentColor" stroke="none"/>',
  cpu:
    '<rect x="6.5" y="6.5" width="11" height="11" rx="2.5"/><rect x="10" y="10" width="4" height="4" rx="1"/><path d="M9.5 3v3.5M14.5 3v3.5M9.5 17.5V21M14.5 17.5V21M3 9.5h3.5M3 14.5h3.5M17.5 9.5H21M17.5 14.5H21"/>',
  map: '<path d="M9 4.5 3.5 6.5v13L9 17.5l6 2 5.5-2v-13l-5.5 2z"/><path d="M9 4.5v13M15 7.5v12"/>',
};

const ICON_ALIASES = {
  lessons: "clipboard",
  settings: "gear",
  realms: "globe",
  home: "home",
};

/** Build one inline SVG. Icons inherit `currentColor` so CSS controls them. */
export function icon(name, className = "") {
  const key = ICON_ALIASES[name] || name;
  const paths = ICON_PATHS[key] || ICON_PATHS.help;

  return `<svg class="${className}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths}</svg>`;
}

/** Replace `<span data-icon="home"></span>` placeholders with real SVGs. */
export function hydrateIcons(root = document) {
  root.querySelectorAll("[data-icon]").forEach((node) => {
    node.innerHTML = icon(node.dataset.icon, node.dataset.iconClass || "");
  });
}

export const BRAND_MARK = `<img class="brand__mark" src="assets/img/logo.png" alt="MODO UP" width="397" height="353">`;

export const GOOGLE_MARK = `<svg viewBox="0 0 48 48" aria-hidden="true">
  <path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9 3.6l6.7-6.7C35.6 2.5 30.2 0 24 0 14.6 0 6.5 5.4 2.6 13.3l7.8 6c1.9-5.6 7.1-9.8 13.6-9.8z"/>
  <path fill="#4285F4" d="M46.1 24.5c0-1.6-.1-2.8-.4-4.1H24v8.3h12.6c-.3 2.1-1.6 5.2-4.6 7.3l7.6 5.9c4.5-4.2 6.5-10.3 6.5-17.4z"/>
  <path fill="#FBBC05" d="M10.4 28.7a14.6 14.6 0 0 1 0-9.4l-7.8-6A24 24 0 0 0 0 24c0 3.9.9 7.5 2.6 10.7z"/>
  <path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.6-5.8l-7.6-5.9c-2 1.4-4.7 2.4-8 2.4-6.5 0-11.7-4.2-13.6-9.8l-7.8 6C6.5 42.6 14.6 48 24 48z"/>
</svg>`;

/* ------------------------------------------------------------------ shell */

const NAV_ITEMS = [
  { key: "home", label: "Home", href: "dashboard.html", icon: "home" },
  { key: "realms", label: "Realms", href: "realms.html", icon: "globe" },
  { key: "lessons", label: "Lessons", href: "lessons.html", icon: "clipboard" },
  { key: "leaderboard", label: "Leaderboard", href: "leaderboard.html", icon: "trophy" },
  { key: "settings", label: "Settings", href: "settings.html", icon: "gear" },
];

const ADMIN_ITEM = {
  key: "admin",
  label: "Admin",
  href: "admin.html",
  icon: "shield",
};

export function initials(name) {
  const parts = String(name || "MODO UP").trim().split(/\s+/);

  return (parts[0][0] + (parts[1] ? parts[1][0] : "")).toUpperCase();
}

/** Keep the header avatar in sync after the picture changes. */
export function updateShellAvatar(user) {
  const slot = document.querySelector(".topbar .avatar");

  if (!slot) return;

  slot.innerHTML =
    user && user.avatar
      ? `<img class="avatar__img" src="${user.avatar}" alt="">`
      : escapeHtml(initials(user && user.full_name));
}

/**
 * Fill the empty sidebar/topbar placeholders and wire the mobile drawer.
 * `active` is one of home, realms, lessons, settings.
 */
export function mountShell({ active = "home", user = null } = {}) {
  const sidebar = document.querySelector('[data-shell="sidebar"]');
  const topbar = document.querySelector('[data-shell="topbar"]');

  if (!sidebar || !topbar) return;

  const navItems =
    user && user.is_admin ? [...NAV_ITEMS, ADMIN_ITEM] : NAV_ITEMS;

  sidebar.innerHTML = `
    <a class="brand" href="dashboard.html">${BRAND_MARK}<span>Modo Up</span></a>
    <nav class="sidebar__nav" aria-label="Main navigation">
      ${navItems.map(
        (item) => `
        <a class="nav-link${item.key === active ? " is-active" : ""}"
           href="${item.href}"
           ${item.key === active ? 'aria-current="page"' : ""}>
          ${icon(item.icon)}<span>${item.label}</span>
        </a>`,
      ).join("")}
    </nav>
    <div class="sidebar__foot">Learn. Connect. Compete. Grow.</div>
  `;

  topbar.innerHTML = `
    <button class="topbar__menu" type="button" aria-label="Open navigation" aria-expanded="false">
      ${icon("menu")}
    </button>
    <form class="search" role="search" data-shell-search>
      ${icon("search")}
      <label class="sr-only" for="shell-search-input">Search lessons and realms</label>
      <input id="shell-search-input" type="search" placeholder="Search lessons, realms..." autocomplete="off">
    </form>
    <div class="topbar__actions">
      <button class="icon-button topbar__theme" type="button" data-theme-toggle aria-label="Toggle colour theme">
        ${icon("palette")}
      </button>
      <a class="icon-button" href="notifications.html" aria-label="Activity and notifications">
        ${icon("bell")}
      </a>
      <a class="avatar" href="profile.html" aria-label="Your profile">
        ${
          user && user.avatar
            ? `<img class="avatar__img" src="${user.avatar}" alt="">`
            : escapeHtml(initials(user && user.full_name))
        }
      </a>
    </div>
  `;

  const toggle = topbar.querySelector(".topbar__menu");
  const scrim = document.createElement("button");

  scrim.type = "button";
  scrim.className = "scrim";
  scrim.setAttribute("aria-label", "Close navigation");
  scrim.hidden = true;

  document.body.appendChild(scrim);

  const setOpen = (open) => {
    sidebar.classList.toggle("is-open", open);
    scrim.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
  };

  toggle.addEventListener("click", () =>
    setOpen(!sidebar.classList.contains("is-open")),
  );
  scrim.addEventListener("click", () => setOpen(false));

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") setOpen(false);
  });

  const themeToggle = topbar.querySelector("[data-theme-toggle]");

  const syncThemeToggle = () => {
    const theme = window.ModoTheme ? window.ModoTheme.getTheme() : "light";
    const next = theme === "dark" ? "light" : "dark";

    themeToggle.setAttribute("aria-label", `Switch to ${next} mode`);
    themeToggle.setAttribute("aria-pressed", String(theme === "dark"));
    themeToggle.dataset.theme = theme;
  };

  themeToggle.addEventListener("click", () => {
    if (window.ModoTheme) window.ModoTheme.toggleTheme();
  });
  window.addEventListener("modoup:theme", syncThemeToggle);
  syncThemeToggle();

  topbar.querySelector("[data-shell-search]").addEventListener("submit", (event) => {
    event.preventDefault();

    const value = event.target.querySelector("input").value.trim();

    window.location.href = value
      ? `lessons.html?q=${encodeURIComponent(value)}`
      : "lessons.html";
  });
}

/* --------------------------------------------------------------- feedback */

export function toast(message, type = "info", timeout = 4200) {
  let stack = document.querySelector(".toast-stack");

  if (!stack) {
    stack = document.createElement("div");
    stack.className = "toast-stack";
    stack.setAttribute("role", "status");
    stack.setAttribute("aria-live", "polite");
    document.body.appendChild(stack);
  }

  const node = document.createElement("div");
  node.className = `toast toast--${type}`;
  node.textContent = message;
  stack.appendChild(node);

  setTimeout(() => {
    node.style.opacity = "0";
    node.style.transition = "opacity 200ms ease";
    setTimeout(() => node.remove(), 220);
  }, timeout);
}

/** Disable a button and show a spinner while an async action runs. */
export function setBusy(button, busy, label = "Please wait...") {
  if (!button) return;

  if (busy) {
    button.dataset.idleHtml = button.innerHTML;
    button.disabled = true;
    button.innerHTML = `<span class="btn__spinner" aria-hidden="true"></span><span>${escapeHtml(label)}</span>`;
  } else {
    button.disabled = false;

    if (button.dataset.idleHtml) button.innerHTML = button.dataset.idleHtml;
  }
}

export function showAlert(element, message, type = "error") {
  if (!element) return;

  element.hidden = !message;
  element.className = `alert alert--${type}`;

  if (message) element.textContent = message;
}

export function clearFieldErrors(form) {
  form.querySelectorAll(".auth-field--invalid, .field--invalid").forEach((node) =>
    node.classList.remove("auth-field--invalid", "field--invalid"),
  );
  form.querySelectorAll("[data-error]").forEach((node) => (node.textContent = ""));
}

export function setFieldError(form, name, message) {
  const slot = form.querySelector(`[data-error="${name}"]`);
  const input = form.querySelector(`[name="${name}"]`);

  if (slot) slot.textContent = message;

  if (input) {
    const wrapper = input.closest(".auth-field, .field");

    if (wrapper) wrapper.classList.add("auth-field--invalid", "field--invalid");
  }
}

/** Fill an element with a loading skeleton of `rows` lines. */
export function skeleton(rows = 3) {
  return `<div aria-hidden="true">
    <div class="skeleton skeleton--title"></div>
    ${Array.from({ length: rows })
      .map(() => '<div class="skeleton skeleton--line"></div>')
      .join("")}
  </div>`;
}

/** Replace a container with an error message and an optional retry control. */
export function renderError(container, error, onRetry) {
  if (!container) return;

  container.innerHTML = `<div class="error-state" role="alert">
      <strong>We could not load this.</strong>
      <div>${escapeHtml(error && error.message ? error.message : String(error))}</div>
    </div>`;

  if (onRetry) {
    const button = document.createElement("button");

    button.type = "button";
    button.className = "btn btn--quiet btn--sm";
    button.textContent = "Try again";
    button.style.marginTop = "0.6rem";
    button.addEventListener("click", onRetry);

    container.querySelector(".error-state").appendChild(button);
  }
}

export function emptyState(title, text, actionHref, actionLabel) {
  return `<div class="empty-state">
    <strong>${escapeHtml(title)}</strong>
    <span>${escapeHtml(text)}</span>
    ${
      actionHref
        ? `<a class="btn btn--quiet btn--sm" href="${actionHref}">${escapeHtml(actionLabel)}</a>`
        : ""
    }
  </div>`;
}

/* ------------------------------------------------------------- formatting */

export function escapeHtml(value) {
  return String(value == null ? "" : value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export function formatNumber(value) {
  const number = Number(value) || 0;

  return number.toLocaleString("en-US");
}

export function percent(value, total) {
  if (!total) return 0;

  return Math.max(0, Math.min(100, Math.round((value / total) * 100)));
}

export function timeAgo(value) {
  if (!value) return "";

  const then = new Date(value).getTime();

  if (Number.isNaN(then)) return "";

  const seconds = Math.max(1, Math.round((Date.now() - then) / 1000));

  if (seconds < 60) return "just now";
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
  if (seconds < 604800) return `${Math.floor(seconds / 86400)}d ago`;

  return new Date(value).toLocaleDateString(undefined, {
    day: "numeric",
    month: "short",
  });
}

export function formatDate(value) {
  if (!value) return "-";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return "-";

  return date.toLocaleDateString(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

/** Relative media URLs come from the backend (`/media/...`). */
export function mediaUrl(url) {
  if (!url) return "";

  if (/^https?:\/\//i.test(url) || url.startsWith("data:")) return url;

  return `${API_BASE}${url.startsWith("/") ? "" : "/"}${url}`;
}

/** Read a query parameter from the current URL. */
export function queryParam(name) {
  return new URLSearchParams(window.location.search).get(name);
}

/** Attach a show/hide toggle to a password input. */
export function wirePasswordToggle(button) {
  const input = button.parentElement.querySelector("input");

  if (!input) return;

  button.addEventListener("click", () => {
    const reveal = input.type === "password";

    input.type = reveal ? "text" : "password";
    button.innerHTML = icon(reveal ? "eyeOff" : "eye");
    button.setAttribute("aria-label", reveal ? "Hide password" : "Show password");
    button.setAttribute("aria-pressed", String(reveal));
  });
}
