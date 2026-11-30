"""Phase 2 — CSS Fundamentals (lessons 11–20, examination, project)."""

MODULE = {
    "title": "Phase 2 — CSS Fundamentals",
    "description": (
        "Style the structure you built: colour, type, spacing, Flexbox, Grid "
        "and responsive layout."
    ),
    "lessons": [
        {
            "title": "Introduction to CSS",
            "description": "Attach styles to HTML and understand the cascade.",
            "minutes": 25,
            "intro": (
                "Your HTML page works, but it looks like a document from 1995. "
                "CSS is what turns structure into a design."
            ),
            "objectives": [
                "Link a stylesheet to a page",
                "Write a rule with a selector and declarations",
                "Explain the cascade and inheritance",
                "Use the browser's style panel",
            ],
            "why": (
                "Every visual decision on the web — spacing, colour, size, "
                "layout — is CSS. Learning it is learning to control what people "
                "see."
            ),
            "explanation": (
                "CSS stands for **Cascading Style Sheets**. A rule is a selector "
                "plus a block of declarations: `p { color: #333; }`.\n\n"
                "Styles can live in three places: an external file (`<link>`), a "
                "`<style>` block, or an inline `style` attribute. Prefer the "
                "external file: one change updates every page.\n\n"
                "The **cascade** decides which rule wins when several match. "
                "Order, specificity and importance all count. **Inheritance** "
                "passes some properties, like colour and font, from parent to "
                "child."
            ),
            "analogy": (
                "HTML is a house's walls and rooms; CSS is the paint, furniture "
                "and lighting. Same house, completely different feeling."
            ),
            "terminology": [
                ("Selector", "The part that chooses which elements to style."),
                ("Declaration", "A property and value pair."),
                ("Cascade", "The rules deciding which declaration wins."),
                ("Inheritance", "Children receiving some parent properties."),
            ],
            "code": {
                "title": "Your first stylesheet",
                "language": "css",
                "code": """/* styles.css */
body {
  font-family: system-ui, sans-serif;
  line-height: 1.6;
  color: #1f2937;
  margin: 0;
  padding: 2rem;
}

h1 {
  color: #2563eb;
  font-size: 2rem;
}""",
                "output": "Readable dark-grey text on white, with a blue heading.",
                "explanation": (
                    "`line-height: 1.6` is a multiplier, not pixels, so it scales "
                    "with the text size."
                ),
            },
            "walkthrough": [
                "Create `styles.css` beside `index.html`.",
                "Link it in the head: `<link rel=\"stylesheet\" href=\"styles.css\">`.",
                "Write a `body` rule for font and colour.",
                "Refresh and confirm the change appears.",
                "Inspect an element and read its computed styles.",
            ],
            "activity": (
                "Change the body colour to three different values and watch the "
                "whole page change at once. That is inheritance."
            ),
            "exercise": {
                "title": "Style an existing page",
                "instructions": "Link a stylesheet and style body, h1, p and a.",
                "requirements": "Paste the CSS and the link tag you used.",
                "criteria": [
                    "External stylesheet linked correctly",
                    "Font, colour and spacing set on body",
                    "At least one link style",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which way of adding CSS is best for a site with many pages?",
                    "options": [("An external stylesheet", True), ("Inline style attributes", False), ("A style block per page", False), ("Attributes like bgcolor", False)],
                    "explanation": "One file styles every page.",
                },
                {
                    "prompt": "What does the cascade decide?",
                    "options": [("Which rule wins when rules conflict", True), ("Which font loads", False), ("How fast CSS downloads", False), ("Which HTML is valid", False)],
                    "explanation": "Specificity, order and importance feed into it.",
                },
                {
                    "prompt": "Which property inherits from parent to child?",
                    "options": [("color", True), ("margin", False), ("border", False), ("padding", False)],
                    "explanation": "Text properties inherit; box properties do not.",
                },
            ],
            "recap": "CSS rules style HTML, and the cascade settles conflicts.",
            "takeaways": [
                "Prefer one external stylesheet",
                "A rule is selector plus declarations",
                "Text properties inherit",
            ],
        },
        {
            "title": "CSS Selectors",
            "description": "Target exactly the elements you mean — no more.",
            "minutes": 25,
            "intro": (
                "A selector is a search query for elements. Precise selectors keep "
                "your CSS small and predictable."
            ),
            "objectives": [
                "Use element, class, id and attribute selectors",
                "Combine and nest selectors",
                "Use pseudo-classes and pseudo-elements",
                "Avoid over-specific selectors",
            ],
            "why": (
                "Most CSS bugs are selector bugs: a rule hits more elements than "
                "intended, or none at all."
            ),
            "explanation": (
                "Element selectors (`p`) hit every paragraph. Classes (`.card`) "
                "style a reusable group. Ids (`#hero`) should be rare. Attribute "
                "selectors (`input[type=\"email\"]`) are precise and readable.\n\n"
                "Combine with descendant (`.card a`), child (`.card > a`) and "
                "grouping (`h1, h2, h3`) selectors. Pseudo-classes describe state: "
                "`:hover`, `:focus-visible`, `:nth-child(2)`. Pseudo-elements create "
                "parts: `::before`, `::after`.\n\n"
                "Keep specificity low: one class is usually enough. Deep chains like "
                "`#app .layout .card .title` are hard to override later."
            ),
            "analogy": (
                "Selectors are like addressing a letter: a class is a street, an id "
                "is a house number. Sending to 'every house on every street' is an "
                "element selector."
            ),
            "terminology": [
                ("Class selector", "Targets elements with a given class."),
                ("Pseudo-class", "Matches a state, like hover or focus."),
                ("Pseudo-element", "Styles a part, like ::before."),
                ("Specificity", "How strongly a selector competes."),
            ],
            "code": {
                "title": "Selectors in one place",
                "language": "css",
                "code": """.card { padding: 1rem; }
.card > h2 { margin-top: 0; }
.card a:hover { text-decoration-thickness: 2px; }
.card:nth-child(2n) { background: #f8fafc; }
input[type="email"] { border-color: #2563eb; }
h1, h2, h3 { line-height: 1.2; }""",
                "output": "Cards with tight headings, striped backgrounds and a highlighted email field.",
                "explanation": (
                    "`> h2` only hits direct children, so headings nested deeper "
                    "are untouched."
                ),
            },
            "walkthrough": [
                "Start with the element, then add a class only if needed.",
                "Use `>` when you mean a direct child.",
                "Use pseudo-classes for interaction states.",
                "Group selectors that share declarations.",
                "Check specificity with DevTools.",
            ],
            "activity": (
                "Write one selector that styles only the second list item, and "
                "another that styles only links inside cards."
            ),
            "exercise": {
                "title": "Selector practice",
                "instructions": "Given a markup snippet, write five selectors: element, class, child, attribute and pseudo-class.",
                "requirements": "Submit the CSS with a comment naming each selector type.",
                "criteria": [
                    "Each selector matches only its intended elements",
                    "Specificity stays low",
                    "Comments explain intent",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which selector targets only direct children?",
                    "options": [(".card > a", True), (".card a", False), (".card + a", False), (".card ~ a", False)],
                    "explanation": "The child combinator is `>`.",
                },
                {
                    "prompt": "What does `:focus-visible` target?",
                    "options": [("Keyboard focus that should be shown", True), ("Any click", False), ("Disabled inputs", False), ("Visited links", False)],
                    "explanation": "It avoids showing focus rings on mouse clicks.",
                },
                {
                    "prompt": "Why avoid long descendant chains?",
                    "options": [("They are hard to override and slow to match", True), ("They are invalid CSS", False), ("They break inheritance", False), ("They disable hover", False)],
                    "explanation": "Simple selectors are easier to maintain.",
                },
            ],
            "recap": "Precise, low-specificity selectors keep CSS predictable.",
            "takeaways": [
                "Classes for reuse, ids rarely",
                "`>` for direct children",
                "Pseudo-classes handle state",
            ],
        },
        {
            "title": "Colors and Typography",
            "description": "Build a readable palette and type scale.",
            "minutes": 25,
            "intro": (
                "Good typography is invisible: readers simply find the page easy. "
                "Bad typography makes them leave without knowing why."
            ),
            "objectives": [
                "Use hex, rgb and hsl colours",
                "Build a small palette with custom properties",
                "Set a readable type scale and line height",
                "Check colour contrast",
            ],
            "why": (
                "Text is most of the web. Contrast and size decide whether people "
                "can read it at all, especially on phones in daylight."
            ),
            "explanation": (
                "Colours can be written as hex (`#2563eb`), `rgb()` or `hsl()`. "
                "`hsl()` is easiest to reason about: hue, saturation, lightness.\n\n"
                "Define a palette once with custom properties on `:root`, then use "
                "`var(--brand)`. Changing one value re-themes the site.\n\n"
                "For type, use a scale (1rem, 1.25rem, 1.5rem, 2rem), `line-height` "
                "between 1.4 and 1.7 for body text, and a measure of 45–75 "
                "characters. Body text should reach at least 4.5:1 contrast."
            ),
            "analogy": (
                "A palette is a football kit: a few colours, used consistently, "
                "look professional. Ten random colours look like a lost bet."
            ),
            "terminology": [
                ("Custom property", "A reusable CSS variable."),
                ("Contrast ratio", "Difference in luminance between colours."),
                ("Type scale", "A fixed set of font sizes."),
                ("Measure", "Line length in characters."),
            ],
            "code": {
                "title": "Palette and type",
                "language": "css",
                "code": """:root {
  --ink: #0f172a;
  --muted: #475569;
  --brand: #2563eb;
  --surface: #f8fafc;
}

body {
  color: var(--ink);
  font-size: 1rem;
  line-height: 1.6;
}

.prose { max-width: 65ch; }
.muted { color: var(--muted); }
h1 { font-size: 2rem; line-height: 1.2; }""",
                "output": "Dark readable text, a muted secondary colour and a capped line length.",
                "explanation": "`65ch` means 65 characters, so it adapts to font size.",
            },
            "walkthrough": [
                "Pick one brand colour and two neutrals.",
                "Declare them on `:root`.",
                "Set body size and line height.",
                "Cap the measure with `max-width`.",
                "Check contrast with DevTools.",
            ],
            "activity": (
                "Darken your muted colour until it passes 4.5:1 against white. "
                "Watch the ratio change live in DevTools."
            ),
            "exercise": {
                "title": "Design a type system",
                "instructions": "Create a palette of four colours and a type scale of four sizes, applied to a sample article.",
                "requirements": "Paste the CSS and the contrast ratio of body text.",
                "criteria": [
                    "All colours come from custom properties",
                    "Line height suits body text",
                    "Body contrast is at least 4.5:1",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which colour format is easiest to adjust by lightness?",
                    "options": [("hsl()", True), ("hex", False), ("named colours", False), ("rgb()", False)],
                    "explanation": "The third value is lightness.",
                },
                {
                    "prompt": "What is the minimum contrast for body text?",
                    "options": [("4.5:1", True), ("1.5:1", False), ("2:1", False), ("10:1", False)],
                    "explanation": "WCAG AA for normal text.",
                },
                {
                    "prompt": "Why cap line length with `ch` units?",
                    "options": [("Long lines are hard to track back", True), ("It loads faster", False), ("It fixes font size", False), ("It enables dark mode", False)],
                    "explanation": "45–75 characters is comfortable.",
                },
            ],
            "recap": "A small palette and a clear scale make text readable.",
            "takeaways": [
                "Custom properties centralise colour",
                "Contrast 4.5:1 for body text",
                "Cap the measure at 65ch",
            ],
        },
        {
            "title": "Backgrounds and Borders",
            "description": "Add depth and separation without clutter.",
            "minutes": 20,
            "intro": (
                "Backgrounds and borders separate content and add character. Used "
                "everywhere at once, they add noise."
            ),
            "objectives": [
                "Use background colour, image and gradient",
                "Control background size and position",
                "Style borders, radii and shadows",
                "Explain when a border beats a shadow",
            ],
            "why": (
                "Separation is how readers know where one card ends and the next "
                "begins. Too many borders look like a spreadsheet."
            ),
            "explanation": (
                "`background` accepts colour, image, gradient, position, size and "
                "repeat. `background-size: cover` fills an area without distortion.\n\n"
                "Borders have width, style and colour: `border: 1px solid #e2e8f0`. "
                "`border-radius` rounds corners. `box-shadow` adds depth.\n\n"
                "Pick one separation technique per design — usually a soft shadow "
                "or a light border, not both everywhere."
            ),
            "analogy": (
                "Borders are fences and shadows are shade. A garden with both "
                "around every flowerbed is hard to walk through."
            ),
            "terminology": [
                ("background-size", "How a background image fills its box."),
                ("border-radius", "Corner rounding."),
                ("box-shadow", "Outer or inner shadow around a box."),
                ("gradient", "A smooth blend between colours."),
            ],
            "code": {
                "title": "A card surface",
                "language": "css",
                "code": """.card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 0.75rem;
  box-shadow: 0 4px 12px rgb(15 23 42 / 0.08);
  padding: 1.5rem;
}

.hero {
  background:
    linear-gradient(rgb(15 23 42 / 0.6), rgb(15 23 42 / 0.6)),
    url("images/hero.jpg") center / cover no-repeat;
  color: #fff;
}""",
                "output": "A soft card and a dark-tinted hero image with readable white text.",
                "explanation": (
                    "The gradient is layered over the photo to guarantee contrast "
                    "for the text."
                ),
            },
            "walkthrough": [
                "Choose colour or image for the surface.",
                "Add a border or shadow, not both heavily.",
                "Round corners consistently.",
                "For hero images, add a dark overlay for contrast.",
                "Test the surface on a dark background.",
            ],
            "activity": (
                "Remove the overlay from the hero and check whether the text is "
                "still readable. Add it back and compare."
            ),
            "exercise": {
                "title": "Three surfaces",
                "instructions": "Build a card, a hero and a notice box, each separated clearly.",
                "requirements": "Paste the CSS and explain your separation choice.",
                "criteria": [
                    "Consistent corner radius",
                    "Text stays readable over images",
                    "Borders and shadows are not overused",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which value makes a background image fill without distortion?",
                    "options": [("cover", True), ("contain", False), ("repeat", False), ("auto", False)],
                    "explanation": "`cover` fills and crops; `contain` leaves gaps.",
                },
                {
                    "prompt": "Why layer a gradient over a hero photo?",
                    "options": [("To keep text readable", True), ("To reduce file size", False), ("To animate it", False), ("To fix aspect ratio", False)],
                    "explanation": "It guarantees contrast.",
                },
                {
                    "prompt": "What does `border-radius` change?",
                    "options": [("Corner rounding", True), ("Border colour", False), ("Border width", False), ("Box shadow", False)],
                    "explanation": "It rounds the corners.",
                },
            ],
            "recap": "Separate content deliberately, and protect text over images.",
            "takeaways": [
                "One separation technique per design",
                "Overlay photos behind text",
                "background-size: cover fills cleanly",
            ],
        },
        {
            "title": "The CSS Box Model",
            "description": "Every element is a box — learn its four layers.",
            "minutes": 25,
            "intro": (
                "That button is 2px too wide. The fix is never guesswork once you "
                "can see the box model."
            ),
            "objectives": [
                "Name the four layers of the box",
                "Use box-sizing: border-box",
                "Calculate real element size",
                "Inspect the box in DevTools",
            ],
            "why": (
                "Almost every spacing bug is a box model misunderstanding. "
                "Understanding it turns guesswork into arithmetic."
            ),
            "explanation": (
                "Each element has content, padding, border and margin. By default, "
                "`width` sets only the content width, so padding and border add to "
                "the visible size.\n\n"
                "`box-sizing: border-box` makes `width` include padding and border, "
                "which is what almost every layout expects. Set it globally.\n\n"
                "Margin is space outside the border and does not take the "
                "background colour. Padding is inside and does."
            ),
            "analogy": (
                "A parcel: the item is content, bubble wrap is padding, the box is "
                "the border and the gap on the shelf is margin."
            ),
            "terminology": [
                ("Content box", "Where text and images live."),
                ("Padding", "Space inside the border."),
                ("Border", "The edge of the box."),
                ("Margin", "Space outside the box."),
            ],
            "image": {
                "file": "css-box-model.svg",
                "alt": "Diagram of the CSS box model: content in the centre, surrounded by padding, then border, then margin.",
                "caption": "Content, padding, border, margin — from the inside out.",
            },
            "code": {
                "title": "Predictable sizing",
                "language": "css",
                "code": """*,
*::before,
*::after { box-sizing: border-box; }

.card {
  width: 20rem;
  padding: 1.5rem;
  border: 1px solid #e2e8f0;
  margin-bottom: 1rem;
}""",
                "output": "A card exactly 20rem wide including padding and border.",
                "explanation": (
                    "Without border-box the card would be 20rem + 3rem + 2px, which "
                    "breaks grid alignment."
                ),
            },
            "walkthrough": [
                "Set border-box globally.",
                "Give a card a width, padding and border.",
                "Inspect the box model diagram in DevTools.",
                "Compare the declared width with the visible width.",
                "Remove border-box and observe the difference.",
            ],
            "activity": (
                "In DevTools, hover the box-model diagram. The coloured bands show "
                "exactly which layer each value affects."
            ),
            "exercise": {
                "title": "Calculate the box",
                "instructions": "Given width 300px, padding 20px, border 2px and border-box, calculate the visible width and content width.",
                "requirements": "Show your arithmetic and confirm with DevTools.",
                "criteria": [
                    "Visible width is 300px",
                    "Content width is 256px",
                    "Reasoning is explained",
                ],
            },
            "quiz": [
                {
                    "prompt": "With border-box, what does width include?",
                    "options": [("Content, padding and border", True), ("Content only", False), ("Content and margin", False), ("Everything including margin", False)],
                    "explanation": "Margin is always outside the declared width.",
                },
                {
                    "prompt": "Which layer shows the element's background colour?",
                    "options": [("Padding and content", True), ("Margin", False), ("Outside the border", False), ("None", False)],
                    "explanation": "Background extends under padding and border, not margin.",
                },
                {
                    "prompt": "Why set border-box globally?",
                    "options": [("It makes widths predictable", True), ("It speeds rendering", False), ("It enables Flexbox", False), ("It removes margins", False)],
                    "explanation": "Declared width becomes the real outer width.",
                },
            ],
            "recap": "Know the four layers and size boxes with border-box.",
            "takeaways": [
                "Content, padding, border, margin",
                "border-box makes width predictable",
                "Inspect the box diagram when confused",
            ],
        },
        {
            "title": "Margins and Padding",
            "description": "Create rhythm with a spacing scale.",
            "minutes": 20,
            "intro": (
                "Spacing is the difference between a tidy page and a cramped one. "
                "A small scale, used consistently, does most of the work."
            ),
            "objectives": [
                "Choose margin vs padding",
                "Understand margin collapse",
                "Use a spacing scale with custom properties",
                "Centre a container with auto margins",
            ],
            "why": (
                "Random spacing values make a page look unfinished. Consistent "
                "steps make it feel designed even with plain colours."
            ),
            "explanation": (
                "Padding pushes content away from its own border; margin pushes "
                "other elements away. Use padding for a card's inner breathing "
                "room and margin for gaps between sections.\n\n"
                "Vertical margins between siblings **collapse** to the larger "
                "value, so 20px and 30px become 30px, not 50px. Padding never "
                "collapses.\n\n"
                "Pick a scale: 4, 8, 12, 16, 24, 32, 48. Store it as custom "
                "properties and use nothing else."
            ),
            "analogy": (
                "Padding is the space between a picture and its frame; margin is "
                "the gap between two frames on the wall."
            ),
            "terminology": [
                ("Margin collapse", "Vertical margins merging into the larger one."),
                ("Spacing scale", "A fixed set of allowed gaps."),
                ("auto margin", "Splits leftover space, centring a block."),
                ("Inline margin", "Left and right spacing."),
            ],
            "code": {
                "title": "A spacing scale",
                "language": "css",
                "code": """:root {
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 1rem;
  --space-4: 1.5rem;
  --space-5: 2rem;
}

.section { margin-block: var(--space-5); }
.card { padding: var(--space-4); }
.container {
  max-width: 72rem;
  margin-inline: auto;
  padding-inline: var(--space-3);
}""",
                "output": "Even vertical rhythm and a centred container.",
                "explanation": (
                    "`margin-block` and `padding-inline` are logical properties that "
                    "follow writing direction."
                ),
            },
            "walkthrough": [
                "Choose your scale values.",
                "Replace every hard-coded gap with a token.",
                "Use padding inside components, margin between them.",
                "Centre the page container with auto inline margins.",
                "Check the rhythm at two screen sizes.",
            ],
            "activity": (
                "Find three margins in your CSS that are not on your scale and "
                "replace them with the nearest token."
            ),
            "exercise": {
                "title": "Spacing audit",
                "instructions": "Restyle a page so every gap comes from a five-step scale.",
                "requirements": "Paste the tokens and list the values you replaced.",
                "criteria": [
                    "Only scale values used",
                    "Padding inside, margin outside",
                    "Container is centred",
                ],
            },
            "quiz": [
                {
                    "prompt": "Two stacked blocks have 20px and 30px vertical margins. Gap?",
                    "options": [("30px", True), ("50px", False), ("10px", False), ("20px", False)],
                    "explanation": "Vertical margins collapse to the larger value.",
                },
                {
                    "prompt": "Which creates space inside a card?",
                    "options": [("padding", True), ("margin", False), ("border", False), ("outline", False)],
                    "explanation": "Padding is inside the border.",
                },
                {
                    "prompt": "How do you centre a container horizontally?",
                    "options": [("margin-inline: auto", True), ("text-align: center", False), ("vertical-align: middle", False), ("position: absolute", False)],
                    "explanation": "Auto inline margins split the leftover space.",
                },
            ],
            "recap": "Use padding inside, margin outside, and one spacing scale.",
            "takeaways": [
                "Vertical margins collapse",
                "Padding never collapses",
                "A small scale beats random values",
            ],
        },
        {
            "title": "Flexbox",
            "description": "Lay items out along one axis and share space.",
            "minutes": 30,
            "intro": (
                "Menus, card rows, centred buttons: Flexbox handles the layouts you "
                "build every day with three or four properties."
            ),
            "objectives": [
                "Use display: flex and flex-direction",
                "Align with justify-content and align-items",
                "Control sizing with flex and gap",
                "Wrap items responsively",
            ],
            "why": (
                "Before Flexbox, centring vertically was a trick. Now it is two "
                "lines, and it works at any size."
            ),
            "explanation": (
                "`display: flex` makes children lay out along the **main axis**. "
                "`justify-content` aligns along it; `align-items` aligns across it.\n\n"
                "`gap` spaces items without margin hacks. `flex: 1` lets items share "
                "leftover space; `flex: 1 1 18rem` grows, shrinks and prefers an "
                "18rem base.\n\n"
                "`flex-wrap: wrap` lets items move to the next line. Combine it with "
                "`flex-basis` for responsive rows without media queries."
            ),
            "analogy": (
                "Flexbox is a row of seats on a bus: people spread out evenly, or "
                "sit at the ends, depending on how you set the seating rule."
            ),
            "terminology": [
                ("Main axis", "The direction items flow."),
                ("Cross axis", "Perpendicular to the main axis."),
                ("flex-basis", "The preferred starting size."),
                ("gap", "Space between items."),
            ],
            "image": {
                "file": "flexbox-grid.svg",
                "alt": "Two diagrams side by side: Flexbox items along one axis, and a CSS Grid with rows and columns.",
                "caption": "Flexbox works on one axis; Grid works on two.",
            },
            "code": {
                "title": "Navigation and card row",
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

.cards > * { flex: 1 1 18rem; }""",
                "output": "A bar with items at each end and cards that wrap into rows.",
                "explanation": (
                    "`space-between` pushes the first and last items to the edges "
                    "with equal gaps between the rest."
                ),
            },
            "walkthrough": [
                "Set display: flex on the container.",
                "Choose row or column.",
                "Align the main axis with justify-content.",
                "Align the cross axis with align-items.",
                "Add gap, then wrapping if needed.",
            ],
            "activity": (
                "Centre a box both horizontally and vertically with Flexbox in "
                "under five lines."
            ),
            "exercise": {
                "title": "Pricing row",
                "instructions": "Lay out three pricing cards that wrap on narrow screens and keep buttons aligned at the bottom.",
                "requirements": "Paste the CSS and explain how you aligned the buttons.",
                "criteria": [
                    "Flex container with gap",
                    "Cards wrap",
                    "Buttons align across cards",
                ],
            },
            "quiz": [
                {
                    "prompt": "Which property aligns along the main axis?",
                    "options": [("justify-content", True), ("align-items", False), ("place-self", False), ("order", False)],
                    "explanation": "align-items handles the cross axis.",
                },
                {
                    "prompt": "What does `flex: 1` mean?",
                    "options": [("Grow and shrink to share space", True), ("Fixed 1px width", False), ("One row only", False), ("Opacity 1", False)],
                    "explanation": "Shorthand for `1 1 0`.",
                },
                {
                    "prompt": "Which property adds space between flex items?",
                    "options": [("gap", True), ("padding", False), ("border-spacing", False), ("margin-block", False)],
                    "explanation": "No trailing margin needed.",
                },
            ],
            "recap": "Flexbox arranges one axis and shares space with flex and gap.",
            "takeaways": [
                "justify-content = main axis",
                "align-items = cross axis",
                "flex shorthand controls growth",
            ],
        },
        {
            "title": "CSS Grid",
            "description": "Build two-dimensional layouts with explicit tracks.",
            "minutes": 30,
            "intro": (
                "When the design has rows *and* columns, Grid is the tool. It also "
                "gives you the shortest responsive card layout in CSS."
            ),
            "objectives": [
                "Define grid-template-columns and rows",
                "Use fr units and repeat()",
                "Place items across lines",
                "Build a responsive auto-fit grid",
            ],
            "why": (
                "Grid removes the need for wrapper divs and float hacks, and keeps "
                "the markup describing content rather than layout."
            ),
            "explanation": (
                "`display: grid` with `grid-template-columns: 16rem 1fr` creates two "
                "tracks. `fr` units share the remaining space.\n\n"
                "`repeat(auto-fit, minmax(16rem, 1fr))` creates as many columns as "
                "fit, each at least 16rem — a responsive gallery with no media "
                "query.\n\n"
                "Place items with `grid-column: 1 / -1` to span every column, and "
                "use `gap` for spacing. Grid for layout, Flexbox for aligning "
                "within a component."
            ),
            "analogy": (
                "Grid is a chessboard: every square is addressable. Flexbox is a "
                "queue: order matters, but there are no columns."
            ),
            "terminology": [
                ("Track", "A row or column."),
                ("fr", "A fraction of the free space."),
                ("auto-fit", "Creates as many tracks as fit."),
                ("Span", "How many tracks an item covers."),
            ],
            "image": {
                "file": "flexbox-grid.svg",
                "alt": "Two diagrams side by side: Flexbox items along one axis, and a CSS Grid with rows and columns.",
                "caption": "Grid gives you rows and columns at once.",
            },
            "code": {
                "title": "Page shell and gallery",
                "language": "css",
                "code": """.page {
  display: grid;
  grid-template-columns: 16rem 1fr;
  gap: 2rem;
}

.gallery {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr));
  gap: 1.5rem;
}

@media (max-width: 48rem) {
  .page { grid-template-columns: 1fr; }
}""",
                "output": "Sidebar plus content on desktop, stacked on mobile, with a self-fitting gallery.",
                "explanation": (
                    "The media query only changes the page shell; the gallery needs "
                    "none at all."
                ),
            },
            "walkthrough": [
                "Set display: grid on the container.",
                "Define columns with fr units.",
                "Add gap.",
                "For cards, use repeat(auto-fit, minmax(...)).",
                "Test at 320px and 1280px.",
            ],
            "activity": (
                "Change `auto-fit` to `auto-fill` and compare the last row. "
                "`auto-fit` collapses empty tracks; `auto-fill` keeps them."
            ),
            "exercise": {
                "title": "Responsive article layout",
                "instructions": "Build a sidebar and main column that become one column below 48rem.",
                "requirements": "Paste the CSS and the widths you tested.",
                "criteria": [
                    "Grid defines both columns",
                    "Breakpoint is content-driven",
                    "No horizontal scrolling at 320px",
                ],
            },
            "quiz": [
                {
                    "prompt": "What does `1fr` mean?",
                    "options": [("One fraction of the free space", True), ("One pixel", False), ("One row", False), ("Fixed 1rem", False)],
                    "explanation": "Fractions share leftover space.",
                },
                {
                    "prompt": "Which creates a responsive card grid without media queries?",
                    "options": [
                        ("repeat(auto-fit, minmax(16rem, 1fr))", True),
                        ("grid-template-columns: 3", False),
                        ("display: inline-block", False),
                        ("float: left", False),
                    ],
                    "explanation": "It fits as many tracks as the container allows.",
                },
                {
                    "prompt": "Grid is preferable to Flexbox when…",
                    "options": [("You need rows and columns together", True), ("You align one row", False), ("You centre text", False), ("You animate colours", False)],
                    "explanation": "Two dimensions is Grid's strength.",
                },
            ],
            "recap": "Grid handles two-dimensional layout and self-fitting card grids.",
            "takeaways": [
                "fr shares free space",
                "auto-fit builds responsive grids",
                "Span with 1 / -1",
            ],
        },
        {
            "title": "Responsive Web Design",
            "description": "Make one page work from phone to desktop.",
            "minutes": 30,
            "intro": (
                "More than half of your visitors are on a phone. Responsive design "
                "is not a separate site — it is one page that adapts."
            ),
            "objectives": [
                "Write mobile-first media queries",
                "Use fluid widths and max-width",
                "Keep tap targets large enough",
                "Test at 320px, 768px and 1280px",
            ],
            "why": (
                "A desktop-only layout on a phone means zooming, horizontal "
                "scrolling and lost users."
            ),
            "explanation": (
                "Start with the small-screen layout using simple stacking, then add "
                "complexity in `min-width` queries as space grows.\n\n"
                "Prefer fluid sizing: `max-width`, percentages, `min()`, `clamp()`. "
                "Reserve fixed widths for small components.\n\n"
                "Tap targets should be at least 44×44px. Test with the viewport "
                "resizer, not just by shrinking the window, and check that nothing "
                "overflows horizontally."
            ),
            "analogy": (
                "Responsive design is water: it takes the shape of its container "
                "instead of demanding a new container."
            ),
            "terminology": [
                ("Breakpoint", "A width where the layout changes."),
                ("Mobile first", "Base styles for small screens, then enhance."),
                ("Fluid", "Sizing that adapts to available space."),
                ("Tap target", "The clickable area of a control."),
            ],
            "code": {
                "title": "Mobile first",
                "language": "css",
                "code": """.features {
  display: grid;
  gap: 1.5rem;
  grid-template-columns: 1fr;
}

@media (min-width: 48rem) {
  .features { grid-template-columns: repeat(2, 1fr); }
}

@media (min-width: 64rem) {
  .features { grid-template-columns: repeat(3, 1fr); }
}

img { max-width: 100%; height: auto; }""",
                "output": "One column on phones, two on tablets, three on desktop.",
                "explanation": (
                    "`min-width` queries add rules as space increases, which keeps "
                    "the base stylesheet small."
                ),
            },
            "walkthrough": [
                "Write the phone layout with no media query.",
                "Resize until the layout looks cramped.",
                "Add a min-width query at that width.",
                "Repeat for the next size.",
                "Check overflow at 320px.",
            ],
            "activity": (
                "Resize a page to 320px and look for horizontal scrolling. Find the "
                "element causing it with DevTools."
            ),
            "exercise": {
                "title": "Responsive card section",
                "instructions": "Make a card section show 1, 2 and 3 columns at phone, tablet and desktop widths.",
                "requirements": "Paste the CSS and the breakpoints you chose.",
                "criteria": [
                    "Mobile-first queries",
                    "No overflow at 320px",
                    "Tap targets at least 44px",
                ],
            },
            "quiz": [
                {
                    "prompt": "Why write mobile-first?",
                    "options": [("Base styles stay simple and CSS stays smaller", True), ("Phones load faster", False), ("It is required by HTML", False), ("It avoids images", False)],
                    "explanation": "You add complexity only when space allows.",
                },
                {
                    "prompt": "What most often causes horizontal scrolling on phones?",
                    "options": [("Fixed widths wider than the viewport", True), ("rem units", False), ("Grid", False), ("Large line height", False)],
                    "explanation": "Fluid widths prevent it.",
                },
                {
                    "prompt": "A comfortable tap target is about…",
                    "options": [("44×44px", True), ("10×10px", False), ("200×200px", False), ("1×1px", False)],
                    "explanation": "Small targets cause mis-taps.",
                },
            ],
            "recap": "Build for the phone, then add complexity with min-width queries.",
            "takeaways": [
                "Mobile first",
                "Fluid widths, no overflow",
                "44px tap targets",
            ],
        },
        {
            "title": "Building a Complete Styled Website",
            "description": "Turn the phase into a polished, responsive site.",
            "minutes": 30,
            "intro": (
                "You have all the CSS tools. Now use them together on a real "
                "landing page with a hero, features, testimonials and a call to "
                "action."
            ),
            "objectives": [
                "Plan a design system before coding",
                "Combine Grid and Flexbox",
                "Keep spacing and type consistent",
                "Run a final quality pass",
            ],
            "why": (
                "Real sites mix techniques. The skill is choosing the simplest tool "
                "for each section instead of forcing one everywhere."
            ),
            "explanation": (
                "Start with tokens: colours, spacing, radius, shadow. Then build "
                "sections one at a time, checking each at phone width before moving "
                "on.\n\n"
                "Use Grid for page-level layout and Flexbox inside components such "
                "as a card footer. Keep one h1 and let sections use h2.\n\n"
                "Finish with a quality pass: contrast, focus states, overflow, "
                "broken images, and a keyboard-only walkthrough."
            ),
            "analogy": (
                "A design system is a recipe card. Once written, anyone can cook the "
                "same dish — including future you."
            ),
            "terminology": [
                ("Design token", "A named design decision, like --space-3."),
                ("Component", "A reusable styled block, like a card."),
                ("Focus state", "How a control looks when focused."),
                ("Quality pass", "A final checklist run before shipping."),
            ],
            "code": {
                "title": "Section layout",
                "language": "css",
                "code": """.hero {
  display: grid;
  gap: 2rem;
  padding-block: 4rem;
}

@media (min-width: 60rem) {
  .hero {
    grid-template-columns: 1.2fr 1fr;
    align-items: center;
  }
}

.card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

:focus-visible {
  outline: 3px solid #2563eb;
  outline-offset: 2px;
}""",
                "output": "A hero that stacks on phones and splits on desktop, with visible keyboard focus.",
                "explanation": (
                    "The focus style is not decoration: without it, keyboard users "
                    "lose their place."
                ),
            },
            "walkthrough": [
                "Write tokens first.",
                "Build the hero, then features, then social proof.",
                "Check each section at 320px.",
                "Add focus styles globally.",
                "Run the quality pass and fix what it finds.",
            ],
            "activity": (
                "Tab through your finished page. Can you always see where you are "
                "and reach every link?"
            ),
            "exercise": {
                "title": "Complete landing page",
                "instructions": "Build a landing page with hero, three features, one testimonial and a CTA.",
                "requirements": "Paste the repository or live URL and your breakpoints.",
                "criteria": [
                    "Consistent spacing and type",
                    "Works at 320px and 1280px",
                    "Visible focus states",
                ],
            },
            "quiz": [
                {
                    "prompt": "When should a section use Flexbox instead of Grid?",
                    "options": [("When aligning items on one axis", True), ("When placing rows and columns", False), ("When animating", False), ("When hiding content", False)],
                    "explanation": "One axis is Flexbox's job.",
                },
                {
                    "prompt": "What belongs in a design token set?",
                    "options": [("Colours, spacing, radius, shadow", True), ("Every HTML tag", False), ("Only fonts", False), ("JavaScript functions", False)],
                    "explanation": "Tokens name repeated decisions.",
                },
                {
                    "prompt": "Why add `:focus-visible` styles?",
                    "options": [("Keyboard users must see the focused element", True), ("It makes pages faster", False), ("It replaces hover", False), ("It hides outlines", False)],
                    "explanation": "Focus visibility is an accessibility requirement.",
                },
            ],
            "recap": "A polished site comes from tokens, simple layouts and a quality pass.",
            "takeaways": [
                "Tokens before components",
                "Grid for layout, Flexbox inside",
                "Focus states are mandatory",
            ],
        },
    ],
    "exam": [
        {
            "prompt": "Which property changes text colour?",
            "options": [("color", True), ("background", False), ("font-style", False), ("text-color", False)],
            "explanation": "`color` sets the text colour.",
        },
        {
            "prompt": "Which selector has the highest specificity?",
            "options": [("#hero", True), (".hero", False), ("section", False), ("*", False)],
            "explanation": "Ids outrank classes and elements.",
        },
        {
            "prompt": "What does `box-sizing: border-box` include in the width?",
            "options": [("Padding and border", True), ("Margin only", False), ("Content only", False), ("Outline", False)],
            "explanation": "Margin stays outside.",
        },
        {
            "prompt": "Two sibling blocks have 10px and 25px vertical margins. The gap is…",
            "options": [("25px", True), ("35px", False), ("10px", False), ("15px", False)],
            "explanation": "Vertical margins collapse.",
        },
        {
            "prompt": "Which display value lays children out in one dimension?",
            "options": [("flex", True), ("grid", False), ("block", False), ("table", False)],
            "explanation": "Flexbox is one-dimensional.",
        },
        {
            "prompt": "Which property aligns flex items on the cross axis?",
            "options": [("align-items", True), ("justify-content", False), ("flex-wrap", False), ("order", False)],
            "explanation": "justify-content handles the main axis.",
        },
        {
            "prompt": "What does `1fr` represent?",
            "options": [("One fraction of free space", True), ("One pixel", False), ("One percent", False), ("One rem", False)],
            "explanation": "Grid fractions share remaining space.",
        },
        {
            "prompt": "Which creates a responsive card grid with no media query?",
            "options": [
                ("repeat(auto-fit, minmax(16rem, 1fr))", True),
                ("display: inline", False),
                ("float: left", False),
                ("width: 33%", False),
            ],
            "explanation": "auto-fit adapts to available width.",
        },
        {
            "prompt": "Mobile-first CSS means…",
            "options": [
                ("Base styles target small screens, then min-width adds complexity", True),
                ("Only caring about phones", False),
                ("Using max-width everywhere", False),
                ("Hiding content on desktop", False),
            ],
            "explanation": "Progressive enhancement by width.",
        },
        {
            "prompt": "Which unit is best for line length?",
            "options": [("ch", True), ("px", False), ("vh", False), ("deg", False)],
            "explanation": "`ch` measures characters.",
        },
        {
            "prompt": "Minimum contrast ratio for body text is…",
            "options": [("4.5:1", True), ("2:1", False), ("1.2:1", False), ("7.5:1", False)],
            "explanation": "WCAG AA for normal text.",
        },
        {
            "prompt": "Which value makes a background image fill its box?",
            "options": [("cover", True), ("contain", False), ("repeat-x", False), ("auto", False)],
            "explanation": "`cover` fills and crops.",
        },
        {
            "prompt": "What does `gap` do in Flexbox and Grid?",
            "options": [("Spaces items without margins", True), ("Sets row height", False), ("Adds padding", False), ("Changes order", False)],
            "explanation": "It is the cleanest way to space items.",
        },
        {
            "prompt": "Which selector targets a direct child only?",
            "options": [(".card > a", True), (".card a", False), (".card ~ a", False), (".card + div a", False)],
            "explanation": "The `>` combinator.",
        },
        {
            "prompt": "Why define colours as custom properties?",
            "options": [("One change updates the whole theme", True), ("They load faster", False), ("They are required", False), ("They enable Grid", False)],
            "explanation": "Tokens centralise decisions.",
        },
        {
            "prompt": "Which pseudo-class shows a keyboard focus ring?",
            "options": [(":focus-visible", True), (":hover", False), (":active", False), (":visited", False)],
            "explanation": "It avoids rings on mouse clicks while keeping them for keyboards.",
        },
        {
            "prompt": "What does `margin-inline: auto` do?",
            "options": [("Centres a block horizontally", True), ("Centres text", False), ("Removes vertical margin", False), ("Adds padding", False)],
            "explanation": "Auto inline margins split leftover space.",
        },
        {
            "prompt": "Which is a logical property?",
            "options": [("padding-inline", True), ("padding-left", False), ("margin-top", False), ("border-right", False)],
            "explanation": "Logical properties follow writing direction.",
        },
        {
            "prompt": "How many h1 elements should a page have?",
            "options": [("One", True), ("One per section", False), ("Any number", False), ("None", False)],
            "explanation": "One page topic.",
        },
        {
            "prompt": "What is the quickest way to find the element causing horizontal scroll?",
            "options": [
                ("Inspect elements at 320px in DevTools", True),
                ("Delete the CSS", False),
                ("Reload the page", False),
                ("Disable JavaScript", False),
            ],
            "explanation": "DevTools shows the overflowing box.",
        },
    ],
    "project": {
        "title": "Phase 2 Project — Responsive Styled Website",
        "description": "A mobile-first, fully styled multi-section website.",
        "instructions": (
            "Take the Phase 1 site and style it completely: tokens, type scale, "
            "hero, cards and navigation. It must work from 320px to 1440px with "
            "visible focus states."
        ),
        "objectives": [
            "Build a design token system",
            "Combine Grid and Flexbox",
            "Ship a responsive layout",
        ],
        "requirements": [
            "Colour and spacing tokens",
            "Responsive navigation",
            "Grid or Flexbox layout used deliberately",
            "No horizontal scroll at 320px",
            "Visible keyboard focus",
        ],
        "technologies": ["HTML", "CSS"],
        "criteria": [
            "Visual hierarchy",
            "Responsive behaviour",
            "Consistency of spacing",
            "Accessibility of contrast and focus",
        ],
        "format": "Repository URL plus a live URL if available.",
    },
}
