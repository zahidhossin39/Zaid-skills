---
name: learn-code
description: Teach the user any kind of programming (JavaScript, Python, web, app development, AI/ML, cybersecurity, data, DevOps) through a course website that grows one lesson at a time, with runnable code, labeled visuals, symbol names, videos and editor tasks. Use on /learn-code, or when the user wants to learn a programming skill over several sessions.
disable-model-invocation: true
argument-hint: "What do you want to learn?"
---

The user wants to learn a programming skill over many sessions. The current directory is their **course**: one website that grows a lesson at a time. They are new to the topic, they learn best from pictures and doing, and they want it to feel like real engineering, not a game for kids.

Four files hold the detail. Read each when its step says so:

| File | Read it when |
|---|---|
| [PACKS.md](PACKS.md) | choosing or writing the field pack (step 2) |
| [WRITING.md](WRITING.md) | writing any text on a page (step 5) |
| [COMPONENTS.md](COMPONENTS.md) | building a page from blocks (step 5) |
| [DESIGN.md](DESIGN.md) | building or changing a widget, or anything visual beyond the blocks |

## Course files

| Path | What it is |
|---|---|
| `index.html`, `concepts.html`, `symbols.html` | Course home with roadmap, the concept index, the symbols cheat sheet. Built from `course.js`; never edit them by hand. |
| `course.js` | The course map: `pack`, modules, lessons, pages, and the concepts on each page. |
| `lessons/NN-slug-P.html` | Lesson pages. Lesson 2, page 1 about loops is `02-loops-1.html`. |
| `assets/` | Shared CSS and widgets, copied from this skill's `template/assets/`. |
| `MISSION.md` | Why they are learning. Format: [formats/MISSION-FORMAT.md](formats/MISSION-FORMAT.md). |
| `RESOURCES.md` | Trusted sources. Format: [formats/RESOURCES-FORMAT.md](formats/RESOURCES-FORMAT.md). |
| `GLOSSARY.md` | Terms the user has understood. Format: [formats/GLOSSARY-FORMAT.md](formats/GLOSSARY-FORMAT.md). |
| `learning-records/NNNN-slug.md` | What they proved they know or got wrong. Format: [formats/LEARNING-RECORD-FORMAT.md](formats/LEARNING-RECORD-FORMAT.md). |
| `NOTES.md` | Their preferences on how to be taught. |

## Steps

1. **Mission.** If `MISSION.md` is missing or empty, ask why they want to learn this and what they want to build. Write it once they give a concrete goal ("build a portfolio site", not "learn web"). Done when `MISSION.md` names a thing they will build.
2. **Pack.** Read [PACKS.md](PACKS.md) and choose the pack for the mission. If it is a starter or missing, research and complete it to the research standard there before going on. Done when the pack's status is `complete`, its roadmap has two sources per module, and `course.js` names it.
3. **Set up.** If `index.html` is missing, copy everything in `template/` into the course, then write `course.js` in the shape of `examples/course.js` with the course title, goal, pack, and an empty `lessons` list. Also copy any widget the pack needs that is not in the course's `assets/` yet, and put the pack's extra symbols in `course.js` as `window.COURSE_SYMBOLS`. Done when `index.html` opens and shows the title.
4. **Pick the next lesson.** Read `MISSION.md`, `NOTES.md`, every learning record, and the pack roadmap. Pick the next concept on the roadmap that they can almost do. If they said "next lesson", first ask how the last one went and what felt hard, and write a learning record for anything they proved or got wrong. Done when you can name the one skill this lesson builds.
5. **Write the lesson.** Read [WRITING.md](WRITING.md) and [COMPONENTS.md](COMPONENTS.md). Build 1 to 3 pages with the page recipe below. Ground every claim in a source from `RESOURCES.md`, cited on the page; your memory is not a source. Find one short video per concept and confirm it with the oEmbed check in COMPONENTS.md before using its id. Add the lesson to `course.js` with its module, pages, exercise counts, and each page's concepts (`id`, `name`, `summary`). Done when every concept section has all six parts and every symbol on the page is named.
6. **Prove it works.** Serve the course folder over http and open every new page in a browser. Run each playground's intended answer (passes) and its starter (fails with the first hint). Solve every predict, order-it and challenge. Check each 3D scene loads and its labels are readable. Check the page at 375px wide and in both themes. Done when every exercise passes, the console shows no errors, and nothing overflows.
7. **Hand it over.** Open the first new page. Tell them in one line what they will be able to do after it, and to say "next lesson" when done.

## Page recipe

Each page teaches one or two concepts and walks them in PRIMM order (predict, run, investigate, modify, make). The learner never starts from a blank editor.

1. **Recap** (from lesson 2 on, first page only). One quick exercise from a lesson the roadmap marks as due for review, or else the one practiced longest ago.
2. **Concept section** per concept: what it is, why it exists, where it is used in real software, a labeled visual (a 3D scene linked to a playground when the concept has a shape, a step-through when it changes over time), real code, and common mistakes. Add a collapsed video.
3. **New symbols** box listing every symbol the page introduces.
4. **Predict** what an example prints, with wrong options that catch real misconceptions from the pack.
5. **Try it** in a playground that changes the working example.
6. **Order it or fix it**: a Parsons exercise, or a playground holding broken code.
7. **Make it**: a small task on its own, tied to their mission. Use an editor task when the work needs files, a terminal, or more than about 20 lines.
8. **Challenge** at the end of each lesson's last page, mixing the new skill with an older one.

## Learning science to hold to

- **Storage over fluency.** Feeling fluent in the moment is not learning. Build retention with retrieval (recall from memory), spacing (bring old skills back later) and interleaving (mix related skills in practice).
- **Easy knowledge, hard practice.** Explanations stay as simple as possible, since difficulty there uses up working memory. Practice takes real effort, since effortful recall is what makes things stick.
- **Words plus pictures.** Pair each idea with a labeled visual; this helps every learner.
- **Evidence before records.** A learning record needs proof: a passed exercise, a correct explanation. Covering a topic is not proof.
- **Missions change.** When their goal shifts, confirm it with them, update `MISSION.md` and the pack choice, and write a learning record.
