"""Seed the Front-End Development track.



Idempotent: when the track already exists nothing is written, so running this

twice cannot duplicate content. Lessons are appended to the existing

``frontend`` realm after its highest ``order_index``, so realm ordering, the

``uq_lesson_realm_order`` constraint and any lessons that already exist are

left untouched.

"""



from sqlalchemy import func



from database import SessionLocal

from model import (

    AchievementBadge,

    Exercise,

    QuizAttempt,

    LearningTrack,

    Lesson,

    LessonContent,

    Project,

    Quiz,

    QuizOption,

    QuizQuestion,

    Realm,

    TrackModule,

)



TRACK_SLUG = "front-end-development"

REALM_SLUG = "frontend"

VIDEO_BASE = "https://videos.modo-up.example/front-end-development"

try:
    from utils.content.extra_lessons import EXTRA_LESSONS
except Exception:  # pragma: no cover
    EXTRA_LESSONS = {}







ORDER_TEXT = 1

ORDER_VIDEO = 2

ORDER_CODE = 3

ORDER_EXERCISE = 4

ORDER_QUIZ = 5

ORDER_PROJECT = 6





MODULES = [

    {

        "title": "HTML Foundations",

        "description": "The structure of every page: elements, semantics, media and forms.",

        "lessons": [

            {

                "title": "How the Web Works and Your First Page",

                "description": "What a browser actually does with the HTML you write.",

                "minutes": 20,

                "body": """A web page is a text document. The browser downloads it, reads it top to bottom, builds a tree of elements (the DOM) and paints that tree to the screen. Everything you build later — CSS, JavaScript, React — starts from this document.



Key ideas:

- The server sends HTML; the browser decides how it looks.

- `<head>` holds metadata, `<body>` holds what people see.

- Elements nest, and that nesting is the structure your CSS and JavaScript rely on.



Learning tip: keep a page open in the browser and use "View Source" beside the rendered result until the connection between the two feels obvious.""",

                "video": {

                    "title": "From URL to Rendered Page",

                    "duration_seconds": 420,

                    "captions_url": None,

                },

                "code": {

                    "title": "A minimal document",

                    "language": "html",

                    "code": """<!DOCTYPE html>

<html lang="en">

  <head>

    <meta charset="utf-8" />

    <meta name="viewport" content="width=device-width, initial-scale=1" />

    <title>My first page</title>

  </head>

  <body>

    <h1>Hello, world</h1>

    <p>This paragraph is a child of the body element.</p>

  </body>

</html>""",

                    "expected_output": "A page with the heading “Hello, world” and one paragraph.",

                    "explanation": "The doctype selects standards mode, `lang` tells screen readers which language to use, and the viewport meta tag is what makes the page usable on a phone.",

                },

                "exercise": {

                    "title": "Build your own index.html",

                    "instructions": "Create an `index.html` with a doctype, `lang`, charset, viewport meta tag, a title and a body containing a heading and two paragraphs about yourself.",

                    "language": "html",

                    "starter_code": """<!DOCTYPE html>

<html lang="en">

  <head>

    <!-- add the required metadata -->

  </head>

  <body>

    <!-- your content -->

  </body>

</html>""",

                    "expected_output": "A valid page that opens locally in a browser.",

                    "requirements": "Paste your full HTML file. It must include `<!DOCTYPE html>`, a `lang` attribute, a charset meta tag and a viewport meta tag.",

                    "criteria": [

                        "Document has a doctype and a language",

                        "Metadata tags are present and correct",

                        "Content is nested inside body",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: the document",

                    "questions": [

                        {

                            "prompt": "Which element contains everything the visitor sees?",

                            "options": [

                                ("<body>", True),

                                ("<head>", False),

                                ("<main>", False),

                                ("<html>", False),

                            ],

                            "explanation": "`<head>` is metadata; `<html>` wraps the whole document; visible content lives in `<body>`.",

                        },

                        {

                            "prompt": "Why does the viewport meta tag matter?",

                            "options": [

                                ("It tells mobile browsers to size the layout to the device width", True),

                                ("It loads the page faster", False),

                                ("It sets the page language", False),

                                ("It enables JavaScript", False),

                            ],

                            "explanation": "Without it a phone renders the page at desktop width and zooms out.",

                        },

                        {

                            "prompt": "What does the browser build from your HTML?",

                            "options": [

                                ("The DOM, a tree of elements", True),

                                ("A compiled binary", False),

                                ("A database table", False),

                                ("A stylesheet", False),

                            ],

                            "explanation": "The DOM is the live tree that CSS and JavaScript read and modify.",

                        },

                    ],

                },

            },

            {

                "title": "Semantic HTML and Document Structure",

                "description": "Choose elements for meaning, not for appearance.",

                "minutes": 25,

                "body": """Semantic elements say what content *is*: `header`, `nav`, `main`, `section`, `article`, `aside`, `footer`. They give screen readers landmarks to jump between and give your CSS meaningful hooks.



The rule of thumb: if an element describes the meaning of the content, use it. If you only need a hook for styling, use a `div` or `span`.



Key ideas:

- One `main` per page, for the primary content.

- Headings (`h1`–`h6`) form an outline; never skip levels for styling.

- `article` is self-contained; `section` is a themed part of a page.""",

                "video": {

                    "title": "Semantic landmarks in practice",

                    "duration_seconds": 480,

                },

                "code": {

                    "title": "A semantic page skeleton",

                    "language": "html",

                    "code": """<body>

  <header>

    <h1>Modo Journal</h1>

    <nav aria-label="Main">

      <a href="/">Home</a>

      <a href="/articles">Articles</a>

    </nav>

  </header>

  <main>

    <article>

      <h2>Why semantics matter</h2>

      <p>Landmarks make a page navigable without a mouse.</p>

    </article>

  </main>

  <footer><p>&copy; 2026 Modo</p></footer>

</body>""",

                    "expected_output": "Screen readers announce banner, navigation, main, article and contentinfo landmarks.",

                    "explanation": "`aria-label` distinguishes several navigation regions when a page has more than one.",

                },

                "exercise": {

                    "title": "Refactor a div soup",

                    "instructions": "Rewrite the supplied markup using header, nav, main, article, section and footer. Keep every piece of text.",

                    "language": "html",

                    "starter_code": """<div class="top">

  <div class="title">Modo Journal</div>

  <div class="links"><a href="/">Home</a></div>

</div>

<div class="middle">

  <div class="post"><div class="h">Post</div><div>Text</div></div>

</div>""",

                    "expected_output": "The same content with semantic landmarks and a correct heading outline.",

                    "requirements": "Submit the rewritten markup and list which element replaced each div.",

                    "criteria": [

                        "Uses header, nav, main, article and footer",

                        "Heading levels follow a logical order",

                        "No content was lost",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: semantics",

                    "questions": [

                        {

                            "prompt": "How many `main` elements should a page have?",

                            "options": [("One", True), ("As many as needed", False), ("Zero", False), ("One per section", False)],

                            "explanation": "`main` marks the single primary content region.",

                        },

                        {

                            "prompt": "Which element is best for a self-contained blog post?",

                            "options": [("article", True), ("section", False), ("div", False), ("aside", False)],

                            "explanation": "An article stands on its own and could be syndicated.",

                        },

                        {

                            "prompt": "Why avoid skipping heading levels?",

                            "options": [

                                ("The outline is how assistive tech navigates the page", True),

                                ("Browsers refuse to render them", False),

                                ("It breaks CSS", False),

                                ("It invalidates the doctype", False),

                            ],

                            "explanation": "Styling should not decide document structure.",

                        },

                    ],

                },

            },

            {

                "title": "Links, Images and Media",

                "description": "Navigate the web and load media without hurting performance.",

                "minutes": 25,

                "body": """Links are the web. Use absolute URLs for other sites, root-relative paths for your own, and descriptive link text — "read the guide" beats "click here".



Images need three things: a real `alt` description, explicit `width`/`height` to avoid layout shift, and the right format. `loading="lazy"` defers off-screen images.



Key ideas:

- `alt=""` for decorative images, real text for meaningful ones.

- `width` and `height` let the browser reserve space.

- `<figure>` plus `<figcaption>` ties a caption to its image.""",

                "video": {

                    "title": "Images that do not wreck your layout",

                    "duration_seconds": 360,

                },

                "code": {

                    "title": "A responsive figure",

                    "language": "html",

                    "code": """<figure>

  <img

    src="/images/hero.webp"

    alt="A developer's desk with a laptop showing a code editor"

    width="1200"

    height="675"

    loading="lazy"

  />

  <figcaption>The workspace used in this module.</figcaption>

</figure>""",

                    "expected_output": "The browser reserves a 16:9 box before the image loads, so nothing jumps.",

                    "explanation": "Width and height are an aspect ratio hint; CSS `max-width: 100%` keeps it fluid.",

                },

                "exercise": {

                    "title": "Accessible image gallery",

                    "instructions": "Build a gallery of three images using figure and figcaption. One image must be decorative and one must be lazy-loaded.",

                    "language": "html",

                    "starter_code": "<section>\n  <!-- three figures here -->\n</section>",

                    "expected_output": "Three figures with correct alt text and reserved dimensions.",

                    "requirements": "Submit the markup and explain your alt text choices in one sentence per image.",

                    "criteria": [

                        "Meaningful alt text on content images",

                        "Empty alt on the decorative image",

                        "Width and height present",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: media",

                    "questions": [

                        {

                            "prompt": "What should `alt` be for a purely decorative image?",

                            "options": [("Empty: alt=\"\"", True), ("A long description", False), ("The file name", False), ("Omitted entirely", False)],

                            "explanation": "Empty alt tells assistive tech to skip it; a missing attribute makes the file name read aloud.",

                        },

                        {

                            "prompt": "What do width and height prevent?",

                            "options": [("Layout shift while the image loads", True), ("Caching", False), ("Colour banding", False), ("Slow DNS", False)],

                            "explanation": "They let the browser reserve the right space up front.",

                        },

                        {

                            "prompt": "Which link text is best?",

                            "options": [("Read the CSS Grid guide", True), ("Click here", False), ("More", False), ("Link", False)],

                            "explanation": "Screen reader users often browse a list of links out of context.",

                        },

                    ],

                },

            },

            {

                "title": "Forms and Accessible Inputs",

                "description": "Collect data without locking people out.",

                "minutes": 30,

                "body": """A form is a conversation. Every input needs a label, every error needs to be announced, and the submit button must say what it does.



Key ideas:

- `<label for="id">` bound to the input's `id` — clicking the label focuses the field.

- Use the right `type`: `email`, `number`, `date`, `password`. Mobile keyboards follow.

- `required`, `minlength`, `pattern` give free client-side validation, but the server must always validate again.

- Group related controls with `<fieldset>` and `<legend>`.""",

                "video": {

                    "title": "Labels, errors and native validation",

                    "duration_seconds": 540,

                },

                "code": {

                    "title": "A labelled signup field",

                    "language": "html",

                    "code": """<form action="/signup" method="post" novalidate>

  <fieldset>

    <legend>Create your account</legend>



    <label for="email">Email address</label>

    <input

      id="email"

      name="email"

      type="email"

      autocomplete="email"

      required

      aria-describedby="email-hint"

    />

    <p id="email-hint">We only use this to sign you in.</p>



    <button type="submit">Create account</button>

  </fieldset>

</form>""",

                    "expected_output": "A field that is announced with its label, hint and required state.",

                    "explanation": "`aria-describedby` links the hint to the input; `novalidate` hands validation to your JavaScript, which can render errors accessibly.",

                },

                "exercise": {

                    "title": "Accessible contact form",

                    "instructions": "Build a contact form with name, email, a message textarea and a submit button. Every control needs a label and the message needs a character limit hint.",

                    "language": "html",

                    "starter_code": "<form>\n  <!-- controls -->\n</form>",

                    "expected_output": "A keyboard-navigable form with visible labels.",

                    "requirements": "Submit the markup. Explain how a screen reader user discovers the character limit.",

                    "criteria": [

                        "Every input has a programmatic label",

                        "Correct input types are used",

                        "Hints are connected with aria-describedby",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: forms",

                    "questions": [

                        {

                            "prompt": "How is a label connected to its input?",

                            "options": [("The label's `for` matches the input's `id`", True), ("They share a class", False), ("The input is inside a div", False), ("By name alone", False)],

                            "explanation": "The `for`/`id` pair is what makes the label programmatic.",

                        },

                        {

                            "prompt": "Why use type=\"email\" instead of type=\"text\"?",

                            "options": [("Mobile keyboards and built-in validation", True), ("It encrypts the value", False), ("It makes the field required", False), ("It styles the border", False)],

                            "explanation": "The type changes keyboard layout and enables native checks.",

                        },

                        {

                            "prompt": "Can client-side validation replace server validation?",

                            "options": [("No, the server must validate everything", True), ("Yes, always", False), ("Only for emails", False), ("Only in React", False)],

                            "explanation": "Anyone can send a request without your page.",

                        },

                    ],

                },

            },

            {

                "title": "Module Project: Personal Profile Page",

                "description": "Put the HTML module together into one real page.",

                "minutes": 90,

                "body": """Build a single-page profile that uses everything from this module: semantic landmarks, a heading outline, an image with real alt text, a navigation list and a working contact form.



This is where structure stops being theory. Plan the outline on paper first: what is the header, what is the main content, what belongs in the footer?""",

                "video": {

                    "title": "Planning a page before writing markup",

                    "duration_seconds": 600,

                },

                "code": {

                    "title": "Project outline",

                    "language": "html",

                    "code": """<header>  <!-- name, role, primary nav -->

<main>

  <section id="about">    <!-- intro + photo -->

  <section id="skills">   <!-- list of skills -->

  <section id="contact">  <!-- labelled form -->

</main>

<footer>                <!-- links -->""",

                    "expected_output": "A skeleton you can fill in without restructuring later.",

                    "explanation": "Deciding the landmarks first prevents the div soup you refactored earlier.",

                },

                "exercise": {

                    "title": "Submit your profile page",

                    "instructions": "Build the page described in the brief and submit the full HTML.",

                    "language": "html",

                    "starter_code": None,

                    "expected_output": "A valid, keyboard-navigable profile page.",

                    "requirements": "Submit `index.html` content plus the repository or live URL.",

                    "criteria": [

                        "Semantic landmarks used correctly",

                        "Heading outline is logical",

                        "Contact form is fully labelled",

                        "No console or validator errors",

                    ],

                },

                "quiz": {

                    "title": "Module review: HTML",

                    "questions": [

                        {

                            "prompt": "Which is the correct landmark for the primary content?",

                            "options": [("main", True), ("section", False), ("article", False), ("content", False)],

                            "explanation": "`main` is the single primary region.",

                        },

                        {

                            "prompt": "What does a `<legend>` do?",

                            "options": [("Names a fieldset for assistive tech", True), ("Adds a tooltip", False), ("Styles a button", False), ("Loads a script", False)],

                            "explanation": "It gives the group of controls a spoken name.",

                        },

                        {

                            "prompt": "A page's h1 should describe…",

                            "options": [("The page's main topic", True), ("The site name only", False), ("The first paragraph", False), ("The navigation", False)],

                            "explanation": "One clear top-level heading anchors the outline.",

                        },

                    ],

                },

            },

        ],

        "project": {

            "title": "Profile Page",

            "description": "A semantic, accessible personal profile built with HTML only.",

            "instructions": "Build one page containing a header with navigation, an about section with a photo, a skills list and a labelled contact form.",

            "objectives": [

                "Plan a page outline before coding",

                "Use semantic landmarks",

                "Write accessible alt text and labels",

            ],

            "requirements": [

                "Single valid HTML file",

                "Semantic landmarks throughout",

                "Fully labelled form",

            ],

            "recommended_technologies": ["HTML"],

            "evaluation_criteria": [

                "Structure and semantics",

                "Accessibility of media and forms",

                "Valid, tidy markup",

            ],

            "submission_format": "Repository URL plus the page's HTML.",

        },

    },

    {

        "title": "CSS — Styling and Layout",

        "description": "Control appearance, spacing and layout with the cascade, Flexbox and Grid.",

        "lessons": [

            {

                "title": "Selectors, Cascade and Specificity",

                "description": "Why one rule wins over another.",

                "minutes": 25,

                "body": """CSS is a set of rules competing for the same element. The winner is decided by origin, importance, specificity and then source order.



Specificity is roughly a score: inline styles beat ids, ids beat classes, classes beat element selectors. `!important` overrides everything and should be a last resort.



Key ideas:

- Prefer classes over ids for styling; ids are for anchors and labels.

- Keep selectors shallow — deeply nested selectors are brittle.

- The custom properties (`--brand`) inherit and make themes possible.""",

                "video": {

                    "title": "The cascade, step by step",

                    "duration_seconds": 420,

                },

                "code": {

                    "title": "Specificity in action",

                    "language": "css",

                    "code": """:root {

  --brand: #2563eb;

}



.card { color: #111; }

.card.featured { color: var(--brand); }

#hero .card { border: 1px solid #ddd; }



/* The featured card wins: two classes beat one class. */""",

                    "expected_output": "Featured cards render in the brand colour.",

                    "explanation": "`.card.featured` scores higher than `.card` regardless of order.",

                },

                "exercise": {

                    "title": "Predict the winner",

                    "instructions": "Given five competing rules, predict the computed colour of each element, then verify in the browser's dev tools.",

                    "language": "css",

                    "starter_code": ".a { color: red; }\n#b { color: blue; }\ndiv.a { color: green; }",

                    "expected_output": "A table of predictions that matches dev tools.",

                    "requirements": "Submit your predictions with a one-line justification each.",

                    "criteria": [

                        "Correct winner for each element",

                        "Specificity reasoning is explicit",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: the cascade",

                    "questions": [

                        {

                            "prompt": "Which selector wins: `.card.featured` or `#hero`?",

                            "options": [("#hero, because ids outrank classes", True), (".card.featured", False), ("They tie", False), ("Whichever comes last", False)],

                            "explanation": "One id beats any number of classes.",

                        },

                        {

                            "prompt": "What is the best use of `!important`?",

                            "options": [("Almost never — fix the specificity instead", True), ("For every colour", False), ("To override resets", False), ("Inside media queries", False)],

                            "explanation": "It makes the cascade unpredictable for the next developer.",

                        },

                        {

                            "prompt": "Custom properties are useful because…",

                            "options": [("They inherit and can be changed at runtime", True), ("They compile to JS", False), ("They replace classes", False), ("They are faster than hex", False)],

                            "explanation": "Changing one variable re-themes everything that uses it.",

                        },

                    ],

                },

            },

            {

                "title": "The Box Model, Spacing and Type",

                "description": "Every element is a box — learn its anatomy.",

                "minutes": 25,

                "body": """Each element is a content box wrapped in padding, a border and a margin. `box-sizing: border-box` makes width include padding and border, which is what almost every layout expects.



Spacing should be systematic: pick a scale (4, 8, 12, 16, 24, 32, 48) and use only those values. Type needs line-height, a measure of 45–75 characters and a clear size hierarchy.



Key ideas:

- Set `box-sizing: border-box` globally.

- Vertical margin collapse: adjacent margins merge, they do not add.

- `max-width` with `margin-inline: auto` is the classic centred container.""",

                "video": {

                    "title": "Box model and spacing scale",

                    "duration_seconds": 480,

                },

                "code": {

                    "title": "A sane base layer",

                    "language": "css",

                    "code": """*,

*::before,

*::after { box-sizing: border-box; }



body {

  margin: 0;

  font-family: system-ui, sans-serif;

  line-height: 1.6;

  color: #1f2937;

}



.container {

  max-width: 72rem;

  margin-inline: auto;

  padding-inline: 1rem;

}



.prose { max-width: 65ch; }""",

                    "expected_output": "Fluid, readable text in a centred container.",

                    "explanation": "`65ch` caps the line length at a comfortable reading measure.",

                },

                "exercise": {

                    "title": "Design a spacing scale",

                    "instructions": "Define a spacing scale with custom properties and restyle a card using only those tokens.",

                    "language": "css",

                    "starter_code": ":root {\n  --space-1: 4px;\n}",

                    "expected_output": "A card with consistent padding, gaps and margins from tokens only.",

                    "requirements": "Submit the CSS and list every token you used.",

                    "criteria": [

                        "All spacing comes from the scale",

                        "border-box is set globally",

                        "Text measure stays readable",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: boxes",

                    "questions": [

                        {

                            "prompt": "What does `box-sizing: border-box` change?",

                            "options": [("Width includes padding and border", True), ("Margins collapse", False), ("Borders disappear", False), ("Content is centred", False)],

                            "explanation": "It makes the declared width the real outer width.",

                        },

                        {

                            "prompt": "Two stacked blocks with 20px and 30px vertical margins end up…",

                            "options": [("30px apart, because margins collapse", True), ("50px apart", False), ("10px apart", False), ("20px apart", False)],

                            "explanation": "Adjacent vertical margins merge to the larger value.",

                        },

                        {

                            "prompt": "A comfortable reading measure is about…",

                            "options": [("45–75 characters", True), ("10–20 characters", False), ("150+ characters", False), ("Exactly 100 words", False)],

                            "explanation": "Too wide and the eye loses the line on the return sweep.",

                        },

                    ],

                },

            },

            {

                "title": "Flexbox: One-Dimensional Layout",

                "description": "Distribute space along a row or a column.",

                "minutes": 30,

                "body": """Flexbox lays items out along a single main axis. Set `display: flex` on the container, choose `flex-direction`, then control alignment with `justify-content` (main axis) and `align-items` (cross axis).



Key ideas:

- `gap` replaces margin hacks between items.

- `flex: 1` makes items share leftover space.

- `flex-wrap: wrap` plus `flex-basis` gives simple responsive rows without media queries.""",

                "video": {

                    "title": "Flexbox from zero",

                    "duration_seconds": 600,

                },

                "code": {

                    "title": "A navigation bar and a card row",

                    "language": "css",

                    "code": """.nav {

  display: flex;

  align-items: center;

  justify-content: space-between;

  gap: 1rem;

}



.cards {

  display: flex;

  flex-wrap: wrap;

  gap: 1.5rem;

}



.cards > * {

  flex: 1 1 18rem;

}""",

                    "expected_output": "Navigation spread edge to edge; cards wrap into new rows when space runs out.",

                    "explanation": "`flex: 1 1 18rem` means grow, shrink, and prefer an 18rem basis.",

                },

                "exercise": {

                    "title": "Pricing row",

                    "instructions": "Lay out three pricing cards in a row that wraps on narrow screens, with equal heights and a footer pinned to the bottom of each card.",

                    "language": "css",

                    "starter_code": ".pricing {\n  /* your flex container */\n}",

                    "expected_output": "Three equal cards that wrap and keep their buttons aligned.",

                    "requirements": "Submit the CSS. Explain how you pinned the buttons.",

                    "criteria": [

                        "Flex container with gap",

                        "Cards wrap on small screens",

                        "Buttons align at the bottom",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: Flexbox",

                    "questions": [

                        {

                            "prompt": "`justify-content` aligns items along…",

                            "options": [("The main axis", True), ("The cross axis", False), ("Both axes", False), ("The z axis", False)],

                            "explanation": "`align-items` handles the cross axis.",

                        },

                        {

                            "prompt": "What does `flex: 1` do?",

                            "options": [("Grow and shrink to share free space", True), ("Fix the width at 1px", False), ("Set opacity", False), ("Wrap items", False)],

                            "explanation": "It is shorthand for `1 1 0`.",

                        },

                        {

                            "prompt": "Which property adds space between flex items?",

                            "options": [("gap", True), ("padding", False), ("margin-block", False), ("border-spacing", False)],

                            "explanation": "`gap` avoids margin tricks and trailing edges.",

                        },

                    ],

                },

            },

            {

                "title": "CSS Grid and Responsive Design",

                "description": "Two-dimensional layout, then make it adapt.",

                "minutes": 35,

                "body": """Grid handles rows and columns at once. `grid-template-columns` defines the tracks; `fr` units share the free space; `repeat(auto-fit, minmax(16rem, 1fr))` creates a responsive card grid with no media query at all.



Responsive design is more than shrinking: reflow content, increase tap targets, and keep the reading order sensible. Mobile-first means writing the small-screen layout, then adding complexity in `min-width` queries.



Key ideas:

- Grid for page and component layout, Flexbox for one-dimensional alignment.

- `min-width` media queries, mobile first.

- Test at 320px, 768px and 1280px at minimum.""",

                "video": {

                    "title": "Grid, fr units and auto-fit",

                    "duration_seconds": 660,

                },

                "code": {

                    "title": "A responsive grid",

                    "language": "css",

                    "code": """.gallery {

  display: grid;

  grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr));

  gap: 1.5rem;

}



.page {

  display: grid;

  grid-template-columns: 16rem 1fr;

  gap: 2rem;

}



@media (max-width: 48rem) {

  .page { grid-template-columns: 1fr; }

}""",

                    "expected_output": "The gallery reflows automatically; the page keeps one column below 48rem.",

                    "explanation": "`auto-fit` collapses empty tracks so the last row stretches cleanly.",

                },

                "exercise": {

                    "title": "Responsive article layout",

                    "instructions": "Build a page with a sidebar and a main column that becomes a single column on narrow screens, using Grid.",

                    "language": "css",

                    "starter_code": ".page {\n  display: grid;\n}",

                    "expected_output": "Two columns on desktop, one on a phone, with no horizontal scroll.",

                    "requirements": "Submit the CSS and the viewport widths you tested.",

                    "criteria": [

                        "Grid defines both columns",

                        "Breakpoint uses min-width or max-width consistently",

                        "No horizontal scrolling at 320px",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: Grid",

                    "questions": [

                        {

                            "prompt": "What does `repeat(auto-fit, minmax(16rem, 1fr))` do?",

                            "options": [("Fits as many 16rem-minimum columns as will fit", True), ("Always makes exactly three columns", False), ("Fixes the grid to 16rem", False), ("Creates rows only", False)],

                            "explanation": "Tracks grow to 1fr but never shrink below 16rem.",

                        },

                        {

                            "prompt": "Why prefer `min-width` media queries?",

                            "options": [("Mobile-first: add complexity as space grows", True), ("They load faster", False), ("They are required by CSS", False), ("They avoid resets", False)],

                            "explanation": "Small screens get the simple layout by default.",

                        },

                        {

                            "prompt": "Grid is the better choice when…",

                            "options": [("You need rows and columns together", True), ("You only need a single row", False), ("You need animations", False), ("There is one child", False)],

                            "explanation": "Use Flexbox for one axis, Grid for two.",

                        },

                    ],

                },

            },

            {

                "title": "Module Project: Responsive Landing Page",

                "description": "Ship a landing page that works from 320px up.",

                "minutes": 120,

                "body": """Build a landing page with a hero, three feature cards, a testimonial and a call to action. It must read well on a phone and look deliberate on a desktop.



Design the spacing scale first, then the type hierarchy, then the layout. Style mobile first and add breakpoints only where the layout actually breaks.""",

                "video": {

                    "title": "From wireframe to responsive page",

                    "duration_seconds": 780,

                },

                "code": {

                    "title": "Layout plan",

                    "language": "css",

                    "code": """.hero { display: grid; gap: 2rem; }

.features { display: grid; gap: 1.5rem;

  grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr)); }



@media (min-width: 60rem) {

  .hero { grid-template-columns: 1.2fr 1fr; align-items: center; }

}""",

                    "expected_output": "A hero that stacks on phones and splits on desktop.",

                    "explanation": "The breakpoint comes from the content, not a device name.",

                },

                "exercise": {

                    "title": "Submit your landing page",

                    "instructions": "Build and submit the landing page described in the brief.",

                    "language": "css",

                    "starter_code": None,

                    "expected_output": "A responsive page with no horizontal scroll and clear focus states.",

                    "requirements": "Submit the repository or live URL and list your breakpoints.",

                    "criteria": [

                        "Spacing and type follow a scale",

                        "Layout reflows correctly at 320px and 1280px",

                        "Focus states are visible",

                    ],

                },

                "quiz": {

                    "title": "Module review: CSS",

                    "questions": [

                        {

                            "prompt": "Which comes first in a mobile-first stylesheet?",

                            "options": [("The single-column base styles", True), ("Desktop overrides", False), ("Print styles", False), ("Animations", False)],

                            "explanation": "Base styles serve the smallest screen; queries add complexity.",

                        },

                        {

                            "prompt": "How do you centre a container horizontally?",

                            "options": [("max-width plus margin-inline: auto", True), ("text-align: center", False), ("vertical-align: middle", False), ("position: absolute", False)],

                            "explanation": "Auto inline margins split the leftover space.",

                        },

                        {

                            "prompt": "What causes horizontal scrolling on phones most often?",

                            "options": [("Fixed widths wider than the viewport", True), ("Too much line-height", False), ("Using rem units", False), ("Grid", False)],

                            "explanation": "Fluid widths and border-box sizing prevent it.",

                        },

                    ],

                },

            },

        ],

        "project": {

            "title": "Responsive Landing Page",

            "description": "A mobile-first landing page with hero, features and call to action.",

            "instructions": "Design and build a landing page for a fictional product. It must be readable and usable from 320px to 1440px.",

            "objectives": [

                "Apply a spacing and type scale",

                "Use Grid and Flexbox appropriately",

                "Build mobile-first with content-driven breakpoints",

            ],

            "requirements": [

                "Hero, features, testimonial and CTA sections",

                "No horizontal scroll at 320px",

                "Visible focus states",

            ],

            "recommended_technologies": ["HTML", "CSS"],

            "evaluation_criteria": [

                "Responsive behaviour",

                "Visual hierarchy",

                "Consistency of spacing",

            ],

            "submission_format": "Repository URL plus a live URL if available.",

        },

    },

    {

        "title": "JavaScript Essentials",

        "description": "Make pages think: values, functions, collections and the DOM.",

        "lessons": [

            {

                "title": "Variables, Types and Operators",

                "description": "The values JavaScript works with, and how it coerces them.",

                "minutes": 25,

                "body": """JavaScript has primitives (string, number, boolean, null, undefined, symbol, bigint) and objects. `const` and `let` are block-scoped; `var` is function-scoped and best avoided.



The famous surprise is coercion: `"5" + 1` is `"51"` while `"5" - 1` is `4`. Use `===` always, and convert explicitly with `Number()`.



Key ideas:

- `const` by default, `let` when reassigning.

- `===` compares type and value; `==` coerces.

- Falsy values: `false`, `0`, `""`, `null`, `undefined`, `NaN`.""",

                "video": {

                    "title": "Types, coercion and equality",

                    "duration_seconds": 480,

                },

                "code": {

                    "title": "Explicit beats implicit",

                    "language": "javascript",

                    "code": """const raw = "42";



const asNumber = Number(raw);      // 42

const isValid = Number.isFinite(asNumber);



console.log(asNumber + 1);         // 43

console.log(raw + 1);              // "421"

console.log(0 == "");              // true  (coercion!)

console.log(0 === "");             // false (predictable)""",

                    "expected_output": "43, then \"421\", then true, then false.",

                    "explanation": "`Number()` makes the conversion visible instead of relying on `+`.",

                },

                "exercise": {

                    "title": "Fix the coercion bugs",

                    "instructions": "Given a snippet that adds strings and compares with ==, rewrite it to be explicit and predictable.",

                    "language": "javascript",

                    "starter_code": "let total = \"10\" + 5;\nif (total == 15) { console.log(\"ok\"); }",

                    "expected_output": "The corrected snippet prints ok only for numeric 15.",

                    "requirements": "Submit the corrected code and a sentence per change.",

                    "criteria": [

                        "Uses explicit numeric conversion",

                        "Uses strict equality",

                        "Explains each fix",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: values",

                    "questions": [

                        {

                            "prompt": "What is `\"5\" + 1`?",

                            "options": [("\"51\"", True), ("6", False), ("NaN", False), ("Throws", False)],

                            "explanation": "`+` with a string concatenates.",

                        },

                        {

                            "prompt": "Which declaration should be the default?",

                            "options": [("const", True), ("var", False), ("let", False), ("global", False)],

                            "explanation": "Signal intent: only use `let` when reassigning.",

                        },

                        {

                            "prompt": "Which value is truthy?",

                            "options": [("\"0\"", True), ("0", False), ("\"\"", False), ("NaN", False)],

                            "explanation": "A non-empty string is truthy even if it looks like zero.",

                        },

                    ],

                },

            },

            {

                "title": "Functions, Scope and Closures",

                "description": "Reusable logic, and the scope it remembers.",

                "minutes": 30,

                "body": """A function packages behaviour. Arrow functions keep the surrounding `this`; regular functions get their own. Parameters can have defaults, and rest parameters collect the remainder.



A closure is a function that keeps access to the scope where it was created. That is how counters, memoisation and event handlers hold private state.



Key ideas:

- `const add = (a, b) => a + b;` is a value you can pass around.

- Each closure has its own copy of the captured variable.

- Avoid mutating shared state from many closures; pass data in.""",

                "video": {

                    "title": "Closures you can actually use",

                    "duration_seconds": 540,

                },

                "code": {

                    "title": "A closure-based counter",

                    "language": "javascript",

                    "code": """function createCounter(start = 0) {

  let value = start;

  return {

    increment: () => ++value,

    reset: () => { value = start; return value; },

    read: () => value,

  };

}



const counter = createCounter(10);

counter.increment();

console.log(counter.read()); // 11""",

                    "expected_output": "11",

                    "explanation": "`value` is not reachable from outside; only the returned functions see it.",

                },

                "exercise": {

                    "title": "Memoise a function",

                    "instructions": "Write `memoize(fn)` that caches results by argument and returns the cached value on repeat calls.",

                    "language": "javascript",

                    "starter_code": "function memoize(fn) {\n  // your code\n}",

                    "expected_output": "A memoised slow function runs once per distinct argument.",

                    "requirements": "Submit the implementation and show it being called three times with two distinct arguments.",

                    "criteria": [

                        "Cache is private to the closure",

                        "Repeat calls return cached values",

                        "Works with at least one argument",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: functions",

                    "questions": [

                        {

                            "prompt": "A closure is…",

                            "options": [("A function that keeps access to its creation scope", True), ("A loop", False), ("An async function", False), ("A class", False)],

                            "explanation": "It captures the variables it needs, not copies of the world.",

                        },

                        {

                            "prompt": "What does an arrow function NOT have?",

                            "options": [("Its own `this`", True), ("Parameters", False), ("A return value", False), ("A body", False)],

                            "explanation": "It inherits `this` from the enclosing scope.",

                        },

                        {

                            "prompt": "Why prefer passing data as parameters?",

                            "options": [("It keeps functions predictable and testable", True), ("It is faster", False), ("It avoids closures", False), ("It enables strict mode", False)],

                            "explanation": "Hidden shared state is the usual source of bugs.",

                        },

                    ],

                },

            },

            {

                "title": "Arrays, Objects and Iteration",

                "description": "Transform collections without writing loops.",

                "minutes": 30,

                "body": """Arrays come with `map`, `filter`, `find`, `some`, `every` and `reduce`. Each returns a new value instead of mutating, which makes data flow easy to follow.



Objects are key/value maps. Use destructuring to pull fields out, spread to copy, and optional chaining (`?.`) to read nested data that might be missing.



Key ideas:

- `map` transforms, `filter` selects, `reduce` folds.

- Never mutate an array a component or caller still uses; return a new one.

- `Object.entries` turns an object into pairs you can iterate.""",

                "video": {

                    "title": "map, filter, reduce in real code",

                    "duration_seconds": 600,

                },

                "code": {

                    "title": "A small data pipeline",

                    "language": "javascript",

                    "code": """const players = [

  { name: "Ada", xp: 320, active: true },

  { name: "Linus", xp: 180, active: true },

  { name: "Grace", xp: 90, active: false },

];



const activeNames = players

  .filter((player) => player.active)

  .map((player) => player.name);



const totalXp = players.reduce((sum, player) => sum + player.xp, 0);



console.log(activeNames); // ["Ada", "Linus"]

console.log(totalXp);     // 590""",

                    "expected_output": "[\"Ada\", \"Linus\"] then 590",

                    "explanation": "Each step produces a new value, so the original array is untouched.",

                },

                "exercise": {

                    "title": "Rank the leaderboard",

                    "instructions": "Given an array of players, return the top three active players sorted by XP, each as `{ name, xp, rank }`.",

                    "language": "javascript",

                    "starter_code": "function leaderboard(players) {\n  // your code\n}",

                    "expected_output": "An array of three ranked objects.",

                    "requirements": "Submit the function and a sample input/output pair.",

                    "criteria": [

                        "Inactive players are excluded",

                        "Sorted by XP descending",

                        "Original array is not mutated",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: collections",

                    "questions": [

                        {

                            "prompt": "Which method selects items?",

                            "options": [("filter", True), ("map", False), ("reduce", False), ("forEach", False)],

                            "explanation": "`filter` keeps items whose predicate is true.",

                        },

                        {

                            "prompt": "`reduce` needs…",

                            "options": [("An accumulator and an initial value", True), ("Two arrays", False), ("A callback only", False), ("A sort function", False)],

                            "explanation": "The accumulator carries the running result.",

                        },

                        {

                            "prompt": "`user?.profile?.name` protects against…",

                            "options": [("Reading a property of null or undefined", True), ("Syntax errors", False), ("Network failure", False), ("Type coercion", False)],

                            "explanation": "Optional chaining short-circuits to `undefined`.",

                        },

                    ],

                },

            },

            {

                "title": "The DOM: Selecting and Changing Elements",

                "description": "Read and update the page from JavaScript.",

                "minutes": 30,

                "body": """`document.querySelector` returns the first match; `querySelectorAll` returns a static NodeList. Once you have an element you can change its text, classes, attributes and structure.



Prefer `textContent` over `innerHTML` for user data: it cannot inject markup. Change classes rather than inline styles so CSS stays in charge.



Key ideas:

- `element.classList.add/remove/toggle` for state.

- `element.dataset` reads `data-*` attributes.

- Build many elements with `document.createElement` or a template, not string concatenation.""",

                "video": {

                    "title": "DOM queries and safe updates",

                    "duration_seconds": 540,

                },

                "code": {

                    "title": "Render a list safely",

                    "language": "javascript",

                    "code": """const list = document.querySelector("#tasks");



for (const task of ["Write HTML", "Style it", "Add behaviour"]) {

  const item = document.createElement("li");

  item.textContent = task;

  item.dataset.status = "todo";

  list.append(item);

}



list.classList.add("is-populated");""",

                    "expected_output": "Three list items, each carrying data-status=\"todo\".",

                    "explanation": "`textContent` cannot execute injected markup; `dataset` writes the data attribute.",

                },

                "exercise": {

                    "title": "Render a task list",

                    "instructions": "Render an array of tasks into a `<ul>`, marking completed ones with a class, using only DOM APIs.",

                    "language": "javascript",

                    "starter_code": "const tasks = [{ text: \"Learn DOM\", done: true }];",

                    "expected_output": "One list item with the completed class.",

                    "requirements": "Submit the code. Explain why innerHTML with user data is risky.",

                    "criteria": [

                        "Uses createElement or a template",

                        "Uses textContent for the text",

                        "Toggles a class rather than inline styles",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: DOM",

                    "questions": [

                        {

                            "prompt": "Which is safer for user-provided text?",

                            "options": [("textContent", True), ("innerHTML", False), ("outerHTML", False), ("insertAdjacentHTML", False)],

                            "explanation": "Only `textContent` cannot introduce markup.",

                        },

                        {

                            "prompt": "`querySelectorAll` returns…",

                            "options": [("A static NodeList", True), ("A live HTMLCollection", False), ("An array", False), ("A single element", False)],

                            "explanation": "Use `Array.from(...)` when you need array methods.",

                        },

                        {

                            "prompt": "How do you read `<li data-status=\"todo\">`?",

                            "options": [("element.dataset.status", True), ("element.data.status", False), ("element.getAttribute(\"status\")", False), ("element.status", False)],

                            "explanation": "`data-status` becomes `dataset.status`.",

                        },

                    ],

                },

            },

            {

                "title": "Module Project: Interactive To-Do List",

                "description": "Combine data, DOM and events into one working app.",

                "minutes": 120,

                "body": """Build a to-do list that adds, completes and deletes items, keeps a count of what is left, and filters by all / active / done.



Keep state in one array and re-render from it. That single rule prevents most "the UI and the data disagree" bugs.""",

                "video": {

                    "title": "State-first rendering",

                    "duration_seconds": 720,

                },

                "code": {

                    "title": "State shape",

                    "language": "javascript",

                    "code": """const state = {

  tasks: [{ id: 1, text: "Learn DOM", done: false }],

  filter: "all", // all | active | done

};



function render() {

  const visible = state.tasks.filter((task) =>

    state.filter === "all" ? true : state.filter === "done" ? task.done : !task.done

  );

  // build the list from `visible`

}""",

                    "expected_output": "One render function driven entirely by `state`.",

                    "explanation": "Every event mutates state, then calls render. Nothing else touches the DOM.",

                },

                "exercise": {

                    "title": "Submit your to-do app",

                    "instructions": "Implement the to-do list with add, toggle, delete and filters.",

                    "language": "javascript",

                    "starter_code": None,

                    "expected_output": "A working app with no console errors.",

                    "requirements": "Submit the repository or live URL and a short description of your state shape.",

                    "criteria": [

                        "State is the single source of truth",

                        "Add, toggle, delete and filter all work",

                        "No innerHTML with raw user input",

                    ],

                },

                "quiz": {

                    "title": "Module review: JavaScript",

                    "questions": [

                        {

                            "prompt": "Why keep state in one object?",

                            "options": [("It gives rendering a single source of truth", True), ("It is faster to type", False), ("It avoids functions", False), ("It enables strict mode", False)],

                            "explanation": "One state shape makes the UI reproducible.",

                        },

                        {

                            "prompt": "Which method removes an item by id without mutating?",

                            "options": [("filter", True), ("splice", False), ("pop", False), ("shift", False)],

                            "explanation": "`splice` mutates; `filter` returns a new array.",

                        },

                        {

                            "prompt": "When should you call render?",

                            "options": [("After every state change", True), ("Only on load", False), ("Every second", False), ("Before state changes", False)],

                            "explanation": "Render follows state, never the reverse.",

                        },

                    ],

                },

            },

        ],

        "project": {

            "title": "Interactive To-Do List",

            "description": "A client-side task manager with filters and persistence to localStorage.",

            "instructions": "Build a to-do app with add, complete, delete and filter. Persist tasks to localStorage so a reload keeps them.",

            "objectives": [

                "Model state explicitly",

                "Render from state",

                "Handle events and persistence",

            ],

            "requirements": [

                "Add, toggle, delete and filter",

                "Tasks survive a reload",

                "No console errors",

            ],

            "recommended_technologies": ["HTML", "CSS", "JavaScript"],

            "evaluation_criteria": [

                "Correctness of state handling",

                "Code organisation",

                "Usability and keyboard support",

            ],

            "submission_format": "Repository URL plus the main JavaScript file.",

        },

    },

    {

        "title": "Modern Frontend — React and Tools",

        "description": "Events, async data, components and the build steps that ship them.",

        "lessons": [

            {

                "title": "Events, Forms and Validation",

                "description": "React to the user without fighting the browser.",

                "minutes": 30,

                "body": """Events bubble from the target up through ancestors. `addEventListener` attaches a handler; `preventDefault()` stops the browser's default action, such as a form submitting and reloading the page.



For forms, read values on submit, or track them as they change. Validate on the client for speed, but always re-validate on the server.



Key ideas:

- `event.target` is the element that fired; `currentTarget` is where the listener sits.

- Debounce expensive validation while typing.

- Announce errors in a live region so screen readers hear them.""",

                "video": {

                    "title": "Event flow and form handling",

                    "duration_seconds": 540,

                },

                "code": {

                    "title": "Validated submit",

                    "language": "javascript",

                    "code": """const form = document.querySelector("#signup");

const error = document.querySelector("#error");



form.addEventListener("submit", (event) => {

  event.preventDefault();

  const email = new FormData(form).get("email");



  if (!email.includes("@")) {

    error.textContent = "Enter a valid email address.";

    return;

  }



  error.textContent = "";

  // send to the server here

});""",

                    "expected_output": "The page never reloads; invalid input shows an inline message.",

                    "explanation": "`FormData` reads named fields without querying each input.",

                },

                "exercise": {

                    "title": "Inline validation",

                    "instructions": "Add validation to a form: required name, valid email, message under 500 characters. Show one error per field.",

                    "language": "javascript",

                    "starter_code": "form.addEventListener(\"submit\", (event) => {\n  event.preventDefault();\n});",

                    "expected_output": "Errors appear next to their fields and clear on correction.",

                    "requirements": "Submit the code and describe where a screen reader hears the error.",

                    "criteria": [

                        "preventDefault is used",

                        "Each field has its own message",

                        "Errors are announced accessibly",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: events",

                    "questions": [

                        {

                            "prompt": "What does `preventDefault()` do on submit?",

                            "options": [("Stops the browser's default page reload", True), ("Stops bubbling", False), ("Clears the form", False), ("Validates fields", False)],

                            "explanation": "You take over submission with JavaScript.",

                        },

                        {

                            "prompt": "Events travel…",

                            "options": [("From target upward (bubbling)", True), ("Only downward", False), ("Randomly", False), ("Only within forms", False)],

                            "explanation": "Capture goes down first, then bubbling goes up.",

                        },

                        {

                            "prompt": "Where must validation be repeated?",

                            "options": [("On the server", True), ("Nowhere", False), ("In CSS", False), ("In the HTML title", False)],

                            "explanation": "The client can be bypassed entirely.",

                        },

                    ],

                },

            },

            {

                "title": "Fetch, Promises and Async/Await",

                "description": "Load data over the network and handle every outcome.",

                "minutes": 35,

                "body": """`fetch` returns a promise for a response. It does **not** reject on HTTP errors: you must check `response.ok`. Always handle three states — loading, success and failure — because the network is not reliable.



Key ideas:

- `async`/`await` reads like synchronous code but stays non-blocking.

- Wrap awaits in `try`/`catch`, or check `ok` explicitly.

- Abort a request when the user navigates away or types again.""",

                "video": {

                    "title": "Fetch, errors and cancellation",

                    "duration_seconds": 660,

                },

                "code": {

                    "title": "A guarded request",

                    "language": "javascript",

                    "code": """async function loadLesson(id) {

  const response = await fetch(`/api/lessons/${id}`);



  if (!response.ok) {

    throw new Error(`Request failed: ${response.status}`);

  }



  return response.json();

}



try {

  const lesson = await loadLesson(3);

  console.log(lesson.title);

} catch (error) {

  console.error("Could not load the lesson", error);

}""",

                    "expected_output": "The lesson prints, or a clear error is logged.",

                    "explanation": "`response.ok` is the check `fetch` does not do for you.",

                },

                "exercise": {

                    "title": "Robust data loader",

                    "instructions": "Write a function that fetches a list of items, shows a loading state, handles errors and cancels a previous request when called again.",

                    "language": "javascript",

                    "starter_code": "async function loadItems(url) {\n  // your code\n}",

                    "expected_output": "Only the latest request updates the UI.",

                    "requirements": "Submit the function and explain your AbortController usage.",

                    "criteria": [

                        "Checks response.ok",

                        "Handles thrown errors",

                        "Cancels stale requests",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: async",

                    "questions": [

                        {

                            "prompt": "Does `fetch` reject on a 404?",

                            "options": [("No, you must check response.ok", True), ("Yes, always", False), ("Only on 500", False), ("Only in React", False)],

                            "explanation": "It rejects on network failure, not HTTP status.",

                        },

                        {

                            "prompt": "`await` can be used…",

                            "options": [("Inside an async function or module top level", True), ("Anywhere", False), ("Only in loops", False), ("Only in classes", False)],

                            "explanation": "Otherwise the parser rejects it.",

                        },

                        {

                            "prompt": "Why use AbortController?",

                            "options": [("To cancel a request that is no longer needed", True), ("To retry automatically", False), ("To cache responses", False), ("To set headers", False)],

                            "explanation": "It prevents stale responses overwriting fresh UI.",

                        },

                    ],

                },

            },

            {

                "title": "Components and State with React",

                "description": "Build UI from functions that return markup.",

                "minutes": 40,

                "body": """A React component is a function that returns elements. Props flow down; state lives inside a component and triggers a re-render when it changes.



Rules that keep React predictable:

- Never mutate state; create new objects and arrays.

- Keys in lists must be stable ids, not indexes, when items can reorder.

- Derive what you can from props and state instead of storing duplicates.""",

                "video": {

                    "title": "Components, props and useState",

                    "duration_seconds": 720,

                },

                "code": {

                    "title": "A counter component",

                    "language": "jsx",

                    "code": """import { useState } from "react";



export default function Counter({ step = 1 }) {

  const [count, setCount] = useState(0);



  return (

    <div>

      <p>Count: {count}</p>

      <button onClick={() => setCount((value) => value + step)}>

        Add {step}

      </button>

    </div>

  );

}""",

                    "expected_output": "Each click adds `step` to the displayed count.",

                    "explanation": "The updater form of `setCount` is safe when several updates happen in one batch.",

                },

                "exercise": {

                    "title": "Task list component",

                    "instructions": "Build a `TaskList` component that receives tasks as props and renders them with a stable key, plus a toggle callback.",

                    "language": "jsx",

                    "starter_code": "export default function TaskList({ tasks, onToggle }) {\n  // your code\n}",

                    "expected_output": "A list that re-renders correctly when a task is toggled.",

                    "requirements": "Submit the component and explain your key choice.",

                    "criteria": [

                        "Props are used, not global state",

                        "Keys are stable ids",

                        "State is not mutated",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: React",

                    "questions": [

                        {

                            "prompt": "What triggers a re-render?",

                            "options": [("A state update", True), ("A prop rename", False), ("A CSS change", False), ("Adding a comment", False)],

                            "explanation": "React re-renders the component whose state changed.",

                        },

                        {

                            "prompt": "Why avoid array indexes as keys?",

                            "options": [("They cause wrong updates when items reorder", True), ("They are slower to type", False), ("React forbids numbers", False), ("They break CSS", False)],

                            "explanation": "React matches elements by key across renders.",

                        },

                        {

                            "prompt": "Props are…",

                            "options": [("Read-only inputs passed from the parent", True), ("Mutable local state", False), ("Global variables", False), ("DOM attributes", False)],

                            "explanation": "A child must never assign to its props.",

                        },

                    ],

                },

            },

            {

                "title": "Tooling, Build Steps and Accessibility Checks",

                "description": "What runs between your source files and the browser.",

                "minutes": 30,

                "body": """Modern frontend code is transformed before it ships: a bundler resolves imports, compiles JSX, minifies output and splits code into chunks. Vite serves your app instantly in development and builds optimised files for production.



Quality gates belong in the same pipeline: a linter, a type checker, and an accessibility check in the browser.



Key ideas:

- `npm run dev` for local work, `npm run build` for a production bundle.

- Environment variables starting with `VITE_` are exposed to the client — never put secrets there.

- Test with keyboard only and with a screen reader before calling a page done.""",

                "video": {

                    "title": "Dev server to production build",

                    "duration_seconds": 600,

                },

                "code": {

                    "title": "A minimal Vite setup",

                    "language": "javascript",

                    "code": """// package.json (excerpt)

{

  "scripts": {

    "dev": "vite",

    "build": "vite build",

    "preview": "vite preview"

  },

  "devDependencies": {

    "vite": "^6.0.0"

  }

}""",

                    "expected_output": "A dev server on localhost and a dist/ folder after build.",

                    "explanation": "`vite preview` serves the built files so you test what actually ships.",

                },

                "exercise": {

                    "title": "Ship a production build",

                    "instructions": "Create a Vite project, build it, serve the build and run a keyboard-only pass through every interactive element.",

                    "language": "javascript",

                    "starter_code": None,

                    "expected_output": "A dist/ build that works when served.",

                    "requirements": "Submit the build output size, the commands you ran and the issues you found.",

                    "criteria": [

                        "Build completes without errors",

                        "Every control is reachable by keyboard",

                        "Focus is visible",

                    ],

                },

                "quiz": {

                    "title": "Checkpoint: tooling",

                    "questions": [

                        {

                            "prompt": "Which env variables reach the browser in Vite?",

                            "options": [("Those prefixed with VITE_", True), ("All of them", False), ("Only NODE_ENV", False), ("None", False)],

                            "explanation": "Anything exposed is public, so secrets must stay server-side.",

                        },

                        {

                            "prompt": "What does a bundler do?",

                            "options": [("Resolves imports and produces optimised files", True), ("Runs your database", False), ("Hosts the site", False), ("Writes CSS", False)],

                            "explanation": "It turns many source modules into files the browser loads efficiently.",

                        },

                        {

                            "prompt": "The first accessibility check should be…",

                            "options": [("Tab through the page with the keyboard", True), ("Colour contrast only", False), ("Lighthouse only", False), ("Zoom to 500%", False)],

                            "explanation": "Keyboard reachability catches the biggest structural problems.",

                        },

                    ],

                },

            },

            {

                "title": "Final Project: Front-End Capstone",

                "description": "Design, build and ship a complete front-end application.",

                "minutes": 240,

                "body": """Bring the whole track together: a real application with semantic HTML, a responsive CSS layout, JavaScript behaviour, data from an API and a production build.



Choose a small, concrete idea — a recipe browser, a habit tracker, a study planner. Small and finished beats ambitious and broken.



Deliverables:

1. A short plan: users, screens, data shape.

2. The working application.

3. A README with how to run it and what you would do next.

4. An accessibility pass: keyboard, contrast, labels.""",

                "video": {

                    "title": "Scoping and shipping a capstone",

                    "duration_seconds": 900,

                },

                "code": {

                    "title": "Capstone checklist",

                    "language": "text",

                    "code": """[ ] Plan written before code

[ ] Semantic landmarks and heading outline

[ ] Responsive from 320px to 1440px

[ ] Loading, empty and error states handled

[ ] Keyboard and screen-reader pass

[ ] Production build succeeds""",

                    "expected_output": "Every box ticked before submission.",

                    "explanation": "The checklist is the evaluation criteria; work through it in order.",

                },

                "exercise": {

                    "title": "Submit your capstone",

                    "instructions": "Build and submit the capstone application described in the brief.",

                    "language": "javascript",

                    "starter_code": None,

                    "expected_output": "A deployed or locally runnable application.",

                    "requirements": "Submit the repository URL, the live URL if available, and your README.",

                    "criteria": [

                        "All planned screens work",

                        "Responsive and accessible",

                        "Production build succeeds",

                        "README explains how to run it",

                    ],

                },

                "quiz": {

                    "title": "Track review",

                    "questions": [

                        {

                            "prompt": "Which is the best scope for a capstone?",

                            "options": [("A small idea, fully finished", True), ("Every feature you can imagine", False), ("A clone of a huge product", False), ("An empty shell with plans", False)],

                            "explanation": "Finishing teaches more than starting.",

                        },

                        {

                            "prompt": "Which states must a data-driven screen handle?",

                            "options": [("Loading, success, empty and error", True), ("Only success", False), ("Only error", False), ("Loading and success", False)],

                            "explanation": "The network and the data are never guaranteed.",

                        },

                        {

                            "prompt": "A production build should be tested because…",

                            "options": [("Minified, bundled output can behave differently from dev", True), ("It is required by HTML", False), ("It enables CSS", False), ("Dev servers cannot run JS", False)],

                            "explanation": "Test what actually ships.",

                        },

                    ],

                },

            },

        ],

        "project": {

            "title": "API-Backed Dashboard",

            "description": "A React dashboard that loads, filters and renders live data.",

            "instructions": "Build a dashboard that fetches a public API, renders the results as a filterable list or grid, and shows loading, empty and error states.",

            "objectives": [

                "Fetch and model remote data",

                "Split the UI into components with props and state",

                "Handle loading, empty and error states",

            ],

            "requirements": [

                "Data comes from a real HTTP request",

                "At least one filter or search control",

                "Loading, empty and error states are visible",

            ],

            "recommended_technologies": ["HTML", "CSS", "JavaScript", "React"],

            "evaluation_criteria": [

                "Correct async data handling",

                "Component structure",

                "State coverage and usability",

            ],

            "submission_format": "Repository URL plus a live URL if available.",

        },

    },

]





def _get_or_create_realm(db) -> Realm:

    """The realm that hosts the track's lessons, created only when missing."""

    realm = (

        db.query(Realm)

        .filter((Realm.slug == REALM_SLUG) | (Realm.name == "Frontend"))

        .first()

    )



    if realm is not None:

        return realm



    next_order = (db.query(func.max(Realm.order_index)).scalar() or 0) + 1



    realm = Realm(

        name="Frontend",

        slug=REALM_SLUG,

        description="Build what users see: HTML, CSS, JavaScript and React.",

        order_index=next_order,

    )

    db.add(realm)

    db.flush()

    return realm





def _next_lesson_order(db, realm_id: int) -> int:

    return (

        db.query(func.max(Lesson.order_index))

        .filter(Lesson.realm_id == realm_id)

        .scalar()

        or 0

    )





def _create_quiz(db, lesson: Lesson, spec: dict) -> Quiz:

    quiz = Quiz(

        lesson_id=lesson.id,

        title=spec["title"],

        description=spec.get("description"),

        passing_score=spec.get("passing_score", 70),

        xp_reward=spec.get("xp_reward", 10),

        order_index=1,

    )

    db.add(quiz)

    db.flush()



    for question_index, question_spec in enumerate(

        spec["questions"], start=1

    ):

        question = QuizQuestion(

            quiz_id=quiz.id,

            prompt=question_spec["prompt"],

            question_type=question_spec.get("type", "single"),

            explanation=question_spec.get("explanation"),

            order_index=question_index,

            points=1,

        )

        db.add(question)

        db.flush()



        for option_index, (text, is_correct) in enumerate(

            question_spec["options"], start=1

        ):

            db.add(QuizOption(

                question_id=question.id,

                text=text,

                is_correct=is_correct,

                order_index=option_index,

            ))



    return quiz





def _create_exercise(db, lesson: Lesson, spec: dict) -> Exercise:

    exercise = Exercise(

        lesson_id=lesson.id,

        title=spec["title"],

        description=spec.get("description"),

        instructions=spec["instructions"],

        language=spec.get("language"),

        starter_code=spec.get("starter_code"),

        expected_output=spec.get("expected_output"),

        submission_requirements=(
            "; ".join(spec.get("requirements"))
            if isinstance(spec.get("requirements"), list)
            else spec.get("requirements")
        ),

        max_score=100,

        evaluation_criteria=spec.get("criteria"),

        xp_reward=spec.get("xp_reward", 10),

        order_index=1,

    )

    db.add(exercise)

    db.flush()

    return exercise





def _create_project(

    db,

    track: LearningTrack,

    module: TrackModule | None,

    lesson: Lesson | None,

    spec: dict,

    order_index: int,

    xp_reward: int,

    is_final: bool = False,

) -> Project:

    project = Project(

        track_id=track.id,

        module_id=module.id if module is not None else None,

        lesson_id=lesson.id if lesson is not None else None,

        title=spec["title"],

        description=spec.get("description"),

        instructions=spec.get("instructions"),

        objectives=spec.get("objectives"),

        requirements=spec.get("requirements"),

        recommended_technologies=spec.get("recommended_technologies"),

        evaluation_criteria=spec.get("evaluation_criteria"),

        submission_format=spec.get("submission_format"),

        is_final=is_final,

        xp_reward=xp_reward,

        order_index=order_index,

    )

    db.add(project)

    db.flush()

    return project





def _add_content_block(

    db,

    lesson: Lesson,

    content_type: str,

    order_index: int,

    **fields,

) -> LessonContent:

    content = LessonContent(

        lesson_id=lesson.id,

        content_type=content_type,

        order_index=order_index,

        is_published=True,

        **fields,

    )

    db.add(content)

    db.flush()

    return content






def _ensure_phase_exam(db, module: TrackModule) -> Quiz | None:
    """Idempotently create a trimmed phase exam from the module's lesson quizzes."""
    existing = (
        db.query(Quiz)
        .filter(
            Quiz.module_id == module.id,
            Quiz.quiz_type == "phase_exam",
        )
        .first()
    )

    lesson_ids = [lesson.id for lesson in module.lessons]
    lesson_quizzes = (
        db.query(Quiz)
        .filter(
            Quiz.lesson_id.in_(lesson_ids),
            Quiz.quiz_type == "lesson",
        )
        .order_by(Quiz.id)
        .all()
    )

    # Select up to ten distinct questions, preferring coverage across lessons.
    selected: list = []
    seen_prompts: set[str] = set()
    for quiz in lesson_quizzes:
        for question in quiz.questions:
            if question.prompt in seen_prompts:
                continue
            seen_prompts.add(question.prompt)
            selected.append(question)
            if len(selected) >= 10:
                break
        if len(selected) >= 10:
            break

    if not selected:
        print(f"WARNING: no questions available for phase exam {module.title}")
        return existing

    if existing is not None:
        attempt_count = (
            db.query(QuizAttempt)
            .filter(QuizAttempt.quiz_id == existing.id)
            .count()
        )
        # Trim oversized exams only when no attempts exist, preserving history.
        if len(existing.questions) > 12 and attempt_count == 0:
            db.delete(existing)
            db.flush()
            existing = None
        else:
            return existing

    exam = Quiz(
        module_id=module.id,
        quiz_type="phase_exam",
        title=f"{module.title} Examination",
        description=f"Comprehensive examination for {module.title}.",
        passing_score=70,
        xp_reward=50,
        order_index=0,
        is_published=True,
    )
    db.add(exam)
    db.flush()

    for order, source_question in enumerate(selected, start=1):
        question = QuizQuestion(
            quiz_id=exam.id,
            prompt=source_question.prompt,
            question_type=source_question.question_type,
            explanation=source_question.explanation,
            order_index=order,
            points=source_question.points or 1,
        )
        db.add(question)
        db.flush()

        for option in source_question.options:
            db.add(QuizOption(
                question_id=question.id,
                text=option.text,
                is_correct=option.is_correct,
                order_index=option.order_index,
            ))

    if len(selected) < 10:
        print(
            f"WARNING: phase exam {module.title} has only "
            f"{len(selected)} questions (shortage)"
        )

    return exam

    exam = Quiz(
        module_id=module.id,
        quiz_type="phase_exam",
        title=f"{module.title} Examination",
        description=f"Comprehensive examination for {module.title}.",
        passing_score=70,
        xp_reward=50,
        order_index=0,
        is_published=True,
    )
    db.add(exam)
    db.flush()

    for order, source_question in enumerate(questions_source, start=1):
        question = QuizQuestion(
            quiz_id=exam.id,
            prompt=source_question.prompt,
            question_type=source_question.question_type,
            explanation=source_question.explanation,
            order_index=order,
            points=source_question.points or 1,
        )
        db.add(question)
        db.flush()

        for option in source_question.options:
            db.add(QuizOption(
                question_id=question.id,
                text=option.text,
                is_correct=option.is_correct,
                order_index=option.order_index,
            ))

    return exam


def _ensure_badges_for_track(db, track: LearningTrack) -> int:
    """Idempotently seed achievement badges for this track."""
    try:
        from utils.seed_frontend import BADGES as frontend_badges
    except Exception:
        return 0

    existing = {row[0] for row in db.query(AchievementBadge.slug).all()}
    created = 0

    for index, spec in enumerate(frontend_badges, start=1):
        if spec["slug"] in existing:
            continue

        criteria = _replace_track_slug(spec["criteria"], track.slug)
        db.add(AchievementBadge(
            slug=spec["slug"],
            name=spec["name"],
            description=spec["description"],
            icon=spec["icon"],
            category=spec["category"],
            criteria=criteria,
            xp_reward=0,
            order_index=index,
            is_active=True,
        ))
        created += 1

    return created


def _replace_track_slug(value, track_slug):
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if key == "track_slug":
                result[key] = track_slug
            else:
                result[key] = _replace_track_slug(item, track_slug)
        return result
    if isinstance(value, list):
        return [_replace_track_slug(item, track_slug) for item in value]
    return value


def _create_lesson(db, module: TrackModule, spec: dict, order_index: int) -> Lesson:

    lesson = Lesson(

        title=spec["title"],

        description=spec.get("description"),

        content=spec["body"],

        order_index=order_index,

        realm_id=module.track.realm_id,

        module_id=module.id,

        estimated_minutes=spec.get("minutes"),

        xp_reward=20,

    )

    db.add(lesson)

    db.flush()



    slug = f"lesson-{order_index:02d}"



    _add_content_block(

        db,

        lesson,

        "text",

        ORDER_TEXT,

        title="Overview",

        body=spec["body"],

        duration_seconds=(spec.get("minutes") or 20) * 60,

    )



    video = spec.get("video")



    if video:

        _add_content_block(

            db,

            lesson,

            "video",

            ORDER_VIDEO,

            title=video.get("title"),

            description=video.get("description"),

            video_url=video.get("video_url"),

            captions_url=video.get("captions_url"),

            duration_seconds=video.get("duration_seconds"),

        )



    code = spec.get("code")



    if code:

        _add_content_block(

            db,

            lesson,

            "code",

            ORDER_CODE,

            title=code.get("title"),

            language=code.get("language"),

            code=code.get("code"),

            body=code.get("explanation"),

            expected_output=code.get("expected_output"),

        )



    exercise_spec = spec.get("exercise")



    if exercise_spec:

        exercise = _create_exercise(db, lesson, exercise_spec)

        _add_content_block(

            db,

            lesson,

            "exercise",

            ORDER_EXERCISE,

            title=exercise.title,

            description=exercise.description,

            exercise_id=exercise.id,

        )



    quiz_spec = spec.get("quiz")



    if quiz_spec:

        quiz = _create_quiz(db, lesson, quiz_spec)

        _add_content_block(

            db,

            lesson,

            "quiz",

            ORDER_QUIZ,

            title=quiz.title,

            description=quiz.description,

            quiz_id=quiz.id,

        )



    return lesson





def _append_missing_lessons(db, track, verbose=True):
    """Append lessons that exist in MODULES/EXTRA_LESSONS but not in DB."""
    created = 0
    for module_index, module_spec in enumerate(MODULES, start=1):
        module = (
            db.query(TrackModule)
            .filter(
                TrackModule.track_id == track.id,
                TrackModule.title == module_spec["title"],
            )
            .first()
        )
        if module is None:
            module = TrackModule(
                track_id=track.id,
                title=module_spec["title"],
                description=module_spec.get("description"),
                order_index=module_index,
                xp_reward=100,
            )
            db.add(module)
            db.flush()

        merged_lessons = list(module_spec["lessons"]) + list(
            EXTRA_LESSONS.get(module_spec["title"], [])
        )
        existing_titles = {
            l.title for l in db.query(Lesson).filter(Lesson.module_id == module.id).all()
        }
        order = _next_lesson_order(db, track.realm_id)
        module_lessons = [
            l for l in db.query(Lesson).filter(Lesson.module_id == module.id).all()
        ]
        for lesson_spec in merged_lessons:
            if lesson_spec["title"] in existing_titles:
                continue
            order += 1
            lesson = _create_lesson(db, module, lesson_spec, order)
            module_lessons.append(lesson)
            created += 1

        # project for module if missing
        project_spec = module_spec.get("project")
        if project_spec and module_lessons:
            existing_projects = db.query(Project).filter(
                Project.module_id == module.id
            ).count()
            if existing_projects == 0:
                last_lesson = module_lessons[-1]
                project = _create_project(
                    db, track, module, last_lesson, project_spec,
                    order_index=module_index, xp_reward=50,
                )
                _add_content_block(
                    db, last_lesson, "project", ORDER_PROJECT,
                    title=project.title, description=project.description,
                    project_id=project.id,
                )

    # final project
    final_spec = MODULES[-1].get("project")
    if final_spec:
        final_module = (
            db.query(TrackModule)
            .filter(
                TrackModule.track_id == track.id,
                TrackModule.title == MODULES[-1]["title"],
            )
            .first()
        )
        if final_module is not None:
            final_lessons = (
                db.query(Lesson).filter(Lesson.module_id == final_module.id).all()
            )
            if final_lessons and db.query(Project).filter(
                Project.track_id == track.id, Project.is_final == True  # noqa: E712
            ).count() == 0:
                final_lesson = final_lessons[-1]
                final_project = _create_project(
                    db, track, None, final_lesson, final_spec,
                    order_index=len(MODULES) + 1, xp_reward=200, is_final=True,
                )
                _add_content_block(
                    db, final_lesson, "project", ORDER_PROJECT + 1,
                    title=final_project.title,
                    description=final_project.description,
                    project_id=final_project.id,
                )

    for module in db.query(TrackModule).filter(TrackModule.track_id == track.id).all():
        _ensure_phase_exam(db, module)

    _ensure_badges_for_track(db, track)

    if created or True:
        db.commit()
        if verbose:
            print(f"Appended {created} missing lessons.")
    else:
        if verbose:
            print("All lessons already present; nothing to do.")
    return created > 0


def seed_learning(verbose: bool = True) -> bool:

    """Create the track once. Returns False when it already exists."""

    db = SessionLocal()



    try:

        existing = (

            db.query(LearningTrack)

            .filter(LearningTrack.slug == TRACK_SLUG)

            .first()

        )



        if existing is not None:
            # Idempotently append any missing lessons.
            added = _append_missing_lessons(db, existing, verbose)
            return added



        realm = _get_or_create_realm(db)

        order = _next_lesson_order(db, realm.id)



        track = LearningTrack(

            name="Front-End Development",

            slug=TRACK_SLUG,

            description=(

                "A practical path from your first HTML page to a shipped "

                "React application."

            ),

            order_index=(

                db.query(func.max(LearningTrack.order_index)).scalar() or 0

            )

            + 1,

            xp_reward=500,

            realm_id=realm.id,

        )

        db.add(track)

        db.flush()



        created_lessons = 0

        created_projects = 0



        for module_index, module_spec in enumerate(MODULES, start=1):
            merged_lessons = list(module_spec["lessons"]) + list(
                EXTRA_LESSONS.get(module_spec["title"], [])
            )
            module_spec = dict(module_spec, lessons=merged_lessons)
            module = TrackModule(

                track_id=track.id,

                title=module_spec["title"],

                description=module_spec.get("description"),

                order_index=module_index,

                xp_reward=100,

            )

            db.add(module)

            db.flush()



            module_lessons: list[Lesson] = []



            for lesson_index, lesson_spec in enumerate(module_spec["lessons"], start=1):

                lesson_spec = dict(lesson_spec)

                try:
                    from utils.content.videos import VIDEOS as _VERIFIED_VIDEOS
                except Exception:
                    _VERIFIED_VIDEOS = {}

                verified = _VERIFIED_VIDEOS.get((module_index, lesson_index))
                if verified is not None:
                    video_spec = dict(lesson_spec.get("video") or {})
                    video_spec.setdefault("title", verified["title"])
                    video_spec.setdefault("description", verified["note"])
                    video_spec["video_url"] = verified["embed_url"]
                    lesson_spec["video"] = video_spec

                order += 1

                module_lessons.append(

                    _create_lesson(db, module, lesson_spec, order)

                )

                created_lessons += 1



            project_spec = module_spec.get("project")

            last_lesson = module_lessons[-1] if module_lessons else None



            if project_spec and last_lesson is not None:

                project = _create_project(

                    db,

                    track,

                    module,

                    last_lesson,

                    project_spec,

                    order_index=module_index,

                    xp_reward=50,

                )

                created_projects += 1

                _add_content_block(

                    db,

                    last_lesson,

                    "project",

                    ORDER_PROJECT,

                    title=project.title,

                    description=project.description,

                    project_id=project.id,

                )





            _ensure_phase_exam(db, module)

        final_spec = MODULES[-1].get("project")

        final_lesson = module_lessons[-1] if module_lessons else None



        if final_spec and final_lesson is not None:

            final_project = _create_project(

                db,

                track,

                None,

                final_lesson,

                final_spec,

                order_index=len(MODULES) + 1,

                xp_reward=200,

                is_final=True,

            )

            created_projects += 1

            _add_content_block(

                db,

                final_lesson,

                "project",

                ORDER_PROJECT + 1,

                title=final_project.title,

                description=final_project.description,

                project_id=final_project.id,

            )



        _ensure_badges_for_track(db, track)

        db.commit()



        if verbose:

            print(

                "Seeded Front-End Development: "

                f"1 track, {len(MODULES)} modules, "

                f"{created_lessons} lessons, {created_projects} projects."

            )



        return True

    except Exception:

        db.rollback()

        raise

    finally:

        db.close()





if __name__ == "__main__":

    seed_learning()

