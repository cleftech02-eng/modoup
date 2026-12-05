import {
  achievementApi,
  activityApi,
  authApi,
  errorMessage,
  profileApi,
} from "../api.js";
import { clearToken, logout, requireUser } from "../auth.js";
import {
  escapeHtml,
  formatDate,
  formatNumber,
  hydrateIcons,
  icon,
  initials,
  mountShell,
  percent,
  renderError,
  setBusy,
  timeAgo,
  toast,
} from "../ui.js";

const user = await requireUser();

if (user) {
  mountShell({ active: "settings", user });
  hydrateIcons();
  initialise();
}

async function initialise() {
  const [profileResult, activityResult, badgeResult] =
    await Promise.allSettled([
      profileApi.me(),
      activityApi.feed(7),
      achievementApi.mine(),
    ]);

  const profile =
    profileResult.status === "fulfilled" ? profileResult.value : null;

  renderBanner(profile, user);

  if (profileResult.status === "rejected") {
    renderError(document.querySelector("[data-profile-card]"), profileResult.reason);
  }

  renderBadges(badgeResult);
  renderActivity(activityResult);
  renderTechSkills(profile);
  wireThemeToggle();
  renderAccount(profile, user);
  loadEmailPreferences();
  wireSecurityActions(profile, user);
}

function renderBanner(profile, currentUser) {
  const slot = document.querySelector("[data-profile-card]");

  if (!profile) return;

  const perLevel = Math.max(1, Math.round(profile.xp_for_next_level / Math.max(profile.level, 1)));
  const intoLevel = Math.max(0, profile.xp - (profile.level - 1) * perLevel);
  const progress = Math.min(100, Math.round((intoLevel / perLevel) * 100));

  const avatarSrc = profile.avatar || currentUser.avatar;

  slot.innerHTML = `
    <div class="avatar avatar--lg" aria-hidden="true">${
      avatarSrc
        ? `<img class="avatar__img" src="${avatarSrc}" alt="">`
        : escapeHtml(initials(currentUser.full_name))
    }</div>
    <div class="profile-banner__body">
      <h2>${escapeHtml(currentUser.full_name)}</h2>
      <p class="profile-banner__role">
        Level ${profile.level}${profile.realm ? ` · ${escapeHtml(profile.realm.name)}` : ""}
        ${profile.current_streak > 0 ? ` · ${profile.current_streak} day streak` : ""}
      </p>
      <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100"
           aria-valuenow="${progress}" aria-label="XP to next level">
        <div class="progress__bar" style="width:${progress}%"></div>
      </div>
      <p class="small" style="margin-top:.4rem;color:rgba(255,255,255,.82)">
        ${formatNumber(intoLevel)} / ${formatNumber(perLevel)} XP
      </p>
    </div>
  `;
}

function renderBadges(result) {
  const slot = document.querySelector("[data-badges]");

  if (result.status === "rejected") {
    renderError(slot, result.reason, () => window.location.reload());

    return;
  }

  const badges = result.value;

  if (!badges.length) {
    slot.innerHTML = `<p class="muted small">${escapeHtml(
      "No badges yet. Finish lessons, pass quizzes and complete a realm to earn them.",
    )}</p>`;

    return;
  }

  slot.innerHTML = badges
    .slice(0, 6)
    .map(
      (badge) => `
      <div class="achievement" title="${escapeHtml(badge.description)}">
        <span class="achievement__icon">${icon(badge.icon || "reward")}</span>
        <span>${escapeHtml(badge.name)}</span>
      </div>`,
    )
    .join("");
}

function renderActivity(result) {
  const slot = document.querySelector("[data-activity]");

  if (result.status === "rejected") {
    renderError(slot, result.reason, () => window.location.reload());

    return;
  }

  if (!result.value.length) {
    slot.innerHTML = '<p class="muted small">Your activity will appear here.</p>';

    return;
  }

  slot.innerHTML = result.value
    .map(
      (item) => `
      <div class="activity">
        <span class="activity__dot${item.type === "badge" ? " activity__dot--gold" : ""}"></span>
        <div>
          <div class="activity__title">${escapeHtml(item.message)}</div>
          <div class="activity__meta">${escapeHtml(item.type)}</div>
        </div>
        <span class="activity__time">${timeAgo(item.created_at)}</span>
      </div>`,
    )
    .join("");
}

function renderTechSkills(profile) {
  const slot = document.querySelector("[data-tech-skills]");

  if (!slot) return;

  const ALLOWED_SKILLS = new Set(["html", "css", "javascript", "react"]);
  const skills = (profile && Array.isArray(profile.skills) ? profile.skills : []).filter(
    (skill) => ALLOWED_SKILLS.has(String(skill.technology || "").toLowerCase()),
  );

  if (!skills.length) {
    slot.innerHTML = '<p class="muted small">Skill levels appear once your learning profile loads.</p>';

    return;
  }

  slot.innerHTML = skills
    .map((skill) => {
      const value = Math.max(0, Math.min(100, skill.progress_percent));
      const hasLessons = skill.total_lessons > 0;

      return `
        <div class="tech-skill">
          <div class="tech-skill__head">
            <span class="tech-skill__name">${escapeHtml(skill.technology)}</span>
            <span class="tech-skill__level">Level ${formatNumber(skill.level)}</span>
          </div>
          <div class="progress skill__meter" role="progressbar" aria-valuemin="0" aria-valuemax="100"
               aria-valuenow="${value}" aria-label="${escapeHtml(skill.technology)} skill level">
            <div class="progress__bar" style="width:${value}%"></div>
          </div>
          <p class="tech-skill__meta">${
            hasLessons
              ? `${formatNumber(skill.completed_lessons)} of ${formatNumber(skill.total_lessons)} lessons complete · ${value}%`
              : "Lessons for this technology open in a future track."
          }</p>
        </div>`;
    })
    .join("");
}

