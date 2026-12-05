import { adminApi, errorMessage } from "../api.js";
import { requireUser } from "../auth.js";
import {
  escapeHtml,
  formatNumber,
  hydrateIcons,
  icon,
  mountShell,
  renderError,
} from "../ui.js";

const user = await requireUser();

if (user) {
  mountShell({ active: "admin", user });
  hydrateIcons();

  if (!user.is_admin) {
    // The backend refuses every /admin request for this account; send the
    // visitor home instead of leaving an administrator page on screen.
    const guard = document.querySelector("[data-admin-guard]");

    guard.hidden = false;
    guard.insertAdjacentHTML(
      "beforeend",
      '<p class="muted small">Returning you to your homeboard...</p>',
    );

    window.setTimeout(() => window.location.replace("dashboard.html"), 2200);
  } else {
    document.querySelector("[data-admin-body]").hidden = false;
    initialise();
  }
}

const STAT_ITEMS = [
  { key: "students", label: "Learners", icon: "users" },
  { key: "tracks", label: "Tracks", icon: "map" },
  { key: "modules", label: "Modules", icon: "book" },
  { key: "lessons", label: "Lessons", icon: "clipboard" },
  { key: "published_lessons", label: "Published lessons", icon: "check" },
  { key: "lesson_completions", label: "Completions", icon: "target" },
  { key: "quiz_attempts", label: "Quiz attempts", icon: "help" },
  { key: "project_submissions", label: "Project submissions", icon: "code" },
  { key: "badges_awarded", label: "Badges awarded", icon: "reward" },
];

async function initialise() {
  const [statsResult, studentsResult, tracksResult] = await Promise.allSettled([
    adminApi.stats(),
    adminApi.students(100, 0),
    adminApi.tracks(),
  ]);

  renderStats(statsResult);
  renderStudents(studentsResult);
  renderTracks(tracksResult);
}

function renderStats(result) {
  const slot = document.querySelector("[data-admin-stats]");

  if (result.status === "rejected") {
    renderError(slot, result.reason, () => window.location.reload());

    return;
  }

  const stats = result.value;

  slot.innerHTML = STAT_ITEMS.map(
    (item) => `
      <div class="admin-stat">
        <span class="admin-stat__icon">${icon(item.icon)}</span>
        <span class="admin-stat__value">${formatNumber(stats[item.key] || 0)}</span>
        <span class="admin-stat__label">${escapeHtml(item.label)}</span>
      </div>`,
  ).join("");
}

function renderStudents(result) {
  const body = document.querySelector("[data-admin-learners]");
  const count = document.querySelector("[data-admin-learners-count]");

  if (result.status === "rejected") {
    body.innerHTML = `<tr><td colspan="7" class="muted small">${escapeHtml(
      errorMessage(result.reason),
    )}</td></tr>`;

    return;
  }

  const students = result.value;

  if (count) count.textContent = `${formatNumber(students.length)} shown`;

  if (!students.length) {
    body.innerHTML = '<tr><td colspan="7" class="muted small">No learners yet.</td></tr>';

    return;
  }

  body.innerHTML = students
    .map(
      (student) => `
      <tr>
        <td class="muted">${student.id}</td>
        <td class="admin-table__name">${escapeHtml(student.full_name)}</td>
        <td class="muted">${escapeHtml(student.email || "-")}</td>
        <td>${formatNumber(student.level)}</td>
        <td>${formatNumber(student.xp)}</td>
        <td>${formatNumber(student.completed_lessons)}</td>
        <td>${formatNumber(student.badges)}</td>
      </tr>`,
    )
    .join("");
}

function renderTracks(result) {
  const slot = document.querySelector("[data-admin-tracks]");
  const count = document.querySelector("[data-admin-tracks-count]");

  if (result.status === "rejected") {
    renderError(slot, result.reason, () => window.location.reload());

    return;
  }

  const tracks = result.value.items ?? result.value;

  if (count) count.textContent = `${formatNumber(tracks.length)} total`;

  if (!tracks.length) {
    slot.innerHTML = '<p class="muted small">No tracks have been created yet.</p>';

    return;
  }

  slot.innerHTML = tracks
    .map(
      (track) => `
      <div class="admin-track">
        <div class="admin-track__head">
          <span class="admin-track__name">${escapeHtml(track.name)}</span>
          <span class="chip${track.is_published ? " chip--success" : " chip--muted"}">
            ${track.is_published ? "Published" : "Draft"}
          </span>
        </div>
        <p class="admin-track__text">${escapeHtml(track.description || "")}</p>
        <div class="admin-track__meta">
          <span>Realm ${track.realm_id ?? "—"}</span>
          <span>${formatNumber(track.xp_reward)} XP</span>
          <span>${escapeHtml(track.slug)}</span>
        </div>
      </div>`,
    )
    .join("");
}

const recoveryButton = document.querySelector("[data-recovery-submit]");

if (recoveryButton) {
  recoveryButton.addEventListener("click", async () => {
    const resultSlot = document.querySelector("[data-recovery-result]");

    const payload = {
      identifier: document.querySelector("[data-recovery-identifier]").value.trim(),
      verification_method: document.querySelector("[data-recovery-method]").value.trim(),
      reason: document.querySelector("[data-recovery-reason]").value.trim(),
      verification_confirmed: Boolean(document.querySelector("[data-recovery-confirm]")?.checked),
      verification_notes: document.querySelector("[data-recovery-notes]").value.trim() || null,
    };

    if (!payload.identifier || !payload.verification_method || !payload.reason) {
      if (resultSlot) {
        resultSlot.hidden = false;
        resultSlot.textContent = "Identifier, verification method and reason are required.";
      }

      return;
    }

    try {
      const result = await adminApi.issueRecovery(payload);

      if (resultSlot) {
        resultSlot.hidden = false;
        resultSlot.textContent = `${result.message}\nAudit #${result.audit_id}\nNew code: ${result.recovery_code}`;
      }
    } catch (error) {
      if (resultSlot) {
        resultSlot.hidden = false;
        resultSlot.textContent = errorMessage(error);
      }
    }
  });
}

const announcementButton = document.querySelector("[data-announcement-submit]");

if (announcementButton) {
  announcementButton.addEventListener("click", async () => {
    const resultSlot = document.querySelector("[data-announcement-result]");
    const subject = document.querySelector("[data-announcement-subject]").value.trim();
    const content = document.querySelector("[data-announcement-content]").value.trim();

    if (!subject || !content) {
      if (resultSlot) {
        resultSlot.hidden = false;
        resultSlot.textContent = "Subject and message are required.";
      }
      return;
    }

    try {
      const result = await adminApi.sendAnnouncement({ subject, content });
      if (resultSlot) {
        resultSlot.hidden = false;
        resultSlot.textContent = `Sent to ${result.sent} of ${result.eligible} eligible learners.`;
      }
    } catch (error) {
      if (resultSlot) {
        resultSlot.hidden = false;
        resultSlot.textContent = errorMessage(error);
      }
    }
  });
}