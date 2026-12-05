/**
 * Reusable, security-conscious coding playground for Modo Up.
 *
 * - No third-party editor CDN is required.
 * - Learner code runs only inside a sandboxed iframe with no same-origin access.
 * - Preview failures are reported as readable messages, never as raw stack traces
 *   that could expose application internals.
 */

const DEFAULT_FILES = {
  "index.html": "<!DOCTYPE html>\n<html>\n<head>\n  <meta charset=\"utf-8\" />\n  <title>Playground</title>\n</head>\n<body>\n  <h1>Hello, MODO UP!</h1>\n  <p>Edit me and press Run.</p>\n</body>\n</html>\n",
  "style.css": "body {\n  font-family: system-ui, sans-serif;\n  padding: 1rem;\n  color: #212529;\n}\n\nh1 { color: #4263EB; }\n",
  "script.js": "console.log('Playground ready');\n",
};

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function buildDocument(files) {
  const html = files["index.html"] || "";
  const css = files["style.css"] || "";
  const js = files["script.js"] || "";
  const body = html
    .replace(/<head[\s\S]*?<\/head>/i, "")
    .replace(/<\/?html[^>]*>/gi, "")
    .replace(/<\/?body[^>]*>/gi, "");
  return `<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src data:; connect-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none';">
<style>${css}</style>
</head>
<body>
${body}
<script>
(function () {
  var __timeout = setTimeout(function () {
    throw new Error('Execution timed out after 5 seconds.');
  }, 5000);
  try {
${js}
  } catch (error) {
    var message = (error && error.message) ? error.message : String(error);
    var pre = document.createElement('pre');
    pre.style.cssText = 'color:#e03131;font-family:monospace;padding:1rem;white-space:pre-wrap;';
    pre.textContent = 'JavaScript error: ' + message;
    document.body.appendChild(pre);
  } finally {
    clearTimeout(__timeout);
  }
  try { parent.postMessage({ type: 'playground-done' }, '*'); } catch (e) {}
})();
<\/script>
</body>
</html>`;
}

export function mountPlayground(root, options = {}) {
  const files = { ...DEFAULT_FILES, ...(options.starterFiles || {}) };
  const starter = { ...files };
  let active = "index.html";

  root.classList.add("playground");
  root.innerHTML = `
    <div class="playground__toolbar">
      <div class="playground__tabs" role="tablist" aria-label="Files">
        ${Object.keys(files).map((name, index) => `
          <button class="playground__tab ${index === 0 ? "is-active" : ""}" data-file="${escapeHtml(name)}" type="button">${escapeHtml(name)}</button>
        `).join("")}
      </div>
      <div class="playground__actions">
        <button class="btn btn--brand btn--sm" type="button" data-action="run">Run</button>
        <button class="btn btn--ghost btn--sm" type="button" data-action="reset">Reset</button>
        <button class="btn btn--ghost btn--sm" type="button" data-action="copy">Copy</button>
      </div>
      <span class="playground__status" data-status>Ready</span>
    </div>
    <div class="playground__editor">
      <textarea class="playground__textarea" data-editor spellcheck="false" aria-label="Code editor"></textarea>
    </div>
    <div class="playground__preview">
      <iframe data-preview title="Code preview" sandbox="allow-scripts" referrerpolicy="no-referrer"></iframe>
    </div>
    <div class="playground__errors" data-errors hidden></div>
  `;

  const tabs = Array.from(root.querySelectorAll("[data-file]"));
  const editor = root.querySelector("[data-editor]");
  const preview = root.querySelector("[data-preview]");
  const status = root.querySelector("[data-status]");
  const errors = root.querySelector("[data-errors]");

  function syncFromEditor() {
    files[active] = editor.value;
  }

  function switchFile(name) {
    syncFromEditor();
    active = name;
    tabs.forEach((tab) => tab.classList.toggle("is-active", tab.dataset.file === name));
    editor.value = files[name] || "";
    editor.setAttribute("aria-label", name + " editor");
  }

  tabs.forEach((tab) => tab.addEventListener("click", () => switchFile(tab.dataset.file)));

  function setStatus(text, kind) {
    status.textContent = text;
    status.classList.remove("is-error", "is-ok");
    if (kind) status.classList.add(kind === "error" ? "is-error" : "is-ok");
  }

  function run() {
    syncFromEditor();
    errors.hidden = true;
    errors.textContent = "";
    setStatus("Running...", null);
    const doc = buildDocument(files);
    const frame = preview;
    frame.srcdoc = doc;

    // Watchdog: terminate a runaway preview after 6 seconds.
    const watchdog = setTimeout(() => {
      frame.srcdoc = "<p style='font-family:sans-serif;padding:1rem;color:#e03131'>Execution stopped: timed out.</p>";
      setStatus("Timed out", "error");
    }, 6000);

    function onMessage(event) {
      if (event.source !== frame.contentWindow) return;
      if (event.data && event.data.type === "playground-done") {
        clearTimeout(watchdog);
        setStatus("Preview updated", "ok");
        window.removeEventListener("message", onMessage);
      }
    }
    window.addEventListener("message", onMessage);
  }

  root.querySelector("[data-action='run']").addEventListener("click", run);

  root.querySelector("[data-action='reset']").addEventListener("click", () => {
    if (!confirm("Reset all files to the starter template?")) return;
    Object.keys(files).forEach((key) => (files[key] = starter[key]));
    switchFile(active);
    setStatus("Reset to starter", "ok");
  });

  root.querySelector("[data-action='copy']").addEventListener("click", async () => {
    syncFromEditor();
    try {
      await navigator.clipboard.writeText(files[active] || "");
      setStatus("Copied", "ok");
    } catch (error) {
      setStatus("Copy failed", "error");
    }
  });

  editor.addEventListener("keydown", (event) => {
    if (event.key === "Tab") {
      event.preventDefault();
      const start = editor.selectionStart;
      const end = editor.selectionEnd;
      editor.value = editor.value.slice(0, start) + "  " + editor.value.slice(end);
      editor.selectionStart = editor.selectionEnd = start + 2;
    }
  });

  switchFile(active);
  setStatus("Ready", null);
  return { run, switchFile, getFiles: () => ({ ...files }) };
}
EOF