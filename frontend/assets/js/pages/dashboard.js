import {
  errorMessage,
  leaderboardApi,
  lessonApi,
  profileApi,
  realmApi,
} from "../api.js";
import { requireUser } from "../auth.js";
import { creatorForLesson } from "../creators.js";
import {
  emptyState,
  escapeHtml,
  formatNumber,
  hydrateIcons,
  icon,
  initials,
  mountShell,
  renderError,
} from "../ui.js";

const user = await requireUser();

if (user) {
  mountShell({ active: "home", user });
  hydrateIcons();
  initialise(user);
}

// Each course card is fronted by the creator of the technology it teaches.
function courseArt(lesson, fallbackIcon = "code") {
  const creator = creatorForLesson(lesson);

  if (!creator) {
    return `<span class="course-card__art">${icon(fallbackIcon)}</span>`;
  }

  return `<span class="course-card__art course-card__art--photo"
    style="background-image:url(${creator.photo})"
    role="img" aria-label="Portrait of ${escapeHtml(creator.name)}"></span>`;
}

function firstName(name) {
  return String(name || "Learner").trim().split(/\s+/)[0];
}

async function initialise(currentUser) {
  renderGreeting(currentUser);

  const [profileResult, lessonsResult, rankingResult, realmsResult, mapResult] =
    await Promise.allSettled([
      profileApi.me(),
      lessonApi.list(),
      leaderboardApi.page(9, 0),
      realmApi.list(),
      realmApi.currentMap(),
    ]);

  const profile =
    profileResult.status === "fulfilled" ? profileResult.value : null;

  renderLevel(profile);
  renderJourney(profile, realmsResult.status === "fulfilled" ? realmsResult.value : []);
  renderSkills(realmsResult.status === "fulfilled" ? realmsResult.value : []);
  renderRecommended(
    lessonsResult,
    realmsResult.status === "fulfilled" ? realmsResult.value : [],
    mapResult.status === "fulfilled" ? mapResult.value : null,
  );
  renderRanking(
    rankingResult,
    currentUser,
    profileResult.status === "fulfilled",
  );
}

function renderGreeting(currentUser) {
  const slot = document.querySelector("[data-greeting]");

  slot.textContent = firstName(currentUser.full_name);

  const avatar = document.querySelector("[data-hero-avatar]");

  if (avatar) {
    avatar.textContent = initials(currentUser.full_name);
    avatar.hidden = false;
  }
}

function renderLevel(profile) {
  const levelSlot = document.querySelector("[data-level]");
  const xpBar = document.querySelector("[data-xp-bar]");
  const xpLabel = document.querySelector("[data-xp-label]");

  if (!profile) {
    xpLabel.textContent = "Level data unavailable";

    return;
  }

  const perLevel = Math.max(1, Math.round(profile.xp_for_next_level / Math.max(profile.level, 1)));
  const intoLevel = Math.max(0, profile.xp - (profile.level - 1) * perLevel);
  const progress = Math.min(100, Math.round((intoLevel / perLevel) * 100));

  levelSlot.textContent = `Level ${profile.level}`;
  xpBar.style.width = `${progress}%`;
  xpLabel.textContent = `${formatNumber(intoLevel)} / ${formatNumber(perLevel)} XP`;

  const bar = xpBar.closest("[role='progressbar']");

  if (bar) bar.setAttribute("aria-valuenow", String(progress));
}

function renderJourney(profile, realms) {
  const slot = document.querySelector("[data-journey]");

  if (!profile) {
    slot.innerHTML = emptyState(
      "Your journey starts here",
      "Pick a realm to unlock your first lesson.",
      "realms.html",
      "Explore realms",
    );

    return;
  }

  if (!profile.realm) {
    slot.innerHTML = `
      <div>
        <h2>Start journey</h2>
        <p class="muted small">Choose a realm and your first lesson unlocks immediately.</p>
      </div>
      <a class="btn btn--brand" href="realms.html">Start Now ${icon("arrowRight")}</a>
    `;

    return;
  }

  slot.innerHTML = `
    <div>
      <h2>${escapeHtml(profile.realm.name)}</h2>
      <p class="muted small">
        ${profile.realm_completed_lessons} of ${profile.realm_total_lessons} lessons complete ·
        ${profile.overall_progress_percent}% of the whole path
      </p>
    </div>
    <a class="btn btn--brand" href="lessons.html">Continue learning ${icon("arrowRight")}</a>
  `;
}

