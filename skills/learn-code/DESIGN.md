# Design

The course is a **Read** surface: the learner is there to understand something, then prove it. Structure serves comprehension first; the reading experience should make them want to stay. It should feel like professional engineering docs (Stripe, Tailwind, a well-made course by a working engineer), never like a kids' game. Distilled from the Impeccable skill.

The look lives in `assets/site.css` tokens. Lessons use the classes in [COMPONENTS.md](COMPONENTS.md) and never add their own colors, fonts or inline styles.

## The world

- **Scene.** A learner at a desk, often in the evening, next to VS Code. Dark is the default theme; light is one click away and just as composed (not an inverted copy).
- **Type.** Geist for prose and UI, Geist Mono for code, data and anything the learner types. Mono is for code only, never as "techy" decoration.
- **Color.** Cool near-neutral surfaces and one accent (amber, the color of a highlighter). The accent marks action, the current place, and the thing to look at. Green means correct and red means wrong, and nothing else. Every color has a role; nothing is decoration.
- **Icons.** Drawn SVG from `assets/icons.js`, one stroke weight. Emoji and unicode glyphs never stand in for icons.

## Layout

Three columns on wide screens: the curriculum sidebar (modules, lessons, and the concepts inside each), the page (prose measure 65 to 75 characters), and "On this page" links from the page's `h2`s. Below 1100px the right column goes away; below 800px the sidebar becomes a drawer.

- Group by meaning with spacing first; add a container only when spacing cannot do it.
- More space above a heading than below it. Tight inside a group, generous between groups.
- A section starts with its heading. Put no small label, kicker or eyebrow above a heading; the heading speaks for itself.
- A concept is one article section, not a pile of same-size cards. Use a boxed container only for things the learner acts on: exercises, tasks, 3D scenes, video.
- Nested boxes are always wrong.

## Surfaces

- Declare elevation once: a 1px border or a soft offset shadow, not both. Radii 10 to 14px; pills only for small controls.
- Callouts (tip, warning, real-world use) are a tinted background with an icon. No thick colored left border.
- No gradient text, no glass blur for decoration, no hard offset block shadows, no background stripes or grids.
- Code blocks have a filename or language tab when it helps the learner place the code.

## Motion

One purposeful moment at a time: a value changing in a 3D scene, a check turning green. Ease out, 150 to 250ms, from an already visible state. Nothing bounces. Everything respects `prefers-reduced-motion`.

The game layer (XP, skill map, challenges) stays, dressed in the same quiet language: a thin progress bar, a small XP count, a restrained completion state. No confetti rain, no toasts sliding over the lesson for routine events.

## Checks before handing a page over

- Text contrast at least 4.5:1 (large text 3:1) in both themes, including muted text and text on tinted callouts.
- Every interactive state exists: hover, focus-visible, disabled, loading, error, empty.
- Controls name their action ("Run", "Check answer", "Show hint 2 of 3"). Errors name the problem and the fix.
- The page works at 375px wide with no sideways scroll, and at 200% zoom.
- Keyboard order matches visual order, and every control is reachable.
