/* RAGPath: static RAG course portal. Data lives in data/lectures.json;
   videos, slides and documents stay in Google Drive; lab code lives in code/.
   Python runs in the page with Pyodide, inside a Web Worker. */
const REPO = 'https://github.com/srinipusuluri/rag_course_interactive';
const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/';
const COURSE_FILES = [
  ['All 20 chapters in one slide deck', 'https://docs.google.com/presentation/d/1yGWBsdk0y7g-7xajewZE2aGBFnYCiMuQUXu6cTPRCiA/preview', 'Google Slides'],
  ['RAG field guide (reading site)', 'https://srinipusuluri.github.io/rag_complete_20_chapter_field_guide/', 'GitHub Pages'],
  ['Course code for all chapters', 'https://github.com/srinipusuluri/rag_complete_20_chapter_field_guide/tree/main/course_code', 'GitHub'],
];
const $ = (s, el = document) => el.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const driveView = (id) => `https://drive.google.com/file/d/${id}/view`;
const drivePreview = (id) => `https://drive.google.com/file/d/${id}/preview`;
const link = (href, title, sub) => `<a class="asset" href="${esc(href)}" target="_blank" rel="noopener"><span><strong>${esc(title)}</strong><span>${esc(sub)}</span></span><span class="dl">↗</span></a>`;
const list = (items) => `<ul>${items.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>`;
let LECTURES = [];
let current = null;

function render(q = '') {
  const words = q.toLowerCase().split(/\s+/).filter(Boolean);
  const hits = LECTURES.filter((l) => words.every((w) => `${l.title} ${l.sectionTitle} ${l.description}`.toLowerCase().includes(w)));
  const sections = [...new Set(hits.map((l) => l.section))];
  $('#curriculumBody').innerHTML = sections.map((n) => {
    const items = hits.filter((l) => l.section === n);
    return `<div class="sec-block"><div class="sec-head"><span class="sec-num">Section ${n}</span><h3>${esc(items[0].sectionTitle)}</h3><span class="meta">${items.length} chapters</span></div>
      <div class="cards">${items.map((l) => `<button class="card" data-lec="${l.lec}">
        <div class="card-top"><span class="card-num">CH${String(l.lec).padStart(2, '0')}</span><span class="card-badges"><span class="badge video">video</span><span class="badge ppt">slides</span><span class="badge lab">lab</span></span></div>
        <h4>${esc(l.title)}</h4><p>${esc(l.description)}</p>
        <div class="card-foot"><span>${esc(l.duration)}</span><span class="go">open →</span></div></button>`).join('')}</div></div>`;
  }).join('');
  $('#resultCount').textContent = `${hits.length} of ${LECTURES.length} chapters`;
}

function notesHtml(n) {
  return `<div class="notes">
    <div><h5>Big idea</h5><p>${esc(n.concept)}</p></div>
    <div><h5>Why it matters</h5>${list(n.why)}</div>
    <div><h5>How it flows</h5><ol class="flow">${n.flow.map((x) => `<li>${esc(x)}</li>`).join('')}</ol></div>
    <div><h5>Common pitfalls</h5>${list(n.pitfalls)}</div>
    <div><h5>Best practices</h5>${list(n.best)}</div>
    <div class="take"><h5>Key takeaway</h5><p>${esc(n.take)}</p></div></div>`;
}

function openLesson(lec) {
  const l = LECTURES.find((x) => x.lec === lec);
  if (!l) return;
  current = l;
  const d = l.drive;
  const codeUrl = `${REPO}/tree/main/code/${l.key}`;
  $('#viewerCrumbs').textContent = `Section ${l.section} · ${l.sectionTitle} · Chapter ${l.lec} of ${LECTURES.length}`;
  $('#viewerTitle').textContent = l.title;
  const tabs = [['slides', 'Slides'], ['notes', 'Notes'], ['lab', 'Lab'], ['files', 'Files']];
  $('#viewerMain').innerHTML = `
    <div class="video-shell"><iframe src="${drivePreview(d.video)}" title="${esc(l.title)} video" allow="autoplay; fullscreen" allowfullscreen></iframe></div>
    <div class="tabs" role="tablist">${tabs.map(([k, t], i) => `<button class="tab" role="tab" data-tab="${k}" aria-selected="${i === 0}">${t}</button>`).join('')}</div>
    <div class="tabpanel" data-panel="slides"><iframe class="slides-frame" src="${drivePreview(d.pptx)}" title="Slides" loading="lazy"></iframe></div>
    <div class="tabpanel" data-panel="notes" hidden>${notesHtml(l.notes)}</div>
    <div class="tabpanel" data-panel="lab" hidden>
      <div class="asset-list">${link(`${REPO}/blob/main/code/${l.key}/README.md`, 'Lab guide with exercises and expected output', 'GitHub')}</div>
      <div class="ts-bar"><button class="btn btn-ghost btn-sm" data-load="lab_starter">Starter</button><button class="btn btn-ghost btn-sm" data-load="lab_solution">Solution</button><button class="btn btn-ghost btn-sm" data-load="demo">Chapter demo</button><button class="btn btn-primary btn-sm" id="runBtn">▶ Run Python</button><span class="py-status" id="pyStatus"></span></div>
      <textarea class="ts-code" id="code" spellcheck="false" aria-label="Python code"></textarea>
      <pre class="ts-out" id="out">Output appears here.</pre></div>
    <div class="tabpanel" data-panel="files" hidden><div class="asset-list">
      ${link(driveView(d.pptx), 'Slide deck (.pptx)', 'Google Drive')}
      ${link(driveView(d.pdf), 'Script and lab workbook (PDF)', 'Google Drive')}
      ${link(driveView(d.labZip), 'Lab files (.zip)', 'Google Drive')}
      ${link(driveView(d.script), 'Narration script (.md)', 'Google Drive')}
      ${link(codeUrl, 'Lab and demo code', 'GitHub')}
    </div></div>`;
  $('#viewerSide').innerHTML = `<h4>About this chapter</h4><p>${esc(l.description)}</p>
    <div class="asset-list">${link(codeUrl, 'Lab code on GitHub', l.key)}${link(driveView(d.video), 'Video in Google Drive', 'Use if the player is blank')}</div>`;
  $('#viewerPrev').disabled = l.lec === 1;
  $('#viewerNext').disabled = l.lec === LECTURES.length;
  $('.viewer-body').scrollTop = 0;
  if (!$('#viewer').open) $('#viewer').showModal();
  loadCode(l, 'lab_starter');
}

