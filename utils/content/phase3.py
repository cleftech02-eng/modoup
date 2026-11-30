"""Phase 3 — JavaScript Fundamentals (lessons 21–30, examination, project)."""

MODULE = {
    "title": "Phase 3 — JavaScript Fundamentals",
    "description": (
        "Make pages think and react: values, logic, functions, collections, the "
        "DOM and live data from APIs."
    ),
    "lessons": [
        {
            "title": "Introduction to JavaScript",
            "description": "Add behaviour to a page and see code run.",
            "minutes": 25,
            "intro": (
                "HTML is the skeleton and CSS is the look. JavaScript is what "
                "makes a page respond when you click, type or scroll."
            ),
            "objectives": [
                "Link a script to an HTML page",
                "Read the browser console",
                "Explain what JavaScript can and cannot do",
                "Run and debug a first script",
            ],
            "why": (
                "Every interactive feature you have used — filters, carts, "
                "notifications — is JavaScript. It is the only programming language "
                "browsers run natively."
            ),
            "explanation": (
                "Add `<script src=\"app.js\" defer></script>` before `</body>`. "
                "`defer` waits until the HTML is parsed, so your script can find "
                "elements.\n\n"
                "JavaScript runs in a sandbox: it can read and change the page and "
                "make network requests, but it cannot read your files or start "
                "programs. That is why it is safe to run any website's code.\n\n"
                "Use `console.log()` and the console to inspect values. The console "
                "is your main debugging tool from day one."
            ),
            "analogy": (
                "HTML is a robot's body, CSS is its paint, JavaScript is its brain: "
                "it decides what happens next."
            ),
            "terminology": [
                ("Script", "A JavaScript file or block."),
                ("Console", "Where logs and errors appear."),
                ("defer", "Runs the script after HTML parsing."),
                ("Statement", "One instruction, usually ending with `;`."),
            ],
            "code": {
                "title": "First script",
                "language": "javascript",
                "code": """const greeting = "Hello, MODO-UP!";
console.log(greeting);

const button = document.querySelector("#start");
button.addEventListener("click", () => {
  alert("You clicked the button!");
});""",
                "output": "A log in the console and an alert when the button is clicked.",
                "explanation": (
                    "`querySelector` finds the element by its CSS selector, and "
                    "`addEventListener` says what to do when it is clicked."
                ),
            },
            "walkthrough": [
                "Create `app.js` beside your HTML.",
                "Link it with `defer`.",
                "Log a message and open the console.",
                "Select an element and log it.",
                "Add a click listener.",
            ],
            "activity": (
                "Open the console on any website and type `document.title`. Then "
                "change it with `document.title = 'Mine'`."
            ),
            "exercise": {
                "title": "Button counter",
                "instructions": "Add a button that logs how many times it has been clicked.",
                "requirements": "Paste the script and the console output after three clicks.",
                "criteria": [
                    "Script linked with defer",
                    "Listener attached correctly",
                    "Count increments correctly",
                ],
            },
            "quiz": [
                {
                    "prompt": "What does `defer` do?",
                    "options": [("Runs the script after HTML is parsed", True), ("Delays the network", False), ("Disables the script", False), ("Loads CSS", False)],
                    "explanation": "It prevents looking for elements too early.",
                },
                {
                    "prompt": "Where do `console.log` messages appear?",
                    "options": [("The browser console", True), ("The page heading", False), ("The server log", False), ("The address bar", False)],
                    "explanation": "DevTools → Console.",
                },
                {
                    "prompt": "Can page JavaScript read files on the visitor's computer?",
                    "options": [("No, it runs sandboxed", True), ("Yes, always", False), ("Only images", False), ("Only on Windows", False)],
                    "explanation": "The browser isolates page scripts.",
                },
            ],
            "recap": "JavaScript adds behaviour and runs sandboxed in the browser.",
            "takeaways": [
                "Link scripts with defer",
                "The console is your debugger",
                "Sandbox protects the user",
            ],
        },
        {
            "title": "Variables and Data Types",
            "description": "Store values and know what kind they are.",
            "minutes": 25,
            "intro": (
                "A variable is a labelled box for a value. Choosing the right kind "
                "of box prevents a surprising number of bugs."
            ),
            "objectives": [
                "Declare with const and let",
                "Name the primitive types",
                "Convert between types explicitly",
                "Avoid the traps of coercion",
            ],
            "why": (
                "`\"5\" + 1` being `\"51\"` has confused every beginner. Knowing types "
                "turns that surprise into an expected result."
            ),
            "explanation": (
                "Use `const` by default and `let` only when reassigning. `var` is "
                "function-scoped and best avoided.\n\n"
                "Primitives: string, number, boolean, null, undefined, symbol, "
                "bigint. Arrays and objects are objects.\n\n"
                "Convert explicitly with `Number()`, `String()` and `Boolean()`. "
                "Use `===` so type and value must both match."
            ),
            "analogy": (
                "A variable is a labelled jar. A jar for water should not be filled "
                "with sand — types keep contents predictable."
            ),
            "terminology": [
                ("const", "A binding that cannot be reassigned."),
                ("let", "A binding that can be reassigned."),
                ("undefined", "A declared variable with no value."),
                ("Coercion", "Automatic type conversion."),
            ],
            "code": {
                "title": "Explicit is predictable",
                "language": "javascript",
                "code": """const raw = "42";
const asNumber = Number(raw);

console.log(asNumber + 1); // 43
console.log(raw + 1);      // "421"
console.log(0 == "");      // true  (coercion)
console.log(0 === "");     // false (strict)""",
                "output": "43, then \"421\", then true, then false.",
                "explanation": "`Number()` makes the conversion visible in the code.",
            },
            "walkthrough": [
                "Declare values with const.",
                "Log `typeof` each one.",
                "Convert a string to a number explicitly.",
                "Compare with == and === and note the difference.",
                "Switch to let only where reassignment is needed.",
            ],
            "activity": (
                "Predict the output of `\"10\" * 2`, `\"10\" + 2` and `Number(\"10\") + 2` "
                "before running them."
            ),
            "exercise": {
                "title": "Fix the types",
                "instructions": "Rewrite a snippet so a total is numeric and comparisons use ===",
                "requirements": "Paste the corrected code and explain each change.",
                "criteria": [
                    "Explicit conversion used",
                    "Strict equality used",
                    "Output is 15, not \"105\"",
                ],
            },
            "quiz": [
                {
                    "prompt": "What is `\"5\" + 1`?",
                    "options": [("\"51\"", True), ("6", False), ("NaN", False), ("Throws", False)],
                    "explanation": "`+` with a string concatenates.",
                },
                {
                    "prompt": "Which declaration should be the default?",
                    "options": [("const", True), ("var", False), ("let", False), ("global", False)],
                    "explanation": "Use let only when reassigning.",
                },
                {
                    "prompt": "What is the type of `null`?",
                    "options": [("\"object\" (a historical quirk)", True), ("\"null\"", False), ("\"undefined\"", False), ("\"boolean\"", False)],
                    "explanation": "`typeof null` returns \"object\" for legacy reasons.",
                },
            ],
            "recap": "Choose const or let deliberately and convert types explicitly.",
            "takeaways": [
                "const by default",
                "=== avoids coercion surprises",
                "Convert with Number/String/Boolean",
            ],
        },
        {
            "title": "Operators and Conditions",
            "description": "Make decisions with comparisons and logic.",
            "minutes": 25,
            "intro": (
                "Every interactive feature is a decision: if the cart is empty, show "
                "a message; if the score passes 70, unlock the next phase."
            ),
            "objectives": [
                "Use arithmetic, comparison and logical operators",
                "Write if / else if / else",
                "Know the falsy values",
                "Use the ternary and nullish operators",
            ],
            "why": (
                "Conditions are how programs react differently to different data. "
                "Getting them wrong is how features quietly break."
            ),
            "explanation": (
                "Comparisons return booleans. Combine them with `&&` (and), `||` "
                "(or) and `!` (not).\n\n"
                "Falsy values are `false`, `0`, `\"\"`, `null`, `undefined` and `NaN`. "
                "Everything else is truthy — including `\"0\"` and `[]`.\n\n"
                "`if / else if / else` handles branches. The ternary `a ? b : c` is "
                "shorter for a single choice. `??` falls back only when the left side "
                "is null or undefined, which is often what you actually want."
            ),
            "analogy": (
                "A condition is a bouncer at a door: a rule, a check, and two "
                "possible outcomes."
            ),
            "terminology": [
                ("Truthy", "A value treated as true in a condition."),
                ("Ternary", "condition ? a : b."),
                ("Optional chaining", "`?.` stops on null or undefined."),
                ("Nullish coalescing", "`??` falls back on null or undefined only."),
            ],
            "code": {
                "title": "Grading logic",
                "language": "javascript",
                "code": """const percentage = 76;

if (percentage >= 90) {
  console.log("Excellent");
} else if (percentage >= 70) {
  console.log("Passed");
} else {
  console.log("Try again");
}

const label = percentage >= 70 ? "pass" : "fail";
const name = user?.profile?.name ?? "Guest";""",
                "output": "\"Passed\" and \"pass\".",
                "explanation": "Check the highest threshold first, or every score passes the lower branch.",
            },
            "walkthrough": [
                "List the possible cases in order.",
                "Check the strictest condition first.",
                "Use === for comparisons.",
                "Add a final else for the fallback.",
                "Test boundary values such as 69, 70 and 71.",
            ],
            "activity": (
                "Write the condition for a 70% pass mark and test 69.9, 70 and 100."
            ),
            "exercise": {
                "title": "Access rules",
                "instructions": "Write logic that allows a student in only if the phase is unlocked and their score is at least 70.",
                "requirements": "Paste the code and the test values you tried.",
                "criteria": [
                    "Both conditions checked",
                    "Boundary 70 passes",
                    "Clear messages per case",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which value is falsy?",
                    "options": [("0", True), ("\"0\"", False), ("[]", False), ("{}", False)],
                    "explanation": "Zero and the empty string are falsy; \"0\" is not.",
                },
                {
                    "prompt": "What does `??` fall back on?",
                    "options": [("null or undefined", True), ("Any falsy value", False), ("Empty strings only", False), ("Zero", False)],
                    "explanation": "It is stricter than `||`.",
                },
                {
                    "prompt": "Why check the highest threshold first?",
                    "options": [("Later branches would never be reached", True), ("It runs faster", False), ("Syntax requires it", False), ("It avoids NaN", False)],
                    "explanation": "Order of conditions changes the result.",
                },
            ],
            "recap": "Conditions branch your program; order and strictness matter.",
            "takeaways": [
                "Strictest condition first",
                "Know the falsy values",
                "?? is not ||",
            ],
        },
        {
            "title": "Loops",
            "description": "Repeat work without repeating code.",
            "minutes": 25,
            "intro": (
                "Ten cards, a hundred rows, a thousand log entries: loops let one "
                "block of code handle them all."
            ),
            "objectives": [
                "Use for, for...of and while",
                "Stop a loop with break and skip with continue",
                "Avoid infinite loops",
                "Choose the right loop for the data",
            ],
            "why": (
                "Rendering lists and processing data are loop work. A wrong "
                "condition can freeze the whole page."
            ),
            "explanation": (
                "`for` is best for counting: `for (let i = 0; i < 5; i++)`. "
                "`for...of` walks array values directly, which is usually what you "
                "want. `while` repeats until a condition turns false.\n\n"
                "`break` exits early; `continue` skips to the next iteration.\n\n"
                "An infinite loop happens when the condition never becomes false. "
                "Always change the variable the condition depends on."
            ),
            "analogy": (
                "A loop is a coach's drill: repeat the same action for each player "
                "on the list, then stop."
            ),
            "terminology": [
                ("Iteration", "One pass through the loop body."),
                ("Index", "The position in a sequence."),
                ("break", "Exit the loop now."),
                ("continue", "Skip to the next iteration."),
            ],
            "code": {
                "title": "Three useful loops",
                "language": "javascript",
                "code": """for (let i = 1; i <= 3; i++) {
  console.log(`Round ${i}`);
}

const skills = ["HTML", "CSS", "JavaScript"];
for (const skill of skills) {
  console.log(skill);
}

let attempts = 0;
while (attempts < 3) {
  attempts++;
}
console.log(attempts); // 3""",
                "output": "Three rounds, three skills, then 3.",
                "explanation": "`for...of` avoids index arithmetic and off-by-one errors.",
            },
            "walkthrough": [
                "Decide whether you are counting or walking a collection.",
                "Use for for counts, for...of for values.",
                "Put the changing condition in the loop header.",
                "Log inside the loop while testing.",
                "Check the final value after the loop.",
            ],
            "activity": (
                "Print the numbers 1–20, but skip multiples of 3. Then print only "
                "the first multiple of 7."
            ),
            "exercise": {
                "title": "FizzBuzz mini",
                "instructions": "Print 1–30, replacing multiples of 3 with Fizz, 5 with Buzz and both with FizzBuzz.",
                "requirements": "Paste the code and the first ten output lines.",
                "criteria": [
                    "Uses a single loop",
                    "Both conditions checked",
                    "Output is correct at 15 and 30",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which loop walks array values directly?",
                    "options": [("for...of", True), ("for...in", False), ("while", False), ("do...while", False)],
                    "explanation": "`for...in` walks keys, not values.",
                },
                {
                    "prompt": "What does `continue` do?",
                    "options": [("Skips to the next iteration", True), ("Exits the loop", False), ("Restarts the loop", False), ("Pauses the loop", False)],
                    "explanation": "`break` is the one that exits.",
                },
                {
                    "prompt": "What causes an infinite loop?",
                    "options": [("A condition that never becomes false", True), ("Using const", False), ("Logging inside", False), ("Nested loops", False)],
                    "explanation": "The exit condition is never reached.",
                },
            ],
            "recap": "Loops repeat work; choose the form that matches the data.",
            "takeaways": [
                "for for counts, for...of for values",
                "break exits, continue skips",
                "Always move towards the exit condition",
            ],
        },
        {
            "title": "Functions",
            "description": "Package logic so it can be reused and tested.",
            "minutes": 30,
            "intro": (
                "A function is a named machine: give it inputs, get an output. Once "
                "written, you never think about its internals again."
            ),
            "objectives": [
                "Declare and call functions",
                "Use parameters and return values",
                "Understand scope and closures",
                "Write small single-purpose functions",
            ],
            "why": (
                "Duplicated logic drifts apart and breaks. Functions keep one copy "
                "of the truth."
            ),
            "explanation": (
                "`function add(a, b) { return a + b; }` and `const add = (a, b) => a + b;` "
                "do the same thing. Arrow functions do not get their own `this`.\n\n"
                "A function without `return` gives `undefined`. Default parameters "
                "(`b = 0`) keep calls simple.\n\n"
                "A closure is a function that keeps access to the scope where it "
                "was created — that is how private state and caches work."
            ),
            "analogy": (
                "A function is a coffee machine: beans in, coffee out. You do not "
                "need to know its wiring to use it."
            ),
            "terminology": [
                ("Parameter", "A named input in the definition."),
                ("Argument", "The value passed in a call."),
                ("Return", "The value handed back."),
                ("Closure", "A function remembering its creation scope."),
            ],
            "code": {
                "title": "A reusable function",
                "language": "javascript",
                "code": """function percentage(score, total) {
  if (total === 0) return 0;
  return Math.round((score / total) * 100);
}

const passed = (value, needed = 70) => value >= needed;

console.log(percentage(18, 20)); // 90
console.log(passed(90));         // true""",
                "output": "90 and true.",
                "explanation": "The guard for `total === 0` prevents a division by zero.",
            },
            "walkthrough": [
                "Name the function after what it returns.",
                "List the inputs it truly needs.",
                "Handle the edge case first.",
                "Return a value instead of logging.",
                "Call it with three different inputs.",
            ],
            "activity": (
                "Write `formatXp(1200)` that returns `\"1,200 XP\"`. Then reuse it in "
                "two places."
            ),
            "exercise": {
                "title": "Grade calculator",
                "instructions": "Write `grade(score, total)` returning a letter and a pass flag.",
                "requirements": "Paste the function and its output for 0, 50, 70 and 100%.",
                "criteria": [
                    "Handles total = 0",
                    "Returns instead of logging",
                    "Boundary 70 passes",
                ],
            },
            "quiz": [
                {
                    "prompt": "What does a function without `return` produce?",
                    "options": [("undefined", True), ("null", False), ("0", False), ("An error", False)],
                    "explanation": "No return means undefined.",
                },
                {
                    "prompt": "A closure is…",
                    "options": [("A function that keeps access to its creation scope", True), ("A loop", False), ("An async function", False), ("A class", False)],
                    "explanation": "It captures the variables it needs.",
                },
                {
                    "prompt": "Why prefer small functions?",
                    "options": [("Easier to read, reuse and test", True), ("They run faster", False), ("They avoid parameters", False), ("They enable CSS", False)],
                    "explanation": "One job per function.",
                },
            ],
            "recap": "Functions turn repeated logic into one reusable unit.",
            "takeaways": [
                "Return values, do not just log",
                "Defaults simplify calls",
                "Guard edge cases first",
            ],
        },
        {
            "title": "Arrays and Objects",
            "description": "Store collections and transform them safely.",
            "minutes": 30,
            "intro": (
                "Real data is lists of things with fields: users, lessons, scores. "
                "Arrays and objects are how JavaScript holds that shape."
            ),
            "objectives": [
                "Create and read arrays and objects",
                "Use map, filter, find and reduce",
                "Destructure and spread",
                "Avoid mutating shared data",
            ],
            "why": (
                "Rendering lists and calculating totals is most of frontend work, "
                "and the array methods do it in one readable line each."
            ),
            "explanation": (
                "`map` transforms, `filter` selects, `find` returns the first match, "
                "`reduce` folds to one value. All except some `reduce` cases return "
                "new values.\n\n"
                "Objects hold named fields. Destructure to pull them out: "
                "`const { name, xp } = player;`. Spread to copy: "
                "`{ ...player, xp: player.xp + 10 }`.\n\n"
                "Do not mutate an array that a component still uses; create a new "
                "one. That rule prevents most state bugs."
            ),
            "analogy": (
                "An array is a queue of players; an object is one player's profile "
                "card."
            ),
            "terminology": [
                ("map", "Transforms every item."),
                ("filter", "Keeps items that pass a test."),
                ("reduce", "Combines items into one value."),
                ("Spread", "Copies items or fields into a new structure."),
            ],
            "code": {
                "title": "A data pipeline",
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

const top = [...players].sort((a, b) => b.xp - a.xp)[0];""",
                "output": "[\"Ada\", \"Linus\"], 590, and Ada's record.",
                "explanation": (
                    "Sorting mutates, so spread a copy first — `[...players]`."
                ),
            },
            "walkthrough": [
                "Model one item as an object.",
                "Put items in an array.",
                "Filter what you need.",
                "Map to the shape you want to display.",
                "Reduce for totals.",
            ],
            "activity": (
                "Build a leaderboard of the top two active players, each with a "
                "rank, without mutating the original array."
            ),
            "exercise": {
                "title": "Leaderboard function",
                "instructions": "Return the top three active players sorted by XP with rank numbers.",
                "requirements": "Paste the function and a sample input/output pair.",
                "criteria": [
                    "Inactive players excluded",
                    "Sorted descending",
                    "Original array unchanged",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which method selects items?",
                    "options": [("filter", True), ("map", False), ("reduce", False), ("forEach", False)],
                    "explanation": "`filter` keeps items whose test passes.",
                },
                {
                    "prompt": "What does `reduce` need?",
                    "options": [("An accumulator and an initial value", True), ("Two arrays", False), ("A sort function", False), ("DOM nodes", False)],
                    "explanation": "The accumulator carries the running result.",
                },
                {
                    "prompt": "Which call mutates the array?",
                    "options": [("sort", True), ("map", False), ("filter", False), ("slice", False)],
                    "explanation": "`sort` and `reverse` mutate in place.",
                },
            ],
            "recap": "Array methods transform data without loops or mutation.",
            "takeaways": [
                "map/filter/reduce cover most needs",
                "Spread before sorting",
                "Destructure for readability",
            ],
        },
        {
            "title": "DOM Manipulation",
            "description": "Read and change the page from code.",
            "minutes": 30,
            "intro": (
                "The DOM is the live page. JavaScript can read it, change it and "
                "add to it — which is how single-page apps work."
            ),
            "objectives": [
                "Select elements with querySelector",
                "Change text, classes and attributes",
                "Create and insert elements",
                "Avoid unsafe innerHTML with user data",
            ],
            "why": (
                "Every interactive interface is the DOM being updated in response "
                "to data or input."
            ),
            "explanation": (
                "`document.querySelector('.card')` returns the first match; "
                "`querySelectorAll` returns a static list. Convert it with "
                "`Array.from` when you need array methods.\n\n"
                "Change text with `textContent`, classes with `classList.add/remove/"
                "toggle`, and attributes with `setAttribute` or `dataset`.\n\n"
                "Never insert user input with `innerHTML`: it can inject markup and "
                "scripts. Build elements with `createElement` and append them."
            ),
            "analogy": (
                "The DOM is a theatre stage. JavaScript is the stage crew moving "
                "props while the audience watches."
            ),
            "terminology": [
                ("Node", "Any element or text in the DOM."),
                ("classList", "Adds, removes or toggles classes."),
                ("dataset", "Reads data-* attributes."),
                ("innerHTML", "Parses a string as markup — risky with user data."),
            ],
            "image": {
                "file": "js-execution.svg",
                "alt": "Diagram of JavaScript execution: script loads, runs, updates the DOM, and the browser repaints.",
                "caption": "Code changes the DOM; the browser repaints the result.",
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
                "output": "Three list items with data-status=\"todo\".",
                "explanation": "`textContent` cannot inject markup, so the text stays text.",
            },
            "walkthrough": [
                "Select the container once.",
                "Create an element per item.",
                "Set text with textContent.",
                "Add attributes with dataset.",
                "Append, then style through a class.",
            ],
            "activity": (
                "Render the same list with innerHTML and then with createElement. "
                "Try a task containing `<b>hi</b>` in both."
            ),
            "exercise": {
                "title": "Task list renderer",
                "instructions": "Render an array of tasks, marking done items with a class, using DOM APIs.",
                "requirements": "Paste the code and explain why innerHTML is risky.",
                "criteria": [
                    "createElement used",
                    "textContent for text",
                    "Class toggled, not inline style",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which is safe for user text?",
                    "options": [("textContent", True), ("innerHTML", False), ("outerHTML", False), ("insertAdjacentHTML", False)],
                    "explanation": "It cannot introduce markup.",
                },
                {
                    "prompt": "What does `querySelectorAll` return?",
                    "options": [("A static NodeList", True), ("A live HTMLCollection", False), ("An array", False), ("One element", False)],
                    "explanation": "Wrap with Array.from for array methods.",
                },
                {
                    "prompt": "How do you read `data-status`?",
                    "options": [("element.dataset.status", True), ("element.status", False), ("element.data.status", False), ("element.getAttribute(\"status\")", False)],
                    "explanation": "data-* becomes dataset.*",
                },
            ],
            "recap": "Select, create and update DOM nodes without injecting markup.",
            "takeaways": [
                "textContent for user data",
                "classList for state",
                "dataset reads data attributes",
            ],
        },
        {
            "title": "Events and Interactions",
            "description": "Respond to clicks, typing and submits correctly.",
            "minutes": 30,
            "intro": (
                "An event is the browser telling you something happened. Your job is "
                "to listen for the right one and update the page in response."
            ),
            "objectives": [
                "Attach and remove listeners",
                "Understand bubbling and delegation",
                "Prevent default behaviour",
                "Debounce expensive handlers",
            ],
            "why": (
                "Event bugs are the most visible kind: a form reloads the page, a "
                "click fires twice, or a filter runs on every keystroke."
            ),
            "explanation": (
                "`addEventListener('click', handler)` attaches. Events bubble from "
                "the target up through ancestors, which is why one listener on a "
                "list can handle every item — that is **delegation**.\n\n"
                "`preventDefault()` stops the browser's built-in action, such as a "
                "form submitting and reloading.\n\n"
                "Debounce handlers that do expensive work, like filtering a long "
                "list on every keystroke."
            ),
            "analogy": (
                "Delegation is a receptionist: instead of every employee having a "
                "phone, one person takes all calls and forwards them."
            ),
            "terminology": [
                ("Listener", "A function run on an event."),
                ("Bubbling", "Events travelling up to ancestors."),
                ("Delegation", "One listener for many children."),
                ("Debounce", "Waiting before running a handler."),
            ],
            "code": {
                "title": "Delegated clicks",
                "language": "javascript",
                "code": """const list = document.querySelector("#tasks");

list.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-id]");
  if (!button) return;

  button.classList.toggle("done");
});

document.querySelector("form").addEventListener("submit", (event) => {
  event.preventDefault();
  // handle the data yourself
});""",
                "output": "Clicking any task button toggles it; submitting never reloads.",
                "explanation": (
                    "`closest` finds the button even when the click lands on its "
                    "text, and the guard ignores clicks elsewhere."
                ),
            },
            "walkthrough": [
                "Choose the event that matches the interaction.",
                "Attach to a stable parent when items come and go.",
                "Guard against clicks you do not care about.",
                "Call preventDefault for forms you handle.",
                "Remove listeners when the element disappears.",
            ],
            "activity": (
                "Add a form that logs its values and never reloads. Then remove "
                "preventDefault and watch what happens."
            ),
            "exercise": {
                "title": "Interactive task list",
                "instructions": "Add, complete and delete tasks with delegated events and no page reload.",
                "requirements": "Paste the script and describe the event flow.",
                "criteria": [
                    "Delegation used",
                    "preventDefault on submit",
                    "No duplicate listeners",
                ],
            },
            "quiz": [
                {
                    "prompt": "What stops a form from reloading?",
                    "options": [("event.preventDefault()", True), ("return true", False), ("event.stopPropagation()", False), ("submit=\"false\"", False)],
                    "explanation": "stopPropagation only stops bubbling.",
                },
                {
                    "prompt": "Event delegation relies on…",
                    "options": [("Bubbling to a shared parent", True), ("Inline handlers", False), ("CSS selectors", False), ("Local storage", False)],
                    "explanation": "One parent listener serves many children.",
                },
                {
                    "prompt": "Why debounce a search input?",
                    "options": [("To avoid work on every keystroke", True), ("To clear the field", False), ("To block typing", False), ("To reload the page", False)],
                    "explanation": "It limits handler runs.",
                },
            ],
            "recap": "Listen for the right event, delegate, and control defaults.",
            "takeaways": [
                "Delegation handles dynamic lists",
                "preventDefault for handled forms",
                "Debounce expensive input handlers",
            ],
        },
        {
            "title": "Working with APIs and JSON",
            "description": "Load live data and handle every outcome.",
            "minutes": 30,
            "intro": (
                "Your page does not have to own its data. APIs let it ask another "
                "service for exactly what it needs."
            ),
            "objectives": [
                "Read JSON into JavaScript objects",
                "Fetch data with async/await",
                "Check response.ok and handle errors",
                "Show loading and error states",
            ],
            "why": (
                "Almost every real app talks to an API. Ignoring failures is how a "
                "page ends up blank with no explanation."
            ),
            "explanation": (
                "JSON is text that looks like JavaScript objects. `response.json()` "
                "parses it.\n\n"
                "`fetch` returns a promise. It rejects on network failure but not on "
                "HTTP errors, so check `response.ok` yourself.\n\n"
                "Always handle three states: loading, success and failure. An "
                "AbortController cancels a request that is no longer needed, such as "
                "a filter the user has changed."
            ),
            "analogy": (
                "An API is a restaurant menu: you order in a fixed format and get "
                "back a predictable dish — or a clear error if it is unavailable."
            ),
            "terminology": [
                ("Endpoint", "A URL that returns data."),
                ("JSON", "A text format for structured data."),
                ("Promise", "A value that arrives later."),
                ("AbortController", "Cancels an in-flight request."),
            ],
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
                "output": "The lesson title, or a clear logged error.",
                "explanation": "`response.ok` is the check fetch does not make for you.",
            },
            "walkthrough": [
                "Find the endpoint and read one example response.",
                "Fetch it and check response.ok.",
                "Parse JSON and log the shape.",
                "Render loading while waiting.",
                "Render a message on failure.",
            ],
            "activity": (
                "Call a public API, log the JSON, then render three fields from it "
                "on the page."
            ),
            "exercise": {
                "title": "Data loader",
                "instructions": "Fetch a list, render it, and show loading and error states.",
                "requirements": "Paste the code and describe what happens when the request fails.",
                "criteria": [
                    "response.ok checked",
                    "try/catch used",
                    "All three states visible",
                ],
            },
            "quiz": [
                {
                    "prompt": "Does `fetch` reject on a 404?",
                    "options": [("No, check response.ok", True), ("Yes, always", False), ("Only on 500", False), ("Only in React", False)],
                    "explanation": "It rejects on network failure only.",
                },
                {
                    "prompt": "What does `response.json()` return?",
                    "options": [("A promise of parsed data", True), ("A string", False), ("A DOM node", False), ("A number", False)],
                    "explanation": "It is asynchronous.",
                },
                {
                    "prompt": "Why show a loading state?",
                    "options": [("The network takes time and users need feedback", True), ("It caches data", False), ("It validates JSON", False), ("It avoids CORS", False)],
                    "explanation": "Silence looks broken.",
                },
            ],
            "recap": "Fetch data, check the response, and always render every state.",
            "takeaways": [
                "JSON is text parsed into objects",
                "Check response.ok",
                "Loading, success and error states",
            ],
        },
        {
            "title": "Building an Interactive JavaScript Project",
            "description": "Ship a state-driven app with real behaviour.",
            "minutes": 30,
            "intro": (
                "Everything so far was a technique. This is the combination: state "
                "in one place, render from it, handle events, persist the result."
            ),
            "objectives": [
                "Model application state",
                "Render the UI from state",
                "Persist data with localStorage",
                "Test edge cases before shipping",
            ],
            "why": (
                "State-first thinking is the single biggest step from writing "
                "snippets to building applications."
            ),
            "explanation": (
                "Keep one `state` object: items, filter, maybe an id counter. Every "
                "event changes state, then calls `render()`. Nothing else touches "
                "the DOM.\n\n"
                "Persist with `localStorage.setItem('key', JSON.stringify(state))` "
                "and read it back on load, with a fallback when it is missing or "
                "corrupt.\n\n"
                "Test the boring cases: empty list, one item, deleting the last "
                "item, reloading mid-task."
            ),
            "analogy": (
                "State is the scoreboard; the screen is just a projection of it. "
                "Update the scoreboard and re-project — never paint the score by hand."
            ),
            "terminology": [
                ("State", "The data that determines what the UI shows."),
                ("Render", "Rebuilding the UI from state."),
                ("localStorage", "Small key/value storage that survives reloads."),
                ("Edge case", "An unusual input that breaks naive code."),
            ],
            "code": {
                "title": "State first",
                "language": "javascript",
                "code": """const state = {
  tasks: [{ id: 1, text: "Learn DOM", done: false }],
  filter: "all",
};

function visibleTasks() {
  return state.tasks.filter((task) =>
    state.filter === "all"
      ? true
      : state.filter === "done"
        ? task.done
        : !task.done
  );
}

function render() {
  // build the list from visibleTasks()
  localStorage.setItem("tasks", JSON.stringify(state.tasks));
}""",
                "output": "One render function driven entirely by state.",
                "explanation": "Filtering is derived, never stored twice.",
            },
            "walkthrough": [
                "Write the state shape before the UI.",
                "Write one render function.",
                "Wire events to state changes.",
                "Persist on every change.",
                "Test empty, single and many items.",
            ],
            "activity": (
                "Reload your app. If the tasks are still there, your persistence "
                "works; if not, check where you save."
            ),
            "exercise": {
                "title": "Complete to-do application",
                "instructions": "Build a to-do app with add, complete, delete, filters and persistence.",
                "requirements": "Paste the repository URL and your state shape.",
                "criteria": [
                    "Single source of truth",
                    "All actions work",
                    "Data survives reload",
                    "No innerHTML with user input",
                ],
            },
            "quiz": [
                {
                    "prompt": "What should happen after every state change?",
                    "options": [("Re-render from state", True), ("Reload the page", False), ("Clear localStorage", False), ("Duplicate the DOM", False)],
                    "explanation": "The UI follows state.",
                },
                {
                    "prompt": "Why derive a filtered list instead of storing it?",
                    "options": [("Two copies can disagree", True), ("It is faster", False), ("localStorage needs it", False), ("It avoids events", False)],
                    "explanation": "One source of truth.",
                },
                {
                    "prompt": "Which edge case is most often missed?",
                    "options": [("The empty list", True), ("Ten items", False), ("One item", False), ("A long title", False)],
                    "explanation": "Empty states are the first thing users see.",
                },
            ],
            "recap": "A real app is state plus a render function plus events.",
            "takeaways": [
                "Model state first",
                "Derive, do not duplicate",
                "Persist and test edge cases",
            ],
        },
    ],
    "exam": [
        {
            "prompt": "Which keyword declares a value that will not be reassigned?",
            "options": [("const", True), ("let", False), ("var", False), ("static", False)],
            "explanation": "const prevents reassignment.",
        },
        {
            "prompt": "What is `\"5\" + 1`?",
            "options": [("\"51\"", True), ("6", False), ("NaN", False), ("undefined", False)],
            "explanation": "String concatenation.",
        },
        {
            "prompt": "Which comparison avoids coercion?",
            "options": [("===", True), ("==", False), ("=", False), ("!=", False)],
            "explanation": "Strict equality checks type and value.",
        },
        {
            "prompt": "Which value is falsy?",
            "options": [("0", True), ("\"0\"", False), ("[]", False), ("{}", False)],
            "explanation": "Zero is falsy.",
        },
        {
            "prompt": "Which loop walks array values?",
            "options": [("for...of", True), ("for...in", False), ("while", False), ("do...while", False)],
            "explanation": "for...in walks keys.",
        },
        {
            "prompt": "What does `continue` do?",
            "options": [("Skips to the next iteration", True), ("Exits the loop", False), ("Restarts the loop", False), ("Throws an error", False)],
            "explanation": "break exits.",
        },
        {
            "prompt": "A function without return returns…",
            "options": [("undefined", True), ("null", False), ("0", False), ("false", False)],
            "explanation": "No return means undefined.",
        },
        {
            "prompt": "Which array method transforms every item?",
            "options": [("map", True), ("filter", False), ("find", False), ("some", False)],
            "explanation": "map returns a new array of the same length.",
        },
        {
            "prompt": "Which method mutates the array?",
            "options": [("sort", True), ("map", False), ("filter", False), ("slice", False)],
            "explanation": "Spread a copy before sorting.",
        },
        {
            "prompt": "Which is safe for user-provided text?",
            "options": [("textContent", True), ("innerHTML", False), ("outerHTML", False), ("document.write", False)],
            "explanation": "It cannot inject markup.",
        },
        {
            "prompt": "What stops a form submission from reloading the page?",
            "options": [("event.preventDefault()", True), ("event.stopPropagation()", False), ("return", False), ("method=\"get\"", False)],
            "explanation": "stopPropagation only stops bubbling.",
        },
        {
            "prompt": "Event delegation works because events…",
            "options": [("Bubble to a shared parent", True), ("Are synchronous", False), ("Never reach children", False), ("Only fire once", False)],
            "explanation": "One parent listener serves many children.",
        },
        {
            "prompt": "Does fetch reject on a 404?",
            "options": [("No, check response.ok", True), ("Yes", False), ("Only on POST", False), ("Only for JSON", False)],
            "explanation": "HTTP errors are not rejections.",
        },
        {
            "prompt": "What does `response.json()` return?",
            "options": [("A promise", True), ("A string", False), ("A DOM node", False), ("An array", False)],
            "explanation": "Parsing is asynchronous.",
        },
        {
            "prompt": "Where should application state live?",
            "options": [("In one place, rendered from", True), ("Duplicated in the DOM", False), ("In CSS", False), ("In the URL only", False)],
            "explanation": "One source of truth prevents drift.",
        },
        {
            "prompt": "What does localStorage store?",
            "options": [("Strings", True), ("Numbers only", False), ("DOM nodes", False), ("Functions", False)],
            "explanation": "Use JSON.stringify for objects.",
        },
        {
            "prompt": "Which is a closure?",
            "options": [
                ("A function keeping access to its creation scope", True),
                ("A loop inside a function", False),
                ("An async function", False),
                ("A class method", False),
            ],
            "explanation": "It captures the scope it was created in.",
        },
        {
            "prompt": "What does `??` fall back on?",
            "options": [("null or undefined", True), ("Any falsy value", False), ("Zero only", False), ("Empty strings", False)],
            "explanation": "It is stricter than ||.",
        },
        {
            "prompt": "Why debounce input handlers?",
            "options": [("To limit work per keystroke", True), ("To clear the input", False), ("To block events", False), ("To reload data", False)],
            "explanation": "It protects performance.",
        },
        {
            "prompt": "What should a data-driven screen always handle?",
            "options": [("Loading, success, empty and error", True), ("Only success", False), ("Only errors", False), ("Only loading", False)],
            "explanation": "The network and data are never guaranteed.",
        },
    ],
    "project": {
        "title": "Phase 3 Project — Interactive JavaScript Application",
        "description": "A state-driven browser app with persistence and live data.",
        "instructions": (
            "Build an interactive application — a task manager, study tracker or "
            "quiz — with add/edit/delete, filtering and localStorage persistence, "
            "plus at least one fetch to a public API."
        ),
        "objectives": [
            "Model state explicitly",
            "Render from state",
            "Handle events and async data",
        ],
        "requirements": [
            "All actions work without reloading",
            "Data survives a refresh",
            "Loading, empty and error states",
            "No innerHTML with raw user input",
        ],
        "technologies": ["HTML", "CSS", "JavaScript"],
        "criteria": [
            "Correctness of state handling",
            "Code organisation",
            "Usability and keyboard support",
        ],
        "format": "Repository URL plus the main JavaScript file.",
    },
}
