import { requireUser } from "../auth.js";
import { draftApi, errorMessage } from "../api.js";
import { mountShell, hydrateIcons } from "../ui.js";

const user = await requireUser();
if (user) {
  mountShell({ active: "lessons", user });
  hydrateIcons();
}

const params = new URLSearchParams(window.location.search);
const lessonId = params.get("lesson") ? Number(params.get("lesson")) : null;

const FILES = {
  "index.html": "<!DOCTYPE html>\n<html>\n<head>\n  <meta charset=\"utf-8\" />\n  <title>Code Lab</title>\n</head>\n<body>\n  <h1>Hello, MODO UP!</h1>\n</body>\n</html>\n",
  "style.css": "body {\n  font-family: system-ui, sans-serif;\n  padding: 1rem;\n}\n",
  "script.js": "console.log('Code Lab ready');\n",
};

const files = { ...FILES };
let activeFile = "index.html";
let editor = null;
let mobileEditor = null;
let useMobile = false;
let saveTimer = null;
let currentVersion = null;
let saveState = "idle";
let restoring = false;
let monacoLoaded = false;

const statusEl = document.querySelector("[data-status]");
const editorHost = document.querySelector("[data-editor]");
const mobileHost = document.querySelector("[data-mobile-editor]");
const previewFrame = document.querySelector("[data-preview-frame]");
const tabs = Array.from(document.querySelectorAll("[data-file]"));

function setStatus(state, text) {
  saveState = state;
  statusEl.textContent = text;
  statusEl.classList.remove("is-error", "is-ok");
  if (state === "error") statusEl.classList.add("is-error");
  if (state === "saved") statusEl.classList.add("is-ok");
}

function languageFor(name) {
  if (name.endsWith(".html")) return "html";
  if (name.endsWith(".css")) return "css";
  if (name.endsWith(".js")) return "javascript";
  return "plaintext";
}

function isMobile() {
  return window.matchMedia("(max-width: 720px)").matches || navigator.maxTouchPoints > 1;
}

function setValue(name, value) {
  files[name] = value;
  if (editor) {
    if (activeFile === name) editor.setValue(value);
  } else if (mobileEditor && activeFile === name) {
    mobileEditor.value = value;
  }
}

function getValue(name) {
  if (editor && activeFile === name) return editor.getValue();
  if (mobileEditor && activeFile === name) return mobileEditor.value;
  return files[name] ?? "";
}

function syncActiveFromEditor() {
  files[activeFile] = getValue(activeFile);
}

function switchFile(name) {
  syncActiveFromEditor();
  activeFile = name;
  tabs.forEach((t) => t.classList.toggle("is-active", t.dataset.file === name));
  const value = files[name] ?? "";
  if (editor) {
    editor.setValue(value);
    window.monaco.editor.setModelLanguage(editor.getModel(), languageFor(name));
  } else if (mobileEditor) mobileEditor.value = value;
}

tabs.forEach((tab) => {
  tab.addEventListener("click", () => switchFile(tab.dataset.file));
});

function buildPreview() {
  syncActiveFromEditor();
  const html = files["index.html"] || "";
  const css = files["style.css"] || "";
  const js = files["script.js"] || "";
  const doc = `<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>${css}</style></head>
<body>
${html.replace(/<head[\s\S]*?<\/head>/i, "").replace(/<\/?html[^>]*>/gi, "").replace(/<\/?body[^>]*>/gi, "")}
<script>${js}<\/script>
</body>
</html>`;
  previewFrame.srcdoc = doc;
}

document.querySelector("[data-action='run']").addEventListener("click", buildPreview);

document.querySelector("[data-action='reset']").addEventListener("click", () => {
  if (!confirm("Reset all files to the starter template?")) return;
  Object.keys(FILES).forEach((k) => (files[k] = FILES[k]));
  switchFile(activeFile);
  setStatus("idle", "Reset to starter");
});

async function loadDraft() {
  if (!lessonId) return;
  try {
    const draft = await draftApi.get(lessonId);
    if (draft && draft.files) {
      // restore files if present
      draft.files.forEach((f) => {
        if (f && f.path) files[f.path] = f.content ?? "";
      });
      if (draft.selected_tab) activeFile = draft.selected_tab;
      currentVersion = draft.version ?? null;
      restoring = true;
      switchFile(activeFile);
      restoring = false;
      setStatus("saved", "Draft restored");
    }
  } catch (err) {
    if (err.status !== 404) setStatus("error", errorMessage(err));
    else setStatus("idle", "No saved draft");
  }
}

function scheduleSave() {
  if (restoring) return;
  if (!lessonId) return;
  if (!navigator.onLine) { queueDraft(); setStatus("error", "Offline (saved locally)"); return; }
  if (saveTimer) clearTimeout(saveTimer);
  saveTimer = setTimeout(saveDraft, 1000);
  setStatus("saving", "Saving...");
}

