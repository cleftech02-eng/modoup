import { errorMessage, realmApi } from "../api.js";
import { requireUser } from "../auth.js";
import { duoPathHtml, wireDuoPath } from "../duo-path.js";
import {
  emptyState,
  escapeHtml,
  formatNumber,
  hydrateIcons,
  icon,
  mountShell,
  renderError,
  toast,
} from "../ui.js";

const user = await requireUser();

if (user) {
  mountShell({ active: "realms", user });
  hydrateIcons();
  initialise();
}

async function initialise() {
  const [realmsResult, mapResult] = await Promise.allSettled([
    realmApi.list(),
    realmApi.currentMap(),
  ]);

  if (realmsResult.status === "rejected") {
    renderError(
      document.querySelector("[data-realm-banner]"),
      realmsResult.reason,
      () => window.location.reload(),
    );

    return;
  }

  const realms = realmsResult.value;
  const map = mapResult.status === "fulfilled" ? mapResult.value : null;

  renderBanner(map);
  renderRoadmap(map, realms);
  renderMilestones(map);
  renderJourneyCard(map);
  renderRealmPicker(realms, map);
}

function renderBanner(map) {
  const slot = document.querySelector("[data-realm-banner]");

  if (!map) {
    slot.innerHTML = `
      <div>
        <h1 class="realm-banner__title">Choose your realm</h1>
        <p class="realm-banner__text">
          Every realm is a guided path. Pick one to unlock its first lesson and
          start earning XP.
        </p>
        <a class="btn btn--brand" href="map.html">Choose on the map ${icon("arrowRight")}</a>
      </div>
    `;

    return;
  }

  const { realm, progress } = map;

  slot.innerHTML = `
    <div>
      <p class="card__eyebrow" style="color:rgba(255,255,255,.7)">Realm</p>
      <h1 class="realm-banner__title">${escapeHtml(realm.name)}</h1>
      <p class="realm-banner__text">${escapeHtml(
        realm.description || "Follow the path and complete each lesson to unlock the next.",
      )}</p>
      <a class="btn btn--brand" href="map.html">Switch realm on the map ${icon("arrowRight")}</a>
    </div>
    <div class="realm-banner__art" aria-hidden="true" style="display:grid;place-items:center;background:linear-gradient(150deg,#1b49d8,#6c2bd9)">
      ${icon("book")}
    </div>
  `;

  const art = slot.querySelector(".realm-banner__art");

  if (art) art.querySelector("svg").style.width = "64px";

  const head = document.querySelector("[data-progress-value]");

  if (head) head.textContent = `${progress.progress_percent}%`;
}

function renderRoadmap(map, realms) {
  const slot = document.querySelector("[data-roadmap]");
  const heading = document.querySelector("[data-roadmap-title]");

  if (heading && map) {
    heading.textContent = `${map.realm.name} roadmap`;
  }

  if (!map) {
    slot.innerHTML = emptyState(
      "No realm selected",
      "Choose a realm below to see its lesson map.",
      "#realm-picker",
      "Choose a realm",
    );

    return;
  }

  if (!map.nodes.length) {
    slot.innerHTML = emptyState(
      "This realm has no lessons yet",
      "Its lessons have not been published. Try another realm.",
      "#realm-picker",
      "See other realms",
    );

    return;
  }

  slot.classList.add("duo-path");
  slot.innerHTML = duoPathHtml(map.nodes);

  wireDuoPath(slot);
}

function renderMilestones(map) {
  const slot = document.querySelector("[data-milestones]");

  if (!map) {
    slot.innerHTML = '<p class="muted small">Pick a realm to track milestones.</p>';

    return;
  }

  const { progress } = map;
  const milestones = [
    {
      icon: "star",
      label: "Five lessons",
      done: progress.completed_lessons >= 5,
      progress: progress.completed_lessons >= 5,
    },
    {
      icon: "sparkles",
      label: "30% progress",
      done: progress.progress_percent >= 30,
      progress: progress.progress_percent > 0,
    },
    {
      icon: "trophy",
      label: "Halfway there",
      done: progress.progress_percent >= 50,
      progress: progress.progress_percent > 0,
    },
    {
      icon: "reward",
      label: "Complete the realm",
      done: progress.is_completed,
      progress: progress.progress_percent > 0,
    },
  ];

  slot.innerHTML = milestones
    .map(
      (milestone) => `
      <div class="milestone${milestone.done ? " milestone--done" : ""}">
        <span class="milestone__icon">${icon(milestone.icon)}</span>
        <span>${milestone.label}</span>
        <span class="milestone__status">${
          milestone.done ? "Completed" : milestone.progress ? "In progress" : "Locked"
        }</span>
      </div>`,
    )
    .join("");
}

function renderJourneyCard(map) {
  const slot = document.querySelector("[data-journey]");

  if (!map) {
    slot.innerHTML = `
      <h3>Your first move</h3>
      <p>Select a realm and its first lesson opens right away.</p>
    `;

    return;
  }

  const next = map.nodes.find((node) => node.state !== "completed" && node.state !== "locked");

  slot.innerHTML = `
    <h3>Keep going!</h3>
    <p>${
      next
        ? `Next up: ${escapeHtml(next.title)}.`
        : "Every lesson in this realm is complete. Try another realm."
    }</p>
  `;
}

function renderRealmPicker(realms, map) {
  const slot = document.querySelector("[data-realm-picker]");

  if (!realms.length) {
    slot.innerHTML = emptyState(
      "No realms published",
      "Realms will appear here once an administrator publishes them.",
    );

    return;
  }

  slot.innerHTML = realms
    .map(
      (realm) => `
      <button class="lesson-card" type="button" data-realm="${realm.id}"
        ${!realm.is_available ? "disabled aria-disabled='true'" : ""}>
        <span class="lesson-card__top">
          <span class="chip chip--purple">Realm ${realm.order_index}</span>
          <span class="chip${realm.is_available ? "" : " chip--muted"}">
            ${realm.is_available ? "Open" : "Locked"}
          </span>
        </span>
        <span class="lesson-card__title">${escapeHtml(realm.name)}</span>
        <span class="lesson-card__text">${escapeHtml(
          realm.description || "A guided path of lessons and a final project.",
        )}</span>
        <span class="lesson-card__foot">
          <span>${formatNumber(realm.xp_reward)} XP reward</span>
          <span>${map && map.realm.id === realm.id ? "Current realm" : "Enter"}</span>
        </span>
      </button>`,
    )
    .join("") +
    (map
      ? `<a class="lesson-card" href="lessons.html">
           <span class="lesson-card__title">All lessons</span>
           <span class="lesson-card__text">Open the full lesson list for your current realm.</span>
         </a>`
      : "");

  slot.querySelectorAll("[data-realm]").forEach((button) => {
    button.addEventListener("click", async () => {
      button.disabled = true;

      try {
        await realmApi.select(Number(button.dataset.realm));
        toast("Realm selected. Loading your path...", "success");
        window.location.reload();
      } catch (error) {
        button.disabled = false;
        toast(errorMessage(error), "error");
      }
    });
  });
}
