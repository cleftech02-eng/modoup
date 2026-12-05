import { errorMessage, lessonApi } from "../api.js";
import { requireUser } from "../auth.js";
import {
  emptyState,
  escapeHtml,
  formatNumber,
  hydrateIcons,
  icon,
  mediaUrl,
  mountShell,
  percent,
  queryParam,
  renderError,
  setBusy,
  toast,
} from "../ui.js";

const user = await requireUser();

// Declared before the first call into initialise(): module bindings are in the
// temporal dead zone until their declaration runs.
// Some live links still carry the junk an older path renderer appended to
// `href` (for example `?id=21 data-node=`). Take the leading number so those
// links open the lesson they name instead of failing, while `?id=abc` is
// still rejected below.
const requestedId = String(queryParam("id") || "").trim();
const lessonId = Number((requestedId.match(/^\d+/) || [""])[0]);
const activitiesSlot = document.querySelector("[data-activities]");

let lessonList = [];

if (user) {
  mountShell({ active: "lessons", user });
  hydrateIcons();
  initialise();
}

async function initialise() {
  if (!lessonId || Number.isNaN(lessonId)) {
    renderError(activitiesSlot, new Error("That lesson link is not valid."));

    return;
  }

  try {
    const [lessonDetail, progress, list] = await Promise.all([
      lessonApi.detail(lessonId),
      lessonApi.progress(lessonId).catch(() => null),
      lessonApi.list().catch(() => []),
    ]);

    lessonList = list;

    renderHeader(lessonDetail);
    renderActivities(lessonDetail, progress);
    renderRail(lessonDetail);
    renderActions(lessonDetail);
  } catch (error) {
    if (error.status === 403 || error.status === 404) {
      activitiesSlot.innerHTML = emptyState(
        "This lesson is not available",
        errorMessage(error),
        "lessons.html",
        "Back to lessons",
      );

      return;
    }

    renderError(activitiesSlot, error, () => window.location.reload());
  }
}

function renderHeader(lesson) {
  // `detail` is intentionally not stored: every render uses this argument so a
  // stale copy can never be shown.
  document.title = `${lesson.title} · MODO UP`;

  const header = document.querySelector("[data-lesson-head]");

  header.innerHTML = `
    <span class="lesson-head__icon">${icon("code")}</span>
    <div>
      <p class="lesson-head__meta">
        ${lesson.module ? `${escapeHtml(lesson.module.title)} · ` : ""}Lesson ${lesson.order_index}
        ${lesson.completed ? " · Completed" : ""}
      </p>
      <h1>${escapeHtml(lesson.title)}</h1>
      <p class="muted small">${escapeHtml(
        lesson.description || "Work through the activities below, then complete the lesson.",
      )}</p>
    </div>
  `;
}

function renderActivities(lesson, progress) {
  const completed = new Set((progress && progress.completed_content_ids) || []);
  const requirements = lesson.requirements || { missing: [] };

  if (!lesson.activities.length) {
    activitiesSlot.innerHTML = `
      <article class="lesson-activity">
        <div class="lesson-activity__head">${icon("book")} Lesson notes</div>
        <p class="prose">${escapeHtml(lesson.content || "This lesson has no content yet.")}</p>
      </article>
    `;

    return;
  }

  activitiesSlot.innerHTML = lesson.activities
    .map((activity) => renderActivity(activity, completed, lesson))
    .join("");

  // The reference opens a reading lesson with one big gradient quote card.
  // Only a leading text activity gets that treatment; everything else keeps
  // the standard white card so code and quizzes stay readable.
  if (lesson.activities[0] && lesson.activities[0].type === "text") {
    const first = activitiesSlot.querySelector(".lesson-activity");

    if (first) first.classList.add("lesson-activity--quote");
  }

  if (requirements.missing && requirements.missing.length) {
    activitiesSlot.insertAdjacentHTML(
      "beforeend",
      `<div class="alert alert--info">
        <div>
          <strong>Before you can complete this lesson:</strong>
          <ul>${requirements.missing.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
        </div>
      </div>`,
    );
  }

  hydrateIcons(activitiesSlot);
  wireActivityActions(lesson);
}

