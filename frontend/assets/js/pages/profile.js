import {
  achievementApi,
  errorMessage,
  leaderboardApi,
  profileApi,
} from "../api.js";
import { requireUser } from "../auth.js";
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
  timeAgo,
  toast,
  updateShellAvatar,
} from "../ui.js";

const user = await requireUser();

if (user) {
  mountShell({ active: "", user });
  hydrateIcons();
  initialise(user);
}

const AVATAR_SIZE = 256;

async function initialise(currentUser) {
  const [profileResult, rankResult, earnedResult, catalogueResult] =
    await Promise.allSettled([
      profileApi.me(),
      leaderboardApi.me(),
      achievementApi.mine(),
      achievementApi.catalogue(),
    ]);

  const profile =
    profileResult.status === "fulfilled" ? profileResult.value : null;

  renderIdentity(currentUser, profile);
  renderPhoto(currentUser, profile);
  renderStats(profile, rankResult);
  renderBadges(earnedResult, catalogueResult);
}

function avatarMarkup(currentUser, profile) {
  const src = (profile && profile.avatar) || currentUser.avatar;

  if (src) {
    return `<img class="avatar__img" src="${src}" alt="">`;
  }

  return `<span aria-hidden="true">${escapeHtml(initials(currentUser.full_name))}</span>`;
}

function renderIdentity(currentUser, profile) {
  document.querySelector("[data-identity]").innerHTML = `
    <div class="avatar avatar--lg" aria-hidden="true">${avatarMarkup(currentUser, profile)}</div>
    <div class="profile-banner__body">
      <h2>${escapeHtml(currentUser.full_name)}</h2>
      <p class="profile-banner__role">
        ${escapeHtml(currentUser.username ? `@${currentUser.username}` : "No username")} · ${escapeHtml(currentUser.email || "No email on file")} ·
        Active account
      </p>
      ${
        profile
          ? `<p class="small" style="color:rgba(255,255,255,.85)">
               Level ${profile.level} · ${formatNumber(profile.xp)} XP ·
               joined ${formatDate(profile.created_at)}
             </p>`
          : ""
      }
    </div>
  `;
}

function renderPhoto(currentUser, profile) {
  const frame = document.querySelector("[data-photo-frame]");
  const removeButton = document.querySelector("[data-photo-remove]");
  const input = document.querySelector("[data-photo-input]");
  const status = document.querySelector("[data-photo-status]");

  if (!frame || !input) return;

  const src = (profile && profile.avatar) || currentUser.avatar || "";

  frame.innerHTML = src
    ? `<img src="${src}" alt="">`
    : `<span aria-hidden="true">${escapeHtml(initials(currentUser.full_name))}</span>`;

  if (removeButton) removeButton.hidden = !src;

  input.addEventListener("change", async () => {
    const file = input.files && input.files[0];

    if (!file) return;

    if (!file.type.startsWith("image/")) {
      toast("Please choose an image file.", "error");

      return;
    }

    status.textContent = "Uploading…";

    try {
      const dataUrl = await shrinkImage(file, AVATAR_SIZE);
      const updated = await profileApi.updateAvatar(dataUrl);

      currentUser.avatar = updated.avatar;
      renderPhoto(currentUser, updated);
      renderIdentity(currentUser, updated);
      updateShellAvatar(currentUser);

      toast("Profile picture updated.", "success");
    } catch (error) {
      toast(errorMessage(error), "error");
      status.textContent = "Upload failed.";
    } finally {
      input.value = "";
    }
  });

  if (removeButton) {
    removeButton.addEventListener("click", async () => {
      removeButton.disabled = true;

      try {
        const updated = await profileApi.updateAvatar(null);

        currentUser.avatar = null;
        renderPhoto({ ...currentUser, avatar: null }, updated);
        renderIdentity(currentUser, { ...updated, avatar: null });
        updateShellAvatar(currentUser);

        toast("Profile picture removed.", "success");
      } catch (error) {
        toast(errorMessage(error), "error");
      } finally {
        removeButton.disabled = false;
      }
    });
  }
}

