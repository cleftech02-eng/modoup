import { requireUser } from "../auth.js";
import { mountShell, hydrateIcons } from "../ui.js";

const user = await requireUser();
if (user) { mountShell({ active: "lessons", user }); hydrateIcons(); }

const STORAGE_KEY = "modoup-expenses";
let expenses = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
let editingId = null;

const form = document.querySelector("[data-form]");
const list = document.querySelector("[data-list]");
const summary = document.querySelector("[data-summary]");
const searchInput = document.querySelector("[data-search]");
const filterSelect = document.querySelector("[data-filter]");

function save() { localStorage.setItem(STORAGE_KEY, JSON.stringify(expenses)); }

function money(n) { return "$" + Number(n).toFixed(2); }

function render() {
  const term = (searchInput.value || "").toLowerCase();
  const cat = filterSelect.value;
  const filtered = expenses.filter((e) => {
    if (cat !== "all" && e.category !== cat) return false;
    if (term && !e.title.toLowerCase().includes(term)) return false;
    return true;
  });

  list.innerHTML = filtered.map((e) => `
    <div class="et__item">
      <div>
        <strong>${escape(e.title)}</strong>
        <div class="muted small">${e.category} · ${new Date(e.createdAt).toLocaleDateString()}</div>
      </div>
      <div style="display:flex;gap:0.5rem;align-items:center">
        <strong>${money(e.amount)}</strong>
        <button class="btn btn--quiet btn--sm" data-edit="${e.id}">Edit</button>
        <button class="btn btn--quiet btn--sm" data-del="${e.id}">Delete</button>
      </div>
    </div>
  `).join("") || '<p class="muted small">No expenses yet.</p>';

  // summaries
  const total = expenses.reduce((s, e) => s + Number(e.amount), 0);
  const byCat = {};
  expenses.forEach((e) => { byCat[e.category] = (byCat[e.category] || 0) + Number(e.amount); });
  summary.innerHTML = `
    <div class="et__card"><div class="muted small">Total</div><strong>${money(total)}</strong></div>
    ${Object.entries(byCat).map(([c, v]) => `<div class="et__card"><div class="muted small">${c}</div><strong>${money(v)}</strong></div>`).join("")}
  `;

  list.querySelectorAll("[data-del]").forEach((btn) => {
    btn.addEventListener("click", () => {
      expenses = expenses.filter((e) => e.id !== btn.dataset.del);
      save(); render();
    });
  });
  list.querySelectorAll("[data-edit]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const e = expenses.find((x) => x.id === btn.dataset.edit);
      if (!e) return;
      editingId = e.id;
      form.title.value = e.title;
      form.amount.value = e.amount;
      form.category.value = e.category;
      form.querySelector("button[type=submit]").textContent = "Update";
    });
  });
}

function escape(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }

form.addEventListener("submit", (ev) => {
  ev.preventDefault();
  const title = form.title.value.trim();
  const amount = parseFloat(form.amount.value);
  const category = form.category.value;
  if (!title || !Number.isFinite(amount) || amount <= 0) return;
  if (editingId) {
    const e = expenses.find((x) => x.id === editingId);
    if (e) { e.title = title; e.amount = amount; e.category = category; }
    editingId = null;
    form.querySelector("button[type=submit]").textContent = "Add";
  } else {
    expenses.push({ id: (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(36).slice(2)), title, amount, category, createdAt: Date.now() });
  }
  form.reset();
  save(); render();
});

searchInput.addEventListener("input", render);
filterSelect.addEventListener("change", render);

render();
