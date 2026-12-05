import { requireUser } from "../auth.js";
import { diagnosticApi, examApi, errorMessage } from "../api.js";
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
    meta.textContent = `${quiz.title} — pass to skip the module's lessons.`;
    renderQuiz(quiz);
  } catch (e) {
    meta.textContent = "Could not load diagnostic.";
  }
}

function renderQuiz(quiz) {
  quizSlot.innerHTML = `
    <p class="muted small">Passing score: ${quiz.passing_score}%. Final projects cannot be skipped.</p>
    ${quiz.questions.map((q, i) => `
      <div class="card" style="margin-bottom:0.75rem">
        <p><strong>Q${i + 1}.</strong> ${escape(q.prompt)}</p>
        ${q.options.map((o) => `<label style="display:block"><input type="radio" name="q${q.id}" value="${o.id}" /> ${escape(o.text)}</label>`).join("")}
      </div>
    `).join("")}
    <button class="btn btn--brand" data-submit>Submit diagnostic</button>
  `;
  quizSlot.querySelector("[data-submit]").addEventListener("click", async () => {
    const answers = quiz.questions.map((q) => {
      const checked = quizSlot.querySelector(`input[name="q${q.id}"]:checked`);
      return { question_id: q.id, option_ids: checked ? [Number(checked.value)] : [] };
    });
    try {
      const result = await diagnosticApi.submit(moduleId, answers);
      resultSlot.hidden = false;
      if (result.passed) {
        resultSlot.innerHTML = `
          <h2>Diagnostic passed</h2>
          <p>Score: ${result.percentage}%</p>
          <p>Skipped lessons: ${result.skipped_lesson_ids.join(", ") || "none"}</p>
          <p class="muted small">You may revisit any lesson. Progression unlocked per backend rules.</p>
        `;
      } else {
        resultSlot.innerHTML = `
          <h2>Diagnostic not passed</h2>
          <p>Score: ${result.percentage}% (need ${result.passing_score}%)</p>
          <p class="muted small">Weak objectives:</p>
          <ul>${result.weak_objectives.map((w) => `<li>${escape(w)}</li>`).join("")}</ul>
          <p class="muted small">The normal lesson path remains available.</p>
        `;
      }
    } catch (e) {
      resultSlot.hidden = false;
      resultSlot.innerHTML = `<p class='is-error'>${errorMessage(e)}</p>`;
    }
  });
}

function escape(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
