import { errorMessage, leaderboardApi } from "../api.js";
import { requireUser } from "../auth.js";
import {
  emptyState,
  escapeHtml,
  formatNumber,
  hydrateIcons,
  initials,
  mountShell,
  renderError,
} from "../ui.js";

const user = await requireUser();

if (user) {
  mountShell({ active: "leaderboard", user });
  hydrateIcons();
  initialise(user);
}

const PODIUM_ORDER = [1, 0, 2]; // second, first, third left-to-right

function avatarFor(entry, currentUser) {
  if (entry.user_id === currentUser.id && currentUser.avatar) {
    return `<img class="avatar__img" src="${currentUser.avatar}" alt="">`;
  }

  if (entry.avatar) {
    return `<img class="avatar__img" src="${entry.avatar}" alt="">`;
  }

  return `<span aria-hidden="true">${escapeHtml(initials(entry.full_name))}</span>`;
}

async function initialise(currentUser) {
  const [pageResult, meResult] = await Promise.allSettled([
    leaderboardApi.page(100, 0),
    leaderboardApi.me(),
  ]);

  const podium = document.querySelector("[data-podium]");
  const list = document.querySelector("[data-list]");
  const total = document.querySelector("[data-total]");
  const myRank = document.querySelector("[data-my-rank]");

  if (pageResult.status === "rejected") {
    renderError(podium, pageResult.reason, () => window.location.reload());
    list.innerHTML = "";
    myRank.textContent = errorMessage(pageResult.reason);

    return;
  }

  const page = pageResult.value;
  const entries = page.entries || [];

  if (total) {
    total.textContent = `${formatNumber(page.total_players)} learners ranked`;
  }

  if (!entries.length) {
    podium.innerHTML = emptyState(
      "No rankings yet",
      "Finish a lesson to be the first on the board.",
    );
    list.innerHTML = "";
    myRank.textContent = "";

    return;
  }

  renderPodium(entries.slice(0, 3), currentUser);
  renderList(entries.slice(3), currentUser);
  renderMyRank(meResult, currentUser, myRank);
}

function renderPodium(top, currentUser) {
  const podium = document.querySelector("[data-podium]");
  const places = { 1: "gold", 2: "silver", 3: "bronze" };

  podium.innerHTML = PODIUM_ORDER.map((index) => {
    const entry = top[index];

    if (!entry) {
      return `<div class="lb-pod lb-pod--${index + 1} lb-pod--empty" aria-hidden="true"></div>`;
    }

    const place = entry.rank;

    return `
      <div class="lb-pod lb-pod--${place}${entry.user_id === currentUser.id ? " is-me" : ""}">
        <div class="lb-pod__crown" aria-hidden="true">${
          place === 1 ? "👑" : ""
        }</div>
        <span class="lb-pod__avatar avatar">${avatarFor(entry, currentUser)}</span>
        <span class="lb-pod__rank">${place}</span>
        <span class="lb-pod__name">${escapeHtml(entry.full_name)}</span>
        <span class="lb-pod__xp">${formatNumber(entry.xp)} XP</span>
        <div class="lb-pod__base lb-pod__base--${places[place]}">
          <span class="lb-pod__medal" aria-hidden="true">${place}</span>
        </div>
      </div>`;
  }).join("");
}

function renderList(rest, currentUser) {
  const list = document.querySelector("[data-list]");

  if (!rest.length) {
    list.innerHTML =
      '<li class="lb-list__empty muted small">Only three learners so far — the podium is the whole board.</li>';

    return;
  }

  list.innerHTML = rest
    .map(
      (entry) => `
      <li class="lb-row${entry.user_id === currentUser.id ? " lb-row--me" : ""}">
        <span class="lb-row__rank">${entry.rank}</span>
        <span class="lb-row__avatar avatar">${avatarFor(entry, currentUser)}</span>
        <span class="lb-row__name">
          ${escapeHtml(entry.full_name)}
          ${entry.user_id === currentUser.id ? '<span class="lb-row__you">You</span>' : ""}
        </span>
        <span class="lb-row__level">Lv ${entry.level}</span>
        <span class="lb-row__xp">${formatNumber(entry.xp)} XP</span>
      </li>`,
    )
    .join("");
}

function renderMyRank(result, currentUser, slot) {
  if (result.status !== "fulfilled") {
    slot.textContent = "";

    return;
  }

  const me = result.value;

  slot.innerHTML = `You are ranked <b>#${me.rank}</b> of ${formatNumber(
    me.total_players,
  )} with <b>${formatNumber(me.xp)} XP</b>.`;
}
