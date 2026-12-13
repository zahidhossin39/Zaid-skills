# Components

Every lesson page is built from these blocks. The working example is [examples/lessons/01-variables-1.html](examples/lessons/01-variables-1.html): copy its head, body attributes and script tags. Every block's look comes from `assets/site.css` and the rules in [DESIGN.md](DESIGN.md); lessons add no colors, fonts or inline styles of their own.

## Page skeleton

```html
<body data-page="02-loops-1" data-root=".." data-lang="js">
  <h1>...</h1><p class="lede">The problem this page solves, in one or two sentences.</p>
  ...concept sections, new symbols, exercises...
  <p class="source">Sources: <a href="...">...</a></p>
  <script src="../course.js"></script>
  <script src="../assets/icons.js"></script>     <!-- first: every widget uses its icons -->
  <script src="../assets/nav.js"></script>       <!-- before every widget below -->
  <script src="../assets/playground.js"></script>
  <script src="../assets/exercises.js"></script>
  <script src="../assets/scrubber.js"></script>
  <script src="../assets/words.js"></script>
  <script src="../assets/concept.js"></script>
  <script src="../assets/symbols.js"></script>
  <script src="../assets/task.js"></script>      <!-- only with an editor task -->
  <script src="../assets/boss.js"></script>      <!-- only with a challenge -->
  <script src="../assets/view3d.js"></script>    <!-- only with a 3D scene -->
</body>
```

