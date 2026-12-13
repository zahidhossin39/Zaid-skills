// Step-through visualizer (scrubber) for Python (Pyodide) and JavaScript (sandboxed iframe).
(function () {
  const PYODIDE_CDN = 'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js';
  const ACORN_CDN = 'https://cdn.jsdelivr.net/npm/acorn@8.12.1/dist/acorn.min.js';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  // 1. Synchronously define window.LCScrub at file load
  window.LCScrub = { open };

  function injectCss() {
    if (document.getElementById('lc-scrub-css')) return;
    const st = document.createElement('style');
    st.id = 'lc-scrub-css';
    st.textContent = `
.lc-scrub { background: var(--card); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px; margin: 16px 0; box-shadow: var(--shadow); }
.lc-scrub:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.lc-bar { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin-bottom: 10px; }
.lc-bar button { display: inline-flex; align-items: center; justify-content: center; gap: 6px; padding: 6px 12px; font-family: var(--font); font-size: 14px; font-weight: 500; border-radius: 8px; border: 1px solid transparent; cursor: pointer; background: var(--accent); color: var(--accent-ink); transition: filter .15s ease-out, background .15s ease-out; }
.lc-bar button:hover { filter: brightness(1.08); }
.lc-bar button.ghost { background: transparent; color: var(--ink); border-color: var(--line); }
.lc-bar button.ghost:hover { background: var(--surface-2); filter: none; }
.lc-bar button:disabled { opacity: .45; cursor: default; filter: none; }
.lc-bar button:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.lc-bar button .icon { width: 1.1em; height: 1.1em; }
.lc-slider { flex: 1; min-width: 100px; accent-color: var(--accent); cursor: pointer; }
.lc-step-lbl { font-family: var(--font); font-size: 13px; font-weight: 500; color: var(--muted); min-width: 85px; text-align: right; }
.lc-caption { font-family: var(--font); font-size: 14px; font-weight: 500; color: var(--ink); background: var(--accent-soft); border-radius: 8px; padding: 8px 12px; margin-bottom: 12px; min-height: 40px; display: flex; align-items: center; }
.lc-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; min-height: 220px; }
@media (max-width: 700px) { .lc-grid { grid-template-columns: 1fr; } }
.lc-code-col { background: var(--code-bg); color: var(--code-ink); border: 1px solid var(--line); border-radius: var(--radius); padding: 8px 0; font-family: var(--mono); font-size: 14px; overflow: auto; max-height: 340px; }
.lc-row { display: flex; align-items: center; padding: 2px 8px 2px 0; line-height: 1.5; white-space: pre; border-left: 2px solid transparent; }
.lc-row.active { background: var(--accent-soft); color: var(--ink); font-weight: 500; border-left-color: var(--accent); }
.lc-num { width: 32px; flex: none; text-align: right; margin-right: 12px; color: var(--muted); user-select: none; font-size: 12px; font-family: var(--mono); }
.lc-row.active .lc-num { color: var(--accent); font-weight: 600; }
.lc-code-txt { font-family: var(--mono); }
.lc-vars-col { background: var(--card); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px; max-height: 340px; overflow-y: auto; }
.lc-vars-head, .lc-out-head { font-family: var(--font); font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 8px; }
.lc-vars-empty { font-family: var(--font); font-size: 13px; color: var(--muted); font-style: italic; }
.lc-var-box { background: var(--code-bg); border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; margin-bottom: 8px; }
.lc-vname { font-family: var(--font); font-size: 12px; font-weight: 500; color: var(--muted); margin-bottom: 4px; }
.lc-vval { font-family: var(--mono); font-size: 13px; color: var(--code-ink); word-break: break-all; }
.lc-arr { display: inline-flex; gap: 4px; overflow-x: auto; max-width: 100%; padding: 2px 0; }
.lc-arr-col { display: flex; flex-direction: column; align-items: center; border: 1px solid var(--line); border-radius: 6px; min-width: 24px; background: var(--surface-2); }
.lc-arr-val { font-family: var(--mono); font-size: 12px; color: var(--code-ink); padding: 2px 6px; border-bottom: 1px solid var(--line); width: 100%; text-align: center; }
.lc-arr-idx { font-family: var(--mono); font-size: 10px; color: var(--muted); padding: 1px 3px; }
.lc-flash { animation: lc-flash 200ms ease-out; }
@keyframes lc-flash { 0% { background: var(--accent-soft); } 100% { background: var(--code-bg); } }
@media (prefers-reduced-motion: reduce) { .lc-flash { animation: none !important; transition: none !important; } }
.lc-out-wrap { margin-top: 12px; }
.lc-out { background: var(--code-bg); color: var(--code-ink); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 14px; min-height: 40px; white-space: pre-wrap; font-family: var(--mono); font-size: 13px; }
.lc-out:empty::before { content: 'No output yet'; color: var(--muted); }
.lc-err { color: var(--bad); display: block; margin-top: 4px; font-family: var(--mono); }
.lc-msg { padding: 24px; text-align: center; color: var(--muted); font-family: var(--font); font-weight: 500; font-size: 15px; }`;
    document.head.appendChild(st);
  }

  // 3. Python recording via Pyodide and sys.settrace
  let pyReady = null;
  function loadPy() {
    if (window.lcLoadPython) return window.lcLoadPython();
    if (pyReady) return pyReady;
    return (pyReady = new Promise((ok, fail) => {
      if (window.loadPyodide) return window.loadPyodide().then(ok, fail);
      const s = document.createElement('script');
      s.src = PYODIDE_CDN;
      s.onload = () => window.loadPyodide().then(ok, fail);
      s.onerror = () => fail(new Error('Could not load Python. Check your internet connection.'));
      document.head.appendChild(s);
    }));
  }

  const PY_TRACER = `import sys, io, types, json
steps, out_buf, old_stdout = [], io.StringIO(), sys.stdout
sys.stdout = out_buf
def cap(s, n=60): s = str(s); return s if len(s) <= n else s[:n - 3] + '...'
def get_vars(locs):
  v = {}
  for k, val in locs.items():
    if k.startswith('_') or isinstance(val, (types.ModuleType, types.FunctionType, types.BuiltinFunctionType, types.MethodType, type)): continue
    try: r = repr(val)
    except Exception: r = str(val)
    v[k] = cap(r, 60)
  return v
tracer_names = {'trace', 'cap', 'get_vars'}
def trace(frame, event, arg):
  if frame.f_code.co_filename != '<string>' or frame.f_code.co_name in tracer_names: return trace
  if event == 'line':
    if len(steps) >= 500: raise RuntimeError('Stopped after 500 steps. Is there a loop that never ends?')
    steps.append({'line': frame.f_lineno, 'vars': get_vars(frame.f_locals), 'out': out_buf.getvalue()})
  return trace
ns = {'__name__': '__main__'}
try:
  compiled = compile(__lc_code, '<string>', 'exec')
  sys.settrace(trace)
  exec(compiled, ns)
  sys.settrace(None)
  if steps: steps.append({'line': steps[-1]['line'], 'vars': get_vars(ns), 'out': out_buf.getvalue()})
except Exception as e:
  sys.settrace(None)
  lineno = getattr(e, 'lineno', None)
  if lineno is None:
    tb = getattr(e, '__traceback__', None)
    while tb:
      if tb.tb_frame.f_code.co_filename == '<string>' and tb.tb_frame.f_code.co_name not in tracer_names: lineno = tb.tb_lineno
      tb = tb.tb_next
  lineno = lineno or (steps[-1]['line'] if steps else 1)
  msg = str(e)
  err = msg if 'Stopped after 500 steps' in msg else (f'{type(e).__name__}: {e}' if str(e) else type(e).__name__)
  steps.append({'line': lineno, 'vars': dict(steps[-1]['vars']) if steps else {}, 'out': out_buf.getvalue(), 'error': err})
finally: sys.settrace(None); sys.stdout = old_stdout
__lc_result = json.dumps(steps)`;

  async function recordPython(code) {
    try {
      const py = await loadPy();
      py.globals.set('__lc_code', code);
      await py.runPythonAsync(PY_TRACER);
      const res = py.globals.get('__lc_result');
      const steps = JSON.parse(res);
      return steps.length ? steps : [{ line: 1, vars: {}, out: '' }];
    } catch (e) {
      return [{ line: 1, vars: {}, out: '', error: String(e.message || e) }];
    }
  }

  // 4. JavaScript recording via Acorn and sandboxed iframe
  let acornReady = null;
  function loadAcorn() {
    if (window.acorn) return Promise.resolve(window.acorn);
    if (acornReady) return acornReady;
    return (acornReady = new Promise((ok, fail) => {
      const s = document.createElement('script');
      s.src = ACORN_CDN;
      s.onload = () => ok(window.acorn);
      s.onerror = () => fail(new Error('Could not load JavaScript parser. Check your internet connection.'));
      document.head.appendChild(s);
    }));
  }

  function recordJs(code) {
    return new Promise(async (done) => {
      let acorn;
      try { acorn = await loadAcorn(); }
      catch (e) { return done([{ line: 1, vars: {}, out: '', error: e.message }]); }
      let ast;
      try { ast = acorn.parse(code, { ecmaVersion: 'latest', locations: true }); }
      catch (e) { return done([{ line: e.loc ? e.loc.line : 1, vars: {}, out: '', error: e.message }]); }

      const varNames = new Set(), stmts = [];
      function extract(n) {
        if (!n) return;
        if (n.type === 'Identifier') varNames.add(n.name);
        else if (n.type === 'AssignmentPattern') extract(n.left);
        else if (n.type === 'ArrayPattern') n.elements.forEach(extract);
        else if (n.type === 'ObjectPattern') n.properties.forEach(p => extract(p.value || p.argument));
        else if (n.type === 'RestElement') extract(n.argument);
      }
      function walk(n) {
        if (!n || typeof n !== 'object') return;
        if (n.type === 'VariableDeclaration') n.declarations.forEach(d => extract(d.id));
        else if (n.type === 'FunctionDeclaration') { if (n.id) varNames.add(n.id.name); n.params.forEach(extract); }
        else if (n.type === 'FunctionExpression' || n.type === 'ArrowFunctionExpression') n.params.forEach(extract);
        if ((n.type === 'Program' || n.type === 'BlockStatement') && Array.isArray(n.body)) {
          n.body.forEach(s => { if (s && s.start != null && s.loc) stmts.push({ start: s.start, line: s.loc.start.line }); });
        }
        for (const k of Object.keys(n)) {
          if (k !== 'loc' && k !== 'range' && n[k] && typeof n[k] === 'object') (Array.isArray(n[k]) ? n[k].forEach(walk) : walk(n[k]));
        }
      }
      walk(ast);

      const entries = Array.from(varNames).map(name => `${JSON.stringify(name)}: (() => { try { return ${name}; } catch (e) { return "(not set yet)"; } })()`).join(', ');
      const probe = line => `__step(${line}, () => ({ ${entries} }));\n`;

      const sorted = stmts.slice().sort((a, b) => b.start - a.start);
      let instrumented = code;
      for (const s of sorted) instrumented = instrumented.slice(0, s.start) + probe(s.line) + instrumented.slice(s.start);
      const lastLine = stmts.length ? stmts[stmts.length - 1].line : 1;
      instrumented += '\n' + probe(lastLine);

      const id = Math.random().toString(36).slice(2);
      const f = document.createElement('iframe');
      f.setAttribute('sandbox', 'allow-scripts');
      f.style.display = 'none';
      const src = JSON.stringify(instrumented).replace(/</g, '\\u003c');
      f.srcdoc = `<script>
let out = ''; const steps = [];
const fmt = a => typeof a === 'string' ? a : (() => { try { return JSON.stringify(a); } catch { return String(a); } })();
console.log = console.info = console.warn = console.error = (...a) => { out += a.map(fmt).join(' ') + '\\n'; };
function cap(s, n) { s = String(s); return s.length <= n ? s : s.slice(0, n - 3) + '...'; }
window.__step = function(line, getVars) {
  if (steps.length >= 500) throw new Error('Stopped after 500 steps. Is there a loop that never ends?');
  const raw = getVars ? getVars() : {}, v = {};
  for (const k in raw) {
    const val = raw[k]; if (val === undefined) continue;
    let s; if (val === '(not set yet)') s = val;
    else { try { s = typeof val === 'string' ? JSON.stringify(val) : (JSON.stringify(val) || String(val)); } catch { s = String(val); } }
    v[k] = cap(s, 60);
  }
  steps.push({ line, vars: v, out });
};
try { new Function(${src})(); }
catch (e) {
  const last = steps[steps.length - 1], msg = String(e.message || e);
  const err = msg.includes('Stopped after 500 steps') ? msg : ((e.name ? e.name + ': ' : '') + msg);
  steps.push({ line: last ? last.line : 1, vars: last ? Object.assign({}, last.vars) : {}, out, error: err });
}
parent.postMessage({ lc: '${id}', steps }, '*');
<\/script>`;

      const timer = setTimeout(() => finish([{ line: 1, vars: {}, out: '', error: 'Your code ran for more than 3 seconds. Is there a loop that never stops?' }]), 3000);
      function onMsg(e) { if (e.data && e.data.lc === id) finish(e.data.steps || []); }
      function finish(res) {
        clearTimeout(timer);
        removeEventListener('message', onMsg);
        f.remove();
        done(res.length ? res : [{ line: 1, vars: {}, out: '' }]);
      }
      addEventListener('message', onMsg);
      document.body.appendChild(f);
    });
  }

  // 5. Value and variable rendering
  function renderVal(val) {
    const s = String(val ?? '');
    if (s.startsWith('[') && s.endsWith(']')) {
      const raw = s.slice(1, -1).trim();
      if (!raw) return '<div class="lc-vval">[]</div>';
      const items = []; let cur = '', depth = 0, inQ = false, qC = '';
      for (let i = 0; i < raw.length; i++) {
        const c = raw[i];
        if (inQ) { cur += c; if (c === qC && raw[i - 1] !== '\\') inQ = false; }
        else if (c === '"' || c === "'") { inQ = true; qC = c; cur += c; }
        else if (c === '[' || c === '{') { depth++; cur += c; }
        else if (c === ']' || c === '}') { depth--; cur += c; }
        else if (c === ',' && depth === 0) { items.push(cur.trim()); cur = ''; }
        else cur += c;
      }
      if (cur.trim()) items.push(cur.trim());
      const cells = items.map((it, idx) => `<div class="lc-arr-col"><div class="lc-arr-val">${esc(it)}</div><div class="lc-arr-idx">${idx}</div></div>`).join('');
      return `<div class="lc-arr">${cells}</div>`;
    }
    return `<div class="lc-vval">${esc(s)}</div>`;
  }

  function renderVars(curStep, prevStep) {
    const curVars = curStep.vars || {}, prevVars = prevStep ? (prevStep.vars || {}) : {};
    const keys = Object.keys(curVars).filter(k => curVars[k] !== '(not set yet)');
    if (keys.length === 0) return '<div class="lc-vars-empty">No variables yet</div>';
    return keys.map(k => {
      const isNew = !(k in prevVars) || prevVars[k] === '(not set yet)';
      const isChanged = !isNew && prevVars[k] !== curVars[k];
      const animCls = (isNew || isChanged) ? ' lc-flash' : '';
      return `<div class="lc-var-box${animCls}"><div class="lc-vname">${esc(k)}</div>${renderVal(curVars[k])}</div>`;
    }).join('');
  }

  function makeCaption(curStep, prevStep) {
    if (curStep.error) return `Line ${curStep.line} crashed: ${curStep.error}`;
    if (!prevStep) return 'Nothing has run yet. The highlighted line runs next.';
    const curVars = curStep.vars || {}, prevVars = prevStep ? (prevStep.vars || {}) : {};
    const line = prevStep ? prevStep.line : curStep.line;
    const newKeys = Object.keys(curVars).filter(k => curVars[k] !== '(not set yet)' && (!(k in prevVars) || prevVars[k] === '(not set yet)'));
    if (newKeys.length === 1) return `Line ${line} ran. A new box named ${newKeys[0]} now holds ${curVars[newKeys[0]]}.`;
    if (newKeys.length > 1) return `Line ${line} ran. New variables: ${newKeys.map(k => `${k} (${curVars[k]})`).join(', ')}.`;
    const changedKeys = Object.keys(curVars).filter(k => curVars[k] !== '(not set yet)' && (k in prevVars) && prevVars[k] !== '(not set yet)' && prevVars[k] !== curVars[k]);
    if (changedKeys.length === 1) return `Line ${line} ran. ${changedKeys[0]} changes from ${prevVars[changedKeys[0]]} to ${curVars[changedKeys[0]]}.`;
    if (changedKeys.length > 1) return `Line ${line} ran. ${changedKeys.map(k => `${k} becomes ${curVars[k]}`).join(', ')}.`;
    return `Line ${line} ran.`;
  }

  function mountWidget(host, code, steps) {
    const lines = code.split('\n');
    let cur = 0, playTimer = null;
    const icon = (name, cls = '') => (window.LCIcon ? window.LCIcon(name, cls) : '');

    host.innerHTML = `<div class="lc-scrub" tabindex="0" aria-label="Code step-through visualizer">
      <div class="lc-bar">
        <button class="ghost" data-a="first" aria-label="First step" title="First step">${icon('skipBack')}</button>
        <button class="ghost" data-a="prev" aria-label="Previous step" title="Previous step">${icon('stepBack')}</button>
        <button data-a="play" aria-label="Play" title="Play">${icon('play')} Play</button>
        <button class="ghost" data-a="next" aria-label="Next step" title="Next step">${icon('stepFwd')}</button>
        <button class="ghost" data-a="last" aria-label="Last step" title="Last step">${icon('skipFwd')}</button>
        <input type="range" class="lc-slider" min="0" max="${steps.length - 1}" value="0" aria-label="Step slider">
        <span class="lc-step-lbl">Step 1 of ${steps.length}</span>
      </div>
      <div class="lc-caption" aria-live="polite"></div>
      <div class="lc-grid">
        <div class="lc-code-col">${lines.map((l, i) => `<div class="lc-row" data-line="${i + 1}"><span class="lc-num">${i + 1}</span><span class="lc-code-txt">${esc(l)}</span></div>`).join('')}</div>
        <div class="lc-vars-col"><div class="lc-vars-head">Variables</div><div class="lc-vars-body"></div></div>
      </div>
      <div class="lc-out-wrap"><div class="lc-out-head">Output</div><div class="lc-out" aria-live="polite"></div></div>
    </div>`;

    const scrubEl = host.querySelector('.lc-scrub'), btnPrev = host.querySelector('[data-a=prev]'), btnNext = host.querySelector('[data-a=next]');
    const btnPlay = host.querySelector('[data-a=play]'), slider = host.querySelector('.lc-slider'), stepLbl = host.querySelector('.lc-step-lbl');
    const captionEl = host.querySelector('.lc-caption'), varsBody = host.querySelector('.lc-vars-body'), outEl = host.querySelector('.lc-out');
    const rowEls = host.querySelectorAll('.lc-row');

    function render(idx, prevIdx) {
      cur = idx;
      const s = steps[cur], prev = prevIdx != null ? steps[prevIdx] : (cur > 0 ? steps[cur - 1] : null);
      slider.value = cur;
      stepLbl.textContent = `Step ${cur + 1} of ${steps.length}`;
      btnPrev.disabled = cur === 0;
      btnNext.disabled = cur === steps.length - 1;
      rowEls.forEach(r => {
        const active = +r.dataset.line === s.line;
        r.classList.toggle('active', active);
        if (active) r.scrollIntoView({ block: 'nearest' });
      });
      captionEl.textContent = makeCaption(s, prev);
      varsBody.innerHTML = renderVars(s, prev);
      let outHtml = esc(s.out || '');
      if (s.error) outHtml += `<span class="lc-err">${esc(s.error)}</span>`;
      outEl.innerHTML = outHtml;
    }

    function go(idx) { render(Math.max(0, Math.min(idx, steps.length - 1)), cur); }
    function pause() {
      if (playTimer) {
        clearInterval(playTimer);
        playTimer = null;
        btnPlay.innerHTML = `${icon('play')} Play`;
        btnPlay.setAttribute('aria-label', 'Play');
        btnPlay.setAttribute('title', 'Play');
      }
    }
    function play() {
      if (cur >= steps.length - 1) go(0);
      playTimer = setInterval(() => { if (cur < steps.length - 1) go(cur + 1); else pause(); }, 700);
      btnPlay.innerHTML = `${icon('pause')} Pause`;
      btnPlay.setAttribute('aria-label', 'Pause');
      btnPlay.setAttribute('title', 'Pause');
    }

    host.querySelector('.lc-bar').addEventListener('click', e => {
      const btn = e.target.closest('button'); if (!btn) return;
      const a = btn.dataset.a;
      if (a === 'play') { playTimer ? pause() : play(); return; }
      pause();
      if (a === 'first') go(0); else if (a === 'prev') go(cur - 1); else if (a === 'next') go(cur + 1); else if (a === 'last') go(steps.length - 1);
    });
    slider.addEventListener('input', () => { pause(); go(+slider.value); });
    scrubEl.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft') { e.preventDefault(); pause(); go(cur - 1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); pause(); go(cur + 1); }
    });

    render(0, null);
  }

  function open(host, code, lang) {
    lang = (lang === 'js' || lang === 'javascript') ? 'js' : 'python';
    injectCss();
    host.innerHTML = `<div class="lc-scrub"><div class="lc-msg">${lang === 'python' ? 'Loading Python (first time takes a few seconds)...' : 'Preparing step-through...'}</div></div>`;
    const runner = lang === 'python' ? recordPython(code) : recordJs(code);
    runner.then(steps => { mountWidget(host, code, steps); })
      .catch(err => { host.innerHTML = `<div class="lc-scrub"><div class="lc-msg" style="color:var(--bad);">${esc(err.message || String(err))}</div></div>`; });
  }

  // 2. Auto-mount on DOMContentLoaded
  function autoMount() {
    document.querySelectorAll('.scrubber').forEach(box => {
      const pre = box.querySelector('pre');
      if (!pre) return;
      const lang = box.dataset.lang || 'python';
      open(box, pre.textContent, lang);
    });
  }

  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', autoMount) : autoMount();
})();
