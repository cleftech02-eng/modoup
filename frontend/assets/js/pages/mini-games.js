import { requireUser } from "../auth.js";
import { mountShell, hydrateIcons } from "../ui.js";

const user = await requireUser();
if (user) { mountShell({ active: "lessons", user }); hydrateIcons(); }

const panel = document.querySelector("[data-game-panel]");
const tabs = Array.from(document.querySelectorAll("[data-game]"));

const games = {
  bug: {
    title: "Find the Bug",
    description: "Read the broken code, find the mistake, then choose the fix.",
    challenges: [
      {
        difficulty: "Beginner",
        prompt: "The heading should turn blue, but it stays black.",
        code: "h1 {\n  color: blue\n}",
        options: [
          "Add the missing semicolon after `blue`.",
          "Change `h1` to `#h1`.",
          "Remove the curly braces.",
        ],
        answer: 0,
        explanation: "CSS declarations should end with a semicolon. Without it, the next declaration can be ignored and the rule becomes fragile.",
        hint: "Look at the end of the `color` declaration.",
      },
      {
        difficulty: "Intermediate",
        prompt: "Clicking the button does not update the count.",
        code: "let count = 0;\nbutton.addEventListener('click', () => {\n  count = count + 1;\n  document.querySelector('#count').textContent = count;\n});",
        options: [
          "The selector should be `#counter`, not `#count`.",
          "Nothing is wrong; refresh the page.",
          "Use `innerHTML` instead of `textContent`.",
        ],
        answer: 0,
        explanation: "The code updates an element with id `count`, but the markup uses `counter`. Matching IDs is required.",
        hint: "Compare the selector with the HTML id.",
      },
    ],
    state: { index: 0, attempts: 0, solved: false },
    render() {
      const c = this.challenges[this.state.index];
      panel.innerHTML = `
        <div class="mg__card">
          <p class="muted small">${c.difficulty}</p>
          <h2>${this.title}</h2>
          <p>${c.prompt}</p>
          <pre class="mg__code">${escape(c.code)}</pre>
          <p class="muted small">Hint: <span data-hint hidden>${c.hint}</span> <button class="btn btn--quiet btn--sm" data-hint-btn type="button">Show hint</button></p>
          <div class="mg__list">
            ${c.options.map((opt, i) => `<button class="mg__item" data-option="${i}" type="button">${escape(opt)}</button>`).join("")}
          </div>
          <p class="mg__status" data-status></p>
          <div style="display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.75rem">
            <button class="btn btn--ghost btn--sm" data-next type="button">Next challenge</button>
            <button class="btn btn--ghost btn--sm" data-reset type="button">Reset</button>
          </div>
        </div>
      `;
      const status = panel.querySelector("[data-status]");
      panel.querySelector("[data-hint-btn]").addEventListener("click", (e) => {
        panel.querySelector("[data-hint]").hidden = false;
        e.target.hidden = true;
      });
      panel.querySelectorAll("[data-option]").forEach((btn) => {
        btn.addEventListener("click", () => {
          this.state.attempts += 1;
          const chosen = Number(btn.dataset.option);
          if (chosen === c.answer) {
            status.textContent = "Correct! " + c.explanation;
            status.className = "mg__status ok";
            this.state.solved = true;
          } else {
            status.textContent = "Not quite. Try again or use the hint.";
            status.className = "mg__status err";
          }
        });
      });
      panel.querySelector("[data-next]").addEventListener("click", () => {
        this.state.index = (this.state.index + 1) % this.challenges.length;
        this.state.solved = false;
        this.render();
      });
      panel.querySelector("[data-reset]").addEventListener("click", () => {
        this.state.index = 0;
        this.state.attempts = 0;
        this.state.solved = false;
        this.render();
      });
    },
  },
  arrange: {
    title: "Arrange the Code",
    description: "Move the snippets into the correct order.",
    challenges: [
      {
        difficulty: "Beginner",
        goal: "Create a paragraph that says Hello.",
        snippets: [
          "<p>Hello</p>",
          "<!DOCTYPE html>",
          "<html>",
          "</html>",
          "<body>",
          "</body>",
        ],
        answer: ["<!DOCTYPE html>", "<html>", "<body>", "<p>Hello</p>", "</body>", "</html>"],
        explanation: "An HTML document starts with the doctype, then html, body, content, and closing tags.",
        hint: "Start with the doctype.",
      },
    ],
    state: { order: [], solved: false },
    render() {
      const c = this.challenges[0];
      this.state.order = [...c.snippets].sort(() => Math.random() - 0.5);
      panel.innerHTML = `
        <div class="mg__card">
          <p class="muted small">${c.difficulty}</p>
          <h2>${this.title}</h2>
          <p>${c.goal}</p>
          <div class="mg__list" data-order>
            ${this.state.order.map((s, i) => `
              <div class="mg__item" draggable="true" data-index="${i}">
                <code>${escape(s)}</code>
                <div style="display:flex;gap:.25rem;margin-top:.25rem">
                  <button class="btn btn--quiet btn--sm" data-up="${i}" type="button">Up</button>
                  <button class="btn btn--quiet btn--sm" data-down="${i}" type="button">Down</button>
                </div>
              </div>
            `).join("")}
          </div>
          <div style="display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.75rem">
            <button class="btn btn--brand btn--sm" data-check type="button">Check</button>
            <button class="btn btn--ghost btn--sm" data-reset type="button">Reset</button>
          </div>
          <p class="mg__status" data-status></p>
          <p class="muted small" data-explain hidden>${c.explanation}</p>
        </div>
      `;
      const status = panel.querySelector("[data-status]");
      const explain = panel.querySelector("[data-explain]");
      function refresh() {
        const items = Array.from(panel.querySelectorAll(".mg__item code")).map((el) => el.textContent);
        // keep state in DOM order
      }
      panel.querySelectorAll("[data-up]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const i = Number(btn.dataset.up);
          if (i === 0) return;
          const items = Array.from(panel.querySelector("[data-order]").children);
          items[i].before(items[i - 1]);
        });
      });
      panel.querySelectorAll("[data-down]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const i = Number(btn.dataset.down);
          const items = Array.from(panel.querySelector("[data-order]").children);
          if (i === items.length - 1) return;
          items[i].after(items[i + 1]);
        });
      });
      panel.querySelector("[data-check]").addEventListener("click", () => {
        const current = Array.from(panel.querySelectorAll(".mg__item code")).map((el) => el.textContent);
        if (JSON.stringify(current) === JSON.stringify(c.answer)) {
          status.textContent = "Correct!";
          status.className = "mg__status ok";
          explain.hidden = false;
        } else {
          status.textContent = "Not quite. Reorder and try again.";
          status.className = "mg__status err";
        }
      });
      panel.querySelector("[data-reset]").addEventListener("click", () => this.render());
    },
  },
  predict: {
    title: "Predict the Output",
    description: "Read the code and choose what it prints.",
    challenges: [
      {
        difficulty: "Beginner",
        code: "let x = 2;\nconsole.log(x + 3);",
        options: ["2", "3", "5", "23"],
        answer: 2,
        explanation: "`x` is 2, so `x + 3` is 5.",
        hint: "Add the numbers, do not concatenate.",
      },
      {
        difficulty: "Intermediate",
        code: "for (let i = 0; i < 3; i++) {\n  console.log(i);\n}",
        options: ["0 1 2", "1 2 3", "0 1 2 3", "3"],
        answer: 0,
        explanation: "The loop runs for 0, 1 and 2, then stops when i reaches 3.",
        hint: "Remember that i starts at 0.",
      },
    ],
    state: { index: 0 },
    render() {
      const c = this.challenges[this.state.index];
      panel.innerHTML = `
        <div class="mg__card">
          <p class="muted small">${c.difficulty}</p>
          <h2>${this.title}</h2>
          <pre class="mg__code">${escape(c.code)}</pre>
          <div class="mg__list">
            ${c.options.map((opt, i) => `<button class="mg__item" data-option="${i}" type="button">${escape(opt)}</button>`).join("")}
          </div>
          <p class="mg__status" data-status></p>
          <p class="muted small" data-hint hidden>${c.hint}</p>
          <div style="display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.75rem">
            <button class="btn btn--quiet btn--sm" data-hint-btn type="button">Hint</button>
            <button class="btn btn--ghost btn--sm" data-next type="button">Next</button>
          </div>
          <p class="muted small" data-explain hidden>${c.explanation}</p>
        </div>
      `;
      const status = panel.querySelector("[data-status]");
      const explain = panel.querySelector("[data-explain]");
      const hint = panel.querySelector("[data-hint]");
      panel.querySelector("[data-hint-btn]").addEventListener("click", () => { hint.hidden = false; });
      panel.querySelectorAll("[data-option]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const chosen = Number(btn.dataset.option);
          if (chosen === c.answer) {
            status.textContent = "Correct!";
            status.className = "mg__status ok";
            explain.hidden = false;
          } else {
            status.textContent = "Incorrect. Try again.";
            status.className = "mg__status err";
          }
        });
      });
      panel.querySelector("[data-next]").addEventListener("click", () => {
        this.state.index = (this.state.index + 1) % this.challenges.length;
        this.render();
      });
    },
  },
};

let activeGame = "bug";

function escape(value) {
  return String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
}

function switchGame(name) {
  activeGame = name;
  tabs.forEach((tab) => tab.classList.toggle("is-active", tab.dataset.game === name));
  games[name].render();
}

tabs.forEach((tab) => tab.addEventListener("click", () => switchGame(tab.dataset.game)));

switchGame(activeGame);