// symbols.js - Symbol dictionary, hover popovers, new-symbols box, and cheat sheet.
(function () {
  'use strict';

  const esc = s => String(s || '').replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));

  const BUILTIN_SYMBOLS = [
    { id: 'assign', sym: '=', name: 'Assignment', say: 'gets or put into', group: 'Storing', meaning: 'Puts a value into a variable (not comparing equality).', example: 'score = 10', langs: ['js', 'python'] },
    { id: 'plus-assign', sym: '+=', name: 'Add and assign', say: 'plus equals', group: 'Storing', meaning: 'Adds a value to an existing variable and saves the new total.', example: 'score += 5', langs: ['js', 'python'] },
    { id: 'minus-assign', sym: '-=', name: 'Subtract and assign', say: 'minus equals', group: 'Storing', meaning: 'Subtracts a value from an existing variable and saves the result.', example: 'lives -= 1', langs: ['js', 'python'] },
    { id: 'null', sym: 'null', name: 'Null (intentionally empty)', say: 'null', group: 'Storing', meaning: 'Represents a variable that intentionally points to no object or value.', example: 'let user = null;', langs: ['js'] },
    { id: 'undefined', sym: 'undefined', name: 'Undefined (not yet set)', say: 'undefined', group: 'Storing', meaning: 'Represents a variable created without any value assigned yet.', example: 'let score;', langs: ['js'] },
    { id: 'none', sym: 'None', name: 'None (nothing value)', say: 'None', group: 'Storing', meaning: 'Python special value representing the absence of a value.', example: 'user = None', langs: ['python'] },
    { id: 'eq', sym: '==', name: 'Loose equality', say: 'equals or is equal to', group: 'Comparing', meaning: 'Checks if two values are equal, converting types if needed in JavaScript.', example: 'score == 10', langs: ['js', 'python'] },
    { id: 'strict-eq', sym: '===', name: 'Strict equality', say: 'strictly equals', group: 'Comparing', meaning: 'Checks if two values have the exact same value and type without conversion.', example: 'score === 10', langs: ['js'] },
    { id: 'neq', sym: '!=', name: 'Loose inequality', say: 'not equal to', group: 'Comparing', meaning: 'Checks if two values are not equal.', example: 'score != 0', langs: ['js', 'python'] },
    { id: 'strict-neq', sym: '!==', name: 'Strict inequality', say: 'strictly not equal to', group: 'Comparing', meaning: 'Checks if two values do not have both the same value and same type.', example: 'score !== "10"', langs: ['js'] },
    { id: 'lt', sym: '<', name: 'Less than', say: 'is less than', group: 'Comparing', meaning: 'Checks if the left value is smaller than the right value.', example: 'lives < 3', langs: ['js', 'python'] },
    { id: 'gt', sym: '>', name: 'Greater than', say: 'is greater than', group: 'Comparing', meaning: 'Checks if the left value is greater than the right value.', example: 'score > 100', langs: ['js', 'python'] },
    { id: 'lte', sym: '<=', name: 'Less than or equal', say: 'is less than or equal to', group: 'Comparing', meaning: 'Checks if the left value is smaller than or equal to the right.', example: 'speed <= 60', langs: ['js', 'python'] },
    { id: 'gte', sym: '>=', name: 'Greater than or equal', say: 'is greater than or equal to', group: 'Comparing', meaning: 'Checks if the left value is greater than or equal to the right.', example: 'age >= 18', langs: ['js', 'python'] },
    { id: 'is', sym: 'is', name: 'Identity comparison', say: 'is', group: 'Comparing', meaning: 'Checks if two variables refer to the exact same object in memory in Python.', example: 'if user is None:', langs: ['python'] },
    { id: 'plus', sym: '+', name: 'Plus (addition)', say: 'plus', group: 'Math', meaning: 'Adds two numbers together or joins two pieces of text.', example: 'total = score + 5', langs: ['js', 'python'] },
    { id: 'minus', sym: '-', name: 'Minus (subtraction)', say: 'minus', group: 'Math', meaning: 'Subtracts the right number from the left or negates a value.', example: 'remaining = lives - 1', langs: ['js', 'python'] },
    { id: 'star', sym: '*', name: 'Asterisk (multiplication)', say: 'times', group: 'Math', meaning: 'Multiplies two numbers together.', example: 'area = width * height', langs: ['js', 'python'] },
    { id: 'slash', sym: '/', name: 'Forward slash (division)', say: 'divided by', group: 'Math', meaning: 'Divides the left number by the right number.', example: 'half = score / 2', langs: ['js', 'python'] },
    { id: 'modulo', sym: '%', name: 'Modulo (remainder)', say: 'mod or remainder', group: 'Math', meaning: 'Calculates the remainder left over after integer division.', example: 'rem = count % 2', langs: ['js', 'python'] },
    { id: 'power', sym: '**', name: 'Exponentiation (power)', say: 'to the power of', group: 'Math', meaning: 'Raises the left number to the power of the right number.', example: 'sq = 4 ** 2', langs: ['js', 'python'] },
    { id: 'increment', sym: '++', name: 'Increment by one', say: 'plus plus', group: 'Math', meaning: 'Increases a numeric variable by 1 in JavaScript.', example: 'count++', langs: ['js'] },
    { id: 'decrement', sym: '--', name: 'Decrement by one', say: 'minus minus', group: 'Math', meaning: 'Decreases a numeric variable by 1 in JavaScript.', example: 'lives--', langs: ['js'] },
    { id: 'and-js', sym: '&&', name: 'Logical AND', say: 'and', group: 'Logic', meaning: 'Returns true only if both left and right conditions are true in JavaScript.', example: 'if (ready && ok)', langs: ['js'] },
    { id: 'or-js', sym: '||', name: 'Logical OR', say: 'or', group: 'Logic', meaning: 'Returns true if either the left or right condition is true in JavaScript.', example: 'if (win || tie)', langs: ['js'] },
    { id: 'not-js', sym: '!', name: 'Logical NOT', say: 'not or bang', group: 'Logic', meaning: 'Inverts a boolean value from true to false or false to true.', example: 'if (!isDone)', langs: ['js'] },
    { id: 'nullish', sym: '??', name: 'Nullish coalescing', say: 'nullish or fallback', group: 'Logic', meaning: 'Uses the fallback on the right if the left value is null or undefined.', example: 'user = name ?? "Guest"', langs: ['js'] },
    { id: 'and-py', sym: 'and', name: 'Logical AND', say: 'and', group: 'Logic', meaning: 'Returns true only if both conditions are true in Python.', example: 'if ready and ok:', langs: ['python'] },
    { id: 'or-py', sym: 'or', name: 'Logical OR', say: 'or', group: 'Logic', meaning: 'Returns true if at least one condition is true in Python.', example: 'if win or tie:', langs: ['python'] },
    { id: 'not-py', sym: 'not', name: 'Logical NOT', say: 'not', group: 'Logic', meaning: 'Inverts a condition from true to false or false to true in Python.', example: 'if not done:', langs: ['python'] },
    { id: 'paren', sym: '( )', tokens: ['(', ')', '()', '( )'], name: 'Parentheses (round brackets)', say: 'parentheses or round brackets', group: 'Grouping (brackets)', meaning: 'Groups math operations or holds arguments passed into a function.', example: 'print(score + 1)', langs: ['js', 'python'] },
    { id: 'bracket', sym: '[ ]', tokens: ['[', ']', '[]', '[ ]'], name: 'Square brackets', say: 'square brackets', group: 'Grouping (brackets)', meaning: 'Creates a list or accesses an element at a specific index number.', example: 'items[0]', langs: ['js', 'python'] },
    { id: 'brace', sym: '{ }', tokens: ['{', '}', '{}', '{ }'], name: 'Curly braces', say: 'curly braces', group: 'Grouping (brackets)', meaning: 'Groups code blocks in JavaScript or defines key-value dictionary objects.', example: 'if (ok) { run(); }', langs: ['js', 'python'] },
    { id: 'quote-double', sym: '"', tokens: ['"'], name: 'Double quotes', say: 'quote', group: 'Text', meaning: 'Wraps text characters into a string value.', example: 'name = "Zaid"', langs: ['js', 'python'] },
    { id: 'quote-single', sym: "'", tokens: ["'"], name: 'Single quotes', say: 'single quote', group: 'Text', meaning: 'Wraps text characters into a string value.', example: "name = 'Zaid'", langs: ['js', 'python'] },
    { id: 'backtick', sym: '`', tokens: ['`'], name: 'Backtick (template literal)', say: 'backtick', group: 'Text', meaning: 'Creates a JavaScript template string capable of embedding live values.', example: '`Score: ${score}`', langs: ['js'] },
    { id: 'template-sub', sym: '${}', tokens: ['${}', '${'], name: 'Template placeholder', say: 'dollar curly', group: 'Text', meaning: 'Evaluates and inserts an expression inside a JavaScript backtick string.', example: '`Total: ${2 + 2}`', langs: ['js'] },
    { id: 'dot', sym: '.', name: 'Dot (property access)', say: 'dot', group: 'Structure', meaning: 'Accesses a property or method belonging to an object.', example: 'console.log(score)', langs: ['js', 'python'] },
    { id: 'opt-chain', sym: '?.', name: 'Optional chaining', say: 'question dot', group: 'Structure', meaning: 'Safely reads nested properties without error if parent is null or undefined.', example: 'user?.profile?.name', langs: ['js'] },
    { id: 'comma', sym: ',', name: 'Comma', say: 'comma', group: 'Structure', meaning: 'Separates items in lists, arguments in functions, or key-value entries.', example: '[1, 2, 3]', langs: ['js', 'python'] },
    { id: 'semicolon', sym: ';', name: 'Semicolon', say: 'semicolon', group: 'Structure', meaning: 'Terminates a statement in JavaScript.', example: 'let x = 10;', langs: ['js'] },
    { id: 'colon', sym: ':', name: 'Colon', say: 'colon', group: 'Structure', meaning: 'Starts an indented block in Python, or separates keys from values in JS objects.', example: 'if score > 0:', langs: ['js', 'python'] },
    { id: 'arrow', sym: '=>', name: 'Arrow function', say: 'arrow or goes to', group: 'Structure', meaning: 'Defines a compact function expression in JavaScript.', example: 'const double = x => x * 2', langs: ['js'] },
    { id: 'spread', sym: '...', name: 'Spread / rest operator', say: 'spread or dot dot dot', group: 'Structure', meaning: 'Unpacks items from a collection or gathers remaining parameters.', example: 'const copy = [...items]', langs: ['js', 'python'] },
    { id: 'in', sym: 'in', name: 'In (membership / loop)', say: 'in', group: 'Structure', meaning: 'Checks collection membership in Python or loops over object keys in JS.', example: 'for item in list:', langs: ['python', 'js'] },
    { id: 'indent', sym: 'indent', tokens: ['indent', '    ', '  '], name: 'Indentation', say: 'indent or 4 spaces', group: 'Structure', meaning: 'Spaces at line start that define nested code blocks in Python.', example: 'if score > 0:\n    print("win")', langs: ['python'] },
    { id: 'comment-line', sym: '//', tokens: ['//'], name: 'Line comment', say: 'slash slash', group: 'Comments', meaning: 'Marks the remainder of the line as an explanatory comment in JavaScript.', example: '// this is a comment', langs: ['js'] },
    { id: 'comment-block', sym: '/* */', tokens: ['/* */', '/*', '*/'], name: 'Block comment', say: 'slash star', group: 'Comments', meaning: 'Marks multi-line explanatory notes ignored by JavaScript.', example: '/* multi-line */', langs: ['js'] },
    { id: 'comment-hash', sym: '#', tokens: ['#'], name: 'Hash comment', say: 'hash or comment', group: 'Comments', meaning: 'Marks the remainder of the line as a comment in Python.', example: '# this is a comment', langs: ['python'] }
  ];

  function getTable() {
    const custom = window.COURSE_SYMBOLS;
    if (!custom) return BUILTIN_SYMBOLS;
    const list = Array.isArray(custom) ? custom : Object.values(custom);
    const map = new Map(BUILTIN_SYMBOLS.map(e => [e.id || e.sym, { ...e }]));
    list.forEach(c => {
      const k = c.id || c.sym;
      if (map.has(k)) map.set(k, { ...map.get(k), ...c });
      else map.set(k, { id: k, ...c });
    });
    return [...map.values()];
  }

  window.LCSymbols = {
    list(lang) {
      const all = getTable();
      if (!lang || lang === 'all') return all;
      return all.filter(e => !e.langs || e.langs.includes(lang) || e.langs.includes('all'));
    },
    lookup(token, lang) {
      if (!token) return null;
      const t = String(token).trim();
      const all = getTable();
      const match = e => e.sym === t || (e.tokens && e.tokens.includes(t)) || e.id === t;
      if (lang && lang !== 'all') {
        const found = all.find(e => match(e) && (!e.langs || e.langs.includes(lang) || e.langs.includes('all')));
        if (found) return found;
      }
      return all.find(match) || null;
    }
  };

  function injectCss() {
    if (document.getElementById('lc-symbols-css')) return;
    const s = document.createElement('style');
    s.id = 'lc-symbols-css';
    s.textContent = `
.sym { border-bottom: 1.5px dotted var(--muted); cursor: help; display: inline; border-radius: 2px; }
.sym:hover, .sym:focus-visible { border-bottom-color: var(--accent); color: var(--accent); outline: none; }
.sym:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.lc-sym-popover { position: fixed; z-index: 100; display: none; background: var(--card); color: var(--ink); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow); padding: 12px 14px; max-width: 290px; font-family: var(--font); font-size: 13px; line-height: 1.45; }
.lc-sym-name { font-weight: 600; font-size: 14px; display: block; color: var(--ink); }
.lc-sym-say { font-size: 12px; color: var(--muted); display: block; margin-top: 2px; }
.lc-sym-meaning { margin: 8px 0; color: var(--ink); }
.lc-sym-foot { margin-top: 6px; padding-top: 6px; border-top: 1px solid var(--line); }
.lc-sym-link { font-size: 12px; font-weight: 600; color: var(--accent); text-decoration: none; }
.lc-sym-link:hover { text-decoration: underline; }
.sym-chip { display: inline-block; background: var(--surface-2); border: 1px solid var(--line); border-radius: 6px; padding: 1px 7px; font-family: var(--mono); font-size: 0.9em; color: var(--ink); text-decoration: none; line-height: 1.4; }
.sym-chip:hover { border-color: var(--accent); color: var(--accent); }
.lc-table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; margin: 12px 0 24px; }
.lc-sym-table { width: 100%; border-collapse: collapse; font-size: 14px; text-align: left; }
.lc-sym-table th, .lc-sym-table td { padding: 9px 12px; border-bottom: 1px solid var(--line); vertical-align: top; }
.lc-sym-table th { font-weight: 600; color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.03em; }
.lc-sym-table td code { font-family: var(--mono); font-size: 0.88em; }
.lc-sym-muted { color: var(--muted); font-size: 13px; }
.sym-row:target, .sym-row.lc-highlight { animation: lc-row-highlight 2s ease-out; }
@keyframes lc-row-highlight { 0%, 70% { background: var(--accent-soft); outline: 2px solid var(--accent); } 100% { background: transparent; outline: none; } }
.symbols-toolbar { display: flex; gap: 12px; flex-wrap: wrap; align-items: center; margin: 24px 0 28px; }
.sym-search-input { min-width: 240px; flex: 1; }
.lang-filters { display: flex; gap: 6px; }
.lang-btn.active { background: var(--accent); color: var(--accent-ink); }
@media (prefers-reduced-motion: reduce) { .sym-row:target, .sym-row.lc-highlight { animation: none !important; background: var(--accent-soft); } }`;
    document.head.appendChild(s);
  }

  const PUNCT_TOKENS = [
    '===', '!==', '...', '==', '!=', '<=', '>=', '+=', '-=', '**', '++', '--',
    '&&', '||', '??', '?.', '=>', '=', '<', '>', '+', '-', '*', '/', '%', '!',
    '(', ')', '[', ']', '{', '}', '.', ',', ';', ':'
  ];

  function tokenizeToHtml(code, lang) {
    let out = '', i = 0;
    const n = code.length, isPy = lang === 'python';
    const symSpan = (sym, raw) => `<span class="sym" tabindex="0" data-sym="${esc(sym)}">${esc(raw || sym)}</span>`;

    while (i < n) {
      if (isPy && (i === 0 || code[i - 1] === '\n') && (code.startsWith('    ', i) || code.startsWith('  ', i))) {
        const sp = code.startsWith('    ', i) ? '    ' : '  ';
        out += symSpan('indent', sp); i += sp.length; continue;
      }
      if (isPy && code[i] === '#') {
        out += symSpan('#', '#'); i++;
        let t = ''; while (i < n && code[i] !== '\n') t += code[i++];
        out += esc(t); continue;
      }
      if (!isPy && code.startsWith('//', i)) {
        out += symSpan('//', '//'); i += 2;
        let t = ''; while (i < n && code[i] !== '\n') t += code[i++];
        out += esc(t); continue;
      }
      if (!isPy && code.startsWith('/*', i)) {
        out += symSpan('/*', '/*'); i += 2;
        let t = ''; while (i < n && !code.startsWith('*/', i)) t += code[i++];
        out += esc(t);
        if (code.startsWith('*/', i)) { out += symSpan('*/', '*/'); i += 2; }
        continue;
      }
      if (isPy && (code.startsWith('"""', i) || code.startsWith("'''", i))) {
        const q = code.slice(i, i + 3);
        out += symSpan(q[0], q); i += 3;
        let t = '';
        while (i < n && !code.startsWith(q, i)) t += (code[i] === '\\' && i + 1 < n) ? code[i++] + code[i++] : code[i++];
        out += esc(t);
        if (code.startsWith(q, i)) { out += symSpan(q[0], q); i += 3; }
        continue;
      }
      if (code[i] === '"' || code[i] === "'") {
        const q = code[i];
        out += symSpan(q, q); i++;
        let t = '';
        while (i < n && code[i] !== q && code[i] !== '\n') t += (code[i] === '\\' && i + 1 < n) ? code[i++] + code[i++] : code[i++];
        out += esc(t);
        if (code[i] === q) { out += symSpan(q, q); i++; }
        continue;
      }
      if (!isPy && code[i] === '`') {
        out += symSpan('`', '`'); i++;
        while (i < n && code[i] !== '`') {
          if (code.startsWith('${', i)) {
            out += symSpan('${}', '${'); i += 2;
            let d = 1, expr = '';
            while (i < n && d > 0) {
              if (code[i] === '{') d++;
              else if (code[i] === '}') { d--; if (d === 0) break; }
              expr += code[i++];
            }
            out += tokenizeToHtml(expr, lang);
            if (code[i] === '}') { out += symSpan('}', '}'); i++; }
          } else if (code[i] === '\\' && i + 1 < n) {
            out += esc(code[i++] + code[i++]);
          } else {
            out += esc(code[i++]);
          }
        }
        if (code[i] === '`') { out += symSpan('`', '`'); i++; }
        continue;
      }
      const wm = code.slice(i).match(/^(and|or|not|in|is|None|null|undefined)\b/);
      if (wm && LCSymbols.lookup(wm[1], lang)) {
        out += symSpan(wm[1], wm[1]); i += wm[1].length; continue;
      }
      let punctFound = false;
      for (const p of PUNCT_TOKENS) {
        if (code.startsWith(p, i)) {
          out += symSpan(p, p); i += p.length; punctFound = true; break;
        }
      }
      if (punctFound) continue;
      out += esc(code[i++]);
    }
    return out;
  }

  let popoverEl = null, activeSymEl = null, hideTimer = null;
  function getPopover() {
    if (popoverEl) return popoverEl;
    popoverEl = document.createElement('div');
    popoverEl.id = 'lc-sym-popover';
    popoverEl.className = 'lc-sym-popover';
    popoverEl.setAttribute('role', 'tooltip');
    popoverEl.setAttribute('aria-hidden', 'true');
    popoverEl.onmouseenter = () => clearTimeout(hideTimer);
    popoverEl.onmouseleave = () => { hideTimer = setTimeout(hidePopover, 150); };
    document.body.appendChild(popoverEl);
    return popoverEl;
  }

  function showPopover(symEl) {
    clearTimeout(hideTimer);
    const token = symEl.dataset.sym;
    const pre = symEl.closest('pre');
    const langEl = (pre && pre.closest('[data-lang]')) || document.body;
    const lang = (langEl.dataset.lang || 'js').toLowerCase();
    const entry = LCSymbols.lookup(token, lang);
    if (!entry) return;

    const pop = getPopover();
    activeSymEl = symEl;
    symEl.setAttribute('aria-describedby', 'lc-sym-popover');
    pop.setAttribute('aria-hidden', 'false');

    const root = document.body.dataset.root || '.';
    const pfx = root === '.' ? '' : root + '/';
    pop.innerHTML = `
      <span class="lc-sym-name">${esc(entry.name)}</span>
      <span class="lc-sym-say">say it: ${esc(entry.say)}</span>
      <div class="lc-sym-meaning">${esc(entry.meaning)}</div>
      <div class="lc-sym-foot"><a class="lc-sym-link" href="${pfx}symbols.html#${encodeURIComponent(entry.id)}">All symbols</a></div>`;
    pop.style.display = 'block';

    const r = symEl.getBoundingClientRect(), pr = pop.getBoundingClientRect(), m = 8;
    const left = Math.max(m, Math.min(window.innerWidth - pr.width - m, r.left));
    const top = (r.bottom + pr.height > window.innerHeight - m) ? Math.max(m, r.top - pr.height - 6) : r.bottom + 6;
    pop.style.left = `${Math.round(left)}px`;
    pop.style.top = `${Math.round(top)}px`;
  }

  function hidePopover() {
    if (!popoverEl || popoverEl.getAttribute('aria-hidden') === 'true') return;
    popoverEl.style.display = 'none';
    popoverEl.setAttribute('aria-hidden', 'true');
    if (activeSymEl) { activeSymEl.removeAttribute('aria-describedby'); activeSymEl = null; }
  }

  function wireSymbols(container) {
    container.querySelectorAll('.sym').forEach(el => {
      el.onmouseenter = () => showPopover(el);
      el.onmouseleave = () => { hideTimer = setTimeout(hidePopover, 150); };
      el.onfocus = () => showPopover(el);
      el.onblur = () => hidePopover();
      el.onclick = e => {
        e.stopPropagation();
        if (activeSymEl === el && popoverEl && popoverEl.style.display !== 'none') hidePopover();
        else showPopover(el);
      };
    });
  }

  function initCodeSymbols(pb) {
    pb.querySelectorAll('pre').forEach(pre => {
      if (pre.closest('.pg-out') || pre.closest('.pg-editor') || pre.closest('[data-no-symbols]') || pre.hasAttribute('data-no-symbols')) return;
      if (pre.dataset.lcSymbols) return;
      pre.dataset.lcSymbols = 'true';
      const langEl = pre.closest('[data-lang]') || document.body;
      const lang = (langEl.dataset.lang || 'js').toLowerCase();
      const target = (pre.children.length === 1 && pre.firstElementChild.tagName === 'CODE') ? pre.firstElementChild : pre;
      if (target.children.length > 0 && target !== pre.firstElementChild) return;
      target.innerHTML = tokenizeToHtml(target.textContent, lang);
      wireSymbols(target);
    });
  }

  function initNewSymbols(pb) {
    const boxes = pb.querySelectorAll('.new-symbols');
    if (!boxes.length) return;
    const root = document.body.dataset.root || '.';
    const pfx = root === '.' ? '' : root + '/';
    const pageLang = (document.body.dataset.lang || 'js').toLowerCase();

    boxes.forEach(box => {
      const raw = (box.dataset.symbols || '').trim();
      let entries = [];
      if (raw.toLowerCase() === 'auto') {
        const seen = new Set(window.COURSE_SEEN_SYMBOLS || []);
        const map = new Map();
        pb.querySelectorAll('.sym').forEach(s => {
          const tok = s.dataset.sym;
          const e = LCSymbols.lookup(tok, pageLang);
          if (e && !seen.has(e.id) && !seen.has(e.sym) && !seen.has(tok)) map.set(e.id, e);
        });
        entries = [...map.values()];
      } else {
        const map = new Map();
        raw.split(',').map(s => s.trim()).filter(Boolean).forEach(tok => {
          const e = LCSymbols.lookup(tok, pageLang);
          if (e) map.set(e.id, e);
        });
        entries = [...map.values()];
      }
      if (!entries.length) { box.style.display = 'none'; return; }
      box.classList.add('card');
      const icon = window.LCIcon ? LCIcon('braces') : '';
      box.innerHTML = `
        <div class="tag">${icon} New symbols on this page</div>
        <div class="lc-table-wrap">
          <table class="lc-sym-table">
            <thead><tr><th scope="col" style="width:70px">Symbol</th><th scope="col">Name</th><th scope="col">Say it</th><th scope="col">Meaning</th></tr></thead>
            <tbody>
              ${entries.map(e => `
                <tr>
                  <td><a class="sym-chip" href="${pfx}symbols.html#${e.id}"><code>${esc(e.sym)}</code></a></td><td><strong>${esc(e.name)}</strong></td>
                  <td class="lc-sym-muted">${esc(e.say)}</td><td>${esc(e.meaning)}</td>
                </tr>`).join('')}
            </tbody>
          </table>
        </div>`;
    });
  }

  function initSymbolsPage() {
    const GROUPS = ['Storing', 'Comparing', 'Math', 'Logic', 'Grouping (brackets)', 'Text', 'Structure', 'Comments'];
    GROUPS.forEach(g => {
      const el = document.querySelector(`.sym-group[data-group="${g}"]`);
      if (!el) return;
      const entries = LCSymbols.list('all').filter(e => e.group === g);
      el.innerHTML = `
        <div class="lc-table-wrap">
          <table class="lc-sym-table">
            <thead>
              <tr>
                <th scope="col" style="width:75px">Symbol</th><th scope="col" style="width:150px">Name</th>
                <th scope="col" style="width:140px">Say it</th><th scope="col">Meaning</th><th scope="col" style="width:190px">Example</th>
              </tr>
            </thead>
            <tbody>
              ${entries.map(e => `
                <tr id="${e.id}" class="sym-row" data-sym="${esc(e.sym)}" data-name="${esc(e.name)}" data-meaning="${esc(e.meaning)}" data-langs="${(e.langs || []).join(',')}">
                  <td><a class="sym-chip" href="#${e.id}"><code>${esc(e.sym)}</code></a></td><td><strong>${esc(e.name)}</strong></td>
                  <td class="lc-sym-muted">${esc(e.say)}</td><td>${esc(e.meaning)}</td><td><code>${esc(e.example)}</code></td>
                </tr>`).join('')}
            </tbody>
          </table>
        </div>`;
    });

    let currentLang = 'all', searchQuery = '';
    function applyFilter() {
      const q = searchQuery.toLowerCase().trim();
      const rows = document.querySelectorAll('.sym-row');
      let visible = 0;
      rows.forEach(r => {
        const sym = (r.dataset.sym || '').toLowerCase();
        const name = (r.dataset.name || '').toLowerCase();
        const meaning = (r.dataset.meaning || '').toLowerCase();
        const langs = (r.dataset.langs || '').split(',');
        const lOk = currentLang === 'all' || langs.includes(currentLang) || langs.includes('all');
        const qOk = !q || sym.includes(q) || name.includes(q) || meaning.includes(q);
        const show = lOk && qOk;
        r.style.display = show ? '' : 'none';
        if (show) visible++;
      });
      document.querySelectorAll('.sym-group').forEach(grp => {
        const h2 = grp.previousElementSibling;
        const has = [...grp.querySelectorAll('.sym-row')].some(r => r.style.display !== 'none');
        grp.style.display = has ? '' : 'none';
        if (h2 && h2.tagName === 'H2') h2.style.display = has ? '' : 'none';
      });
      const noRes = document.getElementById('sym-no-results');
      if (noRes) noRes.style.display = visible === 0 ? 'block' : 'none';
    }

    const searchInp = document.getElementById('sym-search');
    if (searchInp) searchInp.oninput = () => { searchQuery = searchInp.value; applyFilter(); };

    const langBtns = document.querySelectorAll('.lang-btn');
    langBtns.forEach(btn => {
      btn.onclick = () => {
        langBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentLang = btn.dataset.filter;
        applyFilter();
      };
    });

    function checkHash() {
      const hash = (window.location.hash || '').slice(1);
      const target = hash && document.getElementById(hash);
      if (!target) return;
      if (target.style.display === 'none') {
        if (searchInp) searchInp.value = '';
        searchQuery = '';
        langBtns.forEach(b => b.classList.toggle('active', b.dataset.filter === 'all'));
        currentLang = 'all';
        applyFilter();
      }
      target.scrollIntoView({ behavior: 'smooth', block: 'center' });
      target.classList.remove('lc-highlight');
      void target.offsetWidth;
      target.classList.add('lc-highlight');
      setTimeout(() => target.classList.remove('lc-highlight'), 2100);
    }
    window.addEventListener('hashchange', checkHash);
    setTimeout(checkHash, 100);
  }

  function init() {
    injectCss();
    document.addEventListener('keydown', e => { if (e.key === 'Escape') hidePopover(); });
    document.addEventListener('pointerdown', e => {
      if (!popoverEl || popoverEl.style.display === 'none') return;
      if (!popoverEl.contains(e.target) && !e.target.closest('.sym')) hidePopover();
    });
    window.addEventListener('scroll', hidePopover, { passive: true });

    const pb = document.querySelector('.page-body') || document.body;
    initCodeSymbols(pb);
    initNewSymbols(pb);
    if (document.body.dataset.page === 'symbols') initSymbolsPage();
  }

  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
})();
