/**
 * The people who created the technologies on the learning path.
 *
 * Each lesson is credited to the creator of the technology it teaches, using
 * the module title first and the lesson title as a fallback. Photographs are
 * local files under `assets/img/creators` (see CREDITS.md there) and are shown
 * through one shared square crop so every portrait looks the same.
 */

const CREATORS = {
  HTML: {
    technology: "HTML",
    name: "Tim Berners-Lee",
    credit: "Created HTML and the World Wide Web",
    photo: "assets/img/creators/tim-berners-lee.jpg",
  },
  CSS: {
    technology: "CSS",
    name: "Håkon Wium Lie",
    credit: "Proposed CSS with Bert Bos",
    photo: "assets/img/creators/hakon-wium-lie.jpg",
  },
  JavaScript: {
    technology: "JavaScript",
    name: "Brendan Eich",
    credit: "Created JavaScript in ten days",
    photo: "assets/img/creators/brendan-eich.jpg",
  },
  Python: {
    technology: "Python",
    name: "Guido van Rossum",
    credit: "Created the Python language",
    photo: "assets/img/creators/guido-van-rossum.jpg",
  },
};

// Longer, more specific keywords first so "react" never falls through to HTML.
const KEYWORDS = [
  ["Python", ["python", "django", "flask"]],
  ["CSS", ["css", "styling", "stylesheet", "typography", "flexbox", "grid"]],
  [
    "JavaScript",
    ["javascript", "ecmascript", "react", "dom", "json", "api", "hooks"],
  ],
  ["HTML", ["html", "markup", "semantic", "forms", "tables", "media"]],
];

export const CREATOR_LIST = Object.values(CREATORS);

export function creatorFor(technology) {
  return CREATORS[technology] || null;
}

/** Pick the creator for a lesson from its module and title. */
export function creatorForLesson({ title = "", module_title = "" } = {}) {
  const haystack = `${module_title} ${title}`.toLowerCase();

  for (const [technology, keywords] of KEYWORDS) {
    if (keywords.some((keyword) => haystack.includes(keyword))) {
      return CREATORS[technology];
    }
  }

  return null;
}
