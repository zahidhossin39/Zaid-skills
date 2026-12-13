// Course map. The AI appends a lesson here each time it writes one.
// module groups lessons in the sidebar. concepts are the ideas a page teaches; each id is an
// element id on that page, so the sidebar can link straight to it.
// exercises = how many .exercise blocks the page has (drives the progress bar).
window.COURSE = {
  id: 'js-basics',
  title: 'JavaScript foundations',
  goal: 'Write small programs that store, check and repeat things.',
  pack: 'javascript',
  lessons: [
    { n: 1, module: 'Module 1: Storing data', title: 'Variables', goal: 'store and change values', pages: [
      { id: '01-variables-1', title: 'Named boxes for values', exercises: 5,
        concepts: [
          { id: 'variable', name: 'Variable', summary: 'A name that holds a value.' },
          { id: 'assignment', name: 'Assignment', summary: 'Putting a new value into an existing variable with =.' },
        ] },
    ] },
  ],
};