/** Read an image file and return a square-ish, compressed data URL. */
function shrinkImage(file, size) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();

    reader.onerror = () => reject(new Error("Could not read that image."));
    reader.onload = () => {
      const image = new Image();

      image.onerror = () => reject(new Error("That file is not a valid image."));
      image.onload = () => {
        const scale = Math.min(1, size / Math.max(image.width, image.height));
        const width = Math.max(1, Math.round(image.width * scale));
        const height = Math.max(1, Math.round(image.height * scale));
        const canvas = document.createElement("canvas");

        canvas.width = width;
        canvas.height = height;
        canvas.getContext("2d").drawImage(image, 0, 0, width, height);

        resolve(canvas.toDataURL("image/jpeg", 0.82));
      };
      image.src = reader.result;
    };

    reader.readAsDataURL(file);
  });
}

function renderStats(profile, rankResult) {
  const slot = document.querySelector("[data-stats]");

  if (!profile) {
    renderError(slot, new Error("Your profile could not be loaded."), () =>
      window.location.reload(),
    );

    return;
  }

  const rank = rankResult.status === "fulfilled" ? rankResult.value : null;

  const stats = [
    { label: "Level", value: formatNumber(profile.level), icon: "star" },
    { label: "Total XP", value: formatNumber(profile.xp), icon: "sparkles" },
    { label: "Rank", value: rank ? `#${rank.rank}` : "-", icon: "trophy" },
    { label: "Lessons done", value: formatNumber(profile.completed_lessons), icon: "clipboard" },
    { label: "Current streak", value: `${profile.current_streak}d`, icon: "flame" },
    { label: "Longest streak", value: `${profile.longest_streak}d`, icon: "target" },
    { label: "Active days", value: formatNumber(profile.total_active_days), icon: "clock" },
    { label: "Badges", value: formatNumber(profile.badge_count), icon: "reward" },
  ];

  slot.innerHTML =
    stats
      .map(
        (stat) => `
      <div class="stat">
        <span class="stat__icon">${icon(stat.icon)}</span>
        <span class="stat__value" data-counter>${escapeHtml(stat.value)}</span>
        <span class="stat__label">${escapeHtml(stat.label)}</span>
      </div>`,
      )
      .join("") +
    `<div class="stat stat--wide">
       <span class="stat__label">Overall path progress</span>
       <span class="stat__value">${profile.overall_progress_percent}%</span>
       <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100"
            aria-valuenow="${profile.overall_progress_percent}" aria-label="Overall progress">
         <div class="progress__bar" style="width:${profile.overall_progress_percent}%"></div>
       </div>
       <span class="muted small">${profile.completed_lessons} of ${profile.total_lessons} required lessons</span>
     </div>`;
}

function renderBadges(earnedResult, catalogueResult) {
  const slot = document.querySelector("[data-badge-wall]");

  if (catalogueResult.status === "rejected") {
    renderError(slot, catalogueResult.reason, () => window.location.reload());

    return;
  }

  const earned =
    earnedResult.status === "fulfilled" ? earnedResult.value : [];

  const earnedById = new Map(earned.map((badge) => [badge.id, badge]));

  if (!catalogueResult.value.length) {
    slot.innerHTML = '<p class="muted small">No badges have been published yet.</p>';

    return;
  }

  slot.innerHTML = catalogueResult.value
    .map((badge) => {
      const award = earnedById.get(badge.id);

      return `
        <div class="badge-card${award ? " badge-card--earned" : ""}">
          <span class="achievement__icon">${icon(badge.icon || "reward")}</span>
          <div>
            <div class="badge-card__name">${escapeHtml(badge.name)}</div>
            <div class="badge-card__text">${escapeHtml(badge.description)}</div>
            <div class="badge-card__meta">
              ${award ? `Earned ${timeAgo(award.earned_at)}` : escapeHtml(badge.category)}
            </div>
          </div>
        </div>`;
    })
    .join("");
}
