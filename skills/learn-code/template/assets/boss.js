// Challenge layer on top of playground.js.
// Adds challenge header, animated HP bar, damage feedback, and defeat celebration.
(function () {
  const icon = (name, cls = '') => (window.LCIcon ? window.LCIcon(name, cls) : '');

  function injectCss() {
    if (document.getElementById('lc-boss-css')) return;
    const st = document.createElement('style');
    st.id = 'lc-boss-css';
    st.textContent = `
.lc-boss { background: var(--card); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px; margin: 16px 0; box-shadow: var(--shadow); position: relative; }
.lc-boss-header { display: flex; align-items: center; gap: 8px; font-size: 15px; }
.lc-boss-header.defeated { animation: lc-header-defeat .25s ease-out forwards; }
.lc-boss-icon { color: var(--accent); display: inline-flex; align-items: center; flex: none; }
.lc-boss-face { font-size: 16px; line-height: 1; flex: none; user-select: none; }
.lc-boss-face.hit { animation: lc-shake .25s ease-in-out; }
.lc-boss-face.dead { opacity: .5; }
.lc-boss-name { font-weight: 600; color: var(--ink); }
.lc-boss-spacer { flex: 1; }
.lc-boss-xp { font-size: 13px; color: var(--muted); font-family: var(--mono); flex: none; }
.lc-boss-hp { display: flex; align-items: center; gap: 10px; margin-top: 12px; }
.lc-boss-bar { flex: 1; height: 6px; background: var(--line); border-radius: 99px; overflow: hidden; }
.lc-boss-fill { height: 100%; width: 100%; border-radius: 99px; transition: width .25s ease-out, background .25s ease-out; }
.lc-boss-hp-num { font-size: 12px; font-weight: 500; color: var(--muted); font-family: var(--mono); flex: none; }
.lc-boss-intro { font-size: 13px; color: var(--muted); margin: 10px 0 0; line-height: 1.4; }
.lc-boss-banner { margin-top: 12px; padding: 8px 12px; border-radius: 8px; font-size: 14px; font-weight: 600; display: flex; align-items: center; gap: 8px; background: var(--good-soft); color: var(--good); }
.lc-boss-banner[hidden] { display: none; }
.lc-dmg { position: absolute; font-weight: 600; font-size: 14px; color: var(--bad); pointer-events: none; animation: lc-float .6s ease-out forwards; }
.lc-confetti { position: absolute; width: 5px; height: 5px; border-radius: 1px; pointer-events: none; animation: lc-conf .7s ease-out forwards; }
@keyframes lc-header-defeat { 0% { opacity: 1; transform: scale(1); } 50% { opacity: 0.7; transform: scale(0.98); } 100% { opacity: 1; transform: scale(1); } }
@keyframes lc-shake { 0%, 100% { transform: none; } 25% { transform: translateX(-3px); } 75% { transform: translateX(3px); } }
@keyframes lc-float { 0% { opacity: 1; transform: translate(0, 0); } 100% { opacity: 0; transform: translate(4px, -20px); } }
@keyframes lc-conf { 0% { opacity: 1; transform: translate(0, 0); } 100% { opacity: 0; transform: translate(var(--dx), var(--dy)); } }
@media (prefers-reduced-motion: reduce) { .lc-boss-header.defeated, .lc-boss-face.hit, .lc-boss-fill, .lc-dmg, .lc-confetti { animation: none !important; transition: none !important; } }
.lc-boss-live { position: absolute; width: 1px; height: 1px; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); border: 0; }`;
    document.head.appendChild(st);
  }

  const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

  function setup(box) {
    injectCss();
    const name = box.dataset.boss || 'Challenge';
    const faceChar = box.dataset.bossFace || '';
    const xp = +box.dataset.xp || 50;
    const specEl = box.querySelector('script.pg-tests');
    let total = 1;
    try { total = Math.max(1, (JSON.parse(specEl.textContent).tests || []).length); } catch {}

    const key = 'lc:boss:' + (box.dataset.ex || '');
    let isDefeated = false;
    try { isDefeated = !!localStorage.getItem(key) || !!(window.LC && LC.isPassed(box.dataset.ex)); } catch {}

    let best = isDefeated ? total : 0, currentHp = isDefeated ? 0 : total;
    const pct = (currentHp / total) * 100;
    const fillColor = `color-mix(in oklch, var(--bad) ${pct}%, var(--good))`;

    const wrap = document.createElement('div');
    wrap.className = 'lc-boss';
    wrap.innerHTML = `
      <div class="lc-boss-header">
        <span class="lc-boss-icon" aria-hidden="true">${icon('swords')}</span>
        ${faceChar ? `<span class="lc-boss-face">${esc(faceChar)}</span>` : ''}
        <span class="lc-boss-name">${esc(name)}</span>
        <span class="lc-boss-spacer"></span>
        <span class="lc-boss-xp">+${xp} XP</span>
      </div>
      <div class="lc-boss-hp" role="progressbar" aria-valuenow="${currentHp}" aria-valuemin="0" aria-valuemax="${total}" aria-label="Challenge checks">
        <div class="lc-boss-bar"><div class="lc-boss-fill" style="width:${pct}%; background:${fillColor}"></div></div>
        <span class="lc-boss-hp-num">${currentHp} / ${total}</span>
      </div>
      <div class="lc-boss-intro">Fix the code to complete the challenge. Each check that passes takes one bar off. No time limit, and hints are free.</div>
      <div class="lc-boss-banner" ${isDefeated ? '' : 'hidden'}>${icon('check')} Challenge complete. +${xp} XP</div>
      <div class="lc-boss-live" aria-live="polite"></div>`;

    const task = box.querySelector('p');
    task ? task.before(wrap) : box.prepend(wrap);

    const header = wrap.querySelector('.lc-boss-header'), face = wrap.querySelector('.lc-boss-face');
    const hpWrap = wrap.querySelector('.lc-boss-hp'), fill = wrap.querySelector('.lc-boss-fill');
    const hpNum = wrap.querySelector('.lc-boss-hp-num'), banner = wrap.querySelector('.lc-boss-banner');
    const live = wrap.querySelector('.lc-boss-live');
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    if (isDefeated && face) face.classList.add('dead');
    const say = text => { live.textContent = ''; setTimeout(() => live.textContent = text, 50); };

    function updateHp(hp) {
      currentHp = hp;
      hpWrap.setAttribute('aria-valuenow', hp);
      const p = (hp / total) * 100;
      fill.style.width = p + '%';
      fill.style.background = `color-mix(in oklch, var(--bad) ${p}%, var(--good))`;
      hpNum.textContent = `${hp} / ${total}`;
    }

    function spawnDmg(idx) {
      if (reduced) return;
      const d = document.createElement('span');
      d.className = 'lc-dmg';
      d.textContent = '-1';
      d.style.left = (header.offsetLeft + 24 + (idx * 16)) + 'px';
      d.style.top = (header.offsetTop) + 'px';
      wrap.appendChild(d);
      setTimeout(() => d.remove(), 600);
    }

    function spawnConfetti() {
      if (reduced) return;
      const colors = ['var(--accent)', 'var(--good)', 'var(--info)', 'var(--warn)'];
      const originX = wrap.offsetWidth / 2;
      const originY = 24;
      for (let i = 0; i < 12; i++) {
        const c = document.createElement('div');
        const rad = (i / 12) * 2 * Math.PI + (Math.random() * 0.4 - 0.2);
        const dist = 30 + Math.random() * 45;
        c.className = 'lc-confetti';
        c.style.background = colors[i % colors.length];
        c.style.left = originX + 'px';
        c.style.top = originY + 'px';
        c.style.setProperty('--dx', (Math.cos(rad) * dist) + 'px');
        c.style.setProperty('--dy', (Math.sin(rad) * dist + 10) + 'px');
        wrap.appendChild(c);
        setTimeout(() => c.remove(), 700);
      }
    }

    function defeat() {
      isDefeated = true;
      try { localStorage.setItem(key, '1'); } catch {}
      const celebrate = () => {
        if (face) face.classList.add('dead');
        banner.innerHTML = `${icon('check')} Challenge complete. +${xp} XP`;
        banner.hidden = false;
        say(`Challenge complete. +${xp} XP`);
      };
      if (reduced) return celebrate();
      header.classList.remove('defeated');
      void header.offsetWidth;
      header.classList.add('defeated');
      spawnConfetti();
      setTimeout(celebrate, 250);
    }

    box.addEventListener('lc:checked', e => {
      const passed = e.detail && typeof e.detail.passed === 'number' ? e.detail.passed : 0;
      if (passed <= best) return;
      const dmg = passed - best;
      best = passed;
      const nextHp = Math.max(0, total - best);
      updateHp(nextHp);

      if (!reduced) {
        if (face) {
          face.classList.remove('hit');
          void face.offsetWidth;
          face.classList.add('hit');
          setTimeout(() => face.classList.remove('hit'), 250);
        }
        for (let i = 0; i < dmg; i++) setTimeout(() => spawnDmg(i), i * 100);
      }
      say(`Hit! Challenge took ${dmg} damage. ${nextHp} remaining.`);
      if (best === total && !isDefeated) defeat();
    });
  }

  const init = () => setTimeout(() => document.querySelectorAll('.playground.boss').forEach(setup), 0);
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
})();
