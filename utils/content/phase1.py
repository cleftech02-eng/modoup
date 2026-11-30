"""Phase 1 — HTML Fundamentals (lessons 1–10, examination, project)."""

MODULE = {
    "title": "Phase 1 — HTML Fundamentals",
    "description": (
        "Build the structure of every web page: elements, documents, links, "
        "media, forms and semantic landmarks."
    ),
    "lessons": [
        {
            "title": "Introduction to HTML",
            "description": "What HTML is, and why every website starts with it.",
            "minutes": 25,
            "intro": (
                "Every website you have ever used — a game guide, a video page, "
                "your school portal — is built on HTML. In this lesson you write "
                "your very first line of it and see it appear in a browser."
            ),
            "objectives": [
                "Explain what HTML stands for and what it does",
                "Describe the difference between structure and style",
                "Write and open a first HTML file",
                "Recognise tags, elements and attributes",
            ],
            "why": (
                "HTML is the skeleton of the web. CSS makes it look good and "
                "JavaScript makes it respond, but without HTML there is nothing "
                "to style or to click."
            ),
            "explanation": (
                "HTML stands for **HyperText Markup Language**. It is not a "
                "programming language: it does not calculate or make decisions. "
                "It *marks up* content so the browser knows what each piece is.\n\n"
                "You write tags like `<h1>` and `</h1>`. The opening tag, the "
                "content and the closing tag together are an **element**. Some "
                "elements carry extra information called **attributes**, such as "
                "`<img src=\"cat.jpg\">`.\n\n"
                "The browser reads your file top to bottom, builds a tree of "
                "elements and paints it. Change the file, refresh, and the page "
                "changes — that instant feedback is the best way to learn."
            ),
            "analogy": (
                "Think of a school bag. The bag is the page, and each labelled "
                "pocket is an element: one pocket for books, one for a water "
                "bottle. The label tells you what belongs there — exactly what a "
                "tag does for content."
            ),
            "terminology": [
                ("HTML", "The markup language that describes the structure of a page."),
                ("Tag", "A keyword in angle brackets, like `<p>` or `</p>`."),
                ("Element", "An opening tag, its content and its closing tag."),
                ("Attribute", "Extra information inside a tag, like `src` or `href`."),
                ("Render", "The browser turning code into pixels on screen."),
            ],
            "code": {
                "title": "Your first page",
                "language": "html",
                "code": """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>My first page</title>
  </head>
  <body>
    <h1>Hello, MODO-UP!</h1>
    <p>I built this page with HTML.</p>
  </body>
</html>""",
                "output": "A page with a large heading and one paragraph.",
                "explanation": (
                    "`<!DOCTYPE html>` tells the browser to use modern rules. "
                    "`<html lang=\"en\">` marks the document and its language. "
                    "`<head>` holds information about the page; `<body>` holds "
                    "what people see."
                ),
            },
            "walkthrough": [
                "Create a folder called `html-practice`.",
                "Inside it create a file named `index.html`.",
                "Type the code above and save.",
                "Double-click the file: your default browser opens it.",
                "Change the heading text, save, and refresh the page.",
            ],
            "activity": (
                "Open your page and press `Ctrl+U` (or right-click → View Source). "
                "Compare the source with what you see. Find the `<h1>` line in the "
                "source and the matching heading on screen."
            ),
            "exercise": {
                "title": "Build your first page",
                "instructions": (
                    "Create `index.html` with a doctype, a language, a charset, a "
                    "title, an `<h1>` with your name and two `<p>` sentences about "
                    "why you want to build websites."
                ),
                "requirements": (
                    "Paste the full file. It must open without errors and show "
                    "exactly one heading and two paragraphs."
                ),
                "criteria": [
                    "Doctype, html and head are present",
                    "Charset and title are set",
                    "Heading and two paragraphs appear in the browser",
                ],
            },
            "quiz": [
                {
                    "prompt": "What does HTML mainly describe?",
                    "options": [
                        ("The structure and meaning of content", True),
                        ("The colours and fonts", False),
                        ("The database behind a site", False),
                        ("The speed of the network", False),
                    ],
                    "explanation": "Structure is HTML's job; CSS handles appearance.",
                },
                {
                    "prompt": "Which part of `<p>Hello</p>` is the closing tag?",
                    "options": [
                        ("`</p>`", True),
                        ("`<p>`", False),
                        ("`Hello`", False),
                        ("`p`", False),
                    ],
                    "explanation": "The slash marks the end of the element.",
                },
                {
                    "prompt": "Where does visible page content belong?",
                    "options": [
                        ("Inside `<body>`", True),
                        ("Inside `<head>`", False),
                        ("Inside `<title>`", False),
                        ("Outside `<html>`", False),
                    ],
                    "explanation": "`<head>` is metadata; `<body>` is the page.",
                },
            ],
            "recap": (
                "HTML marks up content so the browser knows what it is. You now "
                "have a real page you can edit and refresh."
            ),
            "takeaways": [
                "HTML is structure, not programming",
                "Elements are opening tag + content + closing tag",
                "The browser renders the file you write",
            ],
        },
        {
            "title": "Understanding HTML Document Structure",
            "description": "The skeleton every page shares, and why each part exists.",
            "minutes": 25,
            "intro": (
                "Two pages that look totally different still share the same "
                "skeleton. Learn it once and every HTML file you meet will make "
                "sense."
            ),
            "objectives": [
                "Name the parts of a document and their purpose",
                "Explain doctype, charset and viewport",
                "Write a correct document from memory",
                "Describe how the browser builds the DOM",
            ],
            "why": (
                "Get the skeleton wrong and phones zoom out, accents turn into "
                "strange symbols, and search engines struggle to understand the "
                "page."
            ),
            "explanation": (
                "A document has one `<html>` root with two children: `<head>` for "
                "metadata and `<body>` for content.\n\n"
                "`<meta charset=\"utf-8\">` makes every character render correctly, "
                "including emoji and accented letters. `<meta name=\"viewport\" "
                "content=\"width=device-width, initial-scale=1\">` tells phones to "
                "use their real width instead of pretending to be a desktop.\n\n"
                "The browser parses the tags into the **DOM** (Document Object "
                "Model) — a tree of objects that CSS and JavaScript can read and "
                "change. That is why the order of your elements matters."
            ),
            "analogy": (
                "A document is like a school ID card. The front (body) is what "
                "people look at; the small print and chip (head) tell systems who "
                "you are. Both are needed for the card to work everywhere."
            ),
            "terminology": [
                ("Doctype", "The first line that selects modern browser rules."),
                ("Metadata", "Information about the page, not shown in it."),
                ("Charset", "The character encoding, usually UTF-8."),
                ("Viewport", "The visible area of the page on a device."),
                ("DOM", "The tree of elements the browser builds from HTML."),
            ],
            "image": {
                "file": "html-document-structure.svg",
                "alt": "Diagram of an HTML document: html at the root, head and body as children, with title and meta inside head and visible content inside body.",
                "caption": "The document tree: one root, two main branches.",
            },
            "code": {
                "title": "The complete skeleton",
                "language": "html",
                "code": """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="description" content="A practice page by a MODO-UP student" />
    <title>Document structure</title>
  </head>
  <body>
    <h1>Structure matters</h1>
    <p>Everything visible lives in the body.</p>
  </body>
</html>""",
                "output": "A correctly sized page on both phone and desktop.",
                "explanation": (
                    "The description meta tag is what search engines and link "
                    "previews often show, so write it like a one-sentence summary."
                ),
            },
            "walkthrough": [
                "Start from `<!DOCTYPE html>`.",
                "Add `<html lang=\"en\">` and close it at the very end.",
                "Put charset and viewport meta tags first inside `<head>`.",
                "Add a `<title>` — it appears in the browser tab.",
                "Put all visible content in `<body>`.",
            ],
            "activity": (
                "Open DevTools (F12), go to the Elements panel, and expand the "
                "tree. Find your `<h1>` by clicking it on the page. You are looking "
                "at the DOM, not the file."
            ),
            "exercise": {
                "title": "Rebuild the skeleton from memory",
                "instructions": (
                    "Without copying, write a valid document with charset, "
                    "viewport, description, title, one heading and one paragraph."
                ),
                "requirements": "Paste your file and list the purpose of each meta tag.",
                "criteria": [
                    "Valid nesting of html, head and body",
                    "All three meta tags correct",
                    "Explanation matches each tag",
                ],
            },
            "quiz": [
                {
                    "prompt": "Why is the viewport meta tag important?",
                    "options": [
                        ("It makes phones use their real screen width", True),
                        ("It compresses images", False),
                        ("It sets the page language", False),
                        ("It loads JavaScript", False),
                    ],
                    "explanation": "Without it, phones render at desktop width and zoom out.",
                },
                {
                    "prompt": "How many `<body>` elements should a page have?",
                    "options": [("One", True), ("Two", False), ("One per section", False), ("None", False)],
                    "explanation": "A document has a single body.",
                },
                {
                    "prompt": "What is the DOM?",
                    "options": [
                        ("The tree of elements built from your HTML", True),
                        ("A file on the server", False),
                        ("A CSS framework", False),
                        ("The browser history", False),
                    ],
                    "explanation": "CSS and JavaScript work with this live tree.",
                },
            ],
            "recap": "Every page is one root, a metadata head and a content body.",
            "takeaways": [
                "Charset and viewport are not optional",
                "The title names the tab, not the page",
                "The DOM is what code actually manipulates",
            ],
        },
        {
            "title": "Headings and Paragraphs",
            "description": "Organise text so people and search engines can follow it.",
            "minutes": 20,
            "intro": (
                "Text with no structure is a wall. Headings turn that wall into a "
                "map, and paragraphs give each idea room to breathe."
            ),
            "objectives": [
                "Use h1–h6 in a logical outline",
                "Write paragraphs and inline emphasis correctly",
                "Avoid using headings only for size",
                "Explain why the outline matters for accessibility",
            ],
            "why": (
                "Screen readers can jump between headings. A sensible outline is "
                "the difference between a page that can be skimmed and one that "
                "must be read line by line."
            ),
            "explanation": (
                "Headings run from `<h1>` (the page topic) to `<h6>` (deepest "
                "sub-section). Use them in order: an `<h3>` should sit under an "
                "`<h2>`, never jump from `<h1>` straight to `<h4>`.\n\n"
                "Paragraphs (`<p>`) wrap a single idea. For emphasis inside a "
                "paragraph use `<strong>` for importance and `<em>` for stress — "
                "both carry meaning, unlike a bold-looking `<span>`.\n\n"
                "Never pick a heading level because of its size. Size is CSS's "
                "job; the level describes structure."
            ),
            "analogy": (
                "A textbook uses chapter titles, section titles and sub-headings. "
                "If the book jumped from chapter straight to sub-sub-heading you "
                "would lose your place — the same happens on a page."
            ),
            "terminology": [
                ("Heading", "h1–h6, ranked by importance."),
                ("Paragraph", "A block of text for one idea."),
                ("Strong", "Content of high importance."),
                ("Emphasis", "Stress on a word, changing meaning."),
                ("Outline", "The heading tree of a page."),
            ],
            "code": {
                "title": "A readable article",
                "language": "html",
                "code": """<h1>How to train a game character</h1>
<p>Training is about <strong>consistency</strong>, not long sessions.</p>

<h2>Daily routine</h2>
<p>Pick one skill and practise it for 20 minutes.</p>

<h3>Why 20 minutes works</h3>
<p>Short sessions are <em>easier to repeat</em> every day.</p>""",
                "output": "A clear hierarchy: one topic, one section, one explanation.",
                "explanation": (
                    "The `h3` sits inside the `h2` section, so the outline is "
                    "h1 → h2 → h3 with no gaps."
                ),
            },
            "walkthrough": [
                "Write the page topic as a single `<h1>`.",
                "Break the topic into two or three `<h2>` sections.",
                "Add `<h3>` only inside an existing `<h2>`.",
                "Wrap each idea in its own `<p>`.",
                "Use `<strong>` and `<em>` sparingly for meaning.",
            ],
            "activity": (
                "Take a news article and rewrite its structure as an outline of "
                "h1/h2/h3. Compare it with the real page's headings."
            ),
            "exercise": {
                "title": "Structure a study guide",
                "instructions": (
                    "Write a study guide page with one h1, three h2 sections, at "
                    "least one h3, and a paragraph under each heading."
                ),
                "requirements": "Paste the HTML and your outline as a list.",
                "criteria": [
                    "Exactly one h1",
                    "No skipped heading levels",
                    "Paragraphs are used for prose, headings only for titles",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which heading should appear once per page?",
                    "options": [("h1", True), ("h2", False), ("h3", False), ("h6", False)],
                    "explanation": "One top-level heading anchors the outline.",
                },
                {
                    "prompt": "What does `<strong>` communicate?",
                    "options": [
                        ("Importance to assistive technology", True),
                        ("A larger font", False),
                        ("A link", False),
                        ("A line break", False),
                    ],
                    "explanation": "Meaning, not appearance.",
                },
                {
                    "prompt": "Why avoid choosing a heading by its size?",
                    "options": [
                        ("Size is styling; level is structure", True),
                        ("Browsers reject large headings", False),
                        ("It slows the page", False),
                        ("It breaks forms", False),
                    ],
                    "explanation": "Use CSS when you only want a visual change.",
                },
            ],
            "recap": "Headings form an outline; paragraphs carry the ideas.",
            "takeaways": [
                "One h1, then no skipped levels",
                "strong/em carry meaning",
                "Never style with heading levels",
            ],
        },
        {
            "title": "Links and Navigation",
            "description": "Connect pages and move people around your site.",
            "minutes": 25,
            "intro": (
                "Links are what made the web a web. A single `<a>` tag can send "
                "someone to another page, another site, or a section further down."
            ),
            "objectives": [
                "Write internal, external and anchor links",
                "Choose link text that works out of context",
                "Build a navigation list with `<nav>`",
                "Use `target` and `rel` safely",
            ],
            "why": (
                "Navigation is how visitors find anything. Poor link text and "
                "missing structure make a site feel broken even when every page "
                "loads."
            ),
            "explanation": (
                "A link is `<a href=\"destination\">text</a>`. The `href` can be a "
                "full URL, a path relative to your site, or `#section-id` to jump "
                "inside the same page.\n\n"
                "Group the main links in `<nav>` with an `aria-label` when there "
                "is more than one navigation area. Keep the links in a list: "
                "screen readers announce how many items there are.\n\n"
                "For a new tab use `target=\"_blank\"` together with "
                "`rel=\"noopener\"`. Without `noopener`, the new page can access "
                "your page's window object."
            ),
            "analogy": (
                "A website is a city and links are the roads. Clear road signs "
                "(link text) matter more than the number of roads."
            ),
            "terminology": [
                ("href", "The link destination."),
                ("Relative path", "A path resolved from the current file."),
                ("Anchor", "A link to an element with a matching id."),
                ("noopener", "Prevents a new tab from controlling the opener."),
                ("Navigation", "The set of links for moving around a site."),
            ],
            "code": {
                "title": "A working navigation",
                "language": "html",
                "code": """<nav aria-label="Main">
  <ul>
    <li><a href=\"index.html\">Home</a></li>
    <li><a href=\"lessons.html\">Lessons</a></li>
    <li><a href=\"#contact\">Contact</a></li>
    <li>
      <a href=\"https://developer.mozilla.org\" target=\"_blank\" rel=\"noopener\">
        MDN reference
      </a>
    </li>
  </ul>
</nav>

<h2 id="contact">Contact</h2>""",
                "output": "A list of four working links; the third jumps down the page.",
                "explanation": (
                    "The `id=\"contact\"` matches `href=\"#contact\"`. Remove the id "
                    "and the anchor link stops working."
                ),
            },
            "walkthrough": [
                "Create a second file, `lessons.html`, beside `index.html`.",
                "Link the two files to each other with relative paths.",
                "Add `id` attributes to the sections you want to jump to.",
                "Wrap the main links in `<nav>` and a `<ul>`.",
                "Test every link by clicking it.",
            ],
            "activity": (
                "Add ten links to a page, then tab through them with the keyboard "
                "only. Can you always see where focus is?"
            ),
            "exercise": {
                "title": "Three-page navigation",
                "instructions": (
                    "Build three pages that link to each other, plus one external "
                    "link and one anchor link."
                ),
                "requirements": "Paste all three files and name each link type.",
                "criteria": [
                    "Relative paths resolve",
                    "Nav is a list inside `<nav>`",
                    "External link uses noopener",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which link jumps to an element with `id=\"faq\"`?",
                    "options": [("<a href=\"#faq\">", True), ("<a href=\"faq\">", False), ("<a id=\"faq\">", False), ("<a src=\"#faq\">", False)],
                    "explanation": "The hash marks an anchor on the same page.",
                },
                {
                    "prompt": "Which link text is best?",
                    "options": [("View the HTML reference", True), ("Click here", False), ("More", False), ("Link 4", False)],
                    "explanation": "Link lists are read out of context.",
                },
                {
                    "prompt": "Why add `rel=\"noopener\"` with `target=\"_blank\"`?",
                    "options": [
                        ("It stops the new page from controlling yours", True),
                        ("It speeds up loading", False),
                        ("It blocks ads", False),
                        ("It opens in the same tab", False),
                    ],
                    "explanation": "A security habit worth keeping.",
                },
            ],
            "recap": "Links connect pages; a nav list makes them discoverable.",
            "takeaways": [
                "href can be a URL, a path or an anchor",
                "Descriptive link text is an accessibility feature",
                "noopener belongs with target=_blank",
            ],
        },
        {
            "title": "Images and Media",
            "description": "Show pictures that load fast and make sense to everyone.",
            "minutes": 25,
            "intro": (
                "A picture can explain in one second what a paragraph cannot. But "
                "an image without alt text is invisible to some users and a "
                "layout jump to the rest."
            ),
            "objectives": [
                "Add images with correct alt text",
                "Reserve space with width and height",
                "Choose when to lazy-load",
                "Use figure and figcaption",
            ],
            "why": (
                "Images are usually the largest files on a page. Handling them "
                "well makes the page faster, steadier and usable with a screen "
                "reader."
            ),
            "explanation": (
                "Use `<img src=\"...\" alt=\"...\">`. The `alt` text describes the "
                "image's purpose, not its file name. If the image is purely "
                "decorative, use `alt=\"\"` so assistive technology skips it.\n\n"
                "Always give `width` and `height`. The browser reserves that box "
                "before the file arrives, which stops the page from jumping.\n\n"
                "`loading=\"lazy\"` delays off-screen images until they are needed. "
                "Do not lazy-load the hero image at the top: it is needed "
                "immediately."
            ),
            "analogy": (
                "Alt text is the commentary track for a match. If you cannot see "
                "the screen, the commentary is how you follow what happened."
            ),
            "terminology": [
                ("alt", "Text alternative describing an image."),
                ("Lazy loading", "Deferring an image until it is near the viewport."),
                ("Aspect ratio", "Width-to-height relationship."),
                ("figure", "A self-contained image with an optional caption."),
                ("figcaption", "The caption of a figure."),
            ],
            "code": {
                "title": "An image done properly",
                "language": "html",
                "code": """<figure>
  <img
    src=\"images/setup.webp\"
    alt=\"A desk with a laptop showing a code editor\"
    width=\"1200\"
    height=\"675\"
    loading=\"lazy\"
  />
  <figcaption>The practice setup used in this module.</figcaption>
</figure>

<img src=\"images/divider.svg\" alt=\"\" width=\"600\" height=\"8\" />""",
                "output": "A captioned image plus a decorative divider that is skipped by screen readers.",
                "explanation": (
                    "1200×675 is a 16:9 box. CSS `max-width: 100%` keeps the image "
                    "fluid while the reserved space stays correct."
                ),
            },
            "walkthrough": [
                "Put images in an `images` folder beside your HTML.",
                "Reference them with a relative path.",
                "Write alt text that answers: what is shown, and why?",
                "Add width and height from the file's real dimensions.",
                "Lazy-load everything below the first screen.",
            ],
            "activity": (
                "Turn images off in DevTools and read the page. Does the alt text "
                "still tell the story?"
            ),
            "exercise": {
                "title": "Accessible image gallery",
                "instructions": (
                    "Build a gallery of four images: one decorative, one with a "
                    "caption, two lazy-loaded."
                ),
                "requirements": "Paste the HTML and explain each alt choice in one line.",
                "criteria": [
                    "Meaningful alt text on content images",
                    "Empty alt on the decorative image",
                    "Width and height on every image",
                ],
            },
            "quiz": [
                {
                    "prompt": "What should `alt` be for a decorative image?",
                    "options": [("alt=\"\"", True), ("The file name", False), ("A long description", False), ("Omitted entirely", False)],
                    "explanation": "Empty alt tells assistive tech to skip it.",
                },
                {
                    "prompt": "What do width and height prevent?",
                    "options": [("Layout shift while loading", True), ("Colour banding", False), ("Slow DNS", False), ("Caching", False)],
                    "explanation": "The browser reserves the space up front.",
                },
                {
                    "prompt": "Which image should NOT be lazy-loaded?",
                    "options": [("The hero image at the top", True), ("A gallery image far below", False), ("A footer logo", False), ("An image in the last section", False)],
                    "explanation": "Delaying above-the-fold media makes the page feel slow.",
                },
            ],
            "recap": "Images need real alt text and reserved space.",
            "takeaways": [
                "alt describes purpose, not appearance",
                "Always set width and height",
                "Lazy-load below the fold only",
            ],
        },
        {
            "title": "Lists and Tables",
            "description": "Group items and present data in rows and columns.",
            "minutes": 25,
            "intro": (
                "Lists organise options; tables organise data. Using each for its "
                "real purpose keeps your pages predictable for every reader."
            ),
            "objectives": [
                "Choose between ul, ol and dl",
                "Nest lists correctly",
                "Build an accessible table with a caption and headers",
                "Avoid tables for layout",
            ],
            "why": (
                "Screen readers announce lists and tables differently from plain "
                "text, and give users shortcuts to navigate them. Structure is "
                "function here, not decoration."
            ),
            "explanation": (
                "Use `<ul>` when order does not matter, `<ol>` when it does, and "
                "`<dl>` for term/definition pairs. Lists must contain `<li>` "
                "children; nested lists go inside an `<li>`.\n\n"
                "A table is for data. Give it a `<caption>`, a `<thead>` with `<th "
                "scope=\"col\">` cells, and a `<tbody>`. `scope` tells assistive "
                "technology which cells a header describes.\n\n"
                "Never use a table to lay out a page. That is what CSS Grid and "
                "Flexbox exist for."
            ),
            "analogy": (
                "A shopping list is a `<ul>` (order irrelevant); a recipe's steps "
                "are an `<ol>` (order matters); a dictionary is a `<dl>`."
            ),
            "terminology": [
                ("ul", "Unordered list."),
                ("ol", "Ordered list, numbered by the browser."),
                ("dl", "Description list of terms and definitions."),
                ("scope", "Says whether a header applies to a column or row."),
                ("caption", "The title of a table."),
            ],
            "code": {
                "title": "A data table",
                "language": "html",
                "code": """<table>
  <caption>Lesson XP rewards</caption>
  <thead>
    <tr>
      <th scope=\"col\">Lesson</th>
      <th scope=\"col\">XP</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>Introduction</td><td>20</td></tr>
    <tr><td>Flexbox</td><td>30</td></tr>
  </tbody>
</table>""",
                "output": "A small table whose headers are announced with each cell.",
                "explanation": (
                    "`scope=\"col\"` is what makes the header-cell relationship "
                    "explicit instead of guessed."
                ),
            },
            "walkthrough": [
                "Decide: is this a list of items or real tabular data?",
                "For lists, choose ul, ol or dl by meaning.",
                "For tables, add a caption first.",
                "Put column headers in thead with scope=\"col\".",
                "Keep one piece of data per cell.",
            ],
            "activity": (
                "Find a table on any website and inspect it. Does it have a "
                "caption and header cells, or is it a layout built from divs?"
            ),
            "exercise": {
                "title": "Lesson schedule",
                "instructions": (
                    "Build a table of five lessons with columns for number, title "
                    "and XP, plus a caption and column headers."
                ),
                "requirements": "Paste the HTML and say why a table is the right choice.",
                "criteria": [
                    "caption, thead, tbody present",
                    "th cells use scope",
                    "No layout styling inside the table",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which list numbers its items automatically?",
                    "options": [("<ol>", True), ("<ul>", False), ("<dl>", False), ("<li>", False)],
                    "explanation": "Ordered lists show sequence.",
                },
                {
                    "prompt": "What does `scope=\"col\"` mean?",
                    "options": [
                        ("The header describes that column", True),
                        ("The cell spans columns", False),
                        ("The column is hidden", False),
                        ("The table is sortable", False),
                    ],
                    "explanation": "It links headers to the cells they describe.",
                },
                {
                    "prompt": "When is a table a bad choice?",
                    "options": [
                        ("Laying out page sections", True),
                        ("Comparing prices", False),
                        ("Showing a timetable", False),
                        ("Listing scores", False),
                    ],
                    "explanation": "Layout belongs to CSS.",
                },
            ],
            "recap": "Lists group items; tables present data with headers.",
            "takeaways": [
                "Pick the list type by meaning",
                "Tables need caption and scoped headers",
                "Never use tables for layout",
            ],
        },
        {
            "title": "HTML Forms",
            "description": "Collect information with controls people can actually use.",
            "minutes": 30,
            "intro": (
                "Sign-up screens, search boxes and quizzes are all forms. A form "
                "that lacks labels is a form half your users cannot complete."
            ),
            "objectives": [
                "Connect labels to inputs",
                "Choose the right input type",
                "Group related fields with fieldset and legend",
                "Use native validation attributes",
            ],
            "why": (
                "Forms are where users type personal information. Accessibility "
                "here is not optional: an unlabelled field is a guessing game."
            ),
            "explanation": (
                "Every input needs a `<label for=\"id\">` whose `for` matches the "
                "input's `id`. Clicking the label then focuses the field, and "
                "screen readers announce the pair together.\n\n"
                "Pick the correct `type`: `email`, `password`, `number`, `date`, "
                "`tel`. Phones change their keyboard to match, and the browser "
                "offers basic validation for free.\n\n"
                "Group related controls in `<fieldset>` with a `<legend>`. Add "
                "`required`, `minlength` and `pattern` for quick checks — but the "
                "server must validate everything again, because anyone can bypass "
                "your page."
            ),
            "analogy": (
                "A form is a school office counter. Each window has a sign (label) "
                "saying what to hand over; without signs, everyone queues at the "
                "wrong window."
            ),
            "terminology": [
                ("label", "The accessible name of a form control."),
                ("fieldset", "A group of related controls."),
                ("legend", "The title of a fieldset."),
                ("name", "The key sent to the server for a field."),
                ("Validation", "Checking that input is acceptable."),
            ],
            "code": {
                "title": "A labelled signup form",
                "language": "html",
                "code": """<form action=\"/signup\" method=\"post\">
  <fieldset>
    <legend>Create your account</legend>

    <label for=\"email\">Email address</label>
    <input id=\"email\" name=\"email\" type=\"email\"
           autocomplete=\"email\" required />

    <label for=\"age\">Age</label>
    <input id=\"age\" name=\"age\" type=\"number\" min=\"10\" max=\"17\" />

    <button type=\"submit\">Create account</button>
  </fieldset>
</form>""",
                "output": "Clicking a label focuses its field; the browser blocks an empty email.",
                "explanation": (
                    "`autocomplete=\"email\"` lets a password manager fill the "
                    "field, which is both faster and less error-prone."
                ),
            },
            "walkthrough": [
                "Give every control a unique `id` and a matching label.",
                "Choose the most specific input type.",
                "Add `name` so the value is submitted.",
                "Group related fields in a fieldset with a legend.",
                "Tab through the form and check the focus order.",
            ],
            "activity": (
                "Submit the form empty. Read the browser's message aloud. Then try "
                "with the keyboard only — can you reach every control?"
            ),
            "exercise": {
                "title": "Accessible contact form",
                "instructions": (
                    "Build a form with name, email, age and message, each labelled, "
                    "with a fieldset legend and a submit button."
                ),
                "requirements": "Paste the HTML and explain how a screen reader finds the message limit.",
                "criteria": [
                    "All controls labelled",
                    "Correct types used",
                    "Hints linked with aria-describedby",
                ],
            },
            "quiz": [
                {
                    "prompt": "How is a label tied to an input?",
                    "options": [
                        ("The label's for matches the input's id", True),
                        ("They share a class", False),
                        ("The input is inside a div", False),
                        ("By name alone", False),
                    ],
                    "explanation": "That pair is what makes the name programmatic.",
                },
                {
                    "prompt": "What does `name` do on an input?",
                    "options": [
                        ("It is the key sent with the form data", True),
                        ("It sets the label text", False),
                        ("It styles the field", False),
                        ("It validates the value", False),
                    ],
                    "explanation": "Without `name`, the value is not submitted.",
                },
                {
                    "prompt": "Can client validation replace server validation?",
                    "options": [("No — the server must check again", True), ("Yes, always", False), ("Only for emails", False), ("Only in React", False)],
                    "explanation": "Requests can be sent without your page.",
                },
            ],
            "recap": "Labels, correct types and groups make forms usable.",
            "takeaways": [
                "Every control needs a label",
                "Type changes keyboard and validation",
                "Always validate again on the server",
            ],
        },
        {
            "title": "Semantic HTML",
            "description": "Choose elements for meaning and make pages navigable.",
            "minutes": 25,
            "intro": (
                "`<div>` works for anything, which is exactly why it is a poor "
                "choice for everything. Semantic elements tell browsers, screen "
                "readers and teammates what each region is."
            ),
            "objectives": [
                "Use the main landmark elements",
                "Choose article vs section vs aside",
                "Keep a correct heading outline",
                "Explain the accessibility benefit",
            ],
            "why": (
                "Landmarks let a screen reader user jump straight to the main "
                "content instead of tabbing through the whole navigation."
            ),
            "explanation": (
                "`<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, "
                "`<aside>` and `<footer>` describe regions. Use one `<main>` for "
                "the primary content.\n\n"
                "An `<article>` stands on its own — it could be syndicated. A "
                "`<section>` is a themed part of a page and normally has its own "
                "heading. An `<aside>` is tangentially related content, like a "
                "sidebar.\n\n"
                "Keep at most one `<h1>`, and let headings describe the sections "
                "instead of adding headings purely for looks."
            ),
            "analogy": (
                "A supermarket has signs for aisles, checkout and the exit. A page "
                "without landmarks is a supermarket with no signs."
            ),
            "terminology": [
                ("Landmark", "A region assistive tech can jump to."),
                ("main", "The single primary content region."),
                ("article", "Self-contained content."),
                ("section", "A themed part of a page."),
                ("aside", "Related but secondary content."),
            ],
            "code": {
                "title": "A semantic page",
                "language": "html",
                "code": """<body>
  <header>
    <h1>MODO-UP Journal</h1>
    <nav aria-label=\"Main\"><a href=\"/\">Home</a></nav>
  </header>

  <main>
    <article>
      <h2>Why semantics matter</h2>
      <p>Landmarks make a page navigable without a mouse.</p>
    </article>
    <aside><p>Related: the CSS box model.</p></aside>
  </main>

  <footer><p>&copy; 2026 MODO-UP</p></footer>
</body>""",
                "output": "A page with banner, navigation, main, article and contentinfo landmarks.",
                "explanation": (
                    "The `aria-label` distinguishes this nav from any other "
                    "navigation region on the page."
                ),
            },
            "walkthrough": [
                "Wrap the site header in `<header>`.",
                "Put the main menu inside `<nav>`.",
                "Wrap the primary content in a single `<main>`.",
                "Split content into `<article>` or `<section>` with headings.",
                "Close with `<footer>`.",
            ],
            "activity": (
                "Open any news site with a screen reader's landmark list (or the "
                "accessibility panel in DevTools). Count the landmarks."
            ),
            "exercise": {
                "title": "Refactor a div soup",
                "instructions": (
                    "Rewrite a supplied div-only layout with header, nav, main, "
                    "article, aside and footer, keeping every word."
                ),
                "requirements": "Paste the result and list what replaced each div.",
                "criteria": [
                    "Landmarks used correctly",
                    "One main element",
                    "Heading outline is logical",
                ],
            },
            "quiz": [
                {
                    "prompt": "How many `main` elements should a page have?",
                    "options": [("One", True), ("One per section", False), ("Any number", False), ("None", False)],
                    "explanation": "It marks the single primary region.",
                },
                {
                    "prompt": "Which element suits a self-contained blog post?",
                    "options": [("article", True), ("aside", False), ("div", False), ("section", False)],
                    "explanation": "It could stand alone elsewhere.",
                },
                {
                    "prompt": "What is the main accessibility benefit of landmarks?",
                    "options": [
                        ("Users can jump between regions quickly", True),
                        ("Pages load faster", False),
                        ("Images become smaller", False),
                        ("Forms validate automatically", False),
                    ],
                    "explanation": "Navigation by region instead of by tab.",
                },
            ],
            "recap": "Semantic elements describe regions and enable fast navigation.",
            "takeaways": [
                "One main, one header, one footer",
                "article = self-contained, section = themed",
                "Landmarks are a navigation feature",
            ],
        },
        {
            "title": "Multimedia and Embedded Content",
            "description": "Add video, audio and maps without wrecking your page.",
            "minutes": 25,
            "intro": (
                "Modern HTML can play video, audio and even hold another page "
                "inside yours. Used carelessly, any of them can freeze a phone."
            ),
            "objectives": [
                "Embed video and audio with native elements",
                "Add captions and poster images",
                "Embed a YouTube video responsibly",
                "Recognise when an iframe is the wrong tool",
            ],
            "why": (
                "Media is heavy. Deciding between native elements and an embed "
                "changes how fast your page loads and who can use it."
            ),
            "explanation": (
                "`<video controls>` and `<audio controls>` play media files "
                "directly. Add `<track kind=\"captions\">` so deaf and hard of "
                "hearing users get the dialogue, and a `poster` so something shows "
                "before playback.\n\n"
                "For YouTube, use the `/embed/VIDEO_ID` URL inside an `<iframe>` "
                "with a `title`. Add `loading=\"lazy\"` so the player is only "
                "loaded when scrolled into view.\n\n"
                "`<iframe>` is for third-party content you cannot control. Never "
                "use it to lay out your own pages."
            ),
            "analogy": (
                "Embedding a YouTube player is like putting a window in your wall. "
                "The view is someone else's, and if you cut the window badly the "
                "whole wall suffers."
            ),
            "terminology": [
                ("controls", "Shows play, pause and volume."),
                ("track", "A captions or subtitles file for media."),
                ("poster", "The preview image before a video plays."),
                ("iframe", "An embedded browsing context."),
                ("lazy iframe", "An embed loaded only when needed."),
            ],
            "code": {
                "title": "Native video and a lazy YouTube embed",
                "language": "html",
                "code": """<video controls poster=\"images/poster.jpg\" width=\"640\" height=\"360\">
  <source src=\"media/demo.mp4\" type=\"video/mp4\" />
  <track kind=\"captions\" src=\"media/demo.vtt\" srclang=\"en\" label=\"English\" />
  Your browser does not support video.
</video>

<iframe
  width=\"560\"
  height=\"315\"
  src=\"https://www.youtube.com/embed/VIDEO_ID\"
  title=\"Lesson video\"
  loading=\"lazy\"
  allowfullscreen
></iframe>""",
                "output": "A player with captions plus an embed that loads on scroll.",
                "explanation": (
                    "The text between `<video>` tags appears only when the browser "
                    "cannot play any source — a real fallback, not decoration."
                ),
            },
            "walkthrough": [
                "Decide whether you host the file or embed a platform player.",
                "Add `controls` and a `poster` for native video.",
                "Ship a captions file and reference it with `<track>`.",
                "For embeds, use the platform's embed URL and a `title`.",
                "Lazy-load anything below the first screen.",
            ],
            "activity": (
                "Open DevTools → Network, reload a page with a video, and watch how "
                "much data the media uses compared with the HTML."
            ),
            "exercise": {
                "title": "Add a media section",
                "instructions": (
                    "Add one native video with captions and one lazy YouTube embed "
                    "to a page, each with a heading."
                ),
                "requirements": "Paste the HTML and state the total media weight.",
                "criteria": [
                    "controls and track present",
                    "Embed uses the /embed/ URL",
                    "Both are labelled and lazy where appropriate",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which element supplies captions for a video?",
                    "options": [("<track>", True), ("<caption>", False), ("<sub>", False), ("<legend>", False)],
                    "explanation": "`kind=\"captions\"` adds subtitle tracks.",
                },
                {
                    "prompt": "Which YouTube URL belongs in an iframe?",
                    "options": [
                        ("https://www.youtube.com/embed/VIDEO_ID", True),
                        ("https://www.youtube.com/watch?v=VIDEO_ID", False),
                        ("https://youtu.be/VIDEO_ID", False),
                        ("https://www.youtube.com/results?search_query=VIDEO_ID", False),
                    ],
                    "explanation": "Only the embed path is designed for iframes.",
                },
                {
                    "prompt": "When is an iframe appropriate?",
                    "options": [
                        ("For third-party content such as a map", True),
                        ("For your page header", False),
                        ("For a two-column layout", False),
                        ("For a navigation menu", False),
                    ],
                    "explanation": "Use CSS for your own layout.",
                },
            ],
            "recap": "Media needs controls, captions and a loading strategy.",
            "takeaways": [
                "Always ship captions",
                "Use the /embed/ URL and a title",
                "Lazy-load heavy embeds",
            ],
        },
        {
            "title": "Building Your First Complete HTML Website",
            "description": "Plan, build and check a multi-page site end to end.",
            "minutes": 30,
            "intro": (
                "You now know every piece. This lesson joins them into a real "
                "site: several pages, shared navigation, images, a table and a "
                "working form."
            ),
            "objectives": [
                "Plan a site's pages and navigation",
                "Reuse a consistent structure across pages",
                "Check validity and accessibility before shipping",
                "Publish a static site",
            ],
            "why": (
                "Single-page exercises teach tags; a multi-page site teaches how "
                "those tags work together under real constraints."
            ),
            "explanation": (
                "Start with a page map: Home, About, Lessons, Contact. Draw the "
                "navigation once and repeat it on every page so users never get "
                "lost.\n\n"
                "Keep the same head block everywhere, adjusting only the title and "
                "description. Use relative paths so the site works from any "
                "folder.\n\n"
                "Before publishing, validate the HTML, tab through each page, and "
                "check every link. Publishing to GitHub Pages or Netlify turns the "
                "folder into a public site in minutes."
            ),
            "analogy": (
                "Building a site is like assembling a bike: each part is simple, "
                "but the test ride is what proves the parts work together."
            ),
            "terminology": [
                ("Page map", "The list of pages and how they link."),
                ("Relative path", "A path that works inside the project folder."),
                ("Validator", "A tool that checks markup against the spec."),
                ("Static site", "Files served as-is, with no server code."),
                ("Deploy", "Publishing files to a public host."),
            ],
            "code": {
                "title": "A shared page header",
                "language": "html",
                "code": """<header>
  <a href=\"index.html\" class=\"brand\">My Study Hub</a>
  <nav aria-label=\"Main\">
    <ul>
      <li><a href=\"index.html\">Home</a></li>
      <li><a href=\"about.html\">About</a></li>
      <li><a href=\"lessons.html\">Lessons</a></li>
      <li><a href=\"contact.html\">Contact</a></li>
    </ul>
  </nav>
</header>""",
                "output": "Identical navigation on every page of the site.",
                "explanation": (
                    "Copy this block into each file. Later you will learn templating "
                    "to avoid the duplication."
                ),
            },
            "walkthrough": [
                "Write the page map and navigation labels.",
                "Create one page with the full skeleton and header.",
                "Copy it to the other pages and change the content.",
                "Add images, a table of lessons and a contact form.",
                "Validate every page and click every link.",
            ],
            "activity": (
                "Draw your page map on paper before writing any code. Then build "
                "only the links between pages first, with placeholder text."
            ),
            "exercise": {
                "title": "Complete four-page site",
                "instructions": (
                    "Build Home, About, Lessons and Contact pages with shared "
                    "navigation, one image, one table and one form."
                ),
                "requirements": "Submit all four files plus your page map.",
                "criteria": [
                    "Every link resolves",
                    "Shared navigation is consistent",
                    "One table and one labelled form",
                    "Pages validate",
                ],
            },
            "quiz": [
                {
                    "prompt": "Why use relative paths in a static site?",
                    "options": [
                        ("The site works from any folder or host", True),
                        ("They load faster", False),
                        ("They hide files", False),
                        ("They enable JavaScript", False),
                    ],
                    "explanation": "Absolute machine paths break after deployment.",
                },
                {
                    "prompt": "What should you check before publishing?",
                    "options": [
                        ("Validation, keyboard access and links", True),
                        ("Only the colours", False),
                        ("Only the file size", False),
                        ("Nothing — browsers cope", False),
                    ],
                    "explanation": "These three catch most real problems.",
                },
                {
                    "prompt": "Where should the site's main menu live?",
                    "options": [
                        ("In a nav element in the header", True),
                        ("In the footer only", False),
                        ("Inside a table", False),
                        ("In an iframe", False),
                    ],
                    "explanation": "A single, consistent navigation region.",
                },
            ],
            "recap": "A complete site is planned, consistent and checked before publishing.",
            "takeaways": [
                "Plan pages before writing tags",
                "Keep navigation identical everywhere",
                "Validate and test before shipping",
            ],
        },
    ],
    "exam": [
        {
            "prompt": "Which element holds the visible content of a page?",
            "options": [("body", True), ("head", False), ("html", False), ("meta", False)],
            "explanation": "`head` is metadata; `body` is what people see.",
        },
        {
            "prompt": "What does `<!DOCTYPE html>` do?",
            "options": [
                ("Selects modern standards mode", True),
                ("Loads CSS", False),
                ("Sets the language", False),
                ("Creates the title", False),
            ],
            "explanation": "Without it browsers may use legacy quirks mode.",
        },
        {
            "prompt": "Which attribute gives an image its text alternative?",
            "options": [("alt", True), ("title", False), ("src", False), ("aria-label", False)],
            "explanation": "`alt` is the standard text alternative for images.",
        },
        {
            "prompt": "How many h1 elements should a page normally have?",
            "options": [("One", True), ("Two", False), ("Five", False), ("Zero", False)],
            "explanation": "One top-level heading anchors the outline.",
        },
        {
            "prompt": "Which input type gives a phone an email keyboard?",
            "options": [("type=\"email\"", True), ("type=\"text\"", False), ("type=\"search\"", False), ("type=\"url\"", False)],
            "explanation": "The type changes the keyboard and enables validation.",
        },
        {
            "prompt": "How is a form label associated with its input?",
            "options": [
                ("label's for matches input's id", True),
                ("They share a class", False),
                ("The input is inside the label's div", False),
                ("By order in the document", False),
            ],
            "explanation": "That pairing is the accessible name.",
        },
        {
            "prompt": "Which element is a landmark for primary content?",
            "options": [("main", True), ("section", False), ("div", False), ("article", False)],
            "explanation": "`main` is the single primary region.",
        },
        {
            "prompt": "Which list is correct for recipe steps?",
            "options": [("ol", True), ("ul", False), ("dl", False), ("table", False)],
            "explanation": "The order matters, so use an ordered list.",
        },
        {
            "prompt": "What does `scope=\"col\"` do in a table?",
            "options": [
                ("Declares a column header", True),
                ("Merges cells", False),
                ("Sorts the table", False),
                ("Hides a column", False),
            ],
            "explanation": "It links the header to its column.",
        },
        {
            "prompt": "Which meta tag makes phones use their real width?",
            "options": [
                ("viewport", True),
                ("charset", False),
                ("description", False),
                ("theme-color", False),
            ],
            "explanation": "width=device-width, initial-scale=1.",
        },
        {
            "prompt": "Which link opens a section further down the same page?",
            "options": [("href=\"#contact\"", True), ("href=\"contact.html\"", False), ("src=\"#contact\"", False), ("href=\"/contact\"", False)],
            "explanation": "The hash targets an element id.",
        },
        {
            "prompt": "Why add `loading=\"lazy\"` to images?",
            "options": [
                ("Off-screen images load later", True),
                ("Images become sharper", False),
                ("Alt text is generated", False),
                ("The image is cached forever", False),
            ],
            "explanation": "It saves bandwidth on long pages.",
        },
        {
            "prompt": "Which element supplies captions to a video?",
            "options": [("track", True), ("caption", False), ("legend", False), ("source", False)],
            "explanation": "`<track kind=\"captions\">`.",
        },
        {
            "prompt": "What is the DOM?",
            "options": [
                ("The element tree built from HTML", True),
                ("A CSS file", False),
                ("The server's database", False),
                ("The browser cache", False),
            ],
            "explanation": "It is what scripts and styles operate on.",
        },
        {
            "prompt": "Which is valid nesting?",
            "options": [
                ("ul > li > ul > li", True),
                ("ul > ul > li", False),
                ("li > ul > ul", False),
                ("p > div > p", False),
            ],
            "explanation": "A nested list lives inside its parent item.",
        },
        {
            "prompt": "Which attribute is required for a value to be submitted?",
            "options": [("name", True), ("id", False), ("class", False), ("placeholder", False)],
            "explanation": "Form data is keyed by `name`.",
        },
        {
            "prompt": "What is the purpose of `<figcaption>`?",
            "options": [
                ("Captions a figure", True),
                ("Describes an input", False),
                ("Titles a table", False),
                ("Names a nav region", False),
            ],
            "explanation": "It lives inside `<figure>`.",
        },
        {
            "prompt": "Which YouTube URL works inside an iframe?",
            "options": [
                ("/embed/VIDEO_ID", True),
                ("/watch?v=VIDEO_ID", False),
                ("youtu.be/VIDEO_ID", False),
                ("/shorts/VIDEO_ID", False),
            ],
            "explanation": "The embed path is the iframe-friendly one.",
        },
        {
            "prompt": "Why should tables not be used for layout?",
            "options": [
                ("They mislead assistive technology and break reflow", True),
                ("They load slowly", False),
                ("They cannot be styled", False),
                ("They are deprecated", False),
            ],
            "explanation": "Tables describe data, not design.",
        },
        {
            "prompt": "What belongs in `<head>`?",
            "options": [
                ("Title and metadata", True),
                ("The main heading", False),
                ("Navigation links", False),
                ("The footer text", False),
            ],
            "explanation": "Head describes the document rather than displaying it.",
        },
    ],
    "project": {
        "title": "Phase 1 Project — Complete HTML Website",
        "description": "A multi-page HTML-only website for a topic you care about.",
        "instructions": (
            "Build a four-page website (Home, About, Lessons, Contact) using only "
            "HTML. Include shared navigation, at least two images with alt text, a "
            "data table and a fully labelled contact form."
        ),
        "objectives": [
            "Plan pages and navigation",
            "Use semantic landmarks throughout",
            "Write accessible media and forms",
        ],
        "requirements": [
            "Four linked pages with relative paths",
            "One h1 per page and no skipped heading levels",
            "Two images with meaningful alt text",
            "One table with caption and scoped headers",
            "One labelled form",
        ],
        "technologies": ["HTML"],
        "criteria": [
            "Structure and semantics",
            "Accessibility of media, links and forms",
            "Valid, tidy markup",
        ],
        "format": "Repository URL plus the HTML of your home page.",
    },
}
