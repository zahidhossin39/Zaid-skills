// Runnable code box for Python (Pyodide) and JavaScript (sandboxed iframe), with a 3-step hint ladder.
// Markup: see COMPONENTS.md in the skill. Needs nav.js loaded first.
(function () {
  const icon = (name, cls = '') => (window.LCIcon ? window.LCIcon(name, cls) : '');
  const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js';
  let pyReady = null;

  function loadPython() {
    if (pyReady) return pyReady;
    pyReady = new Promise((ok, fail) => {
      const s = document.createElement('script');
      s.src = PYODIDE;
      s.onload = () => window.loadPyodide().then(ok, fail);
      s.onerror = () => fail(new Error('Could not load Python. Check your internet connection.'));
      document.head.appendChild(s);
    });
    return pyReady;
  }
  window.lcLoadPython = loadPython; // shared with scrubber.js so Python loads once

  // ponytail: Python runs on the main thread, so an infinite loop freezes the tab. Move to a Web Worker if that bites.
  async function runPython(code) {
    const py = await loadPython();
    let out = '';
    py.setStdout({ batched: s => out += s + '\n' });
    py.setStderr({ batched: s => out += s + '\n' });
    try {
      py.globals.set('__lc_code', code);
      await py.runPythonAsync('exec(__lc_code, {"__name__": "__main__"})');
      return { out, error: null };
    } catch (e) {
      const msg = String(e.message || e);
      const lines = msg.trim().split('\n');
      const last = lines[lines.length - 1];
      const m = [...msg.matchAll(/File "<string>", line (\d+)/g)].pop();
      return { out, error: { type: last.split(':')[0], text: last, line: m ? +m[1] : null } };
    }
  }

  // JS runs inside a sandboxed iframe: no access to this page, killed after 3s.
  function runJs(code) {
    return new Promise(done => {
      const id = Math.random().toString(36).slice(2);
      const f = document.createElement('iframe');
      f.setAttribute('sandbox', 'allow-scripts');
      f.style.display = 'none';
      const src = JSON.stringify(code).replace(/</g, '\\u003c');
      f.srcdoc = `<script>
        let out = '';
        const fmt = a => typeof a === 'string' ? a : (() => { try { return JSON.stringify(a); } catch { return String(a); } })();
        console.log = console.info = console.warn = console.error = (...a) => { out += a.map(fmt).join(' ') + '\\n'; };
        let error = null;
        try { new Function(${src})(); }
        catch (e) {
          const m = String(e.stack || '').match(/<anonymous>:(\\d+)/);
          error = { type: e.name, text: e.name + ': ' + e.message, line: m ? +m[1] - 2 : null };
        }
        parent.postMessage({ lc: '${id}', out, error }, '*');
      <\/script>`;
      const timer = setTimeout(() => finish({ out: '', error: { type: 'Timeout', text: 'Your code ran for more than 3 seconds. Is there a loop that never stops?', line: null } }), 3000);
      function onMsg(e) { if (e.data && e.data.lc === id) finish(e.data); }
      function finish(r) { clearTimeout(timer); removeEventListener('message', onMsg); f.remove(); done(r); }
      addEventListener('message', onMsg);
      document.body.appendChild(f);
    });
  }

  // Plain-words explanations for the errors beginners hit most.
  const ERRORS = {
    NameError: 'Python does not know one of your names. Check the spelling, and check you created the variable before using it.',
    SyntaxError: 'Something is typed in a way the language cannot read. Look for a missing bracket, quote, or colon.',
    IndentationError: 'The spaces at the start of a line are off. Lines inside a block need the same indent.',
    TypeError: 'You mixed two kinds of values that do not go together, like adding text to a number.',
    ReferenceError: 'JavaScript does not know one of your names. Check the spelling, and check you declared it with let or const first.',
    ZeroDivisionError: 'You divided by zero. Check the number on the right of the /.',
    IndexError: 'You asked for an item past the end of the list. Lists start counting at 0.',
    KeyError: 'That key is not in the dictionary. Check the spelling of the key.',
    Timeout: 'A loop probably never ends. Check that the loop condition eventually becomes false.',
  };

  function check(test, code, out) {
    const o = out.trim();
    if (test.expect != null && o !== String(test.expect).trim()) return false;
    if (test.output_has != null && !o.includes(test.output_has)) return false;
    if (test.code_has != null && !new RegExp(test.code_has).test(code)) return false;
    if (test.code_lacks != null && new RegExp(test.code_lacks).test(code)) return false;
    return true;
  }

  const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

  function setup(box) {
    const lang = box.dataset.lang === 'js' || box.dataset.lang === 'javascript' ? 'js' : 'python';
    const ed = box.querySelector('textarea');
    ed.classList.add('pg-editor');
    ed.spellcheck = false;
    ed.setAttribute('aria-label', (lang === 'js' ? 'JavaScript' : 'Python') + ' code editor');
    const starter = ed.value;
    const specEl = box.querySelector('script.pg-tests');
    const spec = specEl ? JSON.parse(specEl.textContent) : null;
    const graded = !!(spec && spec.tests && spec.tests.length);

    const bar = document.createElement('div');
    bar.className = 'pg-bar';
    bar.innerHTML = `<button data-a="run">${icon('play')} Run</button>` +
      (graded ? `<button data-a="check">${icon('check')} Check answer</button><button class="ghost" data-a="hint" hidden>${icon('lightbulb')} Show hint</button>` : '') +
      (window.LCScrub ? `<button class="ghost" data-a="step">${icon('footprints')} Step through</button>` : '') +
      `<button class="ghost" data-a="reset">${icon('reset')} Reset</button><span class="lang">${lang === 'js' ? 'JavaScript' : 'Python'}</span>`;
    const out = document.createElement('div');
    out.className = 'pg-out'; out.setAttribute('aria-live', 'polite');
    const fb = document.createElement('div');
    fb.className = 'feedback'; fb.setAttribute('aria-live', 'polite');
    ed.after(bar, out, fb);

    let failing = null, level = 0, last = { out: '', error: null };
    const hintBtn = bar.querySelector('[data-a=hint]');
    const say = (cls, html) => { fb.className = `feedback show ${cls}`; fb.innerHTML = html; };

    function updateHintBtn() {
      if (!hintBtn) return;
      const hints = (failing && failing.hints) || [];
      if (hints.length && level < hints.length) {
        hintBtn.innerHTML = `${icon('lightbulb')} Show hint ${level + 1} of ${hints.length}`;
      } else {
        hintBtn.innerHTML = `${icon('lightbulb')} Show hint`;
      }
    }

    async function run() {
      out.textContent = lang === 'python' && !window.loadPyodide ? 'Loading Python (first run takes a few seconds)...' : 'Running...';
      try { last = await (lang === 'js' ? runJs(ed.value) : runPython(ed.value)); }
      catch (e) { last = { out: '', error: { type: 'Load', text: e.message, line: null } }; }
      out.innerHTML = esc(last.out) + (last.error ? `<span class="err">${esc(last.error.text)}</span>` : '');
      if (last.error) {
        const plain = ERRORS[last.error.type] || 'Read the red message from the bottom up. The last line says what went wrong.';
        say('bad', `<b>Your code crashed${last.error.line ? ' on line ' + last.error.line : ''}.</b> ${plain}`);
      } else fb.className = 'feedback';
      return last;
    }

    async function grade() {
      const r = await run();
      if (r.error) return;
      const results = spec.tests.map(t => check(t, ed.value, r.out));
      box.dispatchEvent(new CustomEvent('lc:checked', { detail: { passed: results.filter(Boolean).length, total: results.length } }));
      const t = spec.tests.find((_, i) => !results[i]);
      if (!t) {
        failing = null;
        if (hintBtn) hintBtn.hidden = true;
        box.classList.add('passed', 'pop');
        say('good', `<b>Nice, that works!</b> ${spec.success ? esc(spec.success) : ''}`);
        window.LC && LC.pass(box.dataset.ex, +box.dataset.xp || 10);
        return;
      }
      if (failing !== t) { failing = t; level = 0; }
      if (hintBtn) {
        hintBtn.hidden = false;
        updateHintBtn();
      }
      say('bad', `<b>Not yet.</b> ${esc(t.name)}. Press Show hint if you want a nudge.`);
    }

    function hint() {
      if (!failing) return;
      const hints = failing.hints || [];
      if (level < hints.length) {
        say('hint', `<b>Hint ${level + 1} of ${hints.length}:</b> ${hints[level]}`);
        level++;
        updateHintBtn();
      } else {
        say('hint', `<b>Still stuck?</b> That is normal. <button class="ghost" data-a="claude">${icon('copy')} Copy for Claude</button> and paste it into chat.`);
        fb.querySelector('[data-a=claude]').onclick = copyForClaude;
      }
    }

    function copyForClaude() {
      const task = box.querySelector('p') ? box.querySelector('p').innerText : '';
      LC.copyForClaude(`I'm stuck on this ${lang === 'js' ? 'JavaScript' : 'Python'} exercise (${document.title}).\nTask: ${task}\n\nMy code:\n${ed.value}\n\nOutput:\n${last.out}${last.error ? '\nError: ' + last.error.text : ''}\n${failing ? '\nFailing check: ' + failing.name : ''}\nGive me one hint, not the answer.`);
    }

    bar.addEventListener('click', e => {
      const a = e.target.closest('button') && e.target.closest('button').dataset.a;
      if (a === 'run') run();
      if (a === 'check') grade();
      if (a === 'hint') hint();
      if (a === 'step') {
        let host = box.querySelector('.pg-steps');
        if (!host) { host = document.createElement('div'); host.className = 'pg-steps'; fb.after(host); }
        LCScrub.open(host, ed.value, lang);
      }
      if (a === 'reset') { ed.value = starter; out.textContent = ''; fb.className = 'feedback'; }
    });
    ed.addEventListener('keydown', e => {
      if (e.key === 'Tab' && !e.shiftKey) {
        e.preventDefault();
        ed.setRangeText('    ', ed.selectionStart, ed.selectionEnd, 'end');
      }
      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); graded ? grade() : run(); }
    });

    if (graded && window.LC && LC.isPassed(box.dataset.ex)) box.classList.add('passed');
  }

  const init = () => document.querySelectorAll('.playground').forEach(setup);
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
})();
