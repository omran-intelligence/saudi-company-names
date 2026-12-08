// Runs render.py and the vendored saudi_company_names package in the browser with Pyodide.
// No server: the names typed in the page never leave it.
"use strict";

const FILES = [
  "saudi_company_names/__init__.py",
  "saudi_company_names/api.py",
  "saudi_company_names/core.py",
  "render.py",
];
const ROOT = "/home/pyodide/scn";

const $ = (id) => document.getElementById(id);
const inA = $("a"), inB = $("b"), out = $("verdict"), forms = $("forms");
let render = null, timer = null;

function fail(message) {
  out.innerHTML = '<div class="scn-verdict scn-empty" role="status">' +
    '<p class="scn-headline">The matcher could not load</p>' +
    '<p class="scn-reason"></p></div>';
  out.querySelector(".scn-reason").textContent = message + " Reload the page to try again.";
}

function update() {
  if (!render) return;
  const [verdictHtml, formsHtml] = render(inA.value, inB.value).toJs();
  out.innerHTML = verdictHtml;
  forms.innerHTML = formsHtml;
  const url = new URL(location.href);
  if (inA.value || inB.value) {
    url.searchParams.set("a", inA.value);
    url.searchParams.set("b", inB.value);
  } else {
    url.search = "";
  }
  history.replaceState(null, "", url);
}

function schedule() {
  clearTimeout(timer);
  timer = setTimeout(update, 150);
}

async function boot() {
  const params = new URLSearchParams(location.search);
  inA.value = params.get("a") ?? "Al-Zubara Sons Co";
  inB.value = params.get("b") ?? "Alzubara Sons Company LLC";

  const pyodide = await loadPyodide();
  pyodide.FS.mkdirTree(ROOT + "/saudi_company_names");
  const texts = await Promise.all(FILES.map(async (f) => {
    const r = await fetch(f);
    if (!r.ok) throw new Error(`${f}: HTTP ${r.status}`);
    return r.text();
  }));
  FILES.forEach((f, i) => pyodide.FS.writeFile(`${ROOT}/${f}`, texts[i]));
  pyodide.runPython(`import sys; sys.path.insert(0, "${ROOT}")`);
  const mod = pyodide.pyimport("render");
  render = mod.run;

  const chips = $("examples");
  for (const ex of mod.EXAMPLES.toJs()) {
    const [label, a, b] = ex;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip";
    btn.textContent = label;
    btn.title = `${a}  /  ${b}`;
    btn.addEventListener("click", () => {
      inA.value = a;
      inB.value = b;
      update();
      out.scrollIntoView({ block: "nearest", behavior: "smooth" });
    });
    chips.appendChild(btn);
  }
  update();
}

inA.addEventListener("input", schedule);
inB.addEventListener("input", schedule);
$("form").addEventListener("submit", (e) => { e.preventDefault(); update(); });

boot().catch((err) => { console.error(err); fail(String(err.message || err)); });
