import { adminApi, errorMessage } from "../api.js";
import { requireUser } from "../auth.js";
import { escapeHtml, formatNumber, hydrateIcons, icon, mountShell, renderError } from "../ui.js";

const user = await requireUser();

if (user) {
  mountShell({ active: "admin", user });
  hydrateIcons();

  if (!user.is_admin) {
    const guard = document.querySelector("[data-admin-guard]");
    if (guard) { guard.hidden = false; guard.insertAdjacentHTML("beforeend", '<p class="muted small">Returning you to your homeboard...</p>'); }
    window.setTimeout(() => window.location.replace("dashboard.html"), 2200);
  } else {
    initialise();
  }
}

function section(id) { return document.getElementById(id); }
function table(id) { return document.getElementById(id); }

function showSection(name) {
  document.querySelectorAll(".admin-section").forEach((s) => s.classList.remove("active"));
  const el = section(name);
  if (el) el.classList.add("active");
  document.querySelectorAll(".admin-nav a").forEach((a) => a.classList.toggle("active", a.dataset.section === name));
  loadSection(name);
}

document.querySelectorAll(".admin-nav a").forEach((a) => {
  a.addEventListener("click", (e) => { e.preventDefault(); showSection(a.dataset.section); closeSidebar(); });
});
const menuToggle = document.getElementById("admin-menu-toggle");
const backdrop = document.getElementById("admin-backdrop");
function closeSidebar() {
  const sb = document.getElementById("admin-sidebar");
  if (sb) sb.classList.remove("open");
  if (backdrop) backdrop.classList.remove("open");
}
if (menuToggle) menuToggle.addEventListener("click", () => {
  const sb = document.getElementById("admin-sidebar");
  if (sb) sb.classList.toggle("open");
  if (backdrop) backdrop.classList.toggle("open");
});
if (backdrop) backdrop.addEventListener("click", closeSidebar);

async function loadSection(name) {
  try {
    switch (name) {
      case "overview": await loadOverview(); break;
      case "learners": await loadLearners(); break;
      case "xp": await loadXpHistory(); break;
      case "curriculum": await loadCurriculum(); break;
      case "realms": await loadRealms(); break;
      case "tracks": await loadTracks(); break;
      case "modules": break;
      case "lessons": break;
      case "quizzes": break;
      case "exercises": await loadExercises(); break;
      case "projects": await loadProjects(); break;
      case "submissions": await loadSubmissions(); break;
      case "badges": await loadBadges(); break;
      case "audit": await loadAudit(); break;
      default: break;
    }
  } catch (err) {
    console.error(err);
  }
}

async function loadOverview() {
  const stats = await adminApi.stats();
  const slot = document.getElementById("overview-stats");
  const items = [
    ["students", "Learners"], ["active_learners", "Active learners"], ["inactive_learners", "Suspended"],
    ["admins", "Admins"], ["realms", "Realms"], ["tracks", "Tracks"], ["modules", "Modules"],
    ["lessons", "Lessons"], ["published_lessons", "Published"], ["unpublished_lessons", "Unpublished"],
    ["lesson_completions", "Completions"], ["quiz_attempts", "Quiz attempts"],
    ["project_submissions", "Project submissions"], ["pending_project_reviews", "Pending reviews"],
    ["badges_awarded", "Badges awarded"], ["xp_distributed", "Total XP"],
    ["recent_registrations_7d", "Recent registrations (7d)"],
  ];
  slot.innerHTML = items.map(([k, l]) => `<div class="admin-stat"><div class="admin-stat__value">${formatNumber(stats[k] ?? 0)}</div><div class="admin-stat__label">${escapeHtml(l)}</div></div>`).join("");
  const recent = document.getElementById("overview-recent");
  recent.innerHTML = (stats.recent_registrations_list || []).map((u) => `<div>${escapeHtml(u.full_name)} — ${escapeHtml(u.email)}</div>`).join("") || "<p class='muted small'>No recent registrations.</p>";
}

