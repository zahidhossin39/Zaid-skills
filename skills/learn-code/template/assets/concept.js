// Progressive enhancement for concept sections and concepts hub index.
(function () {
  const I = (name, cls = '') => (window.LCIcon ? window.LCIcon(name, cls) : '');
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const slug = t => String(t || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

  function injectCss() {
    if (document.getElementById('lc-concept-css')) return;
    const st = document.createElement('style');
    st.id = 'lc-concept-css';
    st.textContent = `
section.concept { margin: 48px 0; padding-bottom: 24px; border-bottom: 1px solid var(--line); }
section.concept:last-of-type { border-bottom: 0; }
.concept-subhead { font-size: 1rem; font-weight: 600; margin: 28px 0 8px; display: flex; align-items: center; gap: 8px; color: var(--ink); }
.concept .callout.use .concept-subhead { margin: 0 0 6px; }
.concept .callout.use { display: flex; gap: 12px; padding: 14px 16px; border-radius: 10px; margin: 20px 0; background: var(--good-soft); }
.concept .callout.use > .icon { color: var(--good); margin-top: 4px; }
.concept-mistakes-list { list-style: none; padding: 0; margin: 12px 0 20px; display: flex; flex-direction: column; gap: 8px; }
.concept-mistakes-list li { display: flex; gap: 10px; align-items: flex-start; }
.concept-mistakes-list li > .icon { color: var(--bad); margin-top: 4px; flex: none; }
.concept-video { margin: 20px 0; }
.concept-video summary { cursor: pointer; display: flex; align-items: center; gap: 10px; font-weight: 600; font-size: 14px; user-select: none; }
.concept-video summary:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.concept-video-content { margin-top: 16px; }
.video-frame-wrap { position: relative; width: 100%; aspect-ratio: 16 / 9; background: var(--code-bg); border-radius: 8px; overflow: hidden; border: 1px solid var(--line); }
.video-frame-wrap iframe { position: absolute; inset: 0; width: 100%; height: 100%; border: 0; }
.video-link-row { margin-top: 12px; }
.concept-check-row { margin: 28px 0 12px; }

/* Concepts page */
.concept-search-wrap { margin: 16px 0 24px; }
.concept-search-input { width: 100%; max-width: 440px; background: var(--code-bg); color: var(--code-ink); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 14px var(--font); }
.concept-search-input:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.concept-group { margin-bottom: 40px; }
.concept-table { border-top: 1px solid var(--line); margin-top: 12px; }
.concept-row { display: grid; grid-template-columns: 24px 1fr auto; gap: 14px; align-items: baseline; padding: 12px 6px; border-bottom: 1px solid var(--line); transition: background .15s ease; }
.concept-row:hover { background: var(--surface-2); }
.concept-row-done { width: 18px; height: 18px; border-radius: 50%; border: 1.5px solid var(--line); display: grid; place-items: center; flex: none; color: var(--bg); font-size: 11px; }
.concept-row-done.done { background: var(--good); border-color: var(--good); }
.concept-row-title a { font-weight: 600; font-size: 15px; color: var(--ink); text-decoration: none; }
.concept-row-title a:hover { color: var(--accent); }
.concept-row-summary { font-size: 13px; color: var(--muted); margin-top: 2px; line-height: 1.4; }
.concept-row-lesson { font-size: 13px; color: var(--muted); white-space: nowrap; }
.concept-row-lesson a { color: var(--muted); text-decoration: none; }
.concept-row-lesson a:hover { color: var(--ink); }
@media (max-width: 600px) {
  .concept-row { grid-template-columns: 24px 1fr; }
  .concept-row-lesson { grid-column: 2; margin-top: -4px; }
}
`;
    document.head.appendChild(st);
  }

  function formatStartTime(startSec) {
    const s = parseInt(startSec, 10) || 0;
    if (s <= 0) return '';
    const m = Math.floor(s / 60);
    const sec = String(s % 60).padStart(2, '0');
    return `${m}:${sec}`;
  }

  // Enhance a single .concept section
  function enhanceConcept(section) {
    if (section.dataset.enhanced) return;
    section.dataset.enhanced = 'true';

    const h2 = section.querySelector('h2');
    if (h2 && !h2.id) {
      h2.id = section.id || slug(section.dataset.name || h2.textContent);
    }

    // 1. "What it is"
    const what = section.querySelector('.what');
    if (what && !what.previousElementSibling?.classList.contains('concept-subhead')) {
      const h3 = document.createElement('h3');
      h3.className = 'concept-subhead';
      h3.innerHTML = `${I('info')} What it is`;
      what.before(h3);
    }

    // 2. "Why it exists"
    const why = section.querySelector('.why');
    if (why && !why.previousElementSibling?.classList.contains('concept-subhead')) {
      const h3 = document.createElement('h3');
      h3.className = 'concept-subhead';
      h3.innerHTML = `${I('lightbulb')} Why it exists`;
      why.before(h3);
    }

    // 3. "Where you will see it" rendered as .callout.use with briefcase icon
    const where = section.querySelector('.where');
    if (where && !where.classList.contains('callout')) {
      where.classList.add('callout', 'use');
      const frag = document.createDocumentFragment();
      while (where.firstChild) frag.appendChild(where.firstChild);
      where.innerHTML = `${I('briefcase')}<div class="callout-body"><h3 class="concept-subhead">Where you will see it</h3></div>`;
      where.querySelector('.callout-body').appendChild(frag);
    }

    // 4. "Real code"
    const realCode = section.querySelector('.real-code');
    if (realCode && !realCode.previousElementSibling?.classList.contains('concept-subhead')) {
      const h3 = document.createElement('h3');
      h3.className = 'concept-subhead';
      h3.innerHTML = `${I('code')} Real code`;
      realCode.before(h3);
    }

    // 5. "Common mistakes"
    const mistakes = section.querySelector('.mistakes');
    if (mistakes) {
      mistakes.classList.add('concept-mistakes-list');
      if (!mistakes.previousElementSibling?.classList.contains('concept-subhead')) {
        const h3 = document.createElement('h3');
        h3.className = 'concept-subhead';
        h3.innerHTML = `${I('alert')} Common mistakes`;
        mistakes.before(h3);
      }
      mistakes.querySelectorAll('li').forEach(li => {
        if (!li.querySelector('.icon')) {
          const iconSpan = document.createElement('span');
          iconSpan.innerHTML = I('alert');
          const svg = iconSpan.firstElementChild;
          if (svg) li.prepend(svg);
        }
      });
    }

    // 6. Video disclosure
    const video = section.querySelector('.video');
    if (video && video.dataset.youtube) {
      const ytid = video.dataset.youtube;
      const startSec = parseInt(video.dataset.start, 10) || 0;
      const timeStr = formatStartTime(startSec);
      const title = video.dataset.title || 'Video explanation';
      const channel = video.dataset.channel || '';

      const summaryParts = ['Watch a short explanation: ' + title];
      if (channel) summaryParts.push(channel);
      if (timeStr) summaryParts.push(timeStr + ' start');
      const summaryText = summaryParts.join(', ');

      const details = document.createElement('details');
      details.className = 'concept-video card';
      details.innerHTML = `
        <summary>${I('video')} <span>${esc(summaryText)}</span></summary>
        <div class="concept-video-content">
          <div class="video-frame-wrap"></div>
          <div class="video-link-row">
            <a href="https://www.youtube.com/watch?v=${encodeURIComponent(ytid)}${startSec ? '&t=' + startSec : ''}" target="_blank" rel="noopener noreferrer">Open on YouTube</a>
          </div>
        </div>`;

      let loaded = false;
      details.addEventListener('toggle', () => {
        if (details.open && !loaded) {
          loaded = true;
          const wrap = details.querySelector('.video-frame-wrap');
          const iframe = document.createElement('iframe');
          const startParam = startSec ? `?start=${startSec}` : '';
          iframe.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(ytid)}${startParam}`;
          iframe.setAttribute('loading', 'lazy');
          iframe.setAttribute('title', title);
          iframe.setAttribute('allow', 'accelerometer; encrypted-media; picture-in-picture');
          iframe.setAttribute('allowfullscreen', '');
          wrap.appendChild(iframe);
        }
      });
      video.replaceWith(details);
    }

    // 7. Check your understanding anchor target if a following .exercise exists
    let sib = section.nextElementSibling;
    let nextEx = null;
    while (sib && !sib.classList.contains('concept')) {
      if (sib.classList.contains('exercise')) {
        nextEx = sib;
        break;
      }
      const inner = sib.querySelector('.exercise');
      if (inner) {
        nextEx = inner;
        break;
      }
      sib = sib.nextElementSibling;
    }
    if (nextEx) {
      if (!nextEx.id) {
        nextEx.id = nextEx.dataset.ex || `ex-${section.id || slug(section.dataset.name) || Math.random().toString(36).slice(2, 7)}`;
      }
      if (!section.querySelector('.concept-check-row')) {
        const p = document.createElement('p');
        p.className = 'concept-check-row';
        p.innerHTML = `<a class="btn ghost" href="#${nextEx.id}">${I('target')} Check your understanding</a>`;
        section.appendChild(p);
      }
    }
  }

  // Render concepts hub page (for concepts.html)
  function renderConceptsHub() {
    const C = window.COURSE;
    if (!C || !C.lessons) return;
    const container = document.getElementById('concepts-list') || document.getElementById('concepts-container');
    if (!container || container.dataset.rendered) return;
    container.dataset.rendered = 'true';

    const root = document.body.dataset.root || '.';
    const progress = (window.LC && typeof LC.progress === 'function' && LC.progress()) || { done: {} };

    // Group concepts by lesson.module
    const modulesMap = new Map();
    C.lessons.forEach(l => {
      const mod = l.module || `Lesson ${l.n}`;
      if (!modulesMap.has(mod)) modulesMap.set(mod, []);
      const list = modulesMap.get(mod);
      (l.pages || []).forEach(p => {
        (p.concepts || []).forEach(c => {
          list.push({
            id: c.id || slug(c.name),
            name: c.name,
            summary: c.summary || '',
            page: p,
            lesson: l,
          });
        });
      });
    });

    let html = '';
    modulesMap.forEach((items, modName) => {
      if (!items.length) return;
      const modId = slug(modName);
      html += `<section class="concept-group" data-module="${esc(modName)}">
        <h2 id="${modId}">${esc(modName)}</h2>
        <div class="concept-table">
          ${items.map(item => {
            const isDone = !!(progress.done && progress.done[item.page.id]);
            const href = `${root}/lessons/${item.page.id}.html#${item.id}`;
            const lessonHref = `${root}/lessons/${item.page.id}.html`;
            return `
            <div class="concept-row" data-name="${esc(item.name.toLowerCase())}" data-summary="${esc(item.summary.toLowerCase())}" data-lesson="${esc(item.lesson.title.toLowerCase())}">
              <span class="concept-row-done ${isDone ? 'done' : ''}" aria-label="${isDone ? 'Completed' : 'Not completed'}" title="${isDone ? 'Completed' : 'Not completed'}">
                ${isDone ? I('check') : ''}
              </span>
              <div class="concept-row-main">
                <div class="concept-row-title"><a href="${href}">${esc(item.name)}</a></div>
                ${item.summary ? `<div class="concept-row-summary">${esc(item.summary)}</div>` : ''}
              </div>
              <div class="concept-row-lesson">
                <a href="${lessonHref}">${esc(item.lesson.title)}</a>
              </div>
            </div>`;
          }).join('')}
        </div>
      </section>`;
    });

    html += '<p id="concept-empty" class="source" style="display:none;margin-top:24px;">No concepts match your search.</p>';
    container.innerHTML = html;

    const input = document.getElementById('concept-search');
    if (input) {
      input.addEventListener('input', () => {
        const q = input.value.toLowerCase().trim();
        let total = 0;
        container.querySelectorAll('.concept-group').forEach(grp => {
          let visibleInGroup = 0;
          grp.querySelectorAll('.concept-row').forEach(row => {
            const match = !q ||
              row.dataset.name.includes(q) ||
              row.dataset.summary.includes(q) ||
              row.dataset.lesson.includes(q) ||
              grp.dataset.module.toLowerCase().includes(q);
            row.style.display = match ? '' : 'none';
            if (match) visibleInGroup++;
          });
          grp.style.display = visibleInGroup ? '' : 'none';
          total += visibleInGroup;
        });
        const empty = document.getElementById('concept-empty');
        if (empty) empty.style.display = total === 0 ? '' : 'none';
      });
    }

    // If nav.js mount() already created the .toc nav element, update it now
    const toc = document.querySelector('.toc');
    if (toc) {
      const hs = [...document.querySelectorAll('.page-body h2, #concepts-list h2')];
      if (hs.length >= 2) {
        hs.forEach(h => { if (!h.id) h.id = slug(h.textContent); });
        toc.innerHTML = '<b>On this page</b>' + hs.map(h => `<a href="#${h.id}">${esc(h.textContent)}</a>`).join('');
        const links = [...toc.querySelectorAll('a')];
        if (typeof IntersectionObserver !== 'undefined') {
          const io = new IntersectionObserver(entries => entries.forEach(e => {
            if (!e.isIntersecting) return;
            links.forEach(a => a.classList.toggle('active', a.getAttribute('href') === '#' + e.target.id));
          }), { rootMargin: '0px 0px -70% 0px' });
          hs.forEach(h => io.observe(h));
        }
      }
    }
  }

  function init() {
    injectCss();
    document.querySelectorAll('section.concept').forEach(enhanceConcept);
    if (document.body && document.body.dataset.page === 'concepts') {
      renderConceptsHub();
    }
  }

  window.LCConcept = {
    enhance: enhanceConcept,
    renderHub: renderConceptsHub,
  };

  injectCss();

  // Run immediately if page is ready so h2s are present before nav.js mount() runs
  if (document.body && document.body.dataset.page === 'concepts' && window.COURSE) {
    renderConceptsHub();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