function renderAccount(profile, currentUser) {
  const slot = document.querySelector("[data-account]");

  slot.innerHTML = [
    ["Full name", currentUser.full_name],
    ["Username", currentUser.username || "-"],
    ["Email", currentUser.email || "Not on file"],
    ["Account status", "Active"],
    ["Member since", profile ? formatDate(profile.created_at) : "-"],
    ["Lessons completed", profile ? formatNumber(profile.completed_lessons) : "-"],
    ["Overall progress", profile ? `${profile.overall_progress_percent}%` : "-"],
  ]
    .map(
      ([label, value]) => `
      <div class="settings-row">
        <div class="settings-row__body">
          <div class="settings-row__title">${escapeHtml(label)}</div>
        </div>
        <span class="muted small">${escapeHtml(value)}</span>
      </div>`,
    )
    .join("");

  if (profile) {
    slot.insertAdjacentHTML(
      "beforeend",
      `<div class="settings-row">
        <div class="settings-row__body">
          <div class="settings-row__title">Overall path</div>
          <div class="progress" style="margin-top:.4rem">
            <div class="progress__bar" style="width:${percent(profile.completed_lessons, profile.total_lessons)}%"></div>
          </div>
        </div>
        <span class="muted small">${profile.completed_lessons}/${profile.total_lessons}</span>
      </div>`,
    );
  }
}

async function loadEmailPreferences() {
  const slot = document.querySelector("[data-email-prefs]");
  if (!slot) return;

  try {
    const prefs = await profileApi.notificationPreferences();
    const fields = [
      ["notify_lesson_completion", "Lesson completion emails"],
      ["notify_achievements", "Achievement emails"],
      ["notify_milestones", "Milestone emails"],
      ["notify_reminders", "Learning reminders"],
      ["subscribe_announcements", "Platform announcements"],
    ];

    slot.innerHTML = fields
      .map(
        ([key, label]) => `
      <label class="settings-row" style="cursor:pointer">
        <div class="settings-row__body">
          <div class="settings-row__title">${escapeHtml(label)}</div>
        </div>
        <input type="checkbox" data-email-pref="${key}" ${prefs[key] ? "checked" : ""} />
      </label>`,
      )
      .join("");

    slot.querySelectorAll("[data-email-pref]").forEach((input) => {
      input.addEventListener("change", async () => {
        const payload = {};
        slot.querySelectorAll("[data-email-pref]").forEach((box) => {
          payload[box.dataset.emailPref] = box.checked;
        });
        try {
          await profileApi.updateNotificationPreferences(payload);
          toast("Email preferences saved.", "success");
        } catch (error) {
          toast(errorMessage(error), "error");
        }
      });
    });
  } catch (error) {
    renderError(slot, error, () => loadEmailPreferences());
  }
}

function wireThemeToggle() {
  const buttons = Array.from(document.querySelectorAll("[data-theme-choice]"));

  if (!buttons.length) return;

  const sync = () => {
    const theme = window.ModoTheme ? window.ModoTheme.getTheme() : "light";

    buttons.forEach((button) => {
      button.classList.toggle("is-active", button.dataset.themeChoice === theme);
      button.setAttribute("aria-pressed", String(button.dataset.themeChoice === theme));
    });
  };

  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      if (window.ModoTheme) {
        window.ModoTheme.setTheme(button.dataset.themeChoice);
      }

      sync();
      toast(
        button.dataset.themeChoice === "dark" ? "Dark mode enabled." : "Light mode enabled.",
        "success",
      );
    });
  });

  sync();
  window.addEventListener("modoup:theme", sync);
}

function wireSecurityActions(profile, currentUser) {
  const signOut = document.querySelector("[data-sign-out]");

  signOut.addEventListener("click", async () => {
    setBusy(signOut, true, "Signing out...");
    await logout();
  });

  const rotateButton = document.querySelector("[data-rotate-recovery-code]");

  if (rotateButton) {
    rotateButton.addEventListener("click", async () => {
      const currentPassword = window.prompt("Enter your current password to replace your recovery code:");

      if (!currentPassword) return;

      setBusy(rotateButton, true, "Replacing...");

      try {
        const result = await authApi.rotateRecoveryCode({
          current_password: currentPassword,
        });

        window.alert(
          `${result.message}\n\nNew recovery code:\n${result.recovery_code}`,
        );
      } catch (error) {
        toast(errorMessage(error), "error");
      } finally {
        setBusy(rotateButton, false);
      }
    });
  }

  const deleteAccount = document.querySelector("[data-delete-account]");

  if (deleteAccount) {
    deleteAccount.addEventListener("click", async () => {
      const confirmed = window.confirm(
        "Delete your MODO UP account and all of your progress? This cannot be undone.",
      );

      if (!confirmed) return;

      setBusy(deleteAccount, true, "Deleting...");

      try {
        await profileApi.deleteAccount();
        clearToken();
        window.location.replace("login.html?deleted=1");
      } catch (error) {
        setBusy(deleteAccount, false);
        toast(errorMessage(error), "error");
      }
    });
  }

  if (profile && profile.badge_count) {
    document.querySelector("[data-badge-count]").textContent = String(profile.badge_count);
  }
}