async function loadCode(l, which) {
  const box = $('#code');
  try {
    const r = await fetch(`code/${l.key}/${l.key}_${which}.py`);
    if (!r.ok) throw new Error(r.status);
    box.value = await r.text();
  } catch (e) { box.value = `# Could not load the ${which.replace('lab_', '')} file (${e.message}).`; }
}

/* ---------- Python in a Web Worker (Pyodide) ---------- */
const WORKER_SRC = `
importScripts('${PYODIDE}pyodide.js');
let py = null;
self.onmessage = async (e) => {
  try {
    if (!py) { py = await loadPyodide({ indexURL: '${PYODIDE}' }); postMessage({ ready: true }); }
    py.setStdout({ batched: (s) => postMessage({ out: s }) });
    py.setStderr({ batched: (s) => postMessage({ out: s }) });
    const ns = py.globals.get('dict')();
    ns.set('__name__', '__main__');
    await py.runPythonAsync(e.data.code, { globals: ns });
    ns.destroy();
  } catch (err) { postMessage({ out: String(err.message || err).trim() }); }
  postMessage({ done: true });
};`;
let worker = null, workerReady = false;
function getWorker() {
  if (!worker) {
    worker = new Worker(URL.createObjectURL(new Blob([WORKER_SRC], { type: 'text/javascript' })));
    workerReady = false;
  }
  return worker;
}

function runPython(code) {
  return new Promise((resolve) => {
    const w = getWorker();
    const lines = [];
    const limit = workerReady ? 15000 : 60000;  // first run also downloads Python
    const finish = (extra) => { clearTimeout(timer); w.onmessage = null; resolve([...lines, ...extra].join('\n')); };
    const timer = setTimeout(() => { w.terminate(); worker = null; finish([`Stopped after ${limit / 1000} seconds.`]); }, limit);
    w.onmessage = (e) => {
      if (e.data.ready) { workerReady = true; const s = $('#pyStatus'); if (s) s.textContent = 'Python is ready'; }
      else if (e.data.out !== undefined) lines.push(e.data.out);
      else if (e.data.done) finish([]);
    };
    w.onerror = (e) => { w.terminate(); worker = null; finish([e.message || 'Python could not start.']); };
    w.postMessage({ code });
  });
}

async function run() {
  const out = $('#out'), btn = $('#runBtn');
  btn.disabled = true;
  out.textContent = workerReady ? 'Running…' : 'Loading Python… (the first run takes a few seconds)';
  const result = await runPython($('#code').value);
  out.textContent = result || '(no output)';
  btn.disabled = false;
}

function closeLesson() { $('#viewerMain').innerHTML = ''; }  // also stops the video

async function boot() {
  const theme = (() => { try { return localStorage.getItem('ragpath.theme'); } catch { return null; } })();
  if (theme) document.documentElement.dataset.theme = theme;
  $('#themeBtn').onclick = () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem('ragpath.theme', next); } catch {}
  };
  $('#courseFiles').innerHTML = COURSE_FILES.map(([t, href, sub]) => link(href, t, sub)).join('');
  LECTURES = await (await fetch('data/lectures.json')).json();
  $('#readyNote').textContent = 'Watch, read the slides and notes, then do the lab.';
  render();
  $('#searchInput').oninput = (e) => render(e.target.value);
  $('#startBtn').onclick = () => openLesson(1);
  $('#viewerPrev').onclick = () => openLesson(current.lec - 1);
  $('#viewerNext').onclick = () => openLesson(current.lec + 1);
  $('#viewerClose').onclick = () => $('#viewer').close();
  $('#viewer').addEventListener('close', closeLesson);
  document.addEventListener('click', (e) => {
    const card = e.target.closest('.card[data-lec]');
    if (card) return openLesson(Number(card.dataset.lec));
    const tab = e.target.closest('.tab');
    if (tab) {
      document.querySelectorAll('.tab').forEach((t) => t.setAttribute('aria-selected', t === tab));
      document.querySelectorAll('.tabpanel').forEach((p) => { p.hidden = p.dataset.panel !== tab.dataset.tab; });
    }
    const load = e.target.closest('[data-load]');
    if (load) loadCode(current, load.dataset.load);
    if (e.target.closest('#runBtn')) run();
  });
}
boot();