let currentLearners = [];
async function loadLearners() {
  const q = document.getElementById("learner-search").value.trim();
  const status = document.getElementById("learner-status").value;
  const data = await adminApi.users({ q: q || undefined, status: status || undefined, page_size: 50 });
  currentLearners = data.items || data || [];
  renderLearnersTable(currentLearners);
}

function renderLearnersTable(list) {
  const t = table("learners-table");
  t.innerHTML = `<thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Level</th><th>XP</th><th>Status</th><th>Actions</th></tr></thead>
    <tbody>${list.map((s) => `<tr>
      <td>${s.id}</td><td>${escapeHtml(s.full_name)}</td><td>${escapeHtml(s.email || "-")}</td>
      <td>${s.level}</td><td>${s.xp}</td><td>${s.is_suspended ? "Suspended" : "Active"}</td>
      <td class="admin-row-actions">
        <button class="btn btn--ghost btn--sm" data-act="view" data-id="${s.id}">View</button>
        <button class="btn btn--ghost btn--sm" data-act="suspend" data-id="${s.id}">${s.is_suspended ? "Reactivate" : "Suspend"}</button>
        <button class="btn btn--danger btn--sm" data-act="softdel" data-id="${s.id}">Soft delete</button>
      </td></tr>`).join("")}</tbody>`;
  t.querySelectorAll("button").forEach((b) => b.addEventListener("click", onLearnerAction));
}

async function onLearnerAction(e) {
  const id = Number(e.target.dataset.id);
  const act = e.target.dataset.act;
  try {
    if (act === "view") {
      const d = await adminApi.user(id);
      const slot = document.getElementById("learner-detail");
      slot.style.display = "block";
      slot.innerHTML = `<h3>${escapeHtml(d.full_name)}</h3>
        <p class="muted small">${escapeHtml(d.email)} · Level ${d.level} · XP ${d.xp}</p>
        <p class="muted small">Completed lessons: ${d.completed_lessons ?? 0} · Badges: ${d.badges ?? 0}</p>`;
    } else if (act === "suspend") {
      const u = currentLearners.find((x) => x.id === id);
      await adminApi.updateUser(id, { is_suspended: !u.is_suspended });
      await loadLearners();
    } else if (act === "softdel") {
      if (!confirm("Soft-delete this learner?")) return;
      await adminApi.deleteUser(id, false);
      await loadLearners();
    }
  } catch (err) { alert(errorMessage(err)); }
}

document.getElementById("learner-search-btn").addEventListener("click", () => loadLearners());

async function loadXpHistory() {
  const id = document.getElementById("xp-user-id").value.trim();
  if (!id) return;
  const data = await adminApi.userXp(Number(id));
  const slot = document.getElementById("xp-history");
  const txns = Array.isArray(data) ? data : (data.transactions || []);
  slot.innerHTML = `<table class="admin-table"><thead><tr><th>ID</th><th>Amount</th><th>Source</th><th>Date</th></tr></thead>
    <tbody>${txns.map((t) => `<tr><td>${t.id}</td><td>${t.amount}</td><td>${escapeHtml(t.source_type || "-")}</td><td>${escapeHtml(String(t.created_at || ""))}</td></tr>`).join("")}</tbody></table>`;
}

document.getElementById("xp-adjust-btn").addEventListener("click", async () => {
  const id = Number(document.getElementById("xp-user-id").value.trim());
  const amount = Number(document.getElementById("xp-amount").value);
  const reason = document.getElementById("xp-reason").value.trim();
  const source = document.getElementById("xp-source").value.trim() || "admin_adjustment";
  const res = document.getElementById("xp-result");
  try {
    const r = await adminApi.adjustXp(id, { amount, reason, source_type: source });
    res.textContent = `New XP: ${r.xp} · Level: ${r.level} · Applied: ${r.amount}`;
    await loadXpHistory();
  } catch (err) { res.textContent = errorMessage(err); }
});

