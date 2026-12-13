// Small exercise types: Parsons (put code lines in order) and Predict (guess the output before running).
// Markup: see COMPONENTS.md in the skill. Needs nav.js loaded first.
(function () {
  const icon = (name, cls = '') => (window.LCIcon ? window.LCIcon(name, cls) : '');
  const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  const shuffle = a => {
    const b = a.slice();
    do { for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } }
    while (b.length > 1 && b.every((x, i) => x === a[i]));
    return b;
  };
  function feedback(box) {
    let fb = box.querySelector('.feedback');
    if (!fb) { fb = document.createElement('div'); fb.setAttribute('aria-live', 'polite'); box.appendChild(fb); }
    return (cls, html) => { fb.className = `feedback show ${cls}`; fb.innerHTML = html; };
  }
  function passed(box, say, msg) {
    box.classList.add('passed', 'pop');
    say('good', `<b>Correct!</b> ${msg || ''}`);
    window.LC && LC.pass(box.dataset.ex);
  }

  // Parsons: the right order is the order lines are written in the <pre>. Drag or use the arrow buttons.
  function parsons(box) {
    const pre = box.querySelector('pre');
    const answer = pre.textContent.replace(/^\n|\n\s*$/g, '').split('\n');
    const hints = JSON.parse(box.dataset.hints || '[]');
    pre.remove();
    const ul = document.createElement('ul');
    ul.className = 'parsons-list';
    shuffle(answer).forEach(line => {
      const li = document.createElement('li');
      li.draggable = true;
      li.dataset.line = line;
      li.innerHTML = `<span class="grip" aria-hidden="true">${icon('grip')}</span><span>${esc(line)}</span><span class="mv"><button type="button" aria-label="Move up" data-dir="up">${icon('arrowUp')}</button><button type="button" aria-label="Move down" data-dir="down">${icon('arrowDown')}</button></span>`;
      ul.appendChild(li);
    });
    const btn = document.createElement('button');
    btn.innerHTML = `${icon('check')} Check order`;
    btn.style.marginTop = '12px';
    box.append(ul, btn);
    const say = feedback(box);
    let tries = 0;

    let dragged = null;
    ul.addEventListener('dragstart', e => { dragged = e.target.closest('li'); dragged.classList.add('dragging'); });
    ul.addEventListener('dragend', () => dragged && dragged.classList.remove('dragging'));
    ul.addEventListener('dragover', e => {
      e.preventDefault();
      const over = e.target.closest('li');
      if (!over || over === dragged) return;
      const r = over.getBoundingClientRect();
      over[e.clientY > r.top + r.height / 2 ? 'after' : 'before'](dragged);
    });
    ul.addEventListener('click', e => {
      const b = e.target.closest('.mv button');
      if (!b) return;
      const li = b.closest('li');
      const isUp = b.getAttribute('aria-label') === 'Move up' || b.dataset.dir === 'up';
      const isDown = b.getAttribute('aria-label') === 'Move down' || b.dataset.dir === 'down';
      if (isUp && li.previousElementSibling) li.previousElementSibling.before(li);
      if (isDown && li.nextElementSibling) li.nextElementSibling.after(li);
      b.focus();
    });
    btn.onclick = () => {
      const got = [...ul.children].map(li => li.dataset.line);
      const firstWrong = got.findIndex((l, i) => l !== answer[i]);
      if (firstWrong < 0) return passed(box, say, box.dataset.success);
      tries++;
      const hint = hints[Math.min(tries, hints.length) - 1];
      const right = firstWrong === 0 ? '' : firstWrong === 1 ? 'Line 1 is right. ' : `Lines 1 to ${firstWrong} are right. `;
      say('bad', `<b>Not yet.</b> ${right}Line ${firstWrong + 1} is in the wrong spot.${hint ? ` ${icon('lightbulb')} ${esc(hint)}` : ''}`);
    };
    if (window.LC && LC.isPassed(box.dataset.ex)) box.classList.add('passed');
  }

  // Predict: pick what the code prints. Each option has a "why" shown when picked.
  function predict(box) {
    const opts = JSON.parse(box.querySelector('script.options').textContent);
    const wrap = document.createElement('div');
    wrap.className = 'choices';
    const say = feedback(box);
    shuffle(opts).forEach(o => {
      const b = document.createElement('button');
      b.textContent = o.text;
      b.onclick = () => {
        b.classList.add(o.right ? 'right' : 'wrong');
        if (o.right) { passed(box, say, o.why); wrap.querySelectorAll('button').forEach(x => x.disabled = true); }
        else say('bad', `<b>Not quite.</b> ${o.why || 'Try tracing the code one line at a time.'}`);
      };
      wrap.appendChild(b);
    });
    box.appendChild(wrap);
    if (window.LC && LC.isPassed(box.dataset.ex)) box.classList.add('passed');
  }

  const init = () => {
    document.querySelectorAll('.parsons').forEach(parsons);
    document.querySelectorAll('.predict').forEach(predict);
  };
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
})();