`nav.js` wraps the page in the three-column shell (curriculum, page, "On this page" from the `h2`s), adds the breadcrumb, theme switch and next/previous links, and tracks progress. `data-page` must match the page `id` in `course.js`. `data-lang` sets the language for symbol names (`js`, `python`, or a pack's language).

## Explaining

**Concept section.** One per concept, an article section (no card around it). Its `id` must match the concept `id` in `course.js`, so the sidebar can link to it.

```html
<section class="concept" id="variable" data-name="Variable">
  <h2>Variable</h2>
  <p class="what">What it is, in one or two sentences.</p>
  <div class="codeblock"><span class="file">score.js</span><pre>let score = 10</pre></div>
  <p class="why">Why it exists: the problem it solves.</p>
  <div class="where"><p>Where it appears in real software.</p></div>
  ...a labeled visual: a 3D scene, a step-through, or a figure with a caption...
  <div class="real-code"><div class="codeblock"><span class="file">cart.js</span><pre>...</pre></div></div>
  <ul class="mistakes"><li>A mistake beginners make, and what happens.</li></ul>
  <div class="video" data-youtube="VIDEO_ID" data-start="0" data-title="..." data-channel="..."></div>
</section>
```

`concept.js` adds the part headings with icons, shows `where` as a callout, and turns `video` into a collapsed "Watch a short explanation" panel that loads the embed only when opened.

**Videos.** One per concept, under about 15 minutes, from the trusted channels in the pack. Before using an id, confirm it exists and allows embedding: `https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=ID&format=json` must return 200 with the expected title and channel. Set `data-start` to the second where the relevant part begins.

**Code blocks.** Wrap code in `.codeblock` with a `.file` tab naming the file (or the language) whenever the learner should picture where it lives.

**Callouts.** `<div class="callout tip">`, `callout warn`, `callout use` (real-world use), or plain `callout` (info). Start with `LCIcon` markup or leave the icon to `concept.js`.

**Plain words / real terms.** Write jargon as `<span class="term" data-real="variable">named box</span>`. Pair whole paragraphs as `<p class="plain">` and `<p class="real">`. A switch appears in the top bar and remembers the learner's choice. Use it for every new term on the page that introduces it.

**Symbols.** Every symbol inside a `<pre>` gets a hover and focus popover automatically: its name, how to say it, what it does, and a link to the course cheat sheet (`symbols.html`). Also add one box per page:

```html
<div class="new-symbols" data-symbols="=,===,{}"></div>   <!-- or data-symbols="auto" -->
```

Symbols the built-in table lacks go in the course's `course.js` as `window.COURSE_SYMBOLS = [{sym, name, say, group, meaning, example, langs}]`, taken from the pack. Add `data-no-symbols` to a `<pre>` to skip it.

## Seeing

**3D scene.** `<div class="card view3d" data-scene="NAME" data-values='JSON'>` with a `.tag` and a one-line `<p>`. Drag to rotate and scroll to zoom. Each part carries a label (name, value, index, top of stack), and a "What you are looking at" line explains the mapping; override it with `data-legend`.
- `variables`, `{"score": 10}`: crates labeled with name and value.
- `list`, `[3, 7, 1]`: cubes with index labels; append, pop, look up an index.
- `loop`, `{"items": [2, 4, 6], "var": "n"}`: a token visits each item and stops after the last.
- `stack`, `{"calls": ["main()", "greet()"]}`: calls stacked as plates; call and return.

**Live link.** Add `data-code-for="PLAYGROUND_ID"` to make the scene follow a JavaScript playground's code as the learner types: variables show every top-level variable; list and loop follow the array named in `data-var` (default: the first array). Use the live link whenever a concept has a 3D scene and a playground on the same page.

**Step through.** `card scrubber` with `data-lang` and code in a `<pre>`: runs the code line by line, showing each variable and the output. Every playground also has a Step through button for the learner's own code.

## Practicing

A practice block is a `.card` with a `.tag` label (Predict, Try it, Order it, Fix it, Make it, Challenge). Add `exercise` to every block the learner must pass; the page is done when every `.exercise` passes, and each pass adds XP.

**Predict.** `card exercise predict`. Code in a `<pre>`, options in `<script type="application/json" class="options">[{"text": "15", "right": true, "why": "..."}, {"text": "10", "why": "..."}]</script>`. Each wrong option's `why` names the misconception it catches. Keep options the same shape and length.

**Playground.** `card exercise playground` with an `id`, `data-lang="js"` or `"python"`, a `<p>` task, a `<textarea>` with starter code, and tests:

```html
<script type="application/json" class="pg-tests">{
  "tests": [{"name": "Make a variable named lives", "code_has": "let\\s+lives\\s*=", "hints": ["idea", "where to look", "near-answer"]}],
  "success": "One line on what they just proved they can do."
}</script>
```

Checks: `expect` (whole output, trimmed), `output_has`, `code_has` (regex), `code_lacks` (regex). The first failing test drives a three-step hint ladder; after the last hint the learner can copy everything for Claude. Leave out tests (and the `exercise` class) for a free sandbox.

**Order it.** `card exercise parsons` with the correct program in a `<pre>`; the page shuffles the lines. Optional `data-hints='["...", "..."]'` and `data-success`.

**Editor task.** For work that needs files, a terminal, or more than about 20 lines. The learner downloads starter files, builds in VS Code, and pastes the output (and optionally the code) back to be checked.

```html
<div class="card exercise task" data-xp="30" data-lang="js" data-run="node wallet.js">
  <h3>Build a tiny wallet in VS Code</h3>
  <ol class="steps"><li>...</li></ol>
  <script type="application/json" class="task-files">{"wallet.js": "// starter\n"}</script>
  <script type="application/json" class="pg-tests">{"tests": [...], "success": "..."}</script>
</div>
```

**Challenge.** A playground with `class="card exercise playground boss" data-xp="50" data-boss="Fix the broken counter"`. Buggy or messy starter code, 3 to 5 tests; each passing test takes a bar off. One per lesson, at the end of its last page, mixing the new skill with an older one.

## Automatic

- **Made no sense.** Every card gets a help button that marks it and copies a re-explain request for the learner to paste into chat. The course home lists every marked part. When one is pasted, re-teach it a different way (a picture or an everyday example, then one check question) and consider a learning record.
- **Roadmap.** The course home shows every lesson as done, current, due for review, or locked. `LCMap.reviewDue()` returns lessons due for spaced review.
- **Concepts page and symbols cheat sheet.** Built from `course.js` and the symbol table; linked from every sidebar.

## Rules

- Python runs through Pyodide from a CDN (a few seconds on first run). JavaScript runs instantly in a sandboxed iframe with a time limit.
- A new reusable widget goes in `assets/` as its own file, follows [DESIGN.md](DESIGN.md), and gets a section here. Code a second lesson would copy never lives inline in a lesson.
