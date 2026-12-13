// Course shell: sidebar, XP, progress, next/prev. Reads window.COURSE from course.js.
// A page declares itself with <body data-page="01-variables-1" data-root="..">.
(function () {
  const C = window.COURSE;
  const body = document.body;
  const pageId = body.dataset.page;
  const root = body.dataset.root || '.';
  const KEY = 'lc:' + C.id;

  function load() {
    try { return JSON.parse(localStorage.getItem(KEY)) || { passed: {}, done: {} }; }
    catch { return { passed: {}, done: {} }; }
  }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch {} }
  let state = load();

  const pages = C.lessons.flatMap(l => l.pages.map(p => ({ ...p, lesson: l })));
  // passed[id] is the XP that exercise gave (older saves stored true = 10).
  const xp = () => Object.values(state.passed).reduce((n, v) => n + (v === true ? 10 : +v || 0), 0);
  const maxXp = () => Math.max(10, pages.reduce((n, p) => n + (p.exercises || 0), 0) * 10);
  const href = p => `${root}/lessons/${p.id}.html`;

  // Public API used by exercise components.
  window.LC = {
    isPassed: id => !!state.passed[id],
    // Read-only progress for map.js and friends: { passed, done, practiced: {pageId: ms timestamp} }.
    progress: () => JSON.parse(JSON.stringify(state)),
    course: C,
    pass(id, points = 10) {
      if (state.passed[id]) return;
      state.passed[id] = points;
      state.practiced = state.practiced || {};
      state.practiced[pageId] = Date.now();
      toast(`+${points} XP`);
      checkPageDone();
      save(state);
      render();
    },
    // Tell the AI in chat what confused you: the note is copied, ready to paste.
    copyForClaude(text) {
      navigator.clipboard.writeText(text).then(() => toast('Copied. Paste it to Claude'), () => prompt('Copy this:', text));
    },
  };

  function checkPageDone() {
    if (!pageId || pageId === 'hub') return;
    const ex = [...document.querySelectorAll('.exercise')];
    if (ex.length && ex.every(e => state.passed[e.dataset.ex])) {
      if (!state.done[pageId]) { state.done[pageId] = true; toast('Page complete!'); }
    }
  }

  function toast(msg) {
    const t = document.createElement('div');
    t.className = 'xp-toast'; t.textContent = msg; t.setAttribute('role', 'status');
    document.body.appendChild(t);
    setTimeout(() => t.remove(), 1700);
  }

  const I = n => (window.LCIcon ? LCIcon(n) : '');
  const slug = t => String(t).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // Lessons group under a module (lesson.module); consecutive lessons with the same module share a heading.
  function sidebarHtml() {
    const pct = Math.min(100, Math.round(xp() / maxXp() * 100));
    const doneCount = pages.filter(p => state.done[p.id]).length;
    let lastModule = null;
    const items = C.lessons.map(l => {
      const mod = l.module || `Lesson ${l.n}`;
      const head = mod !== lastModule ? `<li class="module"><span>${esc(mod)}</span></li>` : '';
      lastModule = mod;
      return head + l.pages.map(p => {
        const concepts = (p.concepts || []).map(c =>
          `<li><a href="${href(p)}#${c.id || slug(c.name)}">${esc(c.name)}</a></li>`).join('');
        return `<li><a class="page ${p.id === pageId ? 'here' : ''} ${state.done[p.id] ? 'done' : ''}" href="${href(p)}"${p.id === pageId ? ' aria-current="page"' : ''}>
          <span class="dot">${state.done[p.id] ? I('check') : ''}</span>${esc(p.title)}</a>
          ${concepts ? `<ol class="concepts">${concepts}</ol>` : ''}</li>`;
      }).join('');
    }).join('');
    return `<a class="course-title" href="${root}/index.html">${esc(C.title)}</a>
      <div class="progress"><div class="progress-row"><span>${doneCount} of ${pages.length} pages</span><span>${xp()} XP</span></div>
      <div class="xpbar" role="progressbar" aria-label="Course progress" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"><i style="width:${pct}%"></i></div></div>
      <ol>${items}</ol>
      <div class="tools">
        <a href="${root}/index.html">${I('map')} Course map</a>
        <a href="${root}/concepts.html">${I('list')} Concepts</a>
        <a href="${root}/symbols.html">${I('braces')} Symbols cheat sheet</a>
      </div>`;
  }

  function render() {
    const side = document.querySelector('.side');
    if (side) side.innerHTML = sidebarHtml();
    document.querySelectorAll('[data-xp-total]').forEach(el => el.textContent = xp());
    document.querySelectorAll('.hero .xpbar > i').forEach(el => el.style.width = Math.min(100, xp() / maxXp() * 100) + '%');
    document.querySelectorAll('[data-page-done]').forEach(el => el.classList.toggle('done', !!state.done[el.dataset.pageDone]));
  }

  // "On this page": one link per h2, with the current section highlighted while scrolling.
  function buildToc(pb, toc) {
    const hs = [...pb.querySelectorAll('h2')];
    if (hs.length < 2) return toc.remove();
    hs.forEach(h => { if (!h.id) h.id = slug(h.textContent); });
    toc.innerHTML = '<b>On this page</b>' + hs.map(h => `<a href="#${h.id}">${esc(h.textContent)}</a>`).join('');
    const links = [...toc.querySelectorAll('a')];
    const io = new IntersectionObserver(entries => entries.forEach(e => {
      if (!e.isIntersecting) return;
      links.forEach(a => a.classList.toggle('active', a.getAttribute('href') === '#' + e.target.id));
    }), { rootMargin: '0px 0px -70% 0px' });
    hs.forEach(h => io.observe(h));
  }

  function themeIcon() { return document.documentElement.dataset.theme === 'light' ? I('moon') : I('sun'); }

  // Wrap the page content in the shell layout: curriculum | page | on this page.
  function mount() {
    const content = [...body.childNodes].filter(n => n.tagName !== 'SCRIPT');
    const shell = document.createElement('div');
    shell.className = 'shell';
    shell.innerHTML = '<nav class="side" aria-label="Course"></nav><main><div class="page-body"></div></main><nav class="toc" aria-label="On this page"></nav>';
    const pb = shell.querySelector('.page-body');
    const here = pages.find(p => p.id === pageId);
    const bar = document.createElement('div');
    bar.className = 'topbar';
    bar.innerHTML = `<button class="ghost menu-btn" aria-label="Open lessons">${I('menu')}</button>
      <span class="crumb">${here ? esc(here.lesson.module || 'Lesson ' + here.lesson.n) + ' / ' + esc(here.lesson.title) : ''}</span>
      <span class="spacer"></span>
      <button class="ghost theme-btn" aria-label="Switch light or dark theme">${themeIcon()}</button>`;
    bar.querySelector('.menu-btn').onclick = () => shell.querySelector('.side').classList.toggle('open');
    bar.querySelector('.theme-btn').onclick = e => { window.LC.toggleTheme(); e.currentTarget.innerHTML = themeIcon(); };
    pb.appendChild(bar);
    content.forEach(n => pb.appendChild(n));
    body.prepend(shell);

    const i = pages.findIndex(p => p.id === pageId);
    if (i >= 0) {
      const np = document.createElement('div');
      np.className = 'nextprev';
      const prev = pages[i - 1], next = pages[i + 1];
      np.innerHTML = (prev ? `<a class="btn ghost" href="${href(prev)}">Previous: ${esc(prev.title)}</a>` : '<span></span>') +
        (next ? `<a class="btn" href="${href(next)}">Next: ${esc(next.title)}</a>` : `<a class="btn" href="${root}/index.html">Back to course map</a>`);
      pb.appendChild(np);
    }
    buildToc(pb, shell.querySelector('.toc'));
    // Number exercises so each has a stable id for progress.
    document.querySelectorAll('.exercise').forEach((e, n) => { e.dataset.ex = e.dataset.ex || `${pageId}#${n}`; });
    render();
  }

  // Theme: dark by default, light on request; remembered per viewer.
  try { const t = localStorage.getItem('lc:theme'); if (t === 'light') document.documentElement.dataset.theme = 'light'; } catch {}
  window.LC.toggleTheme = () => {
    const d = document.documentElement;
    if (d.dataset.theme === 'light') delete d.dataset.theme; else d.dataset.theme = 'light';
    try { localStorage.setItem('lc:theme', d.dataset.theme || 'dark'); } catch {}
  };

  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', mount) : mount();
})();
