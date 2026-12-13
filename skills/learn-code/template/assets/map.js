// Game-style skill-tree map for learn-code courses.
(function () {
  const esc = s => String(s || '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  function isLessonDone(lesson, progress) {
    const done = (progress && progress.done) || {};
    return lesson.pages.length > 0 && lesson.pages.every(p => done[p.id]);
  }

  // Spaced repetition review rule: interval doubles with each later completed lesson, capped at 30 days.
  function isReviewDue(lesson, lessonIndex, lessons, progress, now = Date.now()) {
    const practiced = (progress && progress.practiced) || {};
    const timestamps = lesson.pages.map(p => practiced[p.id] || 0);
    const latest = Math.max(0, ...timestamps);
    if (!latest) return true;
    const laterDone = lessons.slice(lessonIndex + 1).filter(l => isLessonDone(l, progress)).length;
    const intervalDays = Math.min(30, Math.pow(2, laterDone));
    return (now - latest) > intervalDays * 86400000;
  }

  // Returns list of lessons whose spaced-repetition review is due.
  function reviewDue(now = Date.now()) {
    const LC = window.LC, C = (LC && LC.course) || window.COURSE;
    if (!C || !C.lessons) return [];
    const prog = (LC && LC.progress) ? LC.progress() : { passed: {}, done: {}, practiced: {} };
    return C.lessons.filter((l, i) => isLessonDone(l, prog) && isReviewDue(l, i, C.lessons, prog, now));
  }

  window.LCMap = { reviewDue };

  function injectCss() {
    if (document.getElementById('lc-map-css')) return;
    const s = document.createElement('style');
    s.id = 'lc-map-css';
    s.textContent = `
.lc-map-wrap { position: relative; margin: 16px 0 24px; }
.lc-roadmap { position: relative; display: flex; flex-direction: column; gap: 6px; margin: 0 0 12px; }
.lc-roadmap-row { display: flex; align-items: center; gap: 14px; padding: 12px 14px; border-radius: var(--radius); border: 1px solid transparent; text-decoration: none; color: var(--ink); position: relative; transition: background .15s ease-out, border-color .15s ease-out; }
.lc-roadmap-row:hover:not(.locked) { background: var(--surface-2); text-decoration: none; }
.lc-roadmap-row.current { background: var(--accent-soft); border-color: var(--line); }
.lc-roadmap-row.current:hover { background: var(--accent-soft); filter: brightness(1.03); }
.lc-roadmap-row.locked { cursor: not-allowed; opacity: 0.7; }
.lc-node-rail { width: 28px; display: flex; align-items: center; justify-content: center; position: relative; flex: none; align-self: stretch; }
.lc-rail-line { position: absolute; left: 13px; width: 2px; background: var(--line); top: -3px; bottom: -3px; z-index: 1; }
.lc-roadmap-row:first-child .lc-rail-line { top: 50%; }
.lc-roadmap-row:last-child .lc-rail-line { bottom: 50%; }
.lc-roadmap-row:only-child .lc-rail-line { display: none; }
.lc-node-marker { width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; position: relative; z-index: 2; flex: none; background: var(--card); box-sizing: border-box; }
.lc-node-marker.done { background: var(--good); color: var(--bg); border: none; }
.lc-node-marker.done .icon { width: 16px; height: 16px; stroke-width: 2.5; }
.lc-node-marker.current { border: 2px solid var(--accent); background: var(--card); }
.lc-node-marker.current .lc-marker-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--accent); }
.lc-node-marker.review { border: 2px solid var(--warn); background: var(--card); }
.lc-node-marker.review .lc-marker-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--warn); }
.lc-node-marker.locked { border: 1.5px solid var(--line); background: var(--surface-2); color: var(--muted); }
.lc-node-marker.locked .icon { width: 14px; height: 14px; stroke-width: 2; }
.lc-node-body { flex: 1; min-width: 0; }
.lc-node-head { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.lc-node-num { font-family: var(--mono); font-size: 13px; font-weight: 500; color: var(--muted); }
.lc-node-title { font-family: var(--font); font-size: 15px; font-weight: 600; color: var(--ink); }
.lc-roadmap-row.locked .lc-node-title { color: var(--muted); }
.lc-chip-review { display: inline-flex; align-items: center; font-family: var(--font); font-size: 11px; font-weight: 600; color: var(--warn); background: var(--warn-soft); border: 1px solid var(--warn); border-radius: 99px; padding: 1px 8px; line-height: 1.4; }
.lc-node-meta { font-family: var(--font); font-size: 13px; color: var(--muted); line-height: 1.4; margin-top: 2px; }
.lc-node-locked-msg { font-family: var(--font); font-size: 12px; color: var(--muted); margin-top: 3px; }
.lc-continue-btn { margin-left: auto; flex: none; font-size: 13px; padding: 6px 14px; }
.lc-map-status { font-family: var(--font); font-size: 13px; font-weight: 500; color: var(--muted); margin: 12px 0 0; }
@media (prefers-reduced-motion: reduce) { .lc-roadmap-row { transition: none !important; } }`;
    document.head.appendChild(s);
  }

  function init() {
    const mount = document.getElementById('skill-map');
    if (!mount) return;
    const LC = window.LC, C = (LC && LC.course) || window.COURSE;
    if (!C || !C.lessons || !C.lessons.length) return;
    const progress = (LC && LC.progress) ? LC.progress() : { passed: {}, done: {}, practiced: {} };
    const root = (document.body && document.body.dataset && document.body.dataset.root) || '.';
    const pageHref = id => `${root}/lessons/${id}.html`;
    const icon = (name, cls = '') => (window.LCIcon ? window.LCIcon(name, cls) : '');

    injectCss();

    const lessons = C.lessons;
    const doneList = lessons.map(l => isLessonDone(l, progress));
    const currIdx = doneList.findIndex(d => !d);

    const rowsHtml = lessons.map((l, i) => {
      const isDone = doneList[i];
      let state = 'locked';
      if (isDone) state = isReviewDue(l, i, lessons, progress) ? 'review' : 'done';
      else if (i === currIdx) state = 'current';

      const prevN = lessons[i - 1] ? lessons[i - 1].n : (l.n - 1);
      const lockReason = `Finish lesson ${prevN} first`;

      const concepts = (l.pages || []).flatMap(p => (p.concepts || []).map(c => c && c.name)).filter(Boolean);
      const uniqueConcepts = Array.from(new Set(concepts));
      const conceptsText = uniqueConcepts.length ? uniqueConcepts.join(', ') : (l.goal || '');

      let markerContent = '';
      let href = '';
      let ariaLabel = `Lesson ${l.n}: ${esc(l.title)}`;

      if (state === 'done') {
        href = l.pages && l.pages.length ? pageHref(l.pages[0].id) : '#';
        markerContent = icon('check');
        ariaLabel += ' (done)';
      } else if (state === 'current') {
        const notDone = (l.pages && l.pages.find(p => !progress.done || !progress.done[p.id])) || (l.pages && l.pages[0]);
        href = notDone ? pageHref(notDone.id) : '#';
        markerContent = '<span class="lc-marker-dot"></span>';
        ariaLabel += ' (current)';
      } else if (state === 'review') {
        href = l.pages && l.pages.length ? pageHref(l.pages[0].id) : '#';
        markerContent = '<span class="lc-marker-dot"></span>';
        ariaLabel += ' (review due)';
      } else {
        markerContent = icon('lock');
        ariaLabel += ` (locked). ${lockReason}`;
      }

      const rowTag = state === 'locked'
        ? `<a class="lc-roadmap-row locked" role="link" aria-disabled="true" tabindex="0" aria-label="${esc(ariaLabel)}">`
        : `<a class="lc-roadmap-row ${state}" href="${href}" aria-label="${esc(ariaLabel)}">`;

      return `${rowTag}
        <div class="lc-node-rail">
          <div class="lc-rail-line"></div>
          <div class="lc-node-marker ${state}">${markerContent}</div>
        </div>
        <div class="lc-node-body">
          <div class="lc-node-head">
            <span class="lc-node-num">${String(l.n).padStart(2, '0')}</span>
            <span class="lc-node-title">${esc(l.title)}</span>
            ${state === 'review' ? '<span class="lc-chip-review">Review</span>' : ''}
          </div>
          ${conceptsText ? `<div class="lc-node-meta">${esc(conceptsText)}</div>` : ''}
          ${state === 'locked' ? `<div class="lc-node-locked-msg">${esc(lockReason)}</div>` : ''}
        </div>
        ${state === 'current' ? '<span class="btn lc-continue-btn">Continue</span>' : ''}
      </a>`;
    }).join('');

    const doneCount = doneList.filter(Boolean).length;
    mount.innerHTML = `
      <div class="lc-map-wrap">
        <div class="lc-roadmap" role="list">${rowsHtml}</div>
        <p class="lc-map-status">${doneCount} of ${lessons.length} lessons done</p>
      </div>`;

    mount.addEventListener('click', e => {
      const locked = e.target.closest('.lc-roadmap-row.locked');
      if (locked) e.preventDefault();
    });
    mount.addEventListener('keydown', e => {
      if ((e.key === 'Enter' || e.key === ' ') && e.target.closest('.lc-roadmap-row.locked')) {
        e.preventDefault();
      }
    });
  }

  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
})();
