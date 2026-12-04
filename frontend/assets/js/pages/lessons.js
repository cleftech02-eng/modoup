import { realmApi } from "../api.js";
import { requireUser } from "../auth.js";
import { creatorForLesson } from "../creators.js";
import { duoPathHtml, wireDuoPath } from "../duo-path.js";
import {
  emptyState,
  escapeHtml,
  hydrateIcons,
  mountShell,
  queryParam,
  renderError,
} from "../ui.js";

const user = await requireUser();

if (user) {
  mountShell({ active: "lessons", user });
  hydrateIcons();
  initialise();
}

async function initialise() {
  const track = document.querySelector("[data-path]");
  const term = (queryParam("q") || "").trim().toLowerCase();

  let map;

  try {
    map = await realmApi.currentMap();
  } catch (error) {
    // 400 is the documented "Choose a realm first" answer, not a failure.
    if (error.status === 400) {
      document.querySelector("[data-path-title]").textContent = "No realm yet";
      document.querySelector("[data-path-sub]").textContent =
        "Choose a realm to open its learning path.";
      track.innerHTML = emptyState(
        "Choose a realm first",
        "Lessons belong to a realm. Pick one and your path appears here.",
        "realms.html",
        "Choose a realm",
      );

      return;
    }

    renderError(track, error, () => window.location.reload());

    return;
  }

  if (!map.nodes.length) {
    track.innerHTML = emptyState(
      "This realm has no lessons yet",
      "Its lessons have not been published. Try another realm.",
      "realms.html",
      "Browse realms",
    );

    return;
  }

  renderHeader(map);
  renderStages(map, term);
}

function renderHeader(map) {
  const progress = map.progress;

  document.querySelector("[data-path-title]").textContent = `${map.realm.name} journey`;
  document.querySelector("[data-path-sub]").textContent = `${progress.completed_lessons} of ${progress.total_lessons} lessons complete · ${progress.required_lessons} required`;
  document.querySelector("[data-path-progress]").textContent = `${progress.progress_percent}%`;

  document.title = `${map.realm.name} path · MODO UP`;
}

function stagesFor(nodes) {
  const stages = [];

  nodes.forEach((node, index) => {
    const title = node.module_title || "Lessons in this realm";
    const key = `${node.module_id ?? "realm"}:${title}`;
    let stage = stages[stages.length - 1];

    if (!stage || stage.key !== key) {
      stage = { key, title, nodes: [], startIndex: index };

      stages.push(stage);
    }

    stage.nodes.push(node);
  });

  return stages;
}

function renderStages(map, term) {
  const track = document.querySelector("[data-path]");
  const note = document.querySelector("[data-search-note]");
  const nodes = map.nodes;

  const visible = term
    ? nodes.filter((node) => node.title.toLowerCase().includes(term))
    : nodes;

  if (term) {
    note.hidden = false;
    note.innerHTML = `Showing results for <strong>${escapeHtml(
      queryParam("q"),
    )}</strong> · <a href="lessons.html">clear</a>`;
  }

  if (!visible.length) {
    track.innerHTML = emptyState(
      "No lessons match your search",
      "Try a different word, or clear the search.",
      "lessons.html",
      "Clear search",
    );

    return;
  }

  const stages = stagesFor(visible);
  const showStages = stages.length > 1;

  track.innerHTML = stages
    .map((stage, index) => {
      const completed = stage.nodes.filter(
        (node) => node.state === "completed",
      ).length;
      const percent = Math.round((completed / stage.nodes.length) * 100);
      const creator = creatorForLesson({
        module_title: stage.title,
        title: stage.nodes[0] ? stage.nodes[0].title : "",
      });
      // Keep the numbering anchored to the realm, not the filtered slice.
      const numberFrom =
        nodes.findIndex((node) => node.lesson_id === stage.nodes[0].lesson_id) + 1;

      return `
        <section class="path-stage" aria-label="${escapeHtml(stage.title)}">
          <header class="path-stage__head">
            ${
              creator
                ? `<img class="creator-photo" src="${creator.photo}"
                     alt="Portrait of ${escapeHtml(creator.name)}" width="64" height="64" loading="lazy">`
                : ""
            }
            <div class="path-stage__body">
              ${
                showStages
                  ? `<p class="path-stage__step">Stage ${index + 1}</p>`
                  : ""
              }
              <h3>${escapeHtml(stage.title)}</h3>
              <p class="path-stage__meta">
                ${
                  creator
                    ? `${escapeHtml(creator.name)} · ${escapeHtml(creator.credit)} · `
                    : ""
                }${completed} of ${stage.nodes.length} complete
              </p>
            </div>
            <span class="chip ${percent === 100 ? "chip--success" : "chip--purple"}">${percent}%</span>
          </header>

          <div class="duo-path">
            ${duoPathHtml(stage.nodes, {
              numberFrom: Math.max(1, numberFrom),
            })}
          </div>
        </section>`;
    })
    .join("");

  wireDuoPath(track);
}