async function loadRealms() {
  const data = await adminApi.realms();
  const list = Array.isArray(data) ? data : (data.items || []);
  const t = table("realms-table");
  t.innerHTML = `<thead><tr><th>ID</th><th>Name</th><th>Slug</th><th>Order</th><th>Actions</th></tr></thead>
    <tbody>${list.map((r) => `<tr><td>${r.id}</td><td>${escapeHtml(r.name)}</td><td>${escapeHtml(r.slug)}</td><td>${r.order_index ?? 0}</td>
      <td class="admin-row-actions"><button class="btn btn--danger btn--sm" data-del-realm="${r.id}">Delete</button></td></tr>`).join("")}</tbody>`;
  t.querySelectorAll("[data-del-realm]").forEach((b) => b.addEventListener("click", async () => {
    if (!confirm("Delete realm?")) return;
    try { await adminApi.deleteRealm(Number(b.dataset.delRealm)); await loadRealms(); } catch (err) { alert(errorMessage(err)); }
  }));
}

document.getElementById("realm-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const body = {
    name: fd.get("name"), slug: fd.get("slug"), description: fd.get("description") || null,
    order_index: Number(fd.get("order_index") || 0),
  };
  try { await adminApi.createRealm(body); e.target.reset(); await loadRealms(); } catch (err) { alert(errorMessage(err)); }
});

async function loadTracks() {
  const data = await adminApi.tracks();
  const list = data.items || data || [];
  const t = table("tracks-table");
  t.innerHTML = `<thead><tr><th>ID</th><th>Name</th><th>Realm</th><th>Published</th><th>Actions</th></tr></thead>
    <tbody>${list.map((tr) => `<tr><td>${tr.id}</td><td>${escapeHtml(tr.name)}</td><td>${tr.realm_id ?? "-"}</td><td>${tr.is_published ? "Yes" : "No"}</td>
      <td class="admin-row-actions"><button class="btn btn--danger btn--sm" data-del-track="${tr.id}">Delete</button></td></tr>`).join("")}</tbody>`;
  t.querySelectorAll("[data-del-track]").forEach((b) => b.addEventListener("click", async () => {
    if (!confirm("Delete track?")) return;
    try { await adminApi.deleteTrack(Number(b.dataset.delTrack)); await loadTracks(); } catch (err) { alert(errorMessage(err)); }
  }));
}

document.getElementById("track-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const body = {
    name: fd.get("name"), slug: fd.get("slug"), description: fd.get("description") || null,
    realm_id: Number(fd.get("realm_id")), xp_reward: Number(fd.get("xp_reward") || 0),
    is_published: fd.get("is_published") === "on",
  };
  try { await adminApi.createTrack(body); e.target.reset(); await loadTracks(); } catch (err) { alert(errorMessage(err)); }
});

document.getElementById("modules-load-btn").addEventListener("click", async () => {
  const id = Number(document.getElementById("modules-track-id").value);
  try {
    const data = await adminApi.trackModules(id);
    const list = Array.isArray(data) ? data : (data.items || []);
    const t = table("modules-table");
    t.innerHTML = `<thead><tr><th>ID</th><th>Name</th><th>Order</th><th>Published</th><th>Actions</th></tr></thead>
      <tbody>${list.map((m) => `<tr><td>${m.id}</td><td>${escapeHtml(m.name)}</td><td>${m.order_index ?? 0}</td><td>${m.is_published ? "Yes" : "No"}</td>
        <td class="admin-row-actions"><button class="btn btn--danger btn--sm" data-del-mod="${m.id}">Delete</button></td></tr>`).join("")}</tbody>`;
    t.querySelectorAll("[data-del-mod]").forEach((b) => b.addEventListener("click", async () => {
      if (!confirm("Delete module?")) return;
      try { await adminApi.deleteModule(Number(b.dataset.delMod)); document.getElementById("modules-load-btn").click(); } catch (err) { alert(errorMessage(err)); }
    }));
  } catch (err) { alert(errorMessage(err)); }
});

