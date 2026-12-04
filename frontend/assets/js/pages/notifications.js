import { activityApi } from "../api.js";
import { requireUser } from "../auth.js";
import {
  escapeHtml,
  emptyState,
  hydrateIcons,
  icon,
  mountShell,
  renderError,
  timeAgo,
} from "../ui.js";

const user = await requireUser();

if (user) {
  mountShell({ active: "", user });
  hydrateIcons();
  initialise();
}

const TYPE_ICONS = {
  signup: "sparkles",
  lesson_completed: "check",
  lesson: "clipboard",
  badge: "reward",
  quiz: "help",
  project: "book",
  exercise: "edit",
};

async function initialise() {
  const slot = document.querySelector("[data-feed]");
  const summary = document.querySelector("[data-summary]");

  try {
    const items = await activityApi.feed(50);

    summary.textContent = items.length
      ? `${items.length} recent event${items.length === 1 ? "" : "s"} from your account`
      : "No activity recorded yet";

    if (!items.length) {
      slot.innerHTML = emptyState(
        "Nothing here yet",
        "Complete a lesson and your activity will show up on this page.",
        "lessons.html",
        "Go to lessons",
      );

      return;
    }

    slot.innerHTML = items
      .map(
        (item) => `
        <article class="feed-item">
          <span class="feed-item__icon">${icon(TYPE_ICONS[item.type] || "bell")}</span>
          <div class="feed-item__body">
            <div class="feed-item__title">${escapeHtml(item.message)}</div>
            <div class="feed-item__meta">${escapeHtml(
              item.type.replace(/_/g, " "),
            )}</div>
          </div>
          <time class="feed-item__time" datetime="${escapeHtml(item.created_at)}">
            ${timeAgo(item.created_at)}
          </time>
        </article>`,
      )
      .join("");
  } catch (error) {
    renderError(slot, error, () => window.location.reload());
  }
}