function renderActivity(activity, completed, lesson) {
  const isDone = completed.has(activity.id);
  const title = escapeHtml(activity.title || activityLabel(activity.type));

  switch (activity.type) {
    case "text":
      return shell(activity, title, `<p class="prose">${escapeHtml(activity.content || "")}</p>`, isDone, lesson);
    case "code":
      return shell(
        activity,
        title,
        `<pre class="code-block"><code>${escapeHtml(activity.code || "")}</code></pre>
         ${activity.explanation ? `<p class="prose">${escapeHtml(activity.explanation)}</p>` : ""}
         ${activity.expected_output ? `<p class="muted small">Expected output: <code>${escapeHtml(activity.expected_output)}</code></p>` : ""}`,
        isDone,
        lesson,
      );
    case "image":
      return shell(
        activity,
        title,
        activity.image_url
          ? `<img src="${mediaUrl(activity.image_url)}" alt="${escapeHtml(activity.alt_text || "")}" loading="lazy">`
          : '<p class="muted small">No image has been published for this activity.</p>',
        isDone,
        lesson,
      );
    case "video":
      return shell(activity, title, renderVideo(activity), isDone, lesson);
    case "quiz":
      return shell(
        activity,
        title,
        `<p class="muted small">${activity.question_count} question(s) · pass mark ${activity.passing_score}% · ${formatNumber(activity.xp_reward)} XP</p>
         <button class="btn btn--brand btn--sm" type="button" data-quiz="${activity.quiz_id}">
           ${icon("help")} Start quiz
         </button>
         <div data-quiz-slot></div>`,
        isDone,
        lesson,
      );
    case "exercise":
      return shell(activity, title, renderExercise(activity), isDone, lesson);
    case "project":
      return shell(
        activity,
        title,
        `<p class="prose">This lesson ends with a project submission.</p>
         <a class="btn btn--ghost btn--sm" href="notifications.html">Project ${activity.project_id}</a>`,
        isDone,
        lesson,
      );
    default:
      return "";
  }
}

function shell(activity, title, body, isDone, lesson) {
  const passive = ["text", "code", "image", "video"].includes(activity.type);

  return `
    <article class="lesson-activity" data-activity="${activity.id}">
      <div class="lesson-activity__head">
        ${icon(activityIcon(activity.type))} ${title}
        ${isDone ? '<span class="chip chip--success" style="margin-left:auto">Done</span>' : ""}
      </div>
      ${body}
      ${
        passive && !isDone
          ? `<button class="btn btn--quiet btn--sm" type="button" data-mark="${activity.id}" data-lesson="${lesson.id}">
               Mark as read
             </button>`
          : ""
      }
    </article>
  `;
}

/**
 * The catalogue stores YouTube links as `https://www.youtube.com/embed/<id>`,
 * while watch, share and shorts links use other shapes, so read the id from
 * any of them instead of assuming the `?v=` form.
 */
function youtubeId(url) {
  const match = url.match(
    /(?:[?&]v=|youtu\.be\/|\/embed\/|\/shorts\/|\/live\/|\/v\/)([A-Za-z0-9_-]{6,})/,
  );

  return match ? match[1] : "";
}

function renderVideo(activity) {
  if (!activity.video_url) {
    return '<p class="muted small">No video is available for this lesson yet. The text, code examples, exercises and quiz below cover everything you need.</p>';
  }

  const url = mediaUrl(activity.video_url);

  if (/youtu\.?be/.test(url)) {
    const id = youtubeId(url);

    if (!id) {
      return `<p class="muted small">This video could not be embedded.
        <a href="${escapeHtml(url)}" target="_blank" rel="noopener">Watch it on YouTube</a>.</p>`;
    }

    return `<div class="video-frame">
      <iframe src="https://www.youtube.com/embed/${encodeURIComponent(id)}"
        title="${escapeHtml(activity.title || "Lesson video")}" allowfullscreen
        allow="accelerometer; clipboard-write; encrypted-media; picture-in-picture"></iframe>
    </div>`;
  }

  return `<div class="video-frame">
    <video controls preload="metadata" ${activity.poster_url ? `poster="${mediaUrl(activity.poster_url)}"` : ""}>
      <source src="${url}">
      ${activity.captions_url ? `<track kind="captions" src="${mediaUrl(activity.captions_url)}" srclang="en" label="English">` : ""}
      Your browser cannot play this video.
    </video>
  </div>`;
}