document.getElementById("module-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const trackId = Number(fd.get("track_id"));
  const body = {
    title: fd.get("title"), description: fd.get("description") || null,
    order_index: Number(fd.get("order_index") || 0),
    xp_reward: Number(fd.get("xp_reward") || 0),
    is_published: fd.get("is_published") === "on",
  };
  try { await adminApi.createModule(trackId, body); e.target.reset(); document.getElementById("modules-load-btn").click(); } catch (err) { alert(errorMessage(err)); }
});

document.getElementById("lessons-load-btn").addEventListener("click", async () => {
  const id = Number(document.getElementById("lessons-module-id").value);
  try {
    const data = await adminApi.moduleLessons(id);
    const list = Array.isArray(data) ? data : (data.items || []);
    const t = table("lessons-table");
    t.innerHTML = `<thead><tr><th>ID</th><th>Title</th><th>Tech</th><th>Published</th><th>Actions</th></tr></thead>
      <tbody>${list.map((l) => `<tr><td>${l.id}</td><td>${escapeHtml(l.title)}</td><td>${escapeHtml(l.technology || "-")}</td><td>${l.is_published ? "Yes" : "No"}</td>
        <td class="admin-row-actions">
          <button class="btn btn--ghost btn--sm" data-pub="${l.id}" data-state="${l.is_published}">${l.is_published ? "Unpublish" : "Publish"}</button>
          <button class="btn btn--danger btn--sm" data-del-lesson="${l.id}">Delete</button>
        </td></tr>`).join("")}</tbody>`;
    t.querySelectorAll("[data-pub]").forEach((b) => b.addEventListener("click", async () => {
      const lid = Number(b.dataset.pub);
      const newState = b.dataset.state !== "true";
      try { await adminApi.updateLesson(lid, { is_published: newState }); document.getElementById("lessons-load-btn").click(); } catch (err) { alert(errorMessage(err)); }
    }));
    t.querySelectorAll("[data-del-lesson]").forEach((b) => b.addEventListener("click", async () => {
      if (!confirm("Delete lesson?")) return;
      try { await adminApi.deleteLesson(Number(b.dataset.delLesson)); document.getElementById("lessons-load-btn").click(); } catch (err) { alert(errorMessage(err)); }
    }));
  } catch (err) { alert(errorMessage(err)); }
});

document.getElementById("lesson-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const moduleId = Number(fd.get("module_id"));
  const em = fd.get("estimated_minutes");
  const tech = fd.get("technology");
  const diff = fd.get("difficulty");
  const body = {
    title: fd.get("title"),
    description: fd.get("description") || null,
    technology: tech || null,
    difficulty: diff || null,
    content: fd.get("content"),
    xp_reward: Number(fd.get("xp_reward") || 10),
    order_index: Number(fd.get("order_index") || 0),
    estimated_minutes: em ? Number(em) : null,
    is_published: fd.get("is_published") === "on",
    is_required: true,
    require_quiz_pass: true,
    require_exercise_submission: true,
  };
  try { await adminApi.createLesson(moduleId, body); e.target.reset(); document.getElementById("lessons-load-btn").click(); } catch (err) { alert(errorMessage(err)); }
});

async function loadExercises() {
  const data = await adminApi.exercises();
  const list = Array.isArray(data) ? data : (data.items || []);
  const t = table("exercises-table");
  t.innerHTML = `<thead><tr><th>ID</th><th>Title</th><th>Lesson</th></tr></thead><tbody>${list.map((x) => `<tr><td>${x.id}</td><td>${escapeHtml(x.title || x.name || "-")}</td><td>${x.lesson_id ?? "-"}</td></tr>`).join("")}</tbody>`;
}

async function loadProjects() {
  const data = await adminApi.projects();
  const list = Array.isArray(data) ? data : (data.items || []);
  const t = table("projects-table");
  t.innerHTML = `<thead><tr><th>ID</th><th>Title</th><th>Track</th></tr></thead><tbody>${list.map((p) => `<tr><td>${p.id}</td><td>${escapeHtml(p.title || p.name || "-")}</td><td>${p.track_id ?? "-"}</td></tr>`).join("")}</tbody>`;
}

