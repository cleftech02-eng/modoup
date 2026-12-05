"""Additional Code Realm lessons (HTML +5, CSS +5, JS +15, React +5).

Each lesson follows the same spec shape as utils/seed_learning.py so it can be
merged into the existing modules without changing the schema.
"""

EXTRA_LESSONS = {
    "HTML Foundations": [
        {
            "title": "Headings and Paragraphs — Content Architect",
            "description": "Structure readable content with headings and paragraphs.",
            "minutes": 12,
            "body": "Headings (h1-h6) create an outline of your page. Paragraphs (p) hold blocks of text. Use one h1 per page, then nest h2, h3 as needed. Never skip levels for styling; use CSS for size.",
            "video": {"title": "Document outline", "duration_seconds": 300, "captions_url": None},
            "code": {"language": "html", "starter": "<h1>Welcome</h1>\n<p>This is a paragraph.</p>", "solution": "<h1>Welcome</h1>\n<h2>About</h2>\n<p>This is a paragraph.</p>"},
            "exercise": {"title": "Build an outline", "instructions": "Create an h1 and two h2 sections with paragraphs.", "language": "html", "starter_code": "<h1></h1>", "expected_output": "outline", "requirements": ["one h1", "two h2"], "criteria": ["semantics"]},
            "quiz": {"title": "Headings", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "How many h1 should a page have?", "type": "single", "explanation": "One main heading.", "options": [("One", True), ("As many as needed", False), ("Zero", False)]},
            ]},
        },
        {
            "title": "Lists — Information Organiser",
            "description": "Ordered and unordered lists for grouped information.",
            "minutes": 12,
            "body": "Use ul for unordered items, ol for ordered steps, li for items. Nest lists for sub-items. Lists help screen readers announce counts.",
            "video": {"title": "Lists in HTML", "duration_seconds": 280, "captions_url": None},
            "code": {"language": "html", "starter": "<ul>\n  <li>Item</li>\n</ul>", "solution": "<ol>\n  <li>Step 1</li>\n  <li>Step 2</li>\n</ol>"},
            "exercise": {"title": "Shopping list", "instructions": "Create an unordered list of 3 items.", "language": "html", "starter_code": "<ul></ul>", "expected_output": "3 items", "requirements": ["ul", "3 li"], "criteria": ["structure"]},
            "quiz": {"title": "Lists", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "Which tag is ordered?", "type": "single", "explanation": "ol is ordered.", "options": [("ol", True), ("ul", False), ("li", False)]},
            ]},
        },
        {
            "title": "Tables — Data Architect",
            "description": "Tabular data with thead, tbody, th, td.",
            "minutes": 15,
            "body": "Tables are for data, not layout. Use thead/tbody, th for headers, td for cells. Add caption and scope for accessibility.",
            "video": {"title": "HTML tables", "duration_seconds": 320, "captions_url": None},
            "code": {"language": "html", "starter": "<table></table>", "solution": "<table>\n  <thead><tr><th>Name</th></tr></thead>\n  <tbody><tr><td>Alice</td></tr></tbody>\n</table>"},
            "exercise": {"title": "Build a table", "instructions": "Create a 2x2 table with headers.", "language": "html", "starter_code": "<table></table>", "expected_output": "table", "requirements": ["thead", "tbody"], "criteria": ["semantics"]},
            "quiz": {"title": "Tables", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "Use tables for:", "type": "single", "explanation": "Tabular data.", "options": [("Tabular data", True), ("Page layout", False), ("Navigation", False)]},
            ]},
        },
        {
            "title": "HTML Attributes and Metadata — Document Inspector",
            "description": "Attributes, meta tags, title and lang.",
            "minutes": 12,
            "body": "Attributes add info to elements (id, class, src, alt). The head holds metadata: title, meta charset, viewport, description. Set lang on html.",
            "video": {"title": "Attributes and metadata", "duration_seconds": 300, "captions_url": None},
            "code": {"language": "html", "starter": "<html>\n<head></head>\n</html>", "solution": "<html lang=\"en\">\n<head>\n  <meta charset=\"utf-8\" />\n  <title>Page</title>\n</head>\n</html>"},
            "exercise": {"title": "Add metadata", "instructions": "Add lang, charset and title.", "language": "html", "starter_code": "<html><head></head></html>", "expected_output": "metadata", "requirements": ["lang", "charset", "title"], "criteria": ["correctness"]},
            "quiz": {"title": "Metadata", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "viewport meta controls:", "type": "single", "explanation": "Responsive scaling.", "options": [("Responsive scaling", True), ("SEO only", False), ("Fonts", False)]},
            ]},
        },
        {
            "title": "Accessibility and Semantic Structure Practice — Accessibility Detective",
            "description": "Practice semantic, accessible markup.",
            "minutes": 15,
            "body": "Combine semantics, labels, alt text and landmarks into an accessible page. Test with keyboard and screen reader. Avoid div-only structures.",
            "video": {"title": "Accessibility practice", "duration_seconds": 360, "captions_url": None},
            "code": {"language": "html", "starter": "<div>content</div>", "solution": "<main>\n  <h1>Title</h1>\n  <nav aria-label=\"Main\"></nav>\n</main>"},
            "exercise": {"title": "Accessible page", "instructions": "Refactor divs into semantic landmarks.", "language": "html", "starter_code": "<div></div>", "expected_output": "landmarks", "requirements": ["main", "nav", "h1"], "criteria": ["accessibility"]},
            "quiz": {"title": "Accessibility", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "Alt text is for:", "type": "single", "explanation": "Image description.", "options": [("Image description", True), ("SEO only", False), ("Styling", False)]},
            ]},
        },
    ],
    "CSS — Styling and Layout": [
        {
            "title": "Meet CSS — Style Switcher",
            "description": "Introduction to CSS and how styles apply.",
            "minutes": 12,
            "body": "CSS styles HTML. Three ways: inline, internal (style tag), external (link). Prefer external. Rules: selector { property: value; }.",
            "video": {"title": "Meet CSS", "duration_seconds": 300, "captions_url": None},
            "code": {"language": "css", "starter": "p { }", "solution": "p {\n  color: #333;\n  font-size: 16px;\n}"},
            "exercise": {"title": "Style a paragraph", "instructions": "Set color and font size.", "language": "css", "starter_code": "p {}", "expected_output": "styled", "requirements": ["color", "font-size"], "criteria": ["syntax"]},
            "quiz": {"title": "CSS basics", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "Best way to include CSS:", "type": "single", "explanation": "External stylesheet.", "options": [("External link", True), ("Inline only", False), ("JavaScript", False)]},
            ]},
        },
        {
            "title": "Colours and Backgrounds — Colour Studio",
            "description": "Colour formats and background properties.",
            "minutes": 12,
            "body": "Colours: hex, rgb, hsl. Backgrounds: color, image, size, position, repeat. Use contrast for readability.",
            "video": {"title": "Colours and backgrounds", "duration_seconds": 300, "captions_url": None},
            "code": {"language": "css", "starter": "body {}", "solution": "body {\n  background: linear-gradient(135deg, #667eea, #764ba2);\n  color: #fff;\n}"},
            "exercise": {"title": "Gradient background", "instructions": "Add a gradient background.", "language": "css", "starter_code": "body {}", "expected_output": "gradient", "requirements": ["background", "linear-gradient"], "criteria": ["visual"]},
            "quiz": {"title": "Colours", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "hsl stands for:", "type": "single", "explanation": "Hue saturation lightness.", "options": [("Hue Saturation Lightness", True), ("High Style Layout", False), ("Hex Style List", False)]},
            ]},
        },
        {
            "title": "Typography — Type Designer",
            "description": "Fonts, sizes, line height and spacing.",
            "minutes": 12,
            "body": "Typography: font-family, font-size, font-weight, line-height, letter-spacing. Use relative units (rem, em). Limit font families.",
            "video": {"title": "Typography", "duration_seconds": 300, "captions_url": None},
            "code": {"language": "css", "starter": "p {}", "solution": "p {\n  font-family: system-ui, sans-serif;\n  font-size: 1rem;\n  line-height: 1.6;\n}"},
            "exercise": {"title": "Readable text", "instructions": "Set font family, size and line height.", "language": "css", "starter_code": "p {}", "expected_output": "readable", "requirements": ["font-family", "line-height"], "criteria": ["typography"]},
            "quiz": {"title": "Typography", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "Relative unit for root font size:", "type": "single", "explanation": "rem.", "options": [("rem", True), ("px", False), ("pt", False)]},
            ]},
        },
        {
            "title": "Display and Positioning — Layout Control Room",
            "description": "Display, position and z-index.",
            "minutes": 15,
            "body": "Display: block, inline, inline-block, flex, grid, none. Position: static, relative, absolute, fixed, sticky. z-index controls stacking (positioned elements).",
            "video": {"title": "Display and position", "duration_seconds": 320, "captions_url": None},
            "code": {"language": "css", "starter": ".box {}", "solution": ".box {\n  position: sticky;\n  top: 0;\n  z-index: 10;\n}"},
            "exercise": {"title": "Sticky header", "instructions": "Make a header sticky.", "language": "css", "starter_code": ".header {}", "expected_output": "sticky", "requirements": ["position", "top"], "criteria": ["layout"]},
            "quiz": {"title": "Position", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "Sticky positioning is:", "type": "single", "explanation": "Hybrid relative/fixed.", "options": [("Hybrid relative/fixed", True), ("Absolute only", False), ("Static", False)]},
            ]},
        },
        {
            "title": "Animations and Transitions — Motion Studio",
            "description": "Transitions, transforms, keyframes and reduced motion.",
            "minutes": 15,
            "body": "Transitions animate property changes. Transforms: translate, scale, rotate. Keyframes define animations. Respect prefers-reduced-motion for accessibility.",
            "video": {"title": "Motion", "duration_seconds": 360, "captions_url": None},
            "code": {"language": "css", "starter": ".btn {}", "solution": ".btn {\n  transition: transform 0.2s;\n}\n.btn:hover {\n  transform: scale(1.05);\n}\n@media (prefers-reduced-motion: reduce) {\n  .btn { transition: none; }\n}"},
            "exercise": {"title": "Hover animation", "instructions": "Add transition and hover transform.", "language": "css", "starter_code": ".btn {}", "expected_output": "animation", "requirements": ["transition", "transform", "media"], "criteria": ["motion", "accessibility"]},
            "quiz": {"title": "Motion", "passing_score": 70, "xp_reward": 10, "questions": [
                {"prompt": "Respect motion preferences with:", "type": "single", "explanation": "prefers-reduced-motion.", "options": [("prefers-reduced-motion", True), ("color-scheme", False), ("contrast", False)]},
            ]},
        },
    ],
    "JavaScript Essentials": [
        {"title": "Meet JavaScript — Interaction Investigator", "description": "What JavaScript does in the browser.", "minutes": 12, "body": "JavaScript adds behaviour. It runs in the browser, manipulates the DOM, responds to events. Start in the console.", "video": {"title": "Meet JS", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "console.log('hi')", "solution": "console.log('Hello, MODO UP!')"}, "exercise": {"title": "First script", "instructions": "Log a greeting.", "language": "javascript", "starter_code": "console.log()", "expected_output": "greeting", "requirements": ["console.log"], "criteria": ["syntax"]}, "quiz": {"title": "JS intro", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "JS runs in:", "type": "single", "explanation": "The browser.", "options": [("Browser", True), ("Only server", False), ("Database", False)]}]}},
        {"title": "Conditional Statements — Decision Simulator", "description": "if, else, switch.", "minutes": 12, "body": "Use if/else to branch. switch for many cases. Ternary for simple choices.", "video": {"title": "Conditionals", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "if (x) {}", "solution": "if (age >= 18) { status = 'adult' } else { status = 'minor' }"}, "exercise": {"title": "Age check", "instructions": "Set status based on age.", "language": "javascript", "starter_code": "let status", "expected_output": "status", "requirements": ["if"], "criteria": ["logic"]}, "quiz": {"title": "Conditionals", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "Ternary uses:", "type": "single", "explanation": "? :", "options": [("? :", True), ("if then", False), ("switch", False)]}]}},
        {"title": "Logical Operators — Logic Gate Challenge", "description": "&&, ||, !.", "minutes": 12, "body": "Logical AND (&&), OR (||), NOT (!). Short-circuit evaluation. Combine conditions.", "video": {"title": "Logical ops", "duration_seconds": 280, "captions_url": None}, "code": {"language": "javascript", "starter": "a && b", "solution": "const ok = isLoggedIn && hasPermission;"}, "exercise": {"title": "Combine", "instructions": "Check login and permission.", "language": "javascript", "starter_code": "let ok", "expected_output": "boolean", "requirements": ["&&"], "criteria": ["logic"]}, "quiz": {"title": "Logic", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "!true is:", "type": "single", "explanation": "false.", "options": [("false", True), ("true", False), ("undefined", False)]}]}},
        {"title": "Loops — Repetition Controller", "description": "for, while, for...of.", "minutes": 12, "body": "Loops repeat code. for for counted, while for conditions, for...of for iterables. Avoid infinite loops.", "video": {"title": "Loops", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "for (let i=0;i<3;i++){}", "solution": "for (const item of items) { console.log(item) }"}, "exercise": {"title": "Sum array", "instructions": "Sum numbers with a loop.", "language": "javascript", "starter_code": "let sum=0", "expected_output": "sum", "requirements": ["for"], "criteria": ["iteration"]}, "quiz": {"title": "Loops", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "for...of iterates:", "type": "single", "explanation": "Values.", "options": [("Values", True), ("Indices", False), ("Keys", False)]}]}},
        {"title": "Array Methods — Data Processing Workshop", "description": "map, filter, reduce.", "minutes": 15, "body": "map transforms, filter selects, reduce accumulates. Chain them for data pipelines. Prefer immutable methods.", "video": {"title": "Array methods", "duration_seconds": 320, "captions_url": None}, "code": {"language": "javascript", "starter": "arr.map()", "solution": "const total = items.filter(x=>x.active).reduce((s,x)=>s+x.value,0)"}, "exercise": {"title": "Pipeline", "instructions": "Filter then map.", "language": "javascript", "starter_code": "const out", "expected_output": "array", "requirements": ["filter", "map"], "criteria": ["functional"]}, "quiz": {"title": "Arrays", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "map returns:", "type": "single", "explanation": "New array.", "options": [("New array", True), ("Mutates original", False), ("Number", False)]}]}},
        {"title": "Strings and Numbers — Data Transformation Lab", "description": "String/number methods and parsing.", "minutes": 12, "body": "Strings: slice, split, trim, replace. Numbers: parseInt, parseFloat, toFixed. Watch coercion.", "video": {"title": "Strings numbers", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "'a'.toUpperCase()", "solution": "const n = Number(str.trim());"}, "exercise": {"title": "Parse", "instructions": "Trim and parse a number.", "language": "javascript", "starter_code": "const n", "expected_output": "number", "requirements": ["trim", "Number"], "criteria": ["parsing"]}, "quiz": {"title": "Strings", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "' 5 '.trim() is:", "type": "single", "explanation": "'5'.", "options": [("'5'", True), ("' 5 '", False), ("5", False)]}]}},
        {"title": "Events — Event Response Mission", "description": "Event listeners and delegation.", "minutes": 12, "body": "addEventListener binds behaviour. Event object has target. Delegate for dynamic lists. Remove listeners to avoid leaks.", "video": {"title": "Events", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "btn.addEventListener", "solution": "btn.addEventListener('click', (e) => { e.preventDefault() })"}, "exercise": {"title": "Click handler", "instructions": "Add a click listener.", "language": "javascript", "starter_code": "btn", "expected_output": "handler", "requirements": ["addEventListener"], "criteria": ["events"]}, "quiz": {"title": "Events", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "preventDefault stops:", "type": "single", "explanation": "Default action.", "options": [("Default action", True), ("Propagation", False), ("Rendering", False)]}]}},
        {"title": "Forms and Validation — Form Security Inspector", "description": "Validate forms safely.", "minutes": 15, "body": "Validate on submit and on input. Use constraint validation. Never trust client input; validate server-side too.", "video": {"title": "Form validation", "duration_seconds": 320, "captions_url": None}, "code": {"language": "javascript", "starter": "form.addEventListener('submit',", "solution": "form.addEventListener('submit', (e) => { if (!input.value) { e.preventDefault(); show('Required') } })"}, "exercise": {"title": "Required field", "instructions": "Prevent submit if empty.", "language": "javascript", "starter_code": "form", "expected_output": "validation", "requirements": ["preventDefault"], "criteria": ["validation"]}, "quiz": {"title": "Forms", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "Client validation is:", "type": "single", "explanation": "UX only; server must validate.", "options": [("UX only", True), ("Sufficient security", False), ("Optional", False)]}]}},
        {"title": "JSON and Local Storage — Memory Vault", "description": "Persist data locally.", "minutes": 12, "body": "localStorage stores strings. JSON.stringify/parse for objects. Handle quota and parse errors.", "video": {"title": "Storage", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "localStorage.setItem", "solution": "localStorage.setItem('user', JSON.stringify(user)); const u = JSON.parse(localStorage.getItem('user'))"}, "exercise": {"title": "Save user", "instructions": "Store and read an object.", "language": "javascript", "starter_code": "const user", "expected_output": "object", "requirements": ["JSON.stringify", "localStorage"], "criteria": ["persistence"]}, "quiz": {"title": "Storage", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "localStorage values are:", "type": "single", "explanation": "Strings.", "options": [("Strings", True), ("Objects", False), ("Numbers", False)]}]}},
        {"title": "Asynchronous JavaScript — Time and Task Simulator", "description": "setTimeout, setInterval, async flow.", "minutes": 12, "body": "Async code runs later. setTimeout delays, setInterval repeats. Clear timers to avoid leaks.", "video": {"title": "Async basics", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "setTimeout", "solution": "const id = setTimeout(() => {}, 1000); clearTimeout(id)"}, "exercise": {"title": "Delayed log", "instructions": "Log after 1 second.", "language": "javascript", "starter_code": "setTimeout", "expected_output": "log", "requirements": ["setTimeout"], "criteria": ["async"]}, "quiz": {"title": "Async", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "clearTimeout prevents:", "type": "single", "explanation": "Execution.", "options": [("Execution", True), ("Parsing", False), ("Rendering", False)]}]}},
        {"title": "Fetch and APIs — Data Explorer", "description": "Fetch data from APIs.", "minutes": 15, "body": "fetch returns a Promise. Check res.ok. Parse JSON. Handle errors and loading state.", "video": {"title": "Fetch", "duration_seconds": 320, "captions_url": None}, "code": {"language": "javascript", "starter": "fetch(url)", "solution": "const res = await fetch(url); if (!res.ok) throw new Error('fail'); const data = await res.json()"}, "exercise": {"title": "Load users", "instructions": "Fetch and parse JSON.", "language": "javascript", "starter_code": "fetch", "expected_output": "data", "requirements": ["fetch", "json"], "criteria": ["network"]}, "quiz": {"title": "Fetch", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "res.ok is false when status:", "type": "single", "explanation": "Outside 200-299.", "options": [("Outside 200-299", True), ("Equals 200", False), ("Equals 0", False)]}]}},
        {"title": "Error Handling — Debugging Detective", "description": "try/catch and custom errors.", "minutes": 12, "body": "Wrap risky code in try/catch. Throw Error with messages. Use finally for cleanup.", "video": {"title": "Error handling", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "try {} catch(e){}", "solution": "try { risky() } catch (e) { console.error(e.message) } finally { cleanup() }"}, "exercise": {"title": "Safe parse", "instructions": "Wrap JSON.parse in try/catch.", "language": "javascript", "starter_code": "try", "expected_output": "no crash", "requirements": ["try", "catch"], "criteria": ["robustness"]}, "quiz": {"title": "Errors", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "finally runs:", "type": "single", "explanation": "Always.", "options": [("Always", True), ("Only on success", False), ("Only on error", False)]}]}},
        {"title": "Modern JavaScript Modules — Module Architect", "description": "import/export and module scope.", "minutes": 12, "body": "Modules scope variables. export named/default, import them. Use type=module in script tag.", "video": {"title": "Modules", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "export const x", "solution": "export function add(a,b){return a+b}\nimport { add } from './math.js'"}, "exercise": {"title": "Export util", "instructions": "Export a function.", "language": "javascript", "starter_code": "export", "expected_output": "exported", "requirements": ["export"], "criteria": ["modules"]}, "quiz": {"title": "Modules", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "Default export count per module:", "type": "single", "explanation": "One.", "options": [("One", True), ("Many", False), ("Zero", False)]}]}},
        {"title": "Debugging and Browser Developer Tools — Bug Hunter", "description": "Console, breakpoints, network.", "minutes": 12, "body": "Use console.log, debugger, breakpoints. Inspect DOM, network, storage. Read errors carefully.", "video": {"title": "DevTools", "duration_seconds": 300, "captions_url": None}, "code": {"language": "javascript", "starter": "debugger", "solution": "console.table(data); debugger;"}, "exercise": {"title": "Debug", "instructions": "Add a breakpoint.", "language": "javascript", "starter_code": "// code", "expected_output": "breakpoint", "requirements": ["debugger"], "criteria": ["debugging"]}, "quiz": {"title": "DevTools", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "console.table shows:", "type": "single", "explanation": "Tabular data.", "options": [("Tabular data", True), ("Only strings", False), ("Errors", False)]}]}},
        {"title": "Integration Practice — Application Engineer", "description": "Combine skills into a small app.", "minutes": 20, "body": "Build a small app combining DOM, events, fetch and storage. Plan state, render, handle errors.", "video": {"title": "Integration", "duration_seconds": 420, "captions_url": None}, "code": {"language": "javascript", "starter": "// app", "solution": "// state + render + events"}, "exercise": {"title": "Mini app", "instructions": "Build a counter with persistence.", "language": "javascript", "starter_code": "let count=0", "expected_output": "counter", "requirements": ["localStorage", "events"], "criteria": ["integration"]}, "quiz": {"title": "Integration", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "State should be:", "type": "single", "explanation": "Single source of truth.", "options": [("Single source of truth", True), ("Duplicated", False), ("Global mutable", False)]}]}},
    ],
    "Modern Frontend — React and Tools": [
        {"title": "Meet React — Application Anatomy", "description": "What React is and how it renders.", "minutes": 12, "body": "React builds UI from components. It renders a virtual DOM and updates efficiently. Start with createRoot.", "video": {"title": "Meet React", "duration_seconds": 300, "captions_url": None}, "code": {"language": "jsx", "starter": "ReactDOM.createRoot", "solution": "import { createRoot } from 'react-dom/client'; createRoot(root).render(<App />)"}, "exercise": {"title": "Render app", "instructions": "Render a component.", "language": "jsx", "starter_code": "createRoot", "expected_output": "rendered", "requirements": ["createRoot", "render"], "criteria": ["react"]}, "quiz": {"title": "React intro", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "React renders:", "type": "single", "explanation": "Components to DOM.", "options": [("Components to DOM", True), ("HTML files", False), ("CSS", False)]}]}},
        {"title": "JSX — Markup Transformer", "description": "JSX syntax and rules.", "minutes": 12, "body": "JSX looks like HTML in JS. Use className, camelCase props, single root, expressions in braces.", "video": {"title": "JSX", "duration_seconds": 300, "captions_url": None}, "code": {"language": "jsx", "starter": "<div></div>", "solution": "const el = <h1 className=\"title\">{name}</h1>"}, "exercise": {"title": "JSX element", "instructions": "Create an element with expression.", "language": "jsx", "starter_code": "const el", "expected_output": "element", "requirements": ["className", "{}"], "criteria": ["jsx"]}, "quiz": {"title": "JSX", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "Attribute for class in JSX:", "type": "single", "explanation": "className.", "options": [("className", True), ("class", False), ("css", False)]}]}},
        {"title": "Props — Component Communication", "description": "Pass data via props.", "minutes": 12, "body": "Props are read-only inputs. Destructure them. Use PropTypes or TS for safety.", "video": {"title": "Props", "duration_seconds": 300, "captions_url": None}, "code": {"language": "jsx", "starter": "function C(props){}", "solution": "function Greeting({ name }) { return <h1>Hi {name}</h1> }"}, "exercise": {"title": "Props component", "instructions": "Accept and render a prop.", "language": "jsx", "starter_code": "function C", "expected_output": "prop rendered", "requirements": ["props"], "criteria": ["components"]}, "quiz": {"title": "Props", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "Props are:", "type": "single", "explanation": "Read-only.", "options": [("Read-only", True), ("Mutable state", False), ("Global", False)]}]}},
        {"title": "Events and Forms — Action Centre", "description": "Handle events and forms in React.", "minutes": 15, "body": "Use onChange, onSubmit. Controlled components store value in state. Prevent default.", "video": {"title": "Events forms", "duration_seconds": 320, "captions_url": None}, "code": {"language": "jsx", "starter": "<input onChange", "solution": "const [value, setValue] = useState(''); <input value={value} onChange={e=>setValue(e.target.value)} />"}, "exercise": {"title": "Controlled input", "instructions": "Bind input to state.", "language": "jsx", "starter_code": "const [v,setV]", "expected_output": "controlled", "requirements": ["useState", "value", "onChange"], "criteria": ["forms"]}, "quiz": {"title": "Forms", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "Controlled component value comes from:", "type": "single", "explanation": "State.", "options": [("State", True), ("DOM", False), ("Props only", False)]}]}},
        {"title": "Conditional Rendering and Lists — Dynamic Interface Builder", "description": "Render conditionally and list data.", "minutes": 12, "body": "Use &&, ternary, or early return. Map arrays to elements with stable keys.", "video": {"title": "Conditional lists", "duration_seconds": 300, "captions_url": None}, "code": {"language": "jsx", "starter": "items.map", "solution": "{show && <Panel />}\n{items.map(i => <li key={i.id}>{i.name}</li>)}"}, "exercise": {"title": "List render", "instructions": "Render a list with keys.", "language": "jsx", "starter_code": "items.map", "expected_output": "list", "requirements": ["map", "key"], "criteria": ["rendering"]}, "quiz": {"title": "Lists", "passing_score": 70, "xp_reward": 10, "questions": [{"prompt": "List items need:", "type": "single", "explanation": "Stable keys.", "options": [("Stable keys", True), ("Index always", False), ("No keys", False)]}]}},
    ],
}