function renderExercise(activity) {
  return `
    <p class="muted small">
      ${escapeHtml(activity.language || "Any language")} · max ${activity.max_score} points ·
      ${formatNumber(activity.xp_reward)} XP
    </p>
    <form data-exercise="${activity.exercise_id}">
      <div class="field">
        <label class="field__label" for="exercise-content-${activity.exercise_id}">Your solution</label>
        <textarea id="exercise-content-${activity.exercise_id}" name="content" rows="6"
          placeholder="Paste your code or explain your approach..." required></textarea>
      </div>
      <div class="field" style="margin-top:.6rem">
        <label class="field__label" for="exercise-repo-${activity.exercise_id}">Repository URL (optional)</label>
        <input class="field__input" id="exercise-repo-${activity.exercise_id}" name="repository_url"
          type="url" placeholder="https://github.com/you/exercise">
      </div>
      <button class="btn btn--brand btn--sm" type="submit" style="margin-top:.75rem">Submit exercise</button>
      <div data-exercise-result></div>
    </form>
  `;
}

function activityLabel(type) {
  return {
    text: "Reading",
    video: "Video",
    image: "Illustration",
    code: "Code example",
    quiz: "Quiz",
    exercise: "Exercise",
    project: "Project",
  }[type] || "Activity";
}

function activityIcon(type) {
  return {
    text: "book",
    video: "video",
    image: "image",
    code: "code",
    quiz: "help",
    exercise: "edit",
    project: "reward",
  }[type] || "book";
}

function wireActivityActions(lesson) {
  activitiesSlot.querySelectorAll("[data-mark]").forEach((button) => {
    button.addEventListener("click", async () => {
      setBusy(button, true, "Saving...");

      try {
        await lessonApi.markActivity(lesson.id, Number(button.dataset.mark), "completed");
        button.outerHTML = '<span class="chip chip--success">Saved as done</span>';
        toast("Activity marked as done.", "success");
      } catch (error) {
        setBusy(button, false);
        toast(errorMessage(error), "error");
      }
    });
  });

  activitiesSlot.querySelectorAll("[data-quiz]").forEach((button) => {
    button.addEventListener("click", () => openQuiz(button, lesson));
  });

  activitiesSlot.querySelectorAll("[data-exercise]").forEach((form) => {
    form.addEventListener("submit", (event) => submitExercise(event, form, lesson));
  });
}

async function openQuiz(button, lesson) {
  const slot = button.parentElement.querySelector("[data-quiz-slot]");

  setBusy(button, true, "Loading quiz...");

  try {
    const quiz = await lessonApi.quiz(lesson.id, Number(button.dataset.quiz));

    slot.innerHTML = `
      <form class="lesson-activity" data-quiz-form>
        <h3>${escapeHtml(quiz.title)}</h3>
        <p class="muted small">${quiz.question_count} question(s) · pass mark ${quiz.passing_score}%</p>
        ${quiz.questions
          .map(
            (question) => `
          <div class="quiz-question">
            <strong>${escapeHtml(question.prompt)}</strong>
            ${question.options
              .map(
                (option) => `
              <label class="quiz-option">
                <input type="${question.question_type === "multiple" ? "checkbox" : "radio"}"
                  name="q-${question.id}" value="${option.id}">
                <span>${escapeHtml(option.text)}</span>
              </label>`,
              )
              .join("")}
          </div>`,
          )
          .join("")}
        <button class="btn btn--brand btn--sm" type="submit">Submit answers</button>
        <div data-quiz-result></div>
      </form>
    `;

    setBusy(button, false);
    button.hidden = true;

    const form = slot.querySelector("[data-quiz-form]");

    form.addEventListener("submit", (event) => submitQuiz(event, form, lesson, quiz));
  } catch (error) {
    setBusy(button, false);
    slot.innerHTML = `<div class="error-state">${escapeHtml(errorMessage(error))}</div>`;
  }
}

async function submitQuiz(event, form, lesson, quiz) {
  event.preventDefault();

  const answers = quiz.questions.map((question) => ({
    question_id: question.id,
    option_ids: Array.from(
      form.querySelectorAll(`input[name="q-${question.id}"]:checked`),
    ).map((input) => Number(input.value)),
  }));

  const button = form.querySelector('button[type="submit"]');

  setBusy(button, true, "Grading...");

  try {
    const result = await lessonApi.submitQuiz(lesson.id, answers, quiz.id);

    form.querySelector("[data-quiz-result]").innerHTML = `
      <div class="quiz-result">
        <strong>${result.passed ? "Passed" : "Not passed yet"} · ${result.score}/${result.max_score}
        (${result.percentage}%)</strong>
        <div>${result.passed ? `+${result.xp_awarded} XP awarded` : `Pass mark is ${result.passing_score}%`}</div>
      </div>
    `;

    form.querySelectorAll("input").forEach((input) => (input.disabled = true));
    button.hidden = true;
    toast(result.passed ? "Quiz passed." : "Quiz submitted.", result.passed ? "success" : "info");
  } catch (error) {
    toast(errorMessage(error), "error");
    setBusy(button, false);
  }
}