async function loadSubmissions() {
  const data = await adminApi.projectSubmissions();
  const list = Array.isArray(data) ? data : (data.items || []);
  const t = table("submissions-table");
  t.innerHTML = `<thead><tr><th>ID</th><th>Learner</th><th>Project</th><th>Status</th><th>Score</th></tr></thead>
    <tbody>${list.map((s) => `<tr><td>${s.id}</td><td>${s.user_id ?? "-"}</td><td>${s.project_id ?? "-"}</td><td>${escapeHtml(s.status || "-")}</td><td>${s.score ?? "-"}</td></tr>`).join("")}</tbody>`;
}

async function loadBadges() {
  const data = await adminApi.badges();
  const list = Array.isArray(data) ? data : (data.items || []);
  const t = table("badges-table");
  t.innerHTML = `<thead><tr><th>ID</th><th>Name</th><th>XP</th></tr></thead><tbody>${list.map((b) => `<tr><td>${b.id}</td><td>${escapeHtml(b.name)}</td><td>${b.xp_reward ?? 0}</td></tr>`).join("")}</tbody>`;
}

async function loadAudit() {
  const data = await adminApi.auditLogs(1, 50);
  const list = data.items || data || [];
  const t = table("audit-table");
  t.innerHTML = `<thead><tr><th>ID</th><th>Admin</th><th>Action</th><th>Target</th><th>Time</th></tr></thead>
    <tbody>${list.map((a) => `<tr><td>${a.id}</td><td>${a.admin_user_id ?? "-"}</td><td>${escapeHtml(a.action)}</td><td>${escapeHtml(a.target_type || "-")} ${a.target_id ?? ""}</td><td>${escapeHtml(String(a.created_at || ""))}</td></tr>`).join("")}</tbody>`;
}

document.getElementById("ann-send").addEventListener("click", async () => {
  const subject = document.getElementById("ann-subject").value.trim();
  const content = document.getElementById("ann-content").value.trim();
  const res = document.getElementById("ann-result");
  try {
    const r = await adminApi.sendAnnouncement({ subject, content });
    res.textContent = `Sent to ${r.sent} of ${r.eligible} eligible learners.`;
  } catch (err) { res.textContent = errorMessage(err); }
});

async function loadCurriculum() {
  const slot = document.getElementById("curriculum-tree");
  slot.innerHTML = "<p class='muted small'>Loading...</p>";
  try {
    const realms = await adminApi.realms();
    const allTracks = await adminApi.tracks();
    const trackList = allTracks.items || allTracks || [];
    let html = "";
    for (const realm of realms) {
      const tracks = trackList.filter((t) => t.realm_id === realm.id);
      html += `<details open><summary><strong>Realm: ${escapeHtml(realm.name)}</strong></summary><div style="margin-left:1rem">`;
      for (const track of tracks) {
        const mods = await adminApi.trackModules(track.id).catch(() => ({ items: [] }));
        const modList = mods.items || mods || [];
        html += `<details><summary>Track: ${escapeHtml(track.name)}</summary><div style="margin-left:1rem">`;
        for (const m of modList) {
          const less = await adminApi.moduleLessons(m.id).catch(() => ({ items: [] }));
          const lessonList = less.items || less || [];
          html += `<details><summary>Module: ${escapeHtml(m.title || m.name)}</summary><div style="margin-left:1rem">`;
          for (const l of lessonList) {
            html += `<div>Lesson: ${escapeHtml(l.title)} ${l.is_published ? "(published)" : "(draft)"}</div>`;
          }
          html += `</div></details>`;
        }
        html += `</div></details>`;
      }
      html += `</div></details>`;
    }
    slot.innerHTML = html || "<p class='muted small'>No curriculum data.</p>";
  } catch (err) {
    slot.innerHTML = `<p class='muted small'>${escapeHtml(errorMessage(err))}</p>`;
  }
}

