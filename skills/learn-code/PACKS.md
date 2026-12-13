# Field packs

A **pack** tells you how to teach one field: its roadmap of concepts, its symbols, the lesson types that fit it, and the widgets its lessons use. Packs live in [packs/](packs/). The course records its pack in `course.js` as `pack: 'javascript'`.

## Pick the pack

1. Match the learner's mission to a pack in `packs/`. A course may use one main pack and borrow lesson types from another (a web course uses `web` and `javascript`).
2. If a pack exists but its status line says `starter`, finish it with the recipe below before writing the first lesson.
3. If no pack fits, write a new one with the recipe below.

## Research standard

A pack decides what a learner spends weeks on, so its research must be deep and evidenced. Nothing in a pack comes from memory.

- **Sources.** Use primary, high-trust sources: official docs and specs (MDN, python.org, OWASP, NIST, the framework's own docs), recognized curricula (roadmap.sh, CS50, fast.ai, freeCodeCamp, university course pages), and working practitioners' published guides. Marketing pages and content farms do not count.
- **Two sources per roadmap decision.** Every concept on the roadmap and its order is backed by at least two independent sources that agree. Record them.
- **Delegate the legwork when the user's setup says so.** If the user's instructions route research to another agent (such as the Spawn-Gemini skill), use it, then read its sources yourself before trusting them.
- **Check freshness.** Note the version the sources describe (ES2024, Python 3.12, Node 22) and prefer current material. Mark anything version-specific.
- **Record evidence in the pack.** Every pack ends with a `## Sources` list: each link with one line on what it backed.
- **Done when** every roadmap concept has two sources, every symbol has a meaning checked against official docs, and nothing in the pack is marked "unverified".

## Pack format

Copy this shape. Keep a pack under about 150 lines; move big tables into the course's own files.

```md
# Pack: {field}
Status: complete | starter
Languages and tools: {e.g. JavaScript (browser + Node 22)}

## Roadmap
Modules in teaching order. Each module lists its concepts, each with a one-line meaning.
Mark the concepts a beginner must see visually (a 3D scene, a step-through, a diagram).

## Symbols
Symbols this field uses beyond the built-in table in assets/symbols.js, as rows for
window.COURSE_SYMBOLS: sym, name, say, group, meaning, example.

## Lesson types
Which exercise kinds fit this field and when to use each: predict, playground, order-it,
3D scene, step-through, challenge, editor task, and any field-specific widget.

## Widgets
The in-browser tools this field needs. For each: the asset file, and whether it exists yet.

## Real-world anchors
For each module, two or three places the learner will meet these ideas in real work.

## Common misconceptions
The known beginner mistakes per module, from sources, used for predict options and "Common mistakes".

## Videos
Trusted channels for this field, used to find one short video per concept.

## Sources
- [title](url): what it backed.
```

## When a pack needs a widget that does not exist

Build it once as `assets/<name>.js`, following [DESIGN.md](DESIGN.md) and the existing widgets' style: one self-contained file, CSS injected from JS using site.css tokens, icons from `icons.js`, loaded only on pages that use it. Document it in [COMPONENTS.md](COMPONENTS.md), mark it as existing in the pack, and copy it into the skill's `template/assets/` so every future course gets it. Prove it works in the browser before any lesson uses it.
