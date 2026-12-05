/**
 * Shared renderer for the Duolingo-style lesson path.
 *
 * Both the realm page and the lessons board draw the same nodes, so the
 * markup, the alternating stagger and the locked-node feedback live here once.
 */

import { escapeHtml, toast } from "./ui.js";

export const STATE_LABELS = {
  completed: "Completed",
  in_progress: "In progress",
  available: "Start",
  locked: "Locked",
};

export const STAR_ICON = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.6l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.4 6.2 20.5l1.1-6.5L2.6 9.4l6.5-.9z" fill="currentColor"/></svg>`;

export const CHEST_ICON = `<svg viewBox="0 0 64 52" aria-hidden="true"><rect x="4" y="18" width="56" height="30" rx="4" fill="#7a4a24"/><path d="M4 22c0-8 6-14 14-14h28c8 0 14 6 14 14z" fill="#9a6234"/><rect x="4" y="18" width="56" height="6" fill="#c98b4a"/><rect x="26" y="15" width="12" height="15" rx="2" fill="#ffd166"/><circle cx="32" cy="23" r="2.4" fill="#6b4415"/></svg>`;

/**
 * Markup for one stage's nodes.
 *
 * `startIndex` keeps the chest rhythm continuous across stages, and
 * `numberFrom` numbers the aria labels from the first lesson of the realm.
 */
export function duoPathHtml(
  nodes,
  { startIndex = 0, numberFrom = 1, chestEvery = 5 } = {},
) {
  return nodes
    .map((node, index) => {
      const position = startIndex + index;
      const locked = node.state === "locked";
      const tag = locked ? "div" : "a";
      const chest =
        position > 0 && position % chestEvery === 0
          ? `<div class="duo-chest" aria-hidden="true">${CHEST_ICON}</div>`
          : "";

      return `${chest}
        <div class="duo-step duo-step--${position % 4}">
          <${tag} class="duo-node duo-node--${node.state}"
            ${locked ? 'role="link" aria-disabled="true" tabindex="0"' : `href="lesson.html?id=${encodeURIComponent(String(node.lesson_id ?? "").trim())}"`}
            data-node="${node.lesson_id}"
            data-state="${node.state}"
            aria-label="${escapeHtml(
              `${numberFrom + position}. ${node.title} — ${
                STATE_LABELS[node.state] || node.state
              }`,
            )}">
            <span class="duo-node__star">${STAR_ICON}</span>
          </${tag}>
          <span class="duo-node__label">${escapeHtml(node.title)}</span>
        </div>`;
    })
    .join("");
}

/** Locked nodes explain themselves instead of quietly doing nothing. */
export function wireDuoPath(container, { message } = {}) {
  container.querySelectorAll('[data-state="locked"]').forEach((node) => {
    const explain = () =>
      toast(
        message || "Finish the earlier lessons in this path to unlock this one.",
        "info",
      );

    node.addEventListener("click", explain);
    node.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        explain();
      }
    });
  });
}
