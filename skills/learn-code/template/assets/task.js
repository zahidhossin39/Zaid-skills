// "Build it in your editor" task widget for work too big for the page.
(function () {
  const I = (name, cls = '') => (window.LCIcon ? window.LCIcon(name, cls) : '');
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  function injectCss() {
    if (document.getElementById('lc-task-css')) return;
    const st = document.createElement('style');
    st.id = 'lc-task-css';
    st.textContent = `
.task .steps { margin: 12px 0 16px; padding-left: 20px; }
.task .steps li { margin-bottom: 6px; }
.task-dl-btn { margin: 12px 0; }
.task-instruction { font-size: 14px; color: var(--muted); margin: 14px 0 12px; }
.task-instruction code { background: var(--surface-2); border: 1px solid var(--line); padding: 1px 6px; border-radius: 6px; }
.task-field { margin: 14px 0; }
.task-label { display: block; font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 6px; }
.task-output, .task-code { width: 100%; min-height: 80px; background: var(--code-bg); color: var(--code-ink); border: 1px solid var(--line); border-radius: 8px; padding: 10px 12px; font-family: var(--mono); font-size: 14px; line-height: 1.5; resize: vertical; }
.task-output:focus-visible, .task-code:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.task-code-toggle { margin: 14px 0; border: 1px solid var(--line); border-radius: 8px; padding: 10px 12px; background: var(--surface-2); }
.task-code-toggle summary { cursor: pointer; font-size: 13px; font-weight: 600; color: var(--muted); user-select: none; display: flex; align-items: center; gap: 6px; list-style: none; }
.task-code-toggle summary::-webkit-details-marker { display: none; }
.task-code-toggle summary:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.task-code-toggle[open] summary { margin-bottom: 10px; color: var(--ink); }
.task-code-toggle .icon { transition: transform .15s ease; }
.task-code-toggle[open] .icon { transform: rotate(90deg); }
.task-bar { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin: 16px 0 8px; }
`;
    document.head.appendChild(st);
  }

  function checkTest(test, code, out) {
    const o = (out || '').trim();
    if (test.expect != null && o !== String(test.expect).trim()) return false;
    if (test.output_has != null && !o.includes(test.output_has)) return false;

    const needsCode = test.code_has != null || test.code_lacks != null;
    if (needsCode) {
      if (!code || !code.trim()) return false;
      if (test.code_has != null) {
        try {
          if (!new RegExp(test.code_has).test(code)) return false;
        } catch { return false; }
      }
      if (test.code_lacks != null) {
        try {
          if (new RegExp(test.code_lacks).test(code)) return false;
        } catch { return false; }
      }
    }
    return true;
  }

  function setup(box) {
    if (box.dataset.taskReady) return;
    box.dataset.taskReady = 'true';

    const lang = box.dataset.lang === 'python' ? 'python' : 'js';
    const xp = +box.dataset.xp || 30;
    const defaultCmd = lang === 'python' ? 'python main.py' : 'node main.js';
    const runCmd = box.dataset.run || defaultCmd;

    // Tag
    if (!box.querySelector('.tag')) {
      const tag = document.createElement('span');
      tag.className = 'tag';
      tag.innerHTML = `${I('box')} Build it in your editor`;
      box.prepend(tag);
    }

    // Parse files
    let files = null;
    const filesScript = box.querySelector('script.task-files');
    if (filesScript) {
      try { files = JSON.parse(filesScript.textContent); } catch {}
    }

    // Parse tests
    let spec = { tests: [] };
    const specScript = box.querySelector('script.pg-tests');
    if (specScript) {
      try { spec = JSON.parse(specScript.textContent); } catch {}
    }

    const steps = box.querySelector('.steps');

    // Download starter files button
    let dlBtn = null;
    if (files && typeof files === 'object' && Object.keys(files).length > 0) {
      dlBtn = document.createElement('button');
      dlBtn.type = 'button';
      dlBtn.className = 'btn ghost task-dl-btn';
      dlBtn.setAttribute('aria-label', 'Download starter files');
      dlBtn.innerHTML = `${I('download')} Download starter files`;
      dlBtn.onclick = () => {
        const entries = Object.entries(files);
        entries.forEach(([filename, content], idx) => {
          setTimeout(() => {
            const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            a.remove();
            setTimeout(() => URL.revokeObjectURL(url), 1000);
          }, idx * 150);
        });
      };
      if (steps) steps.after(dlBtn);
      else box.appendChild(dlBtn);
    }

    // Instruction line
    const instr = document.createElement('p');
    instr.className = 'task-instruction';
    instr.innerHTML = `Open the folder in VS Code, run it with <code>${esc(runCmd)}</code>, then paste what it prints below.`;
    (dlBtn || steps || box).after(instr);

    // Textarea: Paste your program output
    const uid = Math.random().toString(36).slice(2, 7);
    const outField = document.createElement('div');
    outField.className = 'task-field';
    outField.innerHTML = `
      <label for="task-out-${uid}" class="task-label">Paste your program output</label>
      <textarea id="task-out-${uid}" class="task-output" rows="4" spellcheck="false" placeholder="Paste what your program printed..."></textarea>
    `;
    instr.after(outField);
    const outArea = outField.querySelector('textarea');

    // Optional collapsed textarea: Paste your code too (optional)
    const codeDetails = document.createElement('details');
    codeDetails.className = 'task-code-toggle';
    codeDetails.innerHTML = `
      <summary>${I('chevron')} <span>Paste your code too (optional)</span></summary>
      <div class="task-field" style="margin:8px 0 0">
        <label for="task-code-${uid}" class="task-label" style="display:none">Paste your code too</label>
        <textarea id="task-code-${uid}" class="task-code" rows="6" spellcheck="false" placeholder="Paste your code here..."></textarea>
      </div>
    `;
    outField.after(codeDetails);
    const codeArea = codeDetails.querySelector('textarea');

    // Action bar & buttons
    const bar = document.createElement('div');
    bar.className = 'task-bar';
    bar.innerHTML = `
      <button type="button" class="btn" data-a="check">${I('check')} Check output</button>
      <button type="button" class="btn ghost" data-a="hint" hidden></button>
      <button type="button" class="btn ghost" data-a="claude">${I('help')} Ask Claude to review</button>
    `;
    const fb = document.createElement('div');
    fb.className = 'feedback';
    fb.setAttribute('aria-live', 'polite');
    codeDetails.after(bar, fb);

    const checkBtn = bar.querySelector('[data-a=check]');
    const hintBtn = bar.querySelector('[data-a=hint]');
    const claudeBtn = bar.querySelector('[data-a=claude]');

    let failing = null;
    let level = 0;

    const say = (cls, html) => {
      fb.className = `feedback show ${cls}`;
      fb.innerHTML = html;
    };

    function grade() {
      const outVal = outArea.value;
      const codeVal = codeArea.value;
      const tests = spec.tests || [];
      const failingTest = tests.find(t => !checkTest(t, codeVal, outVal));

      if (!failingTest) {
        failing = null;
        hintBtn.hidden = true;
        box.classList.add('passed', 'pop');
        say('good', `<b>Nice, that works!</b> ${spec.success ? esc(spec.success) : 'Task complete.'}`);
        if (window.LC && typeof LC.pass === 'function') {
          LC.pass(box.dataset.ex, xp);
        }
        return;
      }

      if (failing !== failingTest) {
        failing = failingTest;
        level = 0;
      }

      const hints = failing.hints || [];
      hintBtn.hidden = hints.length === 0;
      if (hints.length > 0) {
        hintBtn.disabled = false;
        hintBtn.innerHTML = `${I('lightbulb')} Show hint ${level + 1} of ${hints.length}`;
      }

      let reason = esc(failing.name);
      if ((failing.code_has != null || failing.code_lacks != null) && (!codeVal || !codeVal.trim())) {
        reason += ' (This check looks for your code. Open "Paste your code too" and paste your code).';
      }
      say('bad', `<b>Not yet.</b> ${reason}`);
    }

    function hint() {
      if (!failing) return;
      const hints = failing.hints || [];
      if (level < hints.length) {
        say('hint', `<b>Hint ${level + 1} of ${hints.length}:</b> ${esc(hints[level])}`);
        level++;
        if (level < hints.length) {
          hintBtn.innerHTML = `${I('lightbulb')} Show hint ${level + 1} of ${hints.length}`;
        } else {
          hintBtn.innerHTML = `${I('lightbulb')} All hints shown`;
          hintBtn.disabled = true;
        }
      }
    }

    function askClaude() {
      const title = (box.querySelector('h3') ? box.querySelector('h3').textContent : 'Build it in your editor').trim();
      const stepItems = [...box.querySelectorAll('.steps li')].map((li, i) => `${i + 1}. ${li.innerText.trim()}`).join('\n');
      const out = outArea.value.trim();
      const code = codeArea.value.trim();
      const failingCheck = failing ? failing.name : 'None';

      const promptText = `I'm working on this task: "${title}" (${document.title || 'Lesson'}).\n\n` +
        `Steps:\n${stepItems || '(none)'}\n\n` +
        `Pasted output:\n${out || '(no output pasted)'}\n\n` +
        `Pasted code:\n${code || '(no code pasted)'}\n\n` +
        `Failing check: ${failingCheck}\n\n` +
        `Please review my work and give me one hint, not the answer.`;

      if (window.LC && typeof LC.copyForClaude === 'function') {
        LC.copyForClaude(promptText);
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(promptText);
      }
    }

    checkBtn.onclick = grade;
    hintBtn.onclick = hint;
    claudeBtn.onclick = askClaude;

    outArea.addEventListener('keydown', e => {
      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        grade();
      }
    });

    if (window.LC && typeof LC.isPassed === 'function' && LC.isPassed(box.dataset.ex)) {
      box.classList.add('passed');
    }
  }

  function init() {
    injectCss();
    document.querySelectorAll('.task').forEach(setup);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