async function renderSkills(realms) {
  const slot = document.querySelector("[data-skills]");

  if (!slot) return;

  if (!realms.length) {
    slot.innerHTML = emptyState("No realms yet", "Realm progress appears once published.");

    return;
  }

  const maps = await Promise.allSettled(
    realms.slice(0, 6).map((realm) => realmApi.map(realm.id)),
  );

  const rows = maps
    .map((result) => (result.status === "fulfilled" ? result.value : null))
    .filter(Boolean);

  if (!rows.length) {
    slot.innerHTML = '<p class="muted small">Realm progress is unavailable right now.</p>';

    return;
  }

  slot.innerHTML = rows
    .map(({ realm, progress }) => {
      const value = Math.max(0, Math.min(100, progress.progress_percent));

      return `
      <div class="skill">
        <div class="skill__head">
          <span class="skill__name">${escapeHtml(realm.name)}</span>
          <span class="skill__value">${value}%</span>
        </div>
        <div class="progress skill__meter" role="progressbar" aria-valuemin="0" aria-valuemax="100"
             aria-valuenow="${value}" aria-label="${escapeHtml(realm.name)} realm progress">
          <div class="progress__bar" style="width:${value}%"></div>
        </div>
        <p class="muted small">${progress.completed_lessons} of ${progress.required_lessons} required lessons complete</p>
      </div>`;
    })
    .join("");
}

function renderRecommended(lessonsResult, realms, map) {
  const slot = document.querySelector("[data-recommended]");
  // The path carries the phase of every lesson, which is what decides the
  // creator portrait on a card.
  const phaseOf = new Map(
    ((map && map.nodes) || []).map((node) => [node.lesson_id, node.module_title]),
  );

  if (lessonsResult.status === "rejected") {
    const detail = lessonsResult.reason;

    // 400 is the documented "Choose a realm first" answer, not a failure.
    if (detail && detail.status === 400) {
      slot.innerHTML = realms
        .filter((realm) => realm.is_available)
        .slice(0, 3)
        .map(
          (realm) => `
          <a class="course-card" href="map.html">
            <span class="course-card__xp">${formatNumber(realm.xp_reward)} XP</span>
            <span class="course-card__art">${icon("code")}</span>
            <span class="course-card__title">${escapeHtml(realm.name)}</span>
            <span class="btn btn--brand">Start Now ${icon("arrowRight")}</span>
          </a>`,
        )
        .join("") ||
        emptyState(
          "No realms available yet",
          "An administrator has not published a realm.",
        );

      return;
    }

    renderError(slot, detail, () => window.location.reload());

    return;
  }

  // The next three unfinished lessons, locked or not, so the row always shows
  // the real path ahead instead of a single card.
  const lessons = lessonsResult.value
    .filter((lesson) => !lesson.completed)
    .slice(0, 3);

  if (!lessons.length) {
    slot.innerHTML = emptyState(
      "You are all caught up",
      "Every unlocked lesson in this realm is complete.",
      "realms.html",
      "Open the realm map",
    );

    return;
  }

  slot.innerHTML = lessons
    .map((lesson) => {
      if (lesson.locked) {
        return `
      <div class="course-card course-card--locked">
        <span class="course-card__xp">${formatNumber(lesson.order_index)}</span>
        <span class="course-card__art">${icon("lock")}</span>
        <span class="course-card__title">${escapeHtml(lesson.title)}</span>
        <span class="course-card__note">Unlocks after the previous lesson</span>
      </div>`;
      }

      const creator = creatorForLesson({
        title: lesson.title,
        module_title: phaseOf.get(lesson.id) || "",
      });

      return `
      <a class="course-card" href="lesson.html?id=${encodeURIComponent(String(lesson.id))}">
        <span class="course-card__xp">${formatNumber(lesson.xp_reward)} XP</span>
        ${courseArt({
          title: lesson.title,
          module_title: phaseOf.get(lesson.id) || "",
        })}
        <span class="course-card__title">${escapeHtml(lesson.title)}</span>
        ${
          creator
            ? `<span class="course-card__credit">${escapeHtml(creator.name)} · ${escapeHtml(creator.technology)}</span>`
            : ""
        }
        <span class="btn btn--brand">Start Now ${icon("arrowRight")}</span>
      </a>`;
    })
    .join("");
}

function renderRanking(result, currentUser, profileLoaded) {
  const slot = document.querySelector("[data-ranking]");

  if (result.status === "rejected") {
    renderError(slot, result.reason, () => window.location.reload());

    return;
  }

  const entries = result.value.entries || [];

  if (!entries.length) {
    slot.innerHTML = emptyState(
      "No rankings yet",
      "Finish a lesson to appear on the leaderboard.",
    );

    return;
  }

  slot.innerHTML = entries
    .map(
      (entry) => `
      <div class="ranking__row${entry.user_id === currentUser.id ? " ranking__row--me" : ""}">
        <span class="ranking__rank">${entry.rank}</span>
        <span class="ranking__avatar" aria-hidden="true">${
          entry.avatar
            ? `<img class="ranking__img" src="${entry.avatar}" alt="">`
            : escapeHtml(initials(entry.full_name))
        }</span>
        <span class="ranking__name">${escapeHtml(entry.full_name)}</span>
        <span class="ranking__xp">${formatNumber(entry.xp)} XP</span>
      </div>`,
    )
    .join("");

  if (!profileLoaded) {
    slot.insertAdjacentHTML(
      "beforeend",
      '<p class="muted small">Your own profile could not be loaded.</p>',
    );
  }
}
