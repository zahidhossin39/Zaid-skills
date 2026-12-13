// Plain words / real terms switch and "Made no sense" card notes for Claude.
(function () {
  const icon = (name, cls = '') => (window.LCIcon ? window.LCIcon(name, cls) : '');
  const esc = s => String(s || '').replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

  function injectCss() {
    if (document.getElementById('lc-words-css')) return;
    const s = document.createElement('style');
    s.id = 'lc-words-css';
    s.textContent = `
.card { position: relative; }
.card.confused { background: var(--warn-soft); }
.lc-confused-btn {
  position: absolute; top: 12px; right: 12px;
  width: 28px; height: 28px; padding: 0;
  display: inline-flex; align-items: center; justify-content: center;
  border-radius: 6px; border: 1px solid var(--line);
  background: transparent; color: var(--muted);
  cursor: pointer; opacity: 0; z-index: 2;
  transition: opacity .15s ease, background .15s ease, color .15s ease, border-color .15s ease;
}
.lc-confused-btn:hover { background: var(--surface-2); color: var(--ink); }
.lc-confused-btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.card:hover .lc-confused-btn,
.card:focus-within .lc-confused-btn,
.card.confused .lc-confused-btn {
  opacity: 1;
}
@media (hover: none) {
  .lc-confused-btn { opacity: 1; }
}
.card.confused .lc-confused-btn,
.lc-confused-btn[aria-pressed="true"] {
  background: var(--warn); color: var(--accent-ink); border-color: var(--warn); opacity: 1;
}
.lc-words-toggle {
  display: inline-flex; align-items: center; gap: 2px;
  background: var(--surface-2); border: 1px solid var(--line);
  border-radius: 6px; padding: 2px;
  font: 500 12px var(--font); color: var(--muted);
  cursor: pointer; user-select: none; flex: none;
  transition: border-color .15s ease;
}
.lc-words-toggle:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.lc-words-toggle .lc-opt-plain,
.lc-words-toggle .lc-opt-real {
  padding: 3px 8px; border-radius: 4px;
  transition: background .15s ease, color .15s ease;
}
.lc-words-toggle .lc-opt-sep { display: none; }
.lc-words-toggle[aria-pressed="false"] .lc-opt-plain,
.lc-words-toggle[aria-pressed="true"] .lc-opt-real {
  background: var(--card); color: var(--ink); font-weight: 600;
  box-shadow: 0 1px 2px oklch(0 0 0 / 0.1);
}
.lc-words-toggle[aria-pressed="false"] .lc-opt-real,
.lc-words-toggle[aria-pressed="true"] .lc-opt-plain {
  color: var(--muted); font-weight: 500;
}
.term { border-bottom: 1.5px dotted var(--accent); cursor: help; transition: opacity .12s ease; }
.term.lc-term-fade { opacity: 0; }
body[data-words="plain"] .real, body:not([data-words="real"]) .real { display: none !important; }
body[data-words="real"] .plain { display: none !important; }
.confused-list { border-top: 1px solid var(--line); margin-top: 12px; }
.confused-row {
  display: block; text-decoration: none; color: var(--ink);
  padding: 12px 4px; border-bottom: 1px solid var(--line);
  transition: background .15s ease;
}
.confused-row:hover { background: var(--surface-2); text-decoration: none; }
.confused-row:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.confused-row-title { font-weight: 600; color: var(--accent); margin-bottom: 4px; font-size: 15px; }
.confused-row-desc { font-size: 14px; color: var(--muted); line-height: 1.5; }
@media (prefers-reduced-motion: reduce) {
  .term, .lc-words-toggle *, .lc-confused-btn, .confused-row { transition: none !important; }
}`;
    document.head.appendChild(s);
  }

  // Feature A: Plain words / real terms switch
  function initWords(pb) {
    if (!document.querySelector('.term, .plain, .real')) return;

    const terms = document.querySelectorAll('.term');
    terms.forEach(t => { if (!t.dataset.plain) t.dataset.plain = t.textContent; });
    let mode = 'plain';
    try { mode = localStorage.getItem('lc:words') || 'plain'; } catch {}
    if (mode !== 'real') mode = 'plain';

    const toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.className = 'lc-words-toggle';
    toggle.innerHTML = '<span class="lc-opt-plain">Plain words</span><span class="lc-opt-sep" aria-hidden="true">|</span><span class="lc-opt-real">Real terms</span>';
    toggle.setAttribute('aria-label', 'Toggle plain words or real terms');

    function apply(m, anim) {
      document.body.dataset.words = m;
      toggle.setAttribute('aria-pressed', m === 'real' ? 'true' : 'false');
      const isReal = m === 'real';
      const swap = () => {
        terms.forEach(t => {
          t.textContent = isReal ? (t.dataset.real || t.dataset.plain) : t.dataset.plain;
          t.title = isReal ? t.dataset.plain : (t.dataset.real || '');
        });
      };
      const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (!anim || reduced || !terms.length) return swap();
      terms.forEach(t => t.classList.add('lc-term-fade'));
      setTimeout(() => { swap(); terms.forEach(t => t.classList.remove('lc-term-fade')); }, 120);
    }

    toggle.onclick = () => {
      const next = document.body.dataset.words === 'real' ? 'plain' : 'real';
      try { localStorage.setItem('lc:words', next); } catch {}
      apply(next, true);
    };

    const topbar = document.querySelector('.topbar');
    const crumb = topbar && topbar.querySelector('.crumb');
    if (crumb) {
      crumb.after(toggle);
    } else if (topbar) {
      const spacer = topbar.querySelector('.spacer');
      if (spacer) spacer.before(toggle);
      else topbar.appendChild(toggle);
    } else {
      pb.prepend(toggle);
    }
    apply(mode, false);
  }

  // Feature B: "This made no sense"
  const CONFUSED_KEY = 'lc:confused';
  function getConfused() {
    try {
      const a = JSON.parse(localStorage.getItem(CONFUSED_KEY));
      return Array.isArray(a) ? a : [];
    } catch { return []; }
  }
  function saveConfused(a) { try { localStorage.setItem(CONFUSED_KEY, JSON.stringify(a)); } catch {} }

  window.LCConfused = { list: getConfused };

  function cardBlockText(card) {
    const clone = card.cloneNode(true);
    clone.querySelectorAll('button, .grip, .feedback, .pg-out, .pg-bar, script, .tag').forEach(n => n.remove());
    return clone.textContent.replace(/\s+/g, ' ').trim().slice(0, 120);
  }

  function renderConfusedList(el) {
    const list = getConfused();
    if (!list.length) return (el.innerHTML = '<p class="source">Nothing marked. Nice.</p>');
    const root = document.body.dataset.root || '.';
    const pfx = root === '.' ? '' : root + '/';
    el.innerHTML = `
      <div style="margin-bottom:12px"><button type="button" class="btn ghost lc-copy-all">${icon('copy')} Copy for Claude</button></div>
      <div class="confused-list">${list.map(it => `
        <a class="confused-row" href="${pfx}lessons/${esc(it.pageId)}.html">
          <div class="confused-row-title">${esc(it.page || it.pageId)}</div>
          <div class="confused-row-desc">${esc(it.block)}</div>
        </a>`).join('')}
      </div>`;
    el.querySelector('.lc-copy-all').onclick = () => {
      const txt = 'These parts of my lessons made no sense to me:\n\n' +
        list.map((it, i) => `${i + 1}. Page: ${it.page || it.pageId}\nPart: ${it.block}`).join('\n\n') +
        '\n\nExplain them in a different way, with a picture or an everyday example, then give me one tiny question to check I get it.';
      if (window.LC && typeof LC.copyForClaude === 'function') LC.copyForClaude(txt);
      else navigator.clipboard && navigator.clipboard.writeText(txt);
    };
  }

  function initConfused(pb) {
    const pageId = document.body.dataset.page || '';
    const cards = [...pb.querySelectorAll('.card')].filter(c => !c.closest('#confused-list, .lesson-card'));
    let list = getConfused();

    cards.forEach((card, i) => {
      const block = cardBlockText(card);
      const key = pageId + '#' + i; // position, not text: Parsons cards reshuffle every load
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'ghost lc-confused-btn';
      btn.setAttribute('aria-label', 'This made no sense');
      btn.title = 'This made no sense';
      btn.innerHTML = icon('help');
      const isMarked = list.some(it => it.key === key);
      if (isMarked) card.classList.add('confused');
      btn.setAttribute('aria-pressed', isMarked ? 'true' : 'false');

      btn.onclick = e => {
        e.stopPropagation();
        list = getConfused();
        const idx = list.findIndex(it => it.key === key);
        if (idx >= 0) {
          list.splice(idx, 1);
          saveConfused(list);
          card.classList.remove('confused');
          btn.setAttribute('aria-pressed', 'false');
        } else {
          list.push({ key, page: document.title, pageId, block, time: new Date().toISOString() });
          saveConfused(list);
          card.classList.add('confused');
          btn.setAttribute('aria-pressed', 'true');
          const msg = `This part of my lesson made no sense to me.\nPage: ${document.title}\nPart: ${block}\nExplain it a different way, with a picture or an everyday example, then give me one tiny question to check I get it.`;
          if (window.LC && typeof LC.copyForClaude === 'function') LC.copyForClaude(msg);
          else navigator.clipboard && navigator.clipboard.writeText(msg);
        }
        const cl = document.getElementById('confused-list');
        if (cl) renderConfusedList(cl);
      };

      card.appendChild(btn);
    });

    const cl = document.getElementById('confused-list');
    if (cl) renderConfusedList(cl);
  }

  function init() {
    injectCss();
    const pb = document.querySelector('.page-body') || document.body;
    initWords(pb);
    initConfused(pb);
  }

  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
})();