document.getElementById("quiz-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const lessonId = fd.get("lesson_id");
  const moduleId = fd.get("module_id");
  const tlm = fd.get("time_limit_minutes");
  const body = {
    title: fd.get("title"),
    description: fd.get("description") || null,
    quiz_type: fd.get("quiz_type"),
    passing_score: Number(fd.get("passing_score") || 70),
    xp_reward: Number(fd.get("xp_reward") || 0),
    time_limit_minutes: tlm ? Number(tlm) : null,
    is_published: fd.get("is_published") === "on",
  };
  if (lessonId) body.lesson_id = Number(lessonId);
  if (moduleId) body.module_id = Number(moduleId);
  try {
    if (fd.get("quiz_type") === "phase_exam") {
      if (!moduleId) { alert("Module ID required for exam"); return; }
      await adminApi.createExam(Number(moduleId), body);
    } else {
      if (!lessonId) { alert("Lesson ID required for quiz"); return; }
      await adminApi.createQuiz(Number(lessonId), body);
    }
    e.target.reset();
    alert("Quiz created");
  } catch (err) { alert(errorMessage(err)); }
});

document.getElementById("quiz-load-btn").addEventListener("click", async () => {
  const id = Number(document.getElementById("quiz-lesson-id").value);
      const slot = document.getElementById("quiz-list");
    document.getElementById("quiz-editor").style.display = "block";
  slot.innerHTML = "Loading...";
  try {
    // Use admin lesson detail to get quizzes
    const lesson = await adminApi.lesson(id);
    const quizzes = lesson.quizzes || [];
    if (!quizzes.length) { slot.innerHTML = "<p class='muted small'>No quizzes.</p>"; return; }
    slot.innerHTML = quizzes.map((q) => `
      <div class="admin-card" data-quizcard="${q.id}">
        <strong>${escapeHtml(q.title)}</strong> (id ${q.id})
        <div class="muted small">Passing: ${q.passing_score}% · XP: ${q.xp_reward}</div>
        <div class="admin-row-actions" style="margin:.25rem 0">
          <button class="btn btn--ghost btn--sm" data-editquiz="${q.id}">Edit quiz</button>
          <button class="btn btn--ghost btn--sm" data-delquiz="${q.id}">Delete quiz</button>
          <button class="btn btn--brand btn--sm" data-loadq="${q.id}">Load questions</button>
        </div>
        <form class="admin-form quiz-edit-form" data-quizform="${q.id}" style="display:none;margin-top:.5rem">
          <input name="title" value="${escapeHtml(q.title)}" placeholder="Title" required />
          <textarea name="description" placeholder="Description">${escapeHtml(q.description || "")}</textarea>
          <input name="passing_score" type="number" value="${q.passing_score}" placeholder="Passing score %" />
          <input name="xp_reward" type="number" value="${q.xp_reward}" placeholder="XP reward" />
          <input name="time_limit_minutes" type="number" value="${q.time_limit_minutes ?? ""}" placeholder="Time limit (min)" />
          <div class="admin-row-actions">
            <button class="btn btn--brand btn--sm" type="submit">Save</button>
            <button class="btn btn--ghost btn--sm" type="button" data-cancelquiz="${q.id}">Cancel</button>
          </div>
        </form>
        <div id="questions-${q.id}"></div>
      </div>`).join("");
    slot.querySelectorAll("[data-editquiz]").forEach((b) => b.addEventListener("click", () => {
      const id = b.dataset.editquiz;
      const form = slot.querySelector(`[data-quizform="${id}"]`);
      if (form) form.style.display = form.style.display === "none" ? "block" : "none";
    }));
    slot.querySelectorAll("[data-cancelquiz]").forEach((b) => b.addEventListener("click", () => {
      const form = slot.querySelector(`[data-quizform="${b.dataset.cancelquiz}"]`);
      if (form) form.style.display = "none";
    }));
    slot.querySelectorAll(".quiz-edit-form").forEach((form) => form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = form.dataset.quizform;
      const fd = new FormData(form);
      const tlm = fd.get("time_limit_minutes");
      const btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      try {
        await adminApi.updateQuiz(Number(id), {
          title: fd.get("title"),
          description: fd.get("description") || null,
          passing_score: Number(fd.get("passing_score") || 70),
          xp_reward: Number(fd.get("xp_reward") || 0),
          time_limit_minutes: tlm === "" ? null : Number(tlm),
        });
        document.getElementById("quiz-load-btn").click();
      } catch (err) { alert(errorMessage(err)); }
      finally { btn.disabled = false; }
    }));
    slot.querySelectorAll("[data-delquiz]").forEach((b) => b.addEventListener("click", async () => {
      if (!confirm("Delete quiz and all its questions?")) return;
      try { await adminApi.deleteQuiz(Number(b.dataset.delquiz)); document.getElementById("quiz-load-btn").click(); } catch (err) { alert(errorMessage(err)); }
    }));
    slot.querySelectorAll("[data-loadq]").forEach((b) => b.addEventListener("click", () => loadQuestions(Number(b.dataset.loadq))));
  } catch (err) { slot.innerHTML = `<p class='muted small'>${escapeHtml(errorMessage(err))}</p>`; }
});

