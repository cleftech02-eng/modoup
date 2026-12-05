import { requireUser } from "../auth.js";
import { mountShell, hydrateIcons } from "../ui.js";

const user = await requireUser();
if (user) { mountShell({ active: "lessons", user }); hydrateIcons(); }

const STORAGE_KEY = "modoup-social-feed";
let posts = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
if (!posts) {
  posts = [
    { id: (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(36).slice(2)), author: "MODO UP", text: "Welcome to the social learning feed! Share what you learned today.", likes: 2, comments: [], createdAt: Date.now() - 100000 },
  ];
  localStorage.setItem(STORAGE_KEY, JSON.stringify(posts));
}

const feed = document.querySelector("[data-feed]");
const composer = document.querySelector("[data-composer]");
const postBtn = document.querySelector("[data-post-btn]");
const searchInput = document.querySelector("[data-search]");
const filterSelect = document.querySelector("[data-filter]");

function save() { localStorage.setItem(STORAGE_KEY, JSON.stringify(posts)); }

function escape(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }

function render() {
  const term = (searchInput.value || "").toLowerCase();
  const filter = filterSelect.value;
  const filtered = posts.filter((p) => {
    if (filter === "mine" && p.author !== (user?.full_name || "You")) return false;
    if (term && !p.text.toLowerCase().includes(term)) return false;
    return true;
  }).sort((a, b) => b.createdAt - a.createdAt);

  if (!filtered.length) {
    feed.innerHTML = '<p class="muted small">No posts yet. Be the first to share!</p>';
    return;
  }

  feed.innerHTML = filtered.map((p) => `
    <div class="sf__post" data-post="${p.id}">
      <div class="muted small">${escape(p.author)} · ${new Date(p.createdAt).toLocaleString()}</div>
      <p>${escape(p.text)}</p>
      <div class="sf__actions">
        <button class="btn btn--quiet btn--sm" data-like="${p.id}">❤ ${p.likes}</button>
        <button class="btn btn--quiet btn--sm" data-toggle-comments="${p.id}">Comments (${p.comments.length})</button>
      </div>
      <div class="sf__comments" data-comments="${p.id}" hidden>
        ${p.comments.map((c) => `<div class="muted small">${escape(c.author)}: ${escape(c.text)}</div>`).join("")}
        <form data-comment-form="${p.id}" style="display:flex;gap:0.5rem;margin-top:0.4rem">
          <input name="text" placeholder="Add a comment" style="flex:1;padding:0.4rem;border-radius:8px;border:1px solid var(--border,#ddd)" />
          <button class="btn btn--quiet btn--sm" type="submit">Send</button>
        </form>
      </div>
    </div>
  `).join("");

  feed.querySelectorAll("[data-like]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = posts.find((x) => x.id === btn.dataset.like);
      if (p) { p.likes += 1; save(); render(); }
    });
  });
  feed.querySelectorAll("[data-toggle-comments]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const el = feed.querySelector(`[data-comments="${btn.dataset.toggleComments}"]`);
      if (el) el.hidden = !el.hidden;
    });
  });
  feed.querySelectorAll("[data-comment-form]").forEach((form) => {
    form.addEventListener("submit", (ev) => {
      ev.preventDefault();
      const text = form.text.value.trim();
      if (!text) return;
      const p = posts.find((x) => x.id === form.dataset.commentForm);
      if (p) { p.comments.push({ author: user?.full_name || "You", text, createdAt: Date.now() }); save(); render(); }
    });
  });
}

postBtn.addEventListener("click", () => {
  const text = composer.value.trim();
  if (!text) return;
  posts.push({ id: (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(36).slice(2)), author: user?.full_name || "You", text, likes: 0, comments: [], createdAt: Date.now() });
  composer.value = "";
  save(); render();
});

searchInput.addEventListener("input", render);
filterSelect.addEventListener("change", render);

render();
