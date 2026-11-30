"""Phase 4 — React Development (lessons 31–40, examination, project)."""

MODULE = {
    "title": "Phase 4 — React Development",
    "description": (
        "Build interfaces from components: JSX, props, state, hooks, forms and "
        "data fetching, then ship a portfolio-ready app."
    ),
    "lessons": [
        {
            "title": "Introduction to React",
            "description": "Why component-based UI exists and what React solves.",
            "minutes": 25,
            "intro": (
                "As pages grow, updating the DOM by hand becomes a web of "
                "listeners. React flips the model: describe what the UI should look "
                "like, and it updates the page for you."
            ),
            "objectives": [
                "Explain the component model",
                "Describe declarative vs imperative UI",
                "Recognise JSX at a glance",
                "Know when React is worth it",
            ],
            "why": (
                "React is the most common frontend library in job listings. More "
                "importantly, its ideas — components, props, state — appear in every "
                "modern framework."
            ),
            "explanation": (
                "React builds a tree of **components**. Each component is a function "
                "that returns markup describing part of the screen.\n\n"
                "Instead of manually changing elements, you change state and React "
                "works out the smallest DOM update. That is **declarative** "
                "rendering.\n\n"
                "React is not always needed: a static page or a small script is "
                "simpler without it. Use it when UI state gets complex."
            ),
            "analogy": (
                "Imperative DOM code is giving turn-by-turn directions. React is "
                "entering the destination: you say where, it works out the route."
            ),
            "terminology": [
                ("Component", "A function returning UI."),
                ("Declarative", "Describe the result, not the steps."),
                ("Virtual DOM", "React's in-memory description of the UI."),
                ("JSX", "JavaScript syntax that looks like HTML."),
            ],
            "code": {
                "title": "A first component",
                "language": "jsx",
                "code": """function Welcome() {
  const name = "Alex";

  return (
    <section>
      <h1>Welcome back, {name}</h1>
      <p>Your next lesson is ready.</p>
    </section>
  );
}

export default Welcome;""",
                "output": "A section with a personalised heading and a paragraph.",
                "explanation": (
                    "Curly braces embed JavaScript expressions inside JSX. The "
                    "component is a plain function."
                ),
            },
            "walkthrough": [
                "Look at a React app: everything is a component.",
                "Read a component as a function returning markup.",
                "Find where data enters as props.",
                "Find where state changes.",
                "Notice that no DOM queries appear in component code.",
            ],
            "activity": (
                "Open a React-based site with DevTools and find the root element "
                "React renders into (`#root`)."
            ),
            "exercise": {
                "title": "Compare approaches",
                "instructions": "Write the same greeting twice: once with DOM APIs, once as a React component.",
                "requirements": "Paste both versions and list two differences.",
                "criteria": [
                    "React version is a function returning JSX",
                    "DOM version queries elements",
                    "Differences are accurate",
                ],
            },
            "quiz": [
                {
                    "prompt": "A React component is…",
                    "options": [("A function that returns UI", True), ("An HTML file", False), ("A CSS class", False), ("A database table", False)],
                    "explanation": "Functions returning elements.",
                },
                {
                    "prompt": "Declarative UI means…",
                    "options": [("You describe the result and React updates the DOM", True), ("You write DOM steps by hand", False), ("You avoid state", False), ("You use only CSS", False)],
                    "explanation": "State in, UI out.",
                },
                {
                    "prompt": "When is React unnecessary?",
                    "options": [("A small static page", True), ("A complex dashboard", False), ("A chat app", False), ("A multi-step form", False)],
                    "explanation": "Complexity should justify the tool.",
                },
            ],
            "recap": "React renders components from state instead of manual DOM edits.",
            "takeaways": [
                "Components are functions returning UI",
                "Declarative rendering",
                "Use it when state gets complex",
            ],
        },
        {
            "title": "Setting Up a React Project",
            "description": "Scaffold, run and build a React app with Vite.",
            "minutes": 25,
            "intro": (
                "React code needs a build step to turn JSX into what browsers run. "
                "Vite makes that step fast enough to forget about."
            ),
            "objectives": [
                "Create a project with Vite",
                "Run the dev server and production build",
                "Read the folder structure",
                "Understand environment variables",
            ],
            "why": (
                "Every React project you join starts with this structure. Knowing "
                "where files belong saves hours."
            ),
            "explanation": (
                "`npm create vite@latest my-app -- --template react` scaffolds the "
                "project. `npm install`, then `npm run dev`.\n\n"
                "Key files: `index.html` (the single page), `src/main.jsx` (entry "
                "point), `src/App.jsx` (root component), `vite.config.js` (build "
                "config).\n\n"
                "Only variables prefixed `VITE_` reach the browser. Anything else "
                "stays on the build machine — and nothing secret should be in a "
                "frontend bundle at all, because bundles are public."
            ),
            "analogy": (
                "Vite is a kitchen prep station: it chops and plates your source "
                "into something the browser can swallow."
            ),
            "terminology": [
                ("Bundler", "Combines modules into browser-ready files."),
                ("Dev server", "Local server with hot reload."),
                ("Entry point", "The first module loaded."),
                ("Build", "Optimised production output."),
            ],
            "code": {
                "title": "Scripts and structure",
                "language": "javascript",
                "code": """// package.json (excerpt)
{
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  }
}

// src/main.jsx
import { createRoot } from "react-dom/client";
import App from "./App.jsx";

createRoot(document.getElementById("root")).render(<App />);""",
                "output": "A dev server on localhost and a dist/ folder after build.",
                "explanation": (
                    "`createRoot` connects React to the single `#root` element in "
                    "`index.html`."
                ),
            },
            "walkthrough": [
                "Scaffold the project.",
                "Install dependencies.",
                "Start the dev server.",
                "Edit App.jsx and watch hot reload.",
                "Run the production build and preview it.",
            ],
            "activity": (
                "Delete the default markup in App.jsx and render your own heading. "
                "Then build and preview."
            ),
            "exercise": {
                "title": "Set up and customise",
                "instructions": "Create a Vite React app, replace the starter UI with your own welcome screen, and build it.",
                "requirements": "Paste the commands, the build output size and a screenshot description.",
                "criteria": [
                    "Dev server runs",
                    "Build succeeds",
                    "Your own component renders",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which command starts the dev server?",
                    "options": [("npm run dev", True), ("npm run build", False), ("npm start build", False), ("vite install", False)],
                    "explanation": "The script is defined in package.json.",
                },
                {
                    "prompt": "Which env variables reach the browser?",
                    "options": [("Those prefixed VITE_", True), ("All of them", False), ("Only NODE_ENV", False), ("None", False)],
                    "explanation": "Everything exposed is public.",
                },
                {
                    "prompt": "Where does React mount the app?",
                    "options": [("The #root element", True), ("document.body directly", False), ("The head", False), ("A service worker", False)],
                    "explanation": "main.jsx targets #root.",
                },
            ],
            "recap": "Vite scaffolds, runs and builds a React app.",
            "takeaways": [
                "dev for development, build for production",
                "main.jsx is the entry point",
                "Never put secrets in a frontend bundle",
            ],
        },
        {
            "title": "Components and JSX",
            "description": "Compose UI from small, reusable pieces.",
            "minutes": 30,
            "intro": (
                "A page in React is a tree of components, each owning one job. This "
                "is how large apps stay editable."
            ),
            "objectives": [
                "Write JSX with expressions and attributes",
                "Split UI into components",
                "Return a single root element",
                "Use fragments",
            ],
            "why": (
                "Composition is React's core idea. Once a component is small, you "
                "can read it, test it and reuse it."
            ),
            "explanation": (
                "JSX looks like HTML but compiles to function calls. Differences: "
                "`className` instead of `class`, `htmlFor` instead of `for`, and "
                "`{expression}` for dynamic values.\n\n"
                "A component returns one root element. Use a fragment `<>...</>` to "
                "group siblings without adding a div.\n\n"
                "Name components with capital letters; lowercase names are treated "
                "as HTML tags."
            ),
            "analogy": (
                "Components are Lego bricks. A house is not one giant brick; it is "
                "many small ones you can rearrange."
            ),
            "terminology": [
                ("JSX", "HTML-like syntax compiled to React calls."),
                ("Fragment", "Groups children without a wrapper element."),
                ("Composition", "Building UI from smaller components."),
                ("className", "JSX's version of the class attribute."),
            ],
            "image": {
                "file": "react-components.svg",
                "alt": "Diagram of a React component tree: App containing Header, LessonList and Footer, with LessonList containing LessonCards.",
                "caption": "A page as a tree of components.",
            },
            "code": {
                "title": "Small components composed",
                "language": "jsx",
                "code": """function Badge({ children }) {
  return <span className="badge">{children}</span>;
}

function LessonCard({ title, xp }) {
  return (
    <article className="card">
      <h2>{title}</h2>
      <Badge>{xp} XP</Badge>
    </article>
  );
}

export default function LessonList() {
  return (
    <>
      <LessonCard title="Flexbox" xp={30} />
      <LessonCard title="Grid" xp={30} />
    </>
  );
}""",
                "output": "Two cards, each with a badge showing its XP.",
                "explanation": (
                    "The fragment lets LessonList return two siblings without an "
                    "extra wrapper element."
                ),
            },
            "walkthrough": [
                "Sketch the UI as a tree of boxes.",
                "Give each box a component name.",
                "Write the smallest components first.",
                "Compose them upwards.",
                "Return one root element or a fragment.",
            ],
            "activity": (
                "Take a page you built in CSS and draw its component tree before "
                "writing any React."
            ),
            "exercise": {
                "title": "Component tree",
                "instructions": "Build a page from at least four components, one of them reused three times.",
                "requirements": "Paste the components and your tree diagram.",
                "criteria": [
                    "One job per component",
                    "Reuse demonstrated",
                    "Fragments used where appropriate",
                ],
            },
            "quiz": [
                {
                    "prompt": "How is the class attribute written in JSX?",
                    "options": [("className", True), ("class", False), ("styles", False), ("css", False)],
                    "explanation": "`class` is reserved in JavaScript.",
                },
                {
                    "prompt": "What does a fragment do?",
                    "options": [("Groups children without an extra element", True), ("Adds a div", False), ("Styles children", False), ("Delays rendering", False)],
                    "explanation": "It keeps the DOM clean.",
                },
                {
                    "prompt": "Why must component names start with a capital letter?",
                    "options": [("Lowercase names are treated as HTML tags", True), ("React requires camelCase", False), ("It improves performance", False), ("It enables JSX", False)],
                    "explanation": "Capitalisation signals a component.",
                },
            ],
            "recap": "React UIs are small components composed into a tree.",
            "takeaways": [
                "className, not class",
                "Fragments avoid wrapper divs",
                "One job per component",
            ],
        },
        {
            "title": "Props",
            "description": "Pass data into components and keep them reusable.",
            "minutes": 25,
            "intro": (
                "Props are how a component receives its data. The same card, given "
                "different props, renders completely different content."
            ),
            "objectives": [
                "Pass and read props",
                "Destructure props for clarity",
                "Use children",
                "Apply default values",
            ],
            "why": (
                "Props make components reusable instead of copy-pasted. They also "
                "make data flow obvious: down the tree, never sideways."
            ),
            "explanation": (
                "Props are read-only. A component must never assign to them; that "
                "is what state is for.\n\n"
                "Destructure in the signature: `function Card({ title, xp = 10 })`. "
                "Defaults handle optional props.\n\n"
                "`children` is a special prop holding whatever you nest inside the "
                "component, which is how layouts and wrappers work."
            ),
            "analogy": (
                "Props are a form you hand to a clerk. The clerk reads it but does "
                "not write on it."
            ),
            "terminology": [
                ("Props", "Read-only inputs passed by a parent."),
                ("children", "Nested content passed into a component."),
                ("Default prop", "A fallback value when none is passed."),
                ("One-way flow", "Data travels parent to child."),
            ],
            "code": {
                "title": "Reusable card",
                "language": "jsx",
                "code": """function LessonCard({ title, xp = 10, children }) {
  return (
    <article className="card">
      <h2>{title}</h2>
      <p>{xp} XP</p>
      {children}
    </article>
  );
}

<LessonCard title="Props" xp={25}>
  <button>Start lesson</button>
</LessonCard>""",
                "output": "A card with a title, XP and a start button.",
                "explanation": "The button arrives through `children`.",
            },
            "walkthrough": [
                "Decide what the component needs to render.",
                "Pass those values as attributes.",
                "Destructure them in the signature.",
                "Add defaults for optional props.",
                "Never mutate props inside the component.",
            ],
            "activity": (
                "Render the same card component five times with different props and "
                "check that only the data changes."
            ),
            "exercise": {
                "title": "Prop-driven list",
                "instructions": "Build a card component and render it from an array of at least five items.",
                "requirements": "Paste the components and the data array.",
                "criteria": [
                    "Props destructured",
                    "Defaults used",
                    "No prop mutation",
                ],
            },
            "quiz": [
                {
                    "prompt": "Props are…",
                    "options": [("Read-only", True), ("Mutable", False), ("Global", False), ("Stored in the DOM", False)],
                    "explanation": "A child never assigns to props.",
                },
                {
                    "prompt": "How is data passed to a child?",
                    "options": [("As attributes on the component", True), ("Through CSS", False), ("By querying the DOM", False), ("Through localStorage", False)],
                    "explanation": "Attributes become the props object.",
                },
                {
                    "prompt": "What is `children`?",
                    "options": [("Nested JSX passed into a component", True), ("A child component's state", False), ("A DOM query", False), ("A prop that must be an array", False)],
                    "explanation": "It enables wrapper components.",
                },
            ],
            "recap": "Props carry data down the tree and are never modified.",
            "takeaways": [
                "Destructure for readability",
                "Defaults for optional props",
                "children enables wrappers",
            ],
        },
        {
            "title": "State and useState",
            "description": "Let components remember and react to changes.",
            "minutes": 30,
            "intro": (
                "Props are fixed from outside. State is what a component owns and "
                "changes itself — and every change re-renders it."
            ),
            "objectives": [
                "Create state with useState",
                "Update state with the updater function",
                "Never mutate state objects",
                "Derive values instead of storing them",
            ],
            "why": (
                "Almost every React bug is a state bug: a mutated array, a stale "
                "value, or duplicated data that falls out of sync."
            ),
            "explanation": (
                "`const [count, setCount] = useState(0)` returns the value and its "
                "setter. Calling the setter schedules a re-render.\n\n"
                "Never mutate: `items.push(x)` changes the array without telling "
                "React. Use `setItems([...items, x])`.\n\n"
                "When the new value depends on the old one, pass a function: "
                "`setCount(c => c + 1)`. That is safe when several updates batch "
                "together."
            ),
            "analogy": (
                "State is a whiteboard the component owns. Erase and rewrite it, and "
                "everyone looking at the board sees the new version."
            ),
            "terminology": [
                ("State", "Data a component owns and can change."),
                ("Setter", "The function that updates state."),
                ("Batching", "Grouping several updates into one render."),
                ("Immutable update", "Creating a new value instead of mutating."),
            ],
            "code": {
                "title": "Counter with immutable updates",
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
      <button onClick={() => setCount(0)}>Reset</button>
    </div>
  );
}""",
                "output": "Each click adds `step`; reset returns to zero.",
                "explanation": "The updater form is safe under batching.",
            },
            "walkthrough": [
                "Identify what must change over time.",
                "Create state with an initial value.",
                "Update through the setter only.",
                "Use the updater form when depending on the old value.",
                "Derive everything else during render.",
            ],
            "activity": (
                "Add a second counter that doubles the first. Notice you do not need "
                "a second piece of state — derive it."
            ),
            "exercise": {
                "title": "Cart quantity",
                "instructions": "Build a quantity control with increase, decrease (never below zero) and reset.",
                "requirements": "Paste the component and describe the edge case handling.",
                "criteria": [
                    "useState used correctly",
                    "No mutation",
                    "Zero floor enforced",
                ],
            },
            "quiz": [
                {
                    "prompt": "What triggers a re-render?",
                    "options": [("A state update", True), ("A CSS change", False), ("A prop rename", False), ("Adding a comment", False)],
                    "explanation": "React re-renders the component whose state changed.",
                },
                {
                    "prompt": "Which update is correct for adding to an array?",
                    "options": [("setItems([...items, x])", True), ("items.push(x)", False), ("items = [...items, x]", False), ("setItems(items.push(x))", False)],
                    "explanation": "Create a new array.",
                },
                {
                    "prompt": "When should you use the updater function?",
                    "options": [("When the new value depends on the old", True), ("Always", False), ("Never", False), ("Only for strings", False)],
                    "explanation": "It avoids stale values under batching.",
                },
            ],
            "recap": "State is owned data; update it immutably and derive the rest.",
            "takeaways": [
                "Never mutate state",
                "Use updater functions",
                "Derive instead of duplicating",
            ],
        },
        {
            "title": "Events in React",
            "description": "Handle interaction the React way.",
            "minutes": 25,
            "intro": (
                "React events look like HTML attributes but are functions you pass "
                "in. That small difference changes how you write handlers."
            ),
            "objectives": [
                "Pass handlers as props",
                "Use synthetic events and preventDefault",
                "Pass arguments to handlers safely",
                "Avoid creating handlers in loops carelessly",
            ],
            "why": (
                "Interaction is where state changes. Getting handler wiring right "
                "keeps components predictable."
            ),
            "explanation": (
                "Use camelCase: `onClick`, `onChange`, `onSubmit`. Pass a function, "
                "not a call: `onClick={handleClick}`, not `onClick={handleClick()}`.\n\n"
                "React wraps native events in a **synthetic event** with the same "
                "useful methods, including `preventDefault()`.\n\n"
                "To pass an argument, wrap it: `onClick={() => remove(id)}`. Never "
                "call the function during render."
            ),
            "analogy": (
                "Passing `handleClick` is giving someone your phone number; "
                "`handleClick()` is calling them immediately."
            ),
            "terminology": [
                ("Handler", "A function run on an event."),
                ("Synthetic event", "React's cross-browser event object."),
                ("Callback prop", "A handler passed from parent to child."),
                ("Inline handler", "An arrow function created in JSX."),
            ],
            "code": {
                "title": "Handlers and arguments",
                "language": "jsx",
                "code": """function TaskItem({ task, onToggle, onDelete }) {
  return (
    <li>
      <label>
        <input
          type="checkbox"
          checked={task.done}
          onChange={() => onToggle(task.id)}
        />
        {task.text}
      </label>
      <button onClick={() => onDelete(task.id)}>Delete</button>
    </li>
  );
}""",
                "output": "Toggling and deleting call the parent's handlers with the id.",
                "explanation": "The arrow function defers the call until the event happens.",
            },
            "walkthrough": [
                "Decide which event matches the interaction.",
                "Define the handler above the return.",
                "Pass it without calling it.",
                "Wrap when you need an argument.",
                "Lift state up when siblings must agree.",
            ],
            "activity": (
                "Break a handler on purpose by writing `onClick={handleClick()}` and "
                "read the error. Then fix it."
            ),
            "exercise": {
                "title": "Lift state up",
                "instructions": "Build a parent list and child item components where children only call callbacks.",
                "requirements": "Paste both components and explain where state lives.",
                "criteria": [
                    "State lives in the parent",
                    "Children receive callbacks",
                    "No handler called during render",
                ],
            },
            "quiz": [
                {
                    "prompt": "How do you pass an argument to a handler?",
                    "options": [("onClick={() => remove(id)}", True), ("onClick={remove(id)}", False), ("onClick={remove} id", False), ("onClick=\"remove(id)\"", False)],
                    "explanation": "Wrap the call so it runs on the event.",
                },
                {
                    "prompt": "Which stops a form's default submit?",
                    "options": [("event.preventDefault()", True), ("return false only", False), ("event.stopPropagation()", False), ("onSubmit=\"none\"", False)],
                    "explanation": "Same method as native events.",
                },
                {
                    "prompt": "Where should shared state live?",
                    "options": [("In the closest common parent", True), ("In every child", False), ("In CSS", False), ("In localStorage only", False)],
                    "explanation": "Lifting state up keeps children in sync.",
                },
            ],
            "recap": "React events are function props; pass them, do not call them.",
            "takeaways": [
                "onClick={fn}, never fn()",
                "Wrap to pass arguments",
                "Lift shared state up",
            ],
        },
        {
            "title": "Conditional Rendering and Lists",
            "description": "Show what matters and render collections safely.",
            "minutes": 30,
            "intro": (
                "Real screens show different things in different states: a spinner, "
                "an empty message, or a list. React renders all of these from the "
                "same code path."
            ),
            "objectives": [
                "Render conditionally with && and ternaries",
                "Map arrays to elements",
                "Use stable keys",
                "Render empty and loading states",
            ],
            "why": (
                "Missing empty states are the most common polish bug, and unstable "
                "keys cause subtle re-render errors."
            ),
            "explanation": (
                "`{isLoading && <Spinner />}` renders only when true. Use a ternary "
                "when you need both branches: `{items.length ? <List/> : <Empty/>}`.\n\n"
                "Render lists with `items.map(item => <Item key={item.id} />)`. Keys "
                "must be stable and unique — ids, not indexes, when order can "
                "change.\n\n"
                "Handle four states explicitly: loading, empty, error and data."
            ),
            "analogy": (
                "Keys are name tags at a party. Without them React cannot tell who "
                "moved where, so it re-introduces everyone."
            ),
            "terminology": [
                ("Conditional rendering", "Showing UI based on a condition."),
                ("Key", "A stable identity for a list item."),
                ("Empty state", "UI shown when there is no data."),
                ("Fallback", "UI shown while data is unavailable."),
            ],
            "code": {
                "title": "Lists and states",
                "language": "jsx",
                "code": """function TaskList({ tasks, isLoading, error }) {
  if (isLoading) return <p>Loading…</p>;
  if (error) return <p role="alert">Could not load tasks.</p>;
  if (!tasks.length) return <p>No tasks yet. Add your first one.</p>;

  return (
    <ul>
      {tasks.map((task) => (
        <li key={task.id}>{task.text}</li>
      ))}
    </ul>
  );
}""",
                "output": "A spinner, an error, an empty message or the list.",
                "explanation": "Early returns keep the success path uncluttered.",
            },
            "walkthrough": [
                "List the possible states of the data.",
                "Handle the non-happy paths first with early returns.",
                "Map the data to elements.",
                "Give each item a stable key.",
                "Check the empty case with an empty array.",
            ],
            "activity": (
                "Render your list with an empty array and confirm the empty message "
                "appears instead of a blank screen."
            ),
            "exercise": {
                "title": "Four-state list",
                "instructions": "Build a list component that handles loading, error, empty and data.",
                "requirements": "Paste the component and describe how you simulated each state.",
                "criteria": [
                    "All four states reachable",
                    "Keys are stable",
                    "Empty message is helpful",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which renders only when `isOpen` is true?",
                    "options": [("{isOpen && <Panel />}", True), ("{isOpen ? null}", False), ("if (isOpen) <Panel />", False), ("{<Panel /> && isOpen}", False)],
                    "explanation": "The `&&` idiom.",
                },
                {
                    "prompt": "Why are indexes risky as keys?",
                    "options": [("They cause wrong updates when items reorder", True), ("React forbids numbers", False), ("They slow rendering", False), ("They break CSS", False)],
                    "explanation": "Identity must follow the item.",
                },
                {
                    "prompt": "Which state is most often forgotten?",
                    "options": [("Empty", True), ("Loading", False), ("Success", False), ("Error", False)],
                    "explanation": "New accounts see empty states first.",
                },
            ],
            "recap": "Render every data state and always use stable keys.",
            "takeaways": [
                "&& for presence, ternary for either/or",
                "Stable keys, not indexes",
                "Handle loading, error, empty, data",
            ],
        },
        {
            "title": "Forms and User Input",
            "description": "Control inputs, validate and submit without surprises.",
            "minutes": 30,
            "intro": (
                "React forms are about one decision: does the component own the "
                "input value, or does the DOM?"
            ),
            "objectives": [
                "Build controlled inputs",
                "Handle submit and reset",
                "Validate and show errors accessibly",
                "Know when uncontrolled inputs are fine",
            ],
            "why": (
                "Forms are where users type real data. Controlled inputs keep the UI "
                "and state in lockstep, which makes validation and resetting easy."
            ),
            "explanation": (
                "A **controlled** input takes `value` from state and updates it in "
                "`onChange`. The component is always the source of truth.\n\n"
                "An **uncontrolled** input keeps its own value and is read with a "
                "ref or FormData — useful for simple forms and file inputs.\n\n"
                "Show errors next to the field and link them with "
                "`aria-describedby`. Use `role=\"alert\"` or an `aria-live` region so "
                "screen readers announce them."
            ),
            "analogy": (
                "A controlled input is a puppet: state holds the strings. An "
                "uncontrolled input is a remote-controlled car with its own memory."
            ),
            "terminology": [
                ("Controlled input", "Value driven by state."),
                ("Uncontrolled input", "Value held by the DOM."),
                ("Validation", "Checking input before accepting it."),
                ("aria-describedby", "Links a field to its error message."),
            ],
            "code": {
                "title": "A controlled form",
                "language": "jsx",
                "code": """import { useState } from "react";

export default function Signup() {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");

  function handleSubmit(event) {
    event.preventDefault();

    if (!email.includes("@")) {
      setError("Enter a valid email address.");
      return;
    }

    setError("");
    setEmail("");
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <label htmlFor="email">Email</label>
      <input
        id="email"
        value={email}
        onChange={(event) => setEmail(event.target.value)}
        aria-describedby="email-error"
      />
      <p id="email-error" role="alert">{error}</p>
      <button type="submit">Sign up</button>
    </form>
  );
}""",
                "output": "The field is always in sync; invalid input shows an announced error.",
                "explanation": "`noValidate` hands validation to your JSX so errors are styled consistently.",
            },
            "walkthrough": [
                "Decide controlled or uncontrolled.",
                "Create state for each controlled value.",
                "Wire value and onChange.",
                "Validate on submit, not on every keystroke.",
                "Show and announce the error.",
            ],
            "activity": (
                "Type an invalid email and submit. Then fix it and confirm the error "
                "clears only after a valid submit."
            ),
            "exercise": {
                "title": "Validated signup form",
                "instructions": "Build a form with name, email and age, each validated with an announced error.",
                "requirements": "Paste the component and explain your validation rules.",
                "criteria": [
                    "Controlled inputs",
                    "Errors linked to fields",
                    "Submit blocked when invalid",
                ],
            },
            "quiz": [
                {
                    "prompt": "A controlled input's value comes from…",
                    "options": [("State", True), ("The DOM only", False), ("CSS", False), ("The URL", False)],
                    "explanation": "State is the source of truth.",
                },
                {
                    "prompt": "When is an uncontrolled input reasonable?",
                    "options": [("A simple form read on submit", True), ("Every input", False), ("Never", False), ("Only for passwords", False)],
                    "explanation": "It avoids state for values you never update.",
                },
                {
                    "prompt": "How should an error be announced?",
                    "options": [("role=\"alert\" and linked with aria-describedby", True), ("Colour only", False), ("A placeholder", False), ("A console log", False)],
                    "explanation": "Colour alone is not perceivable by everyone.",
                },
            ],
            "recap": "Controlled inputs keep state and UI in step; announce errors.",
            "takeaways": [
                "value + onChange = controlled",
                "Validate on submit",
                "Link errors to fields",
            ],
        },
        {
            "title": "React Hooks and API Integration",
            "description": "Load data with useEffect and keep the UI honest.",
            "minutes": 35,
            "intro": (
                "Most components eventually need data from outside. Hooks are how "
                "React components run side effects like fetching."
            ),
            "objectives": [
                "Use useEffect for side effects",
                "Manage loading, error and data state",
                "Understand the dependency array",
                "Cancel or ignore stale requests",
            ],
            "why": (
                "A fetch without cleanup causes race conditions: an old response can "
                "overwrite a newer one and show the wrong lesson."
            ),
            "explanation": (
                "`useEffect(() => {...}, [deps])` runs after render. The dependency "
                "array decides when it runs again; `[]` means once on mount.\n\n"
                "Return a cleanup function to cancel work. With fetch, use an "
                "AbortController and ignore the abort error.\n\n"
                "Keep three pieces of state: data, loading, error. Anything derived "
                "from the data should be computed during render, not stored."
            ),
            "analogy": (
                "Effects are messages you send after decorating the room: they "
                "happen after the visible part is ready."
            ),
            "terminology": [
                ("Hook", "A function that adds React features to a component."),
                ("Effect", "Code that runs after render."),
                ("Dependency array", "Values that trigger the effect again."),
                ("Cleanup", "A function run before the next effect or unmount."),
            ],
            "code": {
                "title": "Fetching with cleanup",
                "language": "jsx",
                "code": """import { useEffect, useState } from "react";

export default function LessonFeed({ lessonId }) {
  const [lesson, setLesson] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);

    fetch(`/api/lessons/${lessonId}`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error("Request failed");
        return response.json();
      })
      .then((data) => { setLesson(data); setError(""); })
      .catch((err) => {
        if (err.name !== "AbortError") setError("Could not load the lesson.");
      })
      .finally(() => setLoading(false));

    return () => controller.abort();
  }, [lessonId]);

  if (loading) return <p>Loading…</p>;
  if (error) return <p role="alert">{error}</p>;
  return <h1>{lesson?.title}</h1>;
}""",
                "output": "A loading message, an error, or the lesson title.",
                "explanation": (
                    "The cleanup aborts the previous request when `lessonId` changes, "
                    "so a stale response cannot win."
                ),
            },
            "walkthrough": [
                "Create state for data, loading and error.",
                "Write the effect with its dependency array.",
                "Check response.ok before parsing.",
                "Abort on cleanup.",
                "Render each state explicitly.",
            ],
            "activity": (
                "Change the dependency array to `[]` and switch lessons. Notice the "
                "content no longer updates — the effect never re-runs."
            ),
            "exercise": {
                "title": "API-backed list",
                "instructions": "Fetch a public API, render the items and handle loading and failure.",
                "requirements": "Paste the component and explain your dependency array.",
                "criteria": [
                    "useEffect with correct deps",
                    "response.ok checked",
                    "Cleanup prevents stale updates",
                ],
            },
            "quiz": [
                {
                    "prompt": "What does an empty dependency array mean?",
                    "options": [("Run once after the first render", True), ("Never run", False), ("Run on every render", False), ("Run before render", False)],
                    "explanation": "It runs on mount.",
                },
                {
                    "prompt": "Why return a cleanup function?",
                    "options": [("To cancel work that is no longer needed", True), ("To re-render", False), ("To reset state", False), ("To memoise", False)],
                    "explanation": "It prevents leaks and stale responses.",
                },
                {
                    "prompt": "Which three pieces of state does a fetch need?",
                    "options": [("Data, loading, error", True), ("Data only", False), ("Loading only", False), ("Error and cache", False)],
                    "explanation": "The UI must reflect all three.",
                },
            ],
            "recap": "Effects fetch data; dependencies and cleanup keep it correct.",
            "takeaways": [
                "[] runs once on mount",
                "Abort on cleanup",
                "Track data, loading and error",
            ],
        },
        {
            "title": "Building a Complete React Application",
            "description": "Plan, build and ship a portfolio-ready app.",
            "minutes": 40,
            "intro": (
                "This is the finish line: a complete application you can put in a "
                "portfolio, with routing, state, data, forms and a production build."
            ),
            "objectives": [
                "Plan components and data flow",
                "Structure folders for growth",
                "Add routing and shared state",
                "Build, test and deploy",
            ],
            "why": (
                "Employers do not ask whether you know useState. They ask what you "
                "built and how you decided."
            ),
            "explanation": (
                "Start with the user journey, then the screens, then the component "
                "tree, then the data shape. Only then write code.\n\n"
                "Structure by feature: `components/`, `features/`, `hooks/`, "
                "`lib/`. Keep fetching in hooks and rendering in components.\n\n"
                "Before shipping: production build, keyboard pass, empty and error "
                "states, README with screenshots and decisions."
            ),
            "analogy": (
                "A portfolio app is a finished dish, not a pile of ingredients. "
                "Presentation and completeness count as much as technique."
            ),
            "terminology": [
                ("Routing", "Mapping URLs to screens."),
                ("Feature folder", "Files grouped by product area."),
                ("Production build", "Minified, optimised output."),
                ("README", "How to run and understand the project."),
            ],
            "code": {
                "title": "Structure that scales",
                "language": "javascript",
                "code": """src/
  components/      Button, Card, Spinner
  features/
    lessons/       LessonList, LessonDetail, useLessons
    progress/      ProgressBar, useProgress
  hooks/           useLocalStorage
  lib/             api.js, format.js
  App.jsx
  main.jsx""",
                "output": "Features are self-contained and share small primitives.",
                "explanation": (
                    "Feature folders keep related files together, so deleting a "
                    "feature is one folder, not twenty greps."
                ),
            },
            "walkthrough": [
                "Write the user journey in five bullet points.",
                "List the screens and the data each needs.",
                "Build primitives first: button, card, spinner.",
                "Build features against real data.",
                "Run the build and the accessibility pass.",
            ],
            "activity": (
                "Write your README before the last feature. It forces you to notice "
                "what is missing."
            ),
            "exercise": {
                "title": "Capstone application",
                "instructions": "Build a complete React app with routing, fetched data, forms and persistence.",
                "requirements": "Submit repository URL, live URL and README.",
                "criteria": [
                    "All screens work",
                    "Loading, empty and error states",
                    "Responsive and keyboard accessible",
                    "Production build succeeds",
                ],
            },
            "quiz": [
                {
                    "prompt": "What should you design first?",
                    "options": [("The user journey and screens", True), ("The folder structure", False), ("The CSS colours", False), ("The database", False)],
                    "explanation": "Structure follows the product.",
                },
                {
                    "prompt": "Why group files by feature?",
                    "options": [("Related code stays together and is easy to remove", True), ("It builds faster", False), ("React requires it", False), ("It avoids imports", False)],
                    "explanation": "Locality of behaviour.",
                },
                {
                    "prompt": "What must be checked before shipping?",
                    "options": [("Build, keyboard access and states", True), ("Only the colours", False), ("Only the bundle size", False), ("Nothing", False)],
                    "explanation": "These catch real user-facing failures.",
                },
            ],
            "recap": "A capstone is planned, structured, accessible and documented.",
            "takeaways": [
                "Journey → screens → components → data",
                "Organise by feature",
                "Build, test, document, deploy",
            ],
        },
    ],
    "exam": [
        {
            "prompt": "A React component is fundamentally…",
            "options": [("A function returning UI", True), ("An HTML file", False), ("A CSS class", False), ("A database row", False)],
            "explanation": "Components are functions.",
        },
        {
            "prompt": "How is `class` written in JSX?",
            "options": [("className", True), ("class", False), ("cssClass", False), ("styleClass", False)],
            "explanation": "`class` is a reserved word.",
        },
        {
            "prompt": "Props are…",
            "options": [("Read-only inputs from the parent", True), ("Mutable local state", False), ("Global variables", False), ("CSS variables", False)],
            "explanation": "Children never assign to props.",
        },
        {
            "prompt": "What does `useState` return?",
            "options": [("A value and a setter", True), ("Only a value", False), ("Only a setter", False), ("A promise", False)],
            "explanation": "Destructure the pair.",
        },
        {
            "prompt": "Which update is correct for adding to an array in state?",
            "options": [("setItems([...items, x])", True), ("items.push(x)", False), ("items[items.length] = x", False), ("setItems(items)", False)],
            "explanation": "Create a new array.",
        },
        {
            "prompt": "What triggers a re-render?",
            "options": [("A state update", True), ("A CSS change", False), ("A console log", False), ("A new comment", False)],
            "explanation": "State changes drive renders.",
        },
        {
            "prompt": "Why use stable keys in lists?",
            "options": [("React matches items across renders by key", True), ("Keys style items", False), ("Keys sort the list", False), ("Keys are required by HTML", False)],
            "explanation": "Identity must follow the item.",
        },
        {
            "prompt": "Which renders a component only when `open` is true?",
            "options": [("{open && <Panel />}", True), ("{open ? <Panel /> : <Panel />}", False), ("if (open) <Panel />", False), ("{<Panel open />}", False)],
            "explanation": "The && idiom.",
        },
        {
            "prompt": "How do you pass an argument to a click handler?",
            "options": [("onClick={() => remove(id)}", True), ("onClick={remove(id)}", False), ("onClick={remove} id", False), ("onClick=\"remove(id)\"", False)],
            "explanation": "Wrap the call.",
        },
        {
            "prompt": "A controlled input gets its value from…",
            "options": [("State", True), ("The DOM", False), ("Props only", False), ("The URL", False)],
            "explanation": "State is the source of truth.",
        },
        {
            "prompt": "What does an empty dependency array in useEffect mean?",
            "options": [("Run once on mount", True), ("Never run", False), ("Run every render", False), ("Run before render", False)],
            "explanation": "It runs after the first render.",
        },
        {
            "prompt": "Why return a cleanup function from useEffect?",
            "options": [("To cancel work no longer needed", True), ("To reset props", False), ("To force a render", False), ("To memoise state", False)],
            "explanation": "It prevents leaks and stale responses.",
        },
        {
            "prompt": "Which env variables reach a Vite browser bundle?",
            "options": [("VITE_ prefixed", True), ("All variables", False), ("Only NODE_ENV", False), ("None", False)],
            "explanation": "Everything exposed is public.",
        },
        {
            "prompt": "What does `npm run build` produce?",
            "options": [("Optimised production files", True), ("A dev server", False), ("A database", False), ("A test report", False)],
            "explanation": "Usually in dist/.",
        },
        {
            "prompt": "Which is a correct fragment?",
            "options": [("<>...</>", True), ("<div>...</div>", False), ("<fragment>...</fragment>", False), ("{...}", False)],
            "explanation": "It groups children without an element.",
        },
        {
            "prompt": "Where should shared state live?",
            "options": [("The closest common parent", True), ("Each child", False), ("CSS", False), ("The index.html", False)],
            "explanation": "Lifting state up keeps siblings in sync.",
        },
        {
            "prompt": "Which states should a data view handle?",
            "options": [("Loading, error, empty and data", True), ("Only data", False), ("Only error", False), ("Only loading", False)],
            "explanation": "All four occur in practice.",
        },
        {
            "prompt": "What is the best key for a list of tasks?",
            "options": [("A stable unique id", True), ("The array index", False), ("The task text", False), ("A random number per render", False)],
            "explanation": "Identity must survive reordering.",
        },
        {
            "prompt": "Why is `noValidate` used on a controlled form?",
            "options": [("To style and announce validation consistently", True), ("To disable the form", False), ("To skip labels", False), ("To block submit", False)],
            "explanation": "You take over validation messaging.",
        },
        {
            "prompt": "What belongs in a project README?",
            "options": [
                ("How to run it, decisions and screenshots", True),
                ("Only the file list", False),
                ("API secrets", False),
                ("Nothing", False),
            ],
            "explanation": "It explains the project to a stranger.",
        },
    ],
    "project": {
        "title": "Phase 4 Project — Portfolio-Ready React Application",
        "description": "A complete React app with routing, data, forms and persistence.",
        "instructions": (
            "Build a multi-screen React application — a study tracker, lesson "
            "browser or habit app — with routing, data from an API, a controlled "
            "form and localStorage persistence. Deploy it and document it."
        ),
        "objectives": [
            "Plan components and data flow",
            "Integrate an API with loading and error states",
            "Ship a production build",
        ],
        "requirements": [
            "At least three screens with routing",
            "Data from a real HTTP request",
            "Controlled form with validation",
            "Responsive and keyboard accessible",
            "README with how to run it",
        ],
        "technologies": ["HTML", "CSS", "JavaScript", "React"],
        "criteria": [
            "Completeness against the plan",
            "Component structure and state handling",
            "Accessibility and responsiveness",
            "Documentation",
        ],
        "format": "Repository URL, live URL and README.",
    },
}