async function saveDraft() {
  if (!lessonId) return;
  syncActiveFromEditor();
  const payload = {
    files: Object.keys(files).map((path) => ({ path, content: files[path] })),
    selected_tab: activeFile,
    hints_used: [],
    base_version: currentVersion,
  };
  try {
    setStatus("saving", "Saving...");
    const result = await draftApi.save(lessonId, payload);
    currentVersion = result.version;
    setStatus("saved", "Saved");
  } catch (err) {
    if (err.status === 409) {
      setStatus("error", "Conflict detected");
      const serverDraft = err.payload?.detail?.server_draft;
      const panel = document.querySelector("[data-conflict-panel]");
      const localPre = document.querySelector("[data-local-draft]");
      const serverPre = document.querySelector("[data-server-draft]");
      if (panel && serverDraft) {
        localPre.textContent = JSON.stringify(files, null, 2);
        serverPre.textContent = JSON.stringify(serverDraft, null, 2);
        panel.hidden = false;
        document.querySelector("[data-conflict-keep-local]").onclick = () => { panel.hidden = true; setStatus("error", "Kept local draft; resolve manually"); };
        document.querySelector("[data-conflict-use-server]").onclick = () => {
          if (serverDraft.files) serverDraft.files.forEach((f) => { if (f && f.path) files[f.path] = f.content ?? ""; });
          if (serverDraft.selected_tab) activeFile = serverDraft.selected_tab;
          currentVersion = serverDraft.version ?? currentVersion;
          switchFile(activeFile);
          panel.hidden = true;
          setStatus("saved", "Server draft loaded");
        };
      }
    } else {
      setStatus("error", errorMessage(err));
      // queue for retry when offline
      if (!navigator.onLine) queueDraft();
    }
  }
}

// autosave on editor change
function wireChange(handler) {
  if (editor) editor.onDidChangeModelContent(() => { syncActiveFromEditor(); scheduleSave(); });
  if (mobileEditor) mobileEditor.addEventListener("input", () => { syncActiveFromEditor(); scheduleSave(); });
}

const QUEUE_KEY = "modoup-draft-queue";
function queueDraft() {
  try { localStorage.setItem(QUEUE_KEY, JSON.stringify({ files, activeFile, version: currentVersion, lessonId, queuedAt: Date.now() })); } catch (e) {}
}
async function flushQueue() {
  const raw = localStorage.getItem(QUEUE_KEY);
  if (!raw) return;
  try {
    const q = JSON.parse(raw);
    if (q.lessonId !== lessonId) return;
    setStatus("saving", "Syncing...");
    const payload = { files: Object.keys(q.files).map((p) => ({ path: p, content: q.files[p] })), selected_tab: q.activeFile, hints_used: [], base_version: q.version };
    const result = await draftApi.save(lessonId, payload);
    currentVersion = result.version;
    localStorage.removeItem(QUEUE_KEY);
    setStatus("saved", "Synced");
  } catch (e) {
    setStatus("error", errorMessage(e));
  }
}
window.addEventListener("online", () => { setStatus("saving", "Back online, syncing..."); flushQueue(); });
window.addEventListener("offline", () => { setStatus("error", "Offline (saved locally)"); queueDraft(); });

async function initMonaco() {
  if (isMobile()) { useMobile = true; return false; }
  try {
    await new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = "https://cdn.jsdelivr.net/npm/monaco-editor@0.45.0/min/vs/loader.js";
      script.onload = resolve;
      script.onerror = reject;
      document.head.appendChild(script);
    });
    await new Promise((resolve) => {
      // eslint-disable-next-line no-undef
      require.config({ paths: { vs: "https://cdn.jsdelivr.net/npm/monaco-editor@0.45.0/min/vs" } });
      // eslint-disable-next-line no-undef
      require(["vs/editor/editor.main"], resolve);
    });
    monacoLoaded = true;
    return true;
  } catch (e) {
    monacoLoaded = false;
    return false;
  }
}

async function boot() {
  const ok = await initMonaco();
  if (ok && window.monaco) {
    editor = window.monaco.editor.create(editorHost, {
      value: files[activeFile],
      language: languageFor(activeFile),
      theme: document.documentElement.getAttribute("data-theme") === "dark" ? "vs-dark" : "vs",
      automaticLayout: true,
      minimap: { enabled: false },
      fontSize: 14,
      lineNumbers: "on",
    });
    editor.onDidChangeModelContent(() => { syncActiveFromEditor(); scheduleSave(); });
    // model switching handled in switchFile via createModel; keep simple
  } else {
    useMobile = true;
    editorHost.hidden = true;
    mobileHost.hidden = false;
    mobileEditor = mobileHost;
    mobileEditor.value = files[activeFile];
    mobileEditor.addEventListener("input", () => { syncActiveFromEditor(); scheduleSave(); });
  }

  // theme sync
  window.addEventListener("modoup:theme", () => {
    if (editor && window.monaco) {
      window.monaco.editor.setTheme(document.documentElement.getAttribute("data-theme") === "dark" ? "vs-dark" : "vs");
    }
  });

  await loadDraft();
  switchFile(activeFile);
  setStatus(lessonId ? "idle" : "idle", lessonId ? "Ready" : "Local only (no lesson)");
  buildPreview();
}

boot();