async function loadQuestions(quizId) {
  const slot = document.getElementById(`questions-${quizId}`);
  slot.innerHTML = "Loading...";
  try {
    const q = await adminApi.quiz(quizId);
    const qs = q.questions || [];
    slot.innerHTML = qs.map((qu) => `
      <div style="margin:.5rem 0;padding:.5rem;border:1px solid #e5e7eb;border-radius:8px">
        <strong>${escapeHtml(qu.prompt)}</strong> (${qu.question_type}, ${qu.points} pts)
        <div class="admin-row-actions" style="margin:.25rem 0">
          <button class="btn btn--ghost btn--sm" data-editq="${qu.id}" data-quiz="${quizId}">Edit</button>
          <button class="btn btn--ghost btn--sm" data-delq="${qu.id}" data-quiz="${quizId}">Delete</button>
        </div>
        <form class="admin-form q-edit-form" data-qform="${qu.id}" data-quiz="${quizId}" style="display:none;margin:.5rem 0">
          <textarea name="prompt" rows="2" required>${escapeHtml(qu.prompt)}</textarea>
          <select name="question_type"><option value="single" ${qu.question_type==="single"?"selected":""}>Single</option><option value="multiple" ${qu.question_type==="multiple"?"selected":""}>Multiple</option></select>
          <input name="points" type="number" value="${qu.points}" />
          <textarea name="explanation" rows="2" placeholder="Explanation">${escapeHtml(qu.explanation || "")}</textarea>
          <input name="order_index" type="number" value="${qu.order_index}" />
          <div class="admin-row-actions">
            <button class="btn btn--brand btn--sm" type="submit">Save</button>
            <button class="btn btn--ghost btn--sm" type="button" data-cancelq="${qu.id}">Cancel</button>
          </div>
        </form>
        <ul>${(qu.options||[]).map((o) => `<li>
          <span>${escapeHtml(o.text)} ${o.is_correct ? "✓" : ""}</span>
          <button class="btn btn--ghost btn--sm" data-edito="${o.id}" data-quiz="${quizId}">Edit</button>
          <button class="btn btn--ghost btn--sm" data-delo="${o.id}" data-quiz="${quizId}">Delete</button>
          <form class="admin-form o-edit-form" data-oform="${o.id}" data-quiz="${quizId}" style="display:none;margin:.25rem 0">
            <input name="text" value="${escapeHtml(o.text)}" required />
            <label><input name="is_correct" type="checkbox" ${o.is_correct?"checked":""} /> Correct</label>
            <input name="order_index" type="number" value="${o.order_index}" />
            <div class="admin-row-actions">
              <button class="btn btn--brand btn--sm" type="submit">Save</button>
              <button class="btn btn--ghost btn--sm" type="button" data-cancalo="${o.id}">Cancel</button>
            </div>
          </form>
        </li>`).join("")}</ul>
      </div>`).join("") || "<p class='muted small'>No questions.</p>";
    slot.querySelectorAll("[data-delq]").forEach((b) => b.addEventListener("click", async () => {
      if (!confirm("Delete question?")) return;
      try { await adminApi.deleteQuestion(Number(b.dataset.delq)); loadQuestions(quizId); } catch (err) { alert(errorMessage(err)); }
    }));
    slot.querySelectorAll("[data-delo]").forEach((b) => b.addEventListener("click", async () => {
      if (!confirm("Delete option?")) return;
      try { await adminApi.deleteOption(Number(b.dataset.delo)); loadQuestions(quizId); } catch (err) { alert(errorMessage(err)); }
    }));
    slot.querySelectorAll("[data-editq]").forEach((b) => b.addEventListener("click", () => {
      const form = slot.querySelector(`[data-qform="${b.dataset.editq}"]`);
      if (form) form.style.display = form.style.display === "none" ? "block" : "none";
    }));
    slot.querySelectorAll("[data-cancelq]").forEach((b) => b.addEventListener("click", () => {
      const form = slot.querySelector(`[data-qform="${b.dataset.cancelq}"]`);
      if (form) form.style.display = "none";
    }));
    slot.querySelectorAll(".q-edit-form").forEach((form) => form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const fd = new FormData(form);
      const btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      try {
        await adminApi.updateQuestion(Number(form.dataset.qform), {
          prompt: fd.get("prompt"),
          question_type: fd.get("question_type"),
          points: Number(fd.get("points") || 1),
          explanation: fd.get("explanation") || null,
          order_index: Number(fd.get("order_index") || 0),
        });
        loadQuestions(quizId);
      } catch (err) { alert(errorMessage(err)); }
      finally { btn.disabled = false; }
    }));
    slot.querySelectorAll("[data-edito]").forEach((b) => b.addEventListener("click", () => {
      const form = slot.querySelector(`[data-oform="${b.dataset.edito}"]`);
      if (form) form.style.display = form.style.display === "none" ? "block" : "none";
    }));
    slot.querySelectorAll("[data-cancalo]").forEach((b) => b.addEventListener("click", () => {
      const form = slot.querySelector(`[data-oform="${b.dataset.cancalo}"]`);
      if (form) form.style.display = "none";
    }));
    slot.querySelectorAll(".o-edit-form").forEach((form) => form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const fd = new FormData(form);
      const btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      try {
        await adminApi.updateOption(Number(form.dataset.oform), {
          text: fd.get("text"),
          is_correct: fd.get("is_correct") === "on",
          order_index: Number(fd.get("order_index") || 0),
        });
        loadQuestions(quizId);
      } catch (err) { alert(errorMessage(err)); }
      finally { btn.disabled = false; }
    }));
  } catch (err) { slot.innerHTML = `<p class='muted small'>${escapeHtml(errorMessage(err))}</p>`; }
}

document.getElementById("question-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const quizId = Number(fd.get("quiz_id"));
  const body = {
    prompt: fd.get("prompt"),
    question_type: fd.get("question_type"),
    points: Number(fd.get("points") || 1),
    explanation: fd.get("explanation") || null,
    order_index: Number(fd.get("order_index") || 0),
  };
  try {
    await adminApi.createQuestion(quizId, body);
    e.target.reset();
    alert("Question added");
    document.getElementById("quiz-lesson-id").value = "";
  } catch (err) { alert(errorMessage(err)); }
});

document.getElementById("option-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const qid = Number(fd.get("question_id"));
  const body = {
    text: fd.get("text"),
    is_correct: fd.get("is_correct") === "on",
    order_index: Number(fd.get("order_index") || 0),
  };
  try {
    await adminApi.createOption(qid, body);
    e.target.reset();
    alert("Option added");
  } catch (err) { alert(errorMessage(err)); }
});

function initialise() {
  showSection("overview");
}
