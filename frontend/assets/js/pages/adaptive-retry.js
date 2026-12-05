import { requireUser } from "../auth.js";
import { examApi, masteryApi, errorMessage } from "../api.js";
import { mountShell, hydrateIcons } from "../ui.js";

const params = new URLSearchParams(window.location.search);
const moduleId = params.get("module") ? Number(params.get("module")) : null;

const user = await requireUser();
if (user) { mountShell({ active: "lessons", user }); hydrateIcons(); }

const meta = document.querySelector("[data-meta]");
const quizSlot = document.querySelector("[data-quiz]");
const resultSlot = document.querySelector("[data-result]");

if (!moduleId) {
  meta.textContent = "Missing module id. Use ?module=<id>.";
} else {
  load();
}

async function load() {
  try {
    const quiz = await examApi.get(moduleId);
    meta.textContent = quiz.title;
    renderQuiz(quiz);
  } catch (e) {
    meta.textContent = "Could not load assessment.";
  }
}

function renderQuiz(quiz) {
  quizSlot.innerHTML = `
    <p class="muted small">Passing score: ${quiz.passing_score}%</p>
    ${quiz.questions.map((q, i) => `
      <div class="card" style="margin-bottom:0.75rem">
        <p><strong>Q${i + 1}.</strong> ${escape(q.prompt)}</p>
        ${q.options.map((o) => `<label style="display:block"><input type="radio" name="q${q.id}" value="${o.id}" /> ${escape(o.text)}</label>`).join("")}
        <div style="margin-top:0.5rem;display:flex;gap:0.5rem;flex-wrap:wrap">
          <button class="btn btn--quiet btn--sm" data-hint="${q.id}" data-level="1">Hint 1</button>
          <button class="btn btn--quiet btn--sm" data-hint="${q.id}" data-level="2">Hint 2</button>
          <button class="btn btn--quiet btn--sm" data-hint="${q.id}" data-level="3">Hint 3</button>
        </div>
        <div data-hint-text="${q.id}" class="muted small" style="margin-top:0.4rem"></div>
      </div>
    `).join("")}
    <button class="btn btn--brand" data-submit>Submit assessment</button>
  `;

  quizSlot.querySelectorAll("[data-hint]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const qid = btn.dataset.hint;
      const level = Number(btn.dataset.level);
      const el = quizSlot.querySelector(`[data-hint-text="${qid}"]`);
      const texts = [
        "Small clue: re-read the question carefully.",
        "Concept reminder: review the related lesson objectives.",
        "Strong hint: focus on the option that matches the definition.",
      ];
      el.textContent = texts[level - 1];
    });
  });

  quizSlot.querySelector("[data-submit]").addEventListener("click", async () => {
    const answers = quiz.questions.map((q) => {
      const checked = quizSlot.querySelector(`input[name="q${q.id}"]:checked`);
      return { question_id: q.id, option_ids: checked ? [Number(checked.value)] : [] };
    });
    try {
      const result = await examApi.submit(moduleId, answers);
      showResult(result);
      try {
        const m = await masteryApi.get(moduleId);
        resultSlot.insertAdjacentHTML("beforeend", `<p class="muted small">Mastery: ${m.mastery_percent}% (${m.mastery_level})</p>`);
      } catch (e) {}
    } catch (e) {
      resultSlot.hidden = false;
      resultSlot.innerHTML = `<p class="is-error">${errorMessage(e)}</p>`;
    }
  });
}

function showResult(result) {
  resultSlot.hidden = false;
  resultSlot.innerHTML = `
    <h2>${result.passed ? "Passed" : "Needs improvement"}</h2>
    <p>Score: ${result.percentage}% (passing ${result.passing_score}%)</p>
    ${result.passed ? "<p style='color:#2f9e44'>Great work. Mastery updated.</p>" : "<p style='color:#e03131'>Review the missed questions and retry targeted practice.</p>"}
    <p class="muted small">Previous attempts are preserved. XP is never deducted for retries or hints.</p>
  `;
}

function escape(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
