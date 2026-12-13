// Interactive 3D visualizer for coding concepts using Three.js and OrbitControls.
(function () {
  const THREE_CDN = 'https://cdn.jsdelivr.net/npm/three@0.169.0/+esm';
  const ORBIT_CDN = 'https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/controls/OrbitControls.js/+esm';
  const ROUND_CDN = 'https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/geometries/RoundedBoxGeometry.js/+esm';

  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hasWebGL = () => { try { const c = document.createElement('canvas'); return !!(window.WebGLRenderingContext && (c.getContext('webgl') || c.getContext('experimental-webgl'))); } catch { return false; } };
  const icon = name => (typeof window.LCIcon === 'function' ? window.LCIcon(name) : '');

  function injectCss() {
    if (document.getElementById('lc-3d-css')) return;
    const st = document.createElement('style'); st.id = 'lc-3d-css';
    st.textContent = `
.v3d-wrap { margin-top: 12px; }
.v3d-viewport { width: 100%; height: 320px; border-radius: var(--radius); overflow: hidden; background: var(--card); border: 1px solid var(--line); position: relative; }
.v3d-viewport canvas { display: block; width: 100% !important; height: 320px !important; outline: none; cursor: grab; } .v3d-viewport canvas:active { cursor: grabbing; }
.v3d-labels { position: absolute; inset: 0; pointer-events: none; overflow: hidden; }
.v3d-chip { position: absolute; font: 500 12px/1.2 var(--mono); color: var(--ink); background: var(--card); border: 1px solid var(--line); border-radius: 6px; padding: 2px 6px; transform: translate(-50%, -50%); white-space: nowrap; pointer-events: none; user-select: none; box-shadow: var(--shadow); }
.v3d-legend { font-size: 13px; color: var(--muted); margin-top: 8px; line-height: 1.5; } .v3d-legend strong { color: var(--ink); font-weight: 600; }
.v3d-bar { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin-top: 10px; } .v3d-bar button { padding: 6px 14px; font-size: 14px; }
.v3d-bar input { background: var(--card); color: var(--ink); border: 1px solid var(--line); border-radius: 8px; padding: 6px 10px; font-family: var(--mono); font-size: 13px; }
.v3d-bar input:focus { outline: 2px solid var(--accent); }
.v3d-caption { font-size: 14px; font-weight: 600; color: var(--ink); background: var(--accent-soft); border-radius: 8px; padding: 8px 12px; margin-top: 8px; min-height: 38px; display: flex; align-items: center; transition: background .15s ease-out, color .15s ease-out; }
.v3d-caption.v3d-err { color: var(--bad); background: var(--bad-soft); }
.v3d-hint { position: absolute; right: 10px; bottom: 8px; font-size: 11px; font-weight: 700; color: var(--muted); pointer-events: none; opacity: .7; }
.v3d-fallback { padding: 20px; text-align: center; border: 1px dashed var(--line); border-radius: var(--radius); margin-top: 12px; color: var(--muted); font-size: 14px; }`;
    document.head.appendChild(st);
  }

  let depsPromise = null;
  function loadDeps() {
    return depsPromise || (depsPromise = Promise.all([
      import(THREE_CDN), import(ORBIT_CDN), import(ROUND_CDN).catch(() => ({ RoundedBoxGeometry: null }))
    ]).then(([THREE, { OrbitControls }, roundMod]) => ({
      THREE, OrbitControls, RoundedBoxGeometry: roundMod?.RoundedBoxGeometry || null
    })));
  }

  // Browsers report site.css colors as oklch(), which THREE.Color cannot parse; paint one pixel to get rgb.
  const rgbCtx = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  function toRgb(css) {
    if (/^(rgb|#)/.test(css)) return css;
    rgbCtx.clearRect(0, 0, 1, 1); rgbCtx.fillStyle = '#000'; rgbCtx.fillStyle = css; rgbCtx.fillRect(0, 0, 1, 1);
    const [r, g, b] = rgbCtx.getImageData(0, 0, 1, 1).data;
    return `rgb(${r}, ${g}, ${b})`;
  }

  function readCssColor(host, varName, fallback) {
    try {
      let p = host._probe;
      if (!p) {
        p = document.createElement('span'); p.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden;pointer-events:none;';
        host.appendChild(p); host._probe = p;
      }
      p.style.color = `var(${varName})`; const c = getComputedStyle(p).color;
      if (c && c !== '') return toRgb(c);
    } catch {}
    return fallback;
  }

  // Solid objects: the card color lifted toward the text color so shapes stand out from the page in both themes.
  const solid = theme => theme.card.clone().lerp(new theme.card.constructor(theme.inkStr), 0.28);

  function loadThemeColors(host, THREE, themeObj) {
    const get = (name, fb) => readCssColor(host, name, fb);
    themeObj.accent.set(get('--accent', '#d97706')); themeObj.card.set(get('--card', '#1e2029'));
    themeObj.line.set(get('--line', '#2e3346')); themeObj.good.set(get('--good', '#10b981'));
    themeObj.bad.set(get('--bad', '#ef4444')); themeObj.inkStr = get('--ink', '#f1f3f9');
    themeObj.mutedStr = get('--muted', '#8f96ab'); themeObj.accentStr = get('--accent', '#d97706');
    themeObj.lineStr = get('--line', '#2e3346'); themeObj.cardStr = get('--card', '#1e2029');
  }

  function makeBoxGeo(RoundedBoxGeometry, THREE, w, h, d, r = 0.08) {
    if (RoundedBoxGeometry) { try { return new RoundedBoxGeometry(w, h, d, 3, r); } catch {} }
    return new THREE.BoxGeometry(w, h, d);
  }

  function makeTex(THREE, text, color, bg, w = 256, h = 128, fontSize = 42) {
    const cvs = document.createElement('canvas'); cvs.width = w; cvs.height = h;
    const ctx = cvs.getContext('2d');
    if (bg) {
      ctx.fillStyle = bg;
      if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(6, 6, w - 12, h - 12, 14); ctx.fill(); }
      else ctx.fillRect(6, 6, w - 12, h - 12);
    }
    ctx.fillStyle = color; ctx.font = `bold ${fontSize}px "Geist Mono", monospace`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(String(text ?? '').slice(0, 14), w / 2, h / 2);
    const tex = new THREE.CanvasTexture(cvs); tex.needsUpdate = true; return tex;
  }

  const makeSprite = (THREE, text, color, bg, sx = 1.4, sy = 0.7) => {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: makeTex(THREE, text, color, bg, 256, 128), transparent: true, depthWrite: false }));
    sp.scale.set(sx, sy, 1); return sp;
  };

  const makeLabel = (THREE, text, color, w = 1.0, h = 0.35) =>
    new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: makeTex(THREE, text, color, null, 256, 96, 40), transparent: true }));

  function getLegendText(sceneName, customLegend) {
    if (customLegend) return customLegend;
    if (sceneName === 'list') return 'Each box is a list item with its value on top and its zero-based index below.';
    if (sceneName === 'loop') return 'The circular track holds the items to loop over; the moving marker is the loop variable.';
    if (sceneName === 'stack') return 'Each plate is an active function call; new calls stack on top and return in reverse order.';
    return 'Each crate is a variable. The label on the front is its name; the number on top is the value it holds.';
  }

  function runLearnerJs(code) {
    return new Promise(done => {
      const id = Math.random().toString(36).slice(2), f = document.createElement('iframe');
      f.setAttribute('sandbox', 'allow-scripts'); f.style.display = 'none';
      const names = [...new Set([...code.matchAll(/(?:let|const|var)\s+([a-zA-Z_$][a-zA-Z0-9_$]*)/g)].map(m => m[1]))];
      const inst = code + '\n;\nconst __s = {};\n' + names.map(n => `try { __s[${JSON.stringify(n)}] = ${n}; } catch {}`).join('\n') + '\nreturn __s;';
      const src = JSON.stringify(inst).replace(/</g, '\\u003c');
      f.srcdoc = `<script>
        let state = null, error = null;
        try {
          const raw = (new Function(${src}))();
          if (raw && typeof raw === 'object') {
            state = {};
            for (const k in raw) {
              try { const v = raw[k]; state[k] = typeof v === 'function' ? '[Function]' : typeof v === 'symbol' ? String(v) : (JSON.stringify(v), v); }
              catch { state[k] = String(raw[k]); }
            }
          }
        } catch (e) { error = (e && e.message) ? (e.name + ': ' + e.message) : String(e); }
        parent.postMessage({ lc3d: '${id}', state, error }, '*');
      <\/script>`;
      const timer = setTimeout(() => finish({ state: null, error: 'Code took too long to run (>1.5s). Is there an infinite loop?' }), 1500);
      function onMsg(e) { if (e.data && e.data.lc3d === id) finish(e.data); }
      function finish(res) { clearTimeout(timer); window.removeEventListener('message', onMsg); f.remove(); done(res); }
      window.addEventListener('message', onMsg);
      document.body.appendChild(f);
    });
  }

  // Base 3D Viewport with OrbitControls, overlay labels, theme observer, and render loop
  function initBase(host, deps, sceneName) {
    const { THREE, OrbitControls } = deps;
    const legendText = getLegendText(sceneName, host.dataset.legend);
    const wrap = document.createElement('div'); wrap.className = 'v3d-wrap';
    wrap.innerHTML = `<div class="v3d-viewport"><div class="v3d-labels"></div><div class="v3d-hint">Drag to rotate • Scroll to zoom</div></div><div class="v3d-legend"><strong>What you are looking at:</strong> ${esc(legendText)}</div><div class="v3d-bar"></div><div class="v3d-caption" aria-live="polite">Ready.</div>`;
    host.appendChild(wrap);

    const vp = wrap.querySelector('.v3d-viewport'), labelsWrap = wrap.querySelector('.v3d-labels'), bar = wrap.querySelector('.v3d-bar'), cap = wrap.querySelector('.v3d-caption');
    const scene = new THREE.Scene(), theme = { accent: new THREE.Color(), card: new THREE.Color(), line: new THREE.Color(), good: new THREE.Color(), bad: new THREE.Color() };
    loadThemeColors(host, THREE, theme);

    const camera = new THREE.PerspectiveCamera(45, (vp.clientWidth || 600) / 320, 0.1, 100); camera.position.set(0, 2.6, 4.6); camera.lookAt(0, 0.6, 0);
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); renderer.setSize(vp.clientWidth || 600, 320, false);
    vp.appendChild(renderer.domElement);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x444455, 0.95));
    const dir = new THREE.DirectionalLight(0xffffff, 0.85); dir.position.set(4, 9, 5); scene.add(dir);
    let grid = new THREE.GridHelper(12, 12, theme.line.getHex(), theme.line.getHex()); grid.position.y = -0.01; scene.add(grid);

    const controls = new OrbitControls(camera, renderer.domElement);
    Object.assign(controls, { enableDamping: true, dampingFactor: 0.06, minDistance: 3, maxDistance: 14, maxPolarAngle: Math.PI / 2 - 0.05 });
    controls.target.set(0, 0.5, 0); controls.addEventListener('change', () => { needsRender = true; });
    vp.addEventListener('pointerdown', () => { isPointerDown = true; });
    window.addEventListener('pointerup', () => { isPointerDown = false; });

    let tweens = [], needsRender = true, isVisible = false, isPointerDown = false;
    const labels = [], themeListeners = [];
    const requestRender = () => { needsRender = true; };

    function addLabel(getPos, getText) {
      const el = document.createElement('div'); el.className = 'v3d-chip';
      labelsWrap.appendChild(el);
      const item = { getPos, getText, el }; labels.push(item); requestRender();
      return { el, remove: () => { const idx = labels.indexOf(item); if (idx !== -1) labels.splice(idx, 1); el.remove(); requestRender(); } };
    }

    function addTween(target, toProps, dur = 400, onDone) {
      if (reducedMotion() || dur <= 0) { Object.assign(target, toProps); onDone?.(); requestRender(); return; }
      const startVals = {}; for (const k in toProps) startVals[k] = target[k];
      tweens.push({ target, startVals, toProps, dur, start: performance.now(), onDone, ease: t => t < .5 ? 2 * t * t : -1 + (4 - 2 * t) * t });
      requestRender();
    }

    function dropWithBounce(target, finalY, onDone) {
      if (reducedMotion()) { target.y = finalY; onDone?.(); requestRender(); return; }
      addTween(target, { y: finalY }, 320, () => addTween(target, { y: finalY + 0.22 }, 120, () => addTween(target, { y: finalY }, 120, onDone)));
    }

    const projVec = new THREE.Vector3();
    function updateLabels() {
      const w = vp.clientWidth || 600, h = 320;
      for (let i = 0; i < labels.length; i++) {
        const it = labels[i], p = it.getPos();
        if (!p) { it.el.style.display = 'none'; continue; }
        projVec.copy(p).project(camera);
        if (projVec.z > 1 || projVec.z < -1) { it.el.style.display = 'none'; }
        else {
          it.el.style.display = '';
          it.el.style.left = `${((projVec.x * 0.5 + 0.5) * w).toFixed(1)}px`;
          it.el.style.top = `${((-projVec.y * 0.5 + 0.5) * h).toFixed(1)}px`;
          if (it.getText) { const txt = it.getText(); if (it.el.textContent !== txt) it.el.textContent = txt; }
        }
      }
    }

    function tick() {
      requestAnimationFrame(tick);
      if (!isVisible) return;
      const now = performance.now();
      if (tweens.length > 0) {
        tweens = tweens.filter(tw => {
          const p = Math.min(1, (now - tw.start) / tw.dur), e = tw.ease(p);
          for (const k in tw.toProps) tw.target[k] = tw.startVals[k] + (tw.toProps[k] - tw.startVals[k]) * e;
          if (p >= 1) { tw.onDone?.(); return false; }
          return true;
        });
        needsRender = true;
      }
      if (controls.update() || isPointerDown) needsRender = true;
      if (needsRender) { updateLabels(); renderer.render(scene, camera); needsRender = false; }
    }
    tick();

    new ResizeObserver(e => {
      const w = e[0]?.contentRect.width;
      if (w > 20) { camera.aspect = w / 320; camera.updateProjectionMatrix(); renderer.setSize(w, 320, false); requestRender(); }
    }).observe(vp);
    new IntersectionObserver(e => { isVisible = e.some(x => x.isIntersecting); if (isVisible) requestRender(); }).observe(vp);

    const mo = new MutationObserver(() => {
      loadThemeColors(host, THREE, theme);
      scene.remove(grid);
      grid = new THREE.GridHelper(12, 12, theme.line.getHex(), theme.line.getHex()); grid.position.y = -0.01; scene.add(grid);
      themeListeners.forEach(fn => fn()); requestRender();
    });
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

    function setCaption(t, isErr = false) {
      cap.textContent = t;
      if (isErr) cap.classList.add('v3d-err'); else cap.classList.remove('v3d-err');
    }

    return {
      scene, camera, renderer, controls, bar, theme, addTween, dropWithBounce, requestRender,
      setCaption, clearError: () => cap.classList.remove('v3d-err'), addLabel, onTheme: fn => themeListeners.push(fn), deps
    };
  }

  // 1. "variables" Scene: Crates with name label on front and value above
  function setupVariables(base, data) {
    const { scene, deps, theme, addTween, dropWithBounce, requestRender, setCaption, bar, addLabel, onTheme } = base;
    const { THREE, RoundedBoxGeometry } = deps;
    const initial = typeof data === 'object' && !Array.isArray(data) ? data : { score: 10, name: '"Zaid"' };
    const crates = [];

    function buildCrate(name, val, targetX, dropIn = false) {
      const grp = new THREE.Group(); grp.position.set(targetX, dropIn ? 3.5 : 0.45, 0);
      const mesh = new THREE.Mesh(makeBoxGeo(RoundedBoxGeometry, THREE, 1.2, 0.9, 1.2), new THREE.MeshStandardMaterial({ color: solid(theme), roughness: 0.35, metalness: 0.1 }));
      grp.add(mesh);
      const lbl = makeLabel(THREE, name, theme.inkStr, 1.0, 0.35); lbl.position.set(0, 0, 0.61); grp.add(lbl);
      const sp = makeSprite(THREE, val, theme.inkStr, theme.lineStr); sp.position.set(0, 1.05, 0); grp.add(sp);
      scene.add(grp);
      // Chips show the real name and current value, placed below and above the crate so they never cover it.
      const record = { name, val, grp, sp, mesh, lbl };
      record.nameChip = addLabel(() => new THREE.Vector3(grp.position.x, grp.position.y - 0.75, 0.62), () => `name: ${record.name}`);
      record.valChip = addLabel(() => new THREE.Vector3(grp.position.x, grp.position.y + 1.5, 0), () => `value: ${record.val}`);
      crates.push(record);
      if (dropIn) dropWithBounce(grp.position, 0.45);
      return record;
    }

    function layout() {
      const n = crates.length;
      crates.forEach((c, i) => addTween(c.grp.position, { x: (i - (n - 1) / 2) * 1.55 }, 300));
    }

    onTheme(() => crates.forEach(c => {
      c.mesh.material.color.copy(solid(theme));
      c.lbl.material.map = makeTex(THREE, c.name, theme.inkStr, null, 256, 96, 40);
      c.sp.material.map = makeTex(THREE, c.val, theme.inkStr, theme.lineStr);
    }));

    Object.entries(initial).forEach(([k, v]) => buildCrate(k, v, 0, false));
    layout();
    setCaption(`Loaded ${crates.length} variable(s). Assign a new value or name below.`);

    bar.innerHTML = `<input type="text" placeholder="name = value" value="score = 25" style="width:160px" aria-label="Assignment expression"><button data-act="run">${icon('play')} Run</button>`;
    const input = bar.querySelector('input');

    function updateValue(existing, val) {
      const oldSp = existing.sp, oldVal = existing.val;
      addTween(oldSp.position, { y: 2.2 }, 320);
      addTween(oldSp.material, { opacity: 0 }, 320, () => existing.grp.remove(oldSp));
      const newSp = makeSprite(THREE, val, theme.accentStr, theme.lineStr);
      newSp.position.set(0, 2.2, 0); newSp.material.opacity = 0;
      existing.grp.add(newSp); existing.sp = newSp; existing.val = val;
      addTween(newSp.position, { y: 1.05 }, 380); addTween(newSp.material, { opacity: 1 }, 380);
      requestRender();
      return `${existing.name} changed from ${oldVal} to ${val}.`;
    }

    function runAssign() {
      const raw = input.value.trim(), eq = raw.indexOf('=');
      if (eq === -1) { setCaption('Type an assignment like: score = 25'); return; }
      const name = raw.slice(0, eq).trim(), val = raw.slice(eq + 1).trim();
      if (!name || !val) { setCaption('Both name and value are required!'); return; }
      const existing = crates.find(c => c.name === name);
      if (existing) setCaption(updateValue(existing, val));
      else { buildCrate(name, val, 0, true); layout(); setCaption(`Created variable "${name}" with value ${val}.`); }
      requestRender();
    }

    bar.addEventListener('click', e => { if (e.target.closest('button[data-act="run"]')) runAssign(); });
    input.addEventListener('keydown', e => { if (e.key === 'Enter') runAssign(); });

    return {
      updateFromState: state => {
        if (!state || typeof state !== 'object') return;
        const changes = [], stateKeys = Object.keys(state);
        stateKeys.forEach(name => {
          const val = typeof state[name] === 'object' ? JSON.stringify(state[name]) : String(state[name]);
          const existing = crates.find(c => c.name === name);
          if (existing) { if (String(existing.val) !== val) changes.push(updateValue(existing, val)); }
          else { buildCrate(name, val, 0, true); changes.push(`Created variable "${name}" with value ${val}.`); }
        });
        for (let i = crates.length - 1; i >= 0; i--) {
          const c = crates[i];
          if (!stateKeys.includes(c.name)) {
            c.nameChip.remove(); c.valChip.remove();
            addTween(c.grp.position, { y: -2 }, 300, () => scene.remove(c.grp));
            crates.splice(i, 1); changes.push(`Removed variable "${c.name}".`);
          }
        }
        layout();
        if (changes.length > 0) setCaption(changes.join(' '));
        requestRender();
      }
    };
  }

  // 2. "list" Scene: Row of cubes on shelf with values and indices underneath
  function setupList(base, data, host) {
    const { scene, deps, theme, addTween, requestRender, setCaption, bar, addLabel, onTheme } = base;
    const { THREE, RoundedBoxGeometry } = deps;
    const initial = Array.isArray(data) ? data : [3, 7, 1];
    const items = [];

    const shelf = new THREE.Mesh(makeBoxGeo(RoundedBoxGeometry, THREE, 9.5, 0.1, 1.4, 0.03), new THREE.MeshStandardMaterial({ color: theme.line, roughness: 0.6 }));
    shelf.position.set(0, 0.05, 0); scene.add(shelf);
    addLabel(() => new THREE.Vector3(0, 1.25, 0), () => `list (length ${items.length})`);

    function createCube(val, xPos, isNew = false) {
      const grp = new THREE.Group(); grp.position.set(xPos, 0.5, 0);
      const mesh = new THREE.Mesh(makeBoxGeo(RoundedBoxGeometry, THREE, 0.9, 0.9, 0.9), new THREE.MeshStandardMaterial({ color: solid(theme), roughness: 0.35 }));
      grp.add(mesh);
      const valLbl = makeLabel(THREE, val, theme.inkStr, 0.8, 0.4); valLbl.position.set(0, 0, 0.46); grp.add(valLbl);
      scene.add(grp);
      const obj = { val, grp, mat: mesh.material, valLbl };
      obj.idxChip = addLabel(() => new THREE.Vector3(grp.position.x, -0.05, 0.55), () => `index ${items.indexOf(obj)}`);
      items.push(obj);
      if (isNew) { grp.position.x = xPos + 2.6; addTween(grp.position, { x: xPos }, 380); }
      return obj;
    }

    function refreshLayout() {
      const n = items.length;
      items.forEach((item, i) => addTween(item.grp.position, { x: (i - (n - 1) / 2) * 1.25 }, 300));
    }

    onTheme(() => {
      shelf.material.color.copy(theme.line);
      items.forEach(it => { it.mat.color.copy(solid(theme)); it.valLbl.material.map = makeTex(THREE, it.val, theme.inkStr, null, 256, 96, 40); });
    });

    initial.forEach(v => createCube(v, 0, false));
    refreshLayout();
    setCaption(`List initialized with ${items.length} element(s).`);

    bar.innerHTML = `<input type="text" placeholder="val" value="9" style="width:55px" aria-label="New element value"><button data-act="append">${icon('box')} Append</button><button data-act="pop" class="ghost">${icon('x')} Pop</button><input type="number" placeholder="idx" value="1" style="width:50px" aria-label="Index to show"><button data-act="show" class="ghost">${icon('target')} Show</button>`;
    const valIn = bar.querySelector('input[type=text]'), idxIn = bar.querySelector('input[type=number]');
    let ghost = null;

    bar.addEventListener('click', e => {
      const btn = e.target.closest('button[data-act]'); if (!btn) return;
      const act = btn.dataset.act;
      if (act === 'append') {
        const v = valIn.value.trim() || '42';
        createCube(v, (items.length - items.length / 2) * 1.25, true);
        refreshLayout(); setCaption(`Appended ${v} at index ${items.length - 1}.`);
      } else if (act === 'pop') {
        if (items.length === 0) { setCaption('List is empty! Nothing to pop.'); return; }
        const last = items.pop();
        last.idxChip.remove(); last.mat.transparent = true;
        addTween(last.grp.position, { y: 2.2 }, 320);
        addTween(last.mat, { opacity: 0 }, 320, () => scene.remove(last.grp));
        refreshLayout(); setCaption(`Popped ${last.val} from the end.`);
      } else if (act === 'show') {
        const idx = parseInt(idxIn.value, 10);
        if (ghost) { scene.remove(ghost); ghost = null; }
        if (idx >= 0 && idx < items.length) {
          const it = items[idx]; it.mat.color.copy(theme.accent);
          addTween(it.grp.position, { y: 0.85 }, 200, () => {
            setTimeout(() => { addTween(it.grp.position, { y: 0.5 }, 200); it.mat.color.copy(solid(theme)); requestRender(); }, 1200);
          });
          setCaption(`Index [${idx}] contains value "${it.val}".`);
        } else {
          const gx = (idx - (items.length - 1) / 2) * 1.25;
          ghost = new THREE.Mesh(makeBoxGeo(RoundedBoxGeometry, THREE, 0.9, 0.9, 0.9), new THREE.MeshBasicMaterial({ color: theme.bad, wireframe: true }));
          ghost.position.set(gx, 0.5, 0); scene.add(ghost);
          setCaption(`IndexError: Index ${idx} is out of range (length ${items.length})!`);
          setTimeout(() => { if (ghost) { scene.remove(ghost); ghost = null; requestRender(); } }, 2000);
        }
      }
      requestRender();
    });

    return {
      updateFromState: state => {
        if (!state || typeof state !== 'object') return;
        const targetVar = host.dataset.var;
        const arr = (targetVar && Array.isArray(state[targetVar])) ? state[targetVar] : Object.values(state).find(v => Array.isArray(v));
        if (!arr) return;
        while (items.length > arr.length) { const removed = items.pop(); removed.idxChip.remove(); scene.remove(removed.grp); }
        arr.forEach((v, i) => {
          const valStr = typeof v === 'object' ? JSON.stringify(v) : String(v);
          if (i < items.length) {
            if (String(items[i].val) !== valStr) { items[i].val = valStr; items[i].valLbl.material.map = makeTex(THREE, valStr, theme.inkStr, null, 256, 96, 40); }
          } else { createCube(valStr, (i - (arr.length - 1) / 2) * 1.25, true); }
        });
        refreshLayout(); setCaption(`List updated to [${arr.join(', ')}].`); requestRender();
      }
    };
  }

  // 3. "loop" Scene: Circular track, station stops, and traveling token
  function setupLoop(base, data, host) {
    const { scene, deps, theme, addTween, requestRender, setCaption, bar, addLabel, onTheme } = base;
    const { THREE } = deps;
    let items = data?.items || [2, 4, 6], vName = data?.var || host.dataset.var || 'n';
    const radius = 2.1;
    let count = items.length;

    const track = new THREE.Mesh(new THREE.RingGeometry(radius - 0.08, radius + 0.08, 48), new THREE.MeshBasicMaterial({ color: theme.line, side: THREE.DoubleSide }));
    track.rotation.x = -Math.PI / 2; track.position.y = 0.02; scene.add(track);

    let stationObjs = [];
    function buildStations() {
      stationObjs.forEach(s => { scene.remove(s.st); scene.remove(s.sp); s.chip.remove(); });
      stationObjs = []; count = items.length;
      items.forEach((item, i) => {
        const th = (i / count) * Math.PI * 2 - Math.PI / 2, x = Math.cos(th) * radius, z = Math.sin(th) * radius;
        const st = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.12, 24), new THREE.MeshStandardMaterial({ color: solid(theme), roughness: 0.4 }));
        st.position.set(x, 0.06, z); scene.add(st);
        const sp = makeSprite(THREE, String(item), theme.inkStr, null, 0.9, 0.5);
        sp.position.set(x, 0.35, z); scene.add(sp);
        const chip = addLabel(() => new THREE.Vector3(x, 0.55, z), () => 'item');
        stationObjs.push({ st, sp, chip, item });
      });
    }
    buildStations();

    const token = new THREE.Group();
    const tokenSphere = new THREE.Mesh(new THREE.SphereGeometry(0.24, 24, 24), new THREE.MeshStandardMaterial({ color: theme.accent, emissive: theme.accent, emissiveIntensity: 0.4 }));
    token.add(tokenSphere);
    const tokenSp = makeSprite(THREE, `${vName} = ?`, theme.accentStr, theme.lineStr, 1.4, 0.7);
    tokenSp.position.set(0, 0.55, 0); token.add(tokenSp);
    scene.add(token);
    addLabel(() => new THREE.Vector3(token.position.x, token.position.y + 0.55, token.position.z), () => `loop variable ${vName}`);

    onTheme(() => {
      track.material.color.copy(theme.line);
      stationObjs.forEach(s => { s.st.material.color.copy(solid(theme)); s.sp.material.map = makeTex(THREE, String(s.item), theme.inkStr, null, 256, 128, 48); });
      tokenSphere.material.color.copy(theme.accent); tokenSphere.material.emissive.copy(theme.accent);
    });

    let cur = 0, finished = false, autoTimer = null;
    function moveTo(idx, animate = true) {
      if (count === 0) return;
      const th = (idx / count) * Math.PI * 2 - Math.PI / 2, tx = Math.cos(th) * radius, tz = Math.sin(th) * radius;
      tokenSp.material.map = makeTex(THREE, `${vName} = ${items[idx]}`, theme.accentStr, theme.lineStr, 256, 128);
      if (animate) addTween(token.position, { x: tx, z: tz }, 380);
      else token.position.set(tx, 0.2, tz);
      setCaption(`${vName} = ${items[idx]}. The loop body has run ${idx + 1} time${idx === 0 ? '' : 's'}.`);
      requestRender();
    }
    moveTo(0, false);

    bar.innerHTML = `<button data-act="step">${icon('stepFwd')} Step</button><button data-act="play" class="ghost">${icon('play')} Play</button><button data-act="reset" class="ghost">${icon('reset')} Reset</button>`;
    const playBtn = bar.querySelector('[data-act=play]');
    const stop = () => { if (autoTimer) { clearInterval(autoTimer); autoTimer = null; playBtn.innerHTML = `${icon('play')} Play`; } };

    function step() {
      if (finished) { finished = false; cur = 0; return moveTo(0, true); }
      if (cur === count - 1) {
        finished = true; stop();
        return setCaption(`No items left, so the loop ends. It ran ${count} time${count === 1 ? '' : 's'}. Press Step to run it again.`);
      }
      cur++; moveTo(cur, true);
    }

    bar.addEventListener('click', e => {
      const btn = e.target.closest('button[data-act]'); if (!btn) return;
      const act = btn.dataset.act;
      if (act === 'step') { stop(); step(); }
      else if (act === 'play') {
        if (autoTimer) { stop(); return; }
        if (finished) step();
        playBtn.innerHTML = `${icon('pause')} Pause`;
        autoTimer = setInterval(step, 950);
      } else if (act === 'reset') {
        stop(); cur = 0; finished = false; moveTo(0, true);
        setCaption(`Loop reset to start. Next value is ${vName} = ${items[0]}.`);
      }
    });

    return {
      updateFromState: state => {
        if (!state || typeof state !== 'object') return;
        const targetVar = host.dataset.var;
        const arr = (targetVar && Array.isArray(state[targetVar])) ? state[targetVar] : Object.values(state).find(v => Array.isArray(v));
        if (!arr || arr.length === 0) return;
        if (targetVar) vName = targetVar;
        items = arr; stop(); cur = 0; finished = false;
        buildStations(); moveTo(0, false);
        setCaption(`Loop updated with ${items.length} item(s). Next is ${vName} = ${items[0]}.`);
        requestRender();
      }
    };
  }

  // 4. "stack" Scene: Function call stack as plates stacking up
  function setupStack(base, data) {
    const { scene, deps, theme, addTween, requestRender, setCaption, bar, addLabel, onTheme } = base;
    const { THREE, RoundedBoxGeometry } = deps;
    const initial = data?.calls || ['main()', 'greet("Zaid")', 'shout("hi")'];
    const plates = [];
    const clean = s => String(s || '').replace(/\(.*?\)/, '').trim();

    addLabel(() => plates.length ? new THREE.Vector3(0, (plates.length - 1) * 0.42 + 0.55, 0.72) : null, () => 'top of stack ↑');
    addLabel(() => new THREE.Vector3(1.8, 1.4, 0), () => 'call (push)');
    addLabel(() => new THREE.Vector3(-1.8, 1.4, 0), () => 'return (pop)');

    function pushPlate(name, drop = false) {
      const idx = plates.length, targetY = idx * 0.42 + 0.2;
      const grp = new THREE.Group(); grp.position.set(0, drop ? 3.5 : targetY, 0);
      const mesh = new THREE.Mesh(makeBoxGeo(RoundedBoxGeometry, THREE, 2.5, 0.32, 1.4, 0.04), new THREE.MeshStandardMaterial({ color: solid(theme), roughness: 0.3 }));
      grp.add(mesh);
      const lbl = makeLabel(THREE, name, theme.inkStr, 2.0, 0.28); lbl.position.set(0, 0, 0.71); grp.add(lbl);
      scene.add(grp);
      plates.push({ name, grp, mat: mesh.material, lbl });
      updateColors();
      if (drop) addTween(grp.position, { y: targetY }, 380);
    }

    function updateColors() {
      plates.forEach((p, i) => p.mat.color.copy(i === plates.length - 1 ? theme.accent : theme.card));
      requestRender();
    }

    onTheme(() => { plates.forEach(p => { p.lbl.material.map = makeTex(THREE, p.name, theme.inkStr, null, 256, 96, 40); }); updateColors(); });

    initial.forEach(c => pushPlate(c, false));
    if (plates.length > 1) setCaption(`${clean(plates[plates.length - 2].name)} is waiting for ${clean(plates[plates.length - 1].name)} to finish.`);
    else setCaption(`Base frame "${plates[0]?.name || 'main()'}" running.`);

    bar.innerHTML = `<input type="text" placeholder="func()" value="format()" style="width:110px" aria-label="Function name to call"><button data-act="call">${icon('arrowUp')} Call</button><button data-act="return" class="ghost">${icon('arrowDown')} Return</button>`;
    const input = bar.querySelector('input');

    bar.addEventListener('click', e => {
      const btn = e.target.closest('button[data-act]'); if (!btn) return;
      const act = btn.dataset.act;
      if (act === 'call') {
        const fn = input.value.trim() || 'task()', prev = plates[plates.length - 1]?.name;
        pushPlate(fn, true);
        setCaption(prev ? `${clean(prev)} is waiting for ${clean(fn)} to finish.` : `Started execution of ${fn}.`);
      } else if (act === 'return') {
        if (plates.length === 0) { setCaption('Call stack is already empty!'); return; }
        const top = plates.pop(); top.mat.transparent = true;
        addTween(top.grp.position, { y: 3.5 }, 300);
        addTween(top.mat, { opacity: 0 }, 300, () => scene.remove(top.grp));
        updateColors();
        const next = plates[plates.length - 1]?.name;
        setCaption(next ? `${top.name} returned. ${next} resumed.` : `${top.name} returned. Call stack empty.`);
      }
    });

    return { updateFromState: null };
  }

  function hookPlayground(host, base, sceneController) {
    const pgId = host.dataset.codeFor; if (!pgId) return;
    const pg = document.getElementById(pgId); if (!pg) return;
    const lang = (pg.dataset.lang || 'python').toLowerCase();
    if (lang !== 'js' && lang !== 'javascript') {
      base.setCaption('Live link works with JavaScript playgrounds.'); return;
    }
    const ta = pg.querySelector('textarea'); if (!ta) return;
    let debounceTimer = null, runId = 0;
    function evaluate() {
      const code = ta.value, currentRun = ++runId;
      runLearnerJs(code).then(res => {
        if (currentRun !== runId) return;
        if (res.error) { base.setCaption(res.error, true); }
        else { base.clearError(); if (sceneController?.updateFromState) sceneController.updateFromState(res.state); }
      });
    }
    ta.addEventListener('input', () => { clearTimeout(debounceTimer); debounceTimer = setTimeout(evaluate, 400); });
    pg.addEventListener('click', e => {
      if (e.target.closest('button[data-act="run"]') || e.target.closest('.pg-bar button')) {
        clearTimeout(debounceTimer); evaluate();
      }
    });
    evaluate();
  }

  // Mount logic per .view3d element
  function mountView(el, deps) {
    if (el.dataset.v3dMounted) return;
    el.dataset.v3dMounted = '1';
    let rawData = null;
    if (el.dataset.values) {
      try {
        let p = JSON.parse(el.dataset.values);
        if (Array.isArray(p) && p.length === 1 && (typeof p[0] === 'object' || Array.isArray(p[0]))) p = p[0];
        rawData = p;
      } catch {}
    }
    try {
      const st = (el.dataset.scene || 'variables').toLowerCase().trim();
      const base = initBase(el, deps, st);
      const controller = st === 'list' ? setupList(base, rawData, el) : st === 'loop' ? setupLoop(base, rawData, el) : st === 'stack' ? setupStack(base, rawData) : setupVariables(base, rawData);
      if (st !== 'stack') hookPlayground(el, base, controller);
    } catch (err) {
      el.innerHTML += `<div class="v3d-fallback">3D visualization unavailable: ${esc(err.message || String(err))}</div>`;
    }
  }

  // Auto-mount when .view3d elements are detected
  function init() {
    const targets = document.querySelectorAll('.view3d'); if (!targets.length) return;
    injectCss();
    if (!hasWebGL()) {
      targets.forEach(t => { t.innerHTML += `<div class="v3d-fallback">3D visualization requires WebGL, which is disabled or unsupported in this browser.</div>`; });
      return;
    }
    loadDeps().then(deps => targets.forEach(t => mountView(t, deps)))
      .catch(err => targets.forEach(t => { t.innerHTML += `<div class="v3d-fallback">Could not load 3D graphics library: ${esc(err.message || String(err))}. Check your connection.</div>`; }));
  }

  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
})();
