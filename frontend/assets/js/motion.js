/**
 * Modo Up motion layer: page transitions, scroll reveals, animated counters
 * and lightweight interaction polish. No dependencies, no layout thrash.
 *
 * Everything degrades to instantly-visible content when JavaScript,
 * IntersectionObserver or motion is unavailable.
 */

const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

const REVEAL_SELECTOR = [
  "[data-reveal]",
  "main > section",
  "main > .dash > .dash__main > *",
  "main > .dash > .dash__side > *",
  "main .card",
  ".realm-card",
  ".track-card",
  ".lesson-card",
  ".achievement-card",
  ".badge-card",
  ".feed-item",
  ".leaderboard-row",
  ".duo-node",
].join(",");

/* ------------------------------------------------------------ page entry */

function enterPage() {
  document.documentElement.classList.add("mp-motion");

  if (reduceMotion.matches) return;

  document.body.classList.add("mp-entering");
  window.setTimeout(() => document.body.classList.remove("mp-entering"), 700);
}

/* ------------------------------------------------------- route transition */

function wireRouteTransitions() {
  document.addEventListener("click", (event) => {
    if (event.defaultPrevented || event.button !== 0) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

    const link = event.target.closest("a[href]");

    if (!link) return;
    if (link.target && link.target !== "_self") return;
    if (link.hasAttribute("download")) return;

    const url = new URL(link.href, window.location.href);

    if (url.origin !== window.location.origin) return;
    if (url.protocol !== "http:" && url.protocol !== "https:") return;

    const samePage =
      url.pathname === window.location.pathname &&
      url.search === window.location.search;

    // In-page anchors keep their native smooth behaviour.
    if (samePage && url.hash) return;

    event.preventDefault();

    if (reduceMotion.matches) {
      window.location.assign(url.href);
      return;
    }

    document.body.classList.add("mp-leaving");

    window.setTimeout(() => window.location.assign(url.href), 150);
  });

  window.addEventListener("pageshow", () => {
    document.body.classList.remove("mp-leaving");
    document.body.classList.remove("mp-entering");
  });
}

/* ------------------------------------------------------------ scroll reveal */

function isRevealable(element) {
  if (element.closest("[hidden]")) return false;
  if (element.closest('[aria-hidden="true"]')) return false;
  if (element.closest(".skeleton")) return false;
  if (element.hasAttribute("data-mp-reveal")) return false;

  // Never animate a child of something already being revealed.
  if (element.parentElement && element.parentElement.closest("[data-mp-reveal]")) {
    return false;
  }

  return true;
}

function collectRevealTargets(root = document) {
  return Array.from(root.querySelectorAll(REVEAL_SELECTOR)).filter(isRevealable);
}

let revealObserver = null;

function applyStagger(targets) {
  const groups = new Map();

  targets.forEach((element) => {
    const parent = element.parentElement;

    if (!parent) return;

    if (!groups.has(parent)) groups.set(parent, []);
    groups.get(parent).push(element);
  });

  groups.forEach((siblings) => {
    siblings.forEach((element, index) => {
      const delay = Math.min(index, 6) * 70;

      if (delay) element.style.setProperty("--mp-delay", `${delay}ms`);
    });
  });
}

function revealAll(elements) {
  elements.forEach((element) => {
    element.setAttribute("data-mp-reveal", "");
    element.classList.add("mp-in");
  });
}

function observeReveals(targets) {
  if (!targets.length) return;

  applyStagger(targets);

  const supported = "IntersectionObserver" in window;

  if (reduceMotion.matches || !supported) {
    revealAll(targets);
    return;
  }

  if (!revealObserver) {
    revealObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;

          entry.target.classList.add("mp-in");
          revealObserver.unobserve(entry.target);
        });
      },
      { rootMargin: "0px 0px -6% 0px", threshold: 0.06 },
    );
  }

  targets.forEach((element) => {
    element.setAttribute("data-mp-reveal", "");
    revealObserver.observe(element);
  });
}

function initReveal() {
  observeReveals(collectRevealTargets());

  if (!("MutationObserver" in window)) return;

  let pending = null;

  const observer = new MutationObserver(() => {
    if (pending) return;

    pending = window.setTimeout(() => {
      pending = null;
      observeReveals(collectRevealTargets());
      initCounters();
    }, 160);
  });

  observer.observe(document.body, { childList: true, subtree: true });
}

/* --------------------------------------------------------- animated counters */

const counters = new WeakMap();

function animateCounter(element) {
  const raw = (element.textContent || "").trim();
  const match = raw.match(/^(-?[\d,]+(?:\.\d+)?)(.*)$/);

  if (!match) return;

  const target = Number(match[1].replace(/,/g, ""));

  if (!Number.isFinite(target)) return;

  const previous = Number(element.dataset.mpCountTo || NaN);

  if (previous === target) return;

  element.dataset.mpCountTo = String(target);

  if (reduceMotion.matches) {
    element.textContent = raw;
    return;
  }

  const suffix = match[2] || "";
  const decimals = (match[1].split(".")[1] || "").length;
  const duration = 850;
  const started = performance.now();

  if (counters.has(element)) cancelAnimationFrame(counters.get(element));

  const frame = (now) => {
    const progress = Math.min((now - started) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const value = target * eased;

    element.textContent =
      (decimals
        ? value.toFixed(decimals)
        : Math.round(value).toLocaleString("en-US")) + suffix;

    if (progress < 1) {
      counters.set(element, requestAnimationFrame(frame));
    } else {
      element.textContent = raw;
      counters.delete(element);
    }
  };

  counters.set(element, requestAnimationFrame(frame));
}

function initCounters(root = document) {
  root.querySelectorAll("[data-counter]").forEach((element) => {
    if (element.dataset.mpCountTo === undefined) animateCounter(element);
  });
}

/* ------------------------------------------------------------------- boot */

enterPage();
wireRouteTransitions();
initCounters();

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", () => {
    initReveal();
    initCounters();
  });
} else {
  initReveal();
  initCounters();
}