async function submitExercise(event, form, lesson) {
  event.preventDefault();

  const exerciseId = Number(form.dataset.exercise);
  const content = form.content.value.trim();

  if (!content) {
    toast("Add your solution before submitting.", "error");

    return;
  }

  const button = form.querySelector('button[type="submit"]');

  setBusy(button, true, "Submitting...");

  try {
    const submission = await lessonApi.submitExercise(
      lesson.id,
      exerciseId,
      content,
      form.repository_url.value.trim(),
      null,
    );

    form.querySelector("[data-exercise-result]").innerHTML = `
      <div class="quiz-result" style="margin-top:.75rem">
        <strong>Submitted</strong> · status ${escapeHtml(submission.status)}
        ${submission.xp_awarded ? ` · +${submission.xp_awarded} XP` : ""}
        ${submission.feedback ? `<div>${escapeHtml(submission.feedback)}</div>` : ""}
      </div>
    `;

    toast("Exercise submitted.", "success");
  } catch (error) {
    toast(errorMessage(error), "error");
  } finally {
    setBusy(button, false);
  }
}

function renderRail(lesson) {
  const done = lessonList.filter((item) => item.completed).length;
  const total = lessonList.length || 1;
  const progress = percent(done, total);
  const nextMilestone = Math.min(5, Math.ceil((done + 1) / 5) * 5);

  document.querySelector("[data-rail]").innerHTML = `
    <div class="rail-card">
      <p class="rail-xp"><span>+${formatNumber(lesson.xp_reward)} XP</span><br>Keep Going.</p>
      <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100"
           aria-valuenow="${progress}" aria-label="Lessons completed">
        <div class="progress__bar" style="width:${progress}%"></div>
      </div>
      <p class="muted small">${done} of ${total} lessons complete</p>
    </div>

    <div class="card">
      <p class="card__eyebrow">Next milestone</p>
      <p class="small">Complete ${nextMilestone} lessons to keep your streak alive.</p>
      <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="5"
           aria-valuenow="${Math.min(done, 5)}" aria-label="Milestone progress">
        <div class="progress__bar" style="width:${(Math.min(done, 5) / 5) * 100}%"></div>
      </div>
      <p class="muted small">${Math.min(done, 5)} / ${nextMilestone}</p>
    </div>
  `;
}

function renderActions(lesson) {
  const slot = document.querySelector("[data-lesson-actions]");
  const index = lessonList.findIndex((item) => item.id === lesson.id);
  const nextLesson = index >= 0 ? lessonList[index + 1] : null;
  const canComplete = lesson.requirements ? lesson.requirements.can_complete : true;

  slot.innerHTML = `
    <button class="btn btn--brand btn--block" type="button" data-complete
      ${lesson.completed || !canComplete ? "disabled" : ""}>
      ${lesson.completed ? "Completed" : canComplete ? "Complete lesson" : "Requirements pending"}
    </button>
    ${
      nextLesson && !nextLesson.locked
        ? `<a class="btn btn--ghost btn--block" href="lesson.html?id=${encodeURIComponent(String(nextLesson.id))}">
             Next ${icon("arrowRight")}
           </a>`
        : nextLesson
          ? `<span class="btn btn--ghost btn--block" aria-disabled="true" title="Complete this lesson to unlock the next">
               Locked ${icon("lock")}
             </span>`
          : '<a class="btn btn--ghost btn--block" href="lessons.html">Back to lessons</a>'
    }
  `;

  const completeButton = slot.querySelector("[data-complete]");

  completeButton.addEventListener("click", async () => {
    setBusy(completeButton, true, "Completing...");

    try {
      const result = await lessonApi.complete(lesson.id);

      toast(
        `${result.message} Level ${result.level} · ${result.completed_lessons} lessons complete.`,
        "success",
      );

      setTimeout(() => window.location.reload(), 900);
    } catch (error) {
      setBusy(completeButton, false);
      toast(errorMessage(error), "error");
    }
  });
}
