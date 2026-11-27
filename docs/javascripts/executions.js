/**
 * Runs the exercises of docs/my-executions in the browser with Pyodide.
 * Fills every `.exec-run[data-exercise]` box of an exercise page, and the `#exec-catalog` table of the catalog page.
 */
(function () {
  const SCRIPT_URL = document.currentScript.src;
  const ROOT = new URL("../", SCRIPT_URL);
  const LANG = (document.documentElement.lang || "fr").toLowerCase().startsWith("en") ? "en" : "fr";
  const REPO = "https://github.com/vincentbaticle/reminder.git";

  const TEXT = {
    fr: {
      run: "Exécuter dans le navigateur",
      rerun: "Relancer",
      runAll: "Tout exécuter dans le navigateur",
      loading: "Chargement de Python dans le navigateur (Pyodide {v}, plusieurs Mo la première fois, puis en cache)...",
      files: "Fichiers chargés : {n}",
      passed: "Réussi",
      failed: "Échec",
      running: "En cours...",
      browser: "Navigateur",
      docker: "Local, Docker",
      local: "En local :",
      dockerNote: "Cet exercice a besoin de Docker ({r}), il ne tourne pas dans le navigateur. Je clone le dépôt et je le lance sur ma machine :",
      expectDiff: "La sortie ne correspond pas au fichier attendu {f}.",
      noCatalog: "Catalogue introuvable : le site a-t-il été construit avec le hook tools/mkdocs_hook.py ?",
      role: "Métier",
      exercise: "Exercice",
      where: "Où",
      result: "Résultat",
      summary: "{p} réussis, {f} en échec, {s} à lancer en local",
    },
    en: {
      run: "Run in the browser",
      rerun: "Run again",
      runAll: "Run everything in the browser",
      loading: "Loading Python in the browser (Pyodide {v}, several MB the first time, then cached)...",
      files: "Files loaded: {n}",
      passed: "Passed",
      failed: "Failed",
      running: "Running...",
      browser: "Browser",
      docker: "Local, Docker",
      local: "Locally:",
      dockerNote: "This exercise needs Docker ({r}), it does not run in the browser. I clone the repository and run it on my machine:",
      expectDiff: "The output does not match the expected file {f}.",
      noCatalog: "Catalog not found: was the site built with the tools/mkdocs_hook.py hook?",
      role: "Role",
      exercise: "Exercise",
      where: "Where",
      result: "Result",
      summary: "{p} passed, {f} failed, {s} to run locally",
    },
  }[LANG];

  const PY_HELPER = `
import os, runpy, shlex, sys
sys.dont_write_bytecode = True

def _reminder_run(workdir, step):
    for name, module in list(sys.modules.items()):
        if (getattr(module, "__file__", None) or "").startswith("/work/"):
            del sys.modules[name]
    os.chdir(workdir)
    sys.path.insert(0, workdir)
    try:
        parts = shlex.split(step)
        if parts[0] == "pytest":
            import pytest
            return int(pytest.main(["-q", "-p", "no:cacheprovider", *parts[1:]]))
        if parts[0] == "python":
            sys.argv = parts[1:]
            try:
                runpy.run_path(parts[1], run_name="__main__")
            except SystemExit as stop:
                return stop.code if isinstance(stop.code, int) else (0 if stop.code is None else 1)
            return 0
        print("unsupported step in the browser: " + step, file=sys.stderr)
        return 2
    finally:
        sys.path.remove(workdir)
`;

  let catalogPromise = null;
  let pyodidePromise = null;
  let queue = Promise.resolve();

  function fill(template, values) {
    return template.replace(/\{(\w+)\}/g, (_, key) => String(values[key]));
  }

  function loadCatalog() {
    if (!catalogPromise) {
      catalogPromise = fetch(new URL("my-executions/catalog.json", ROOT)).then((response) => {
        if (!response.ok) throw new Error(TEXT.noCatalog);
        return response.json();
      });
    }
    return catalogPromise;
  }

  function loadPython(version) {
    if (!pyodidePromise) {
      const base = `https://cdn.jsdelivr.net/pyodide/v${version}/full/`;
      pyodidePromise = new Promise((resolve, reject) => {
        const tag = document.createElement("script");
        tag.src = base + "pyodide.js";
        tag.onload = () => window.loadPyodide({ indexURL: base }).then(resolve, reject);
        tag.onerror = () => reject(new Error("Pyodide " + version + " could not be loaded"));
        document.head.appendChild(tag);
      }).then(async (pyodide) => {
        await pyodide.loadPackage(["pytest", "micropip"]);
        await pyodide.runPythonAsync(PY_HELPER);
        return pyodide;
      });
    }
    return pyodidePromise;
  }

  async function writeFiles(pyodide, exercise, workdir) {
    const names = exercise.files[LANG];
    const contents = await Promise.all(
      names.map((name) =>
        fetch(new URL(`my-executions/${exercise.id}/${LANG}/${name}`, ROOT)).then((r) => r.arrayBuffer())
      )
    );
    names.forEach((name, index) => {
      const path = `${workdir}/${name}`;
      pyodide.FS.mkdirTree(path.substring(0, path.lastIndexOf("/")));
      pyodide.FS.writeFile(path, new Uint8Array(contents[index]));
    });
    return names.length;
  }

  async function runSteps(exercise, write) {
    const print = (line) => write(line + "\n");
    const catalog = await loadCatalog();
    print(fill(TEXT.loading, { v: catalog.pyodide }));
    const pyodide = await loadPython(catalog.pyodide);
    if (exercise.packages.length) await pyodide.loadPackage(exercise.packages);
    if (exercise.pip.length) await pyodide.pyimport("micropip").install(exercise.pip);
    const workdir = `/work/${exercise.id}/${LANG}`;
    print(fill(TEXT.files, { n: await writeFiles(pyodide, exercise, workdir) }));
    const run = pyodide.globals.get("_reminder_run");
    let ok = true;
    for (const step of exercise.steps) {
      const stdout = [];
      const outDecoder = new TextDecoder();
      const errDecoder = new TextDecoder();
      pyodide.setStdout({ write: (buffer) => { const text = outDecoder.decode(buffer, { stream: true }); stdout.push(text); write(text); return buffer.length; } });
      pyodide.setStderr({ write: (buffer) => { write(errDecoder.decode(buffer, { stream: true })); return buffer.length; } });
      print("$ " + step.run);
      let code = run(workdir, step.run);
      if (code === 0 && step.expect) {
        const expected = new TextDecoder().decode(pyodide.FS.readFile(`${workdir}/${step.expect}`)).trim();
        if (stdout.join("").trim() !== expected) {
          print(fill(TEXT.expectDiff, { f: step.expect }));
          code = 1;
        }
      }
      ok = ok && code === 0;
    }
    run.destroy();
    return ok;
  }

  function enqueue(task) {
    const next = queue.then(task, task);
    queue = next.catch(() => undefined);
    return next;
  }

  function localCommand(exercise) {
    return `git clone ${REPO}\ncd reminder\nmise run executions -- ${exercise.id} --lang ${LANG}`;
  }

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function renderBox(box, exercise) {
    box.replaceChildren();
    if (exercise.runtime !== "browser") {
      box.append(element("p", "exec-note", fill(TEXT.dockerNote, { r: exercise.requires || "Docker" })));
      box.append(element("pre", "exec-command", localCommand(exercise)));
      return;
    }
    const bar = element("div", "exec-bar");
    const button = element("button", "md-button md-button--primary exec-button", TEXT.run);
    const status = element("span", "exec-status");
    bar.append(button, status);
    const local = element("details", "exec-local");
    local.append(element("summary", null, TEXT.local), element("pre", "exec-command", localCommand(exercise)));
    const output = element("pre", "exec-output");
    output.hidden = true;
    box.append(bar, local, output);
    button.addEventListener("click", () => {
      button.disabled = true;
      output.hidden = false;
      output.textContent = "";
      status.textContent = TEXT.running;
      status.className = "exec-status";
      const write = (text) => { output.textContent += text; output.scrollTop = output.scrollHeight; };
      enqueue(() => runSteps(exercise, write))
        .then((ok) => {
          status.textContent = ok ? TEXT.passed : TEXT.failed;
          status.className = "exec-status " + (ok ? "exec-pass" : "exec-fail");
        })
        .catch((error) => {
          write(String(error) + "\n");
          status.textContent = TEXT.failed;
          status.className = "exec-status exec-fail";
        })
        .finally(() => {
          button.disabled = false;
          button.textContent = TEXT.rerun;
        });
    });
  }

  function pageUrl(exercise) {
    const prefix = LANG === "en" ? "en/" : "";
    return new URL(`${prefix}${exercise.page}/#${exercise.anchor[LANG]}`, ROOT).href;
  }

  function renderCatalog(container, catalog) {
    const runAll = element("button", "md-button md-button--primary exec-button", TEXT.runAll);
    const summary = element("p", "exec-summary");
    const table = element("table", "exec-table");
    const head = element("tr");
    [TEXT.role, TEXT.exercise, TEXT.where, TEXT.result].forEach((label) => head.append(element("th", null, label)));
    table.append(element("thead"), element("tbody"));
    table.tHead.append(head);
    const rows = catalog.exercises.map((exercise) => {
      const row = element("tr");
      const link = element("a", null, exercise.title[LANG]);
      link.href = pageUrl(exercise);
      const cell = element("td");
      cell.append(link);
      const result = element("td", "exec-status");
      row.append(element("td", null, exercise.role), cell, element("td", null, exercise.runtime === "browser" ? TEXT.browser : TEXT.docker), result);
      table.tBodies[0].append(row);
      return { exercise, result };
    });
    container.replaceChildren(runAll, summary, table);
    runAll.addEventListener("click", async () => {
      runAll.disabled = true;
      let passed = 0;
      let failed = 0;
      const local = rows.filter((row) => row.exercise.runtime !== "browser").length;
      for (const row of rows) {
        if (row.exercise.runtime !== "browser") continue;
        row.result.textContent = TEXT.running;
        const ok = await enqueue(() => runSteps(row.exercise, () => undefined)).catch(() => false);
        row.result.textContent = ok ? TEXT.passed : TEXT.failed;
        row.result.className = "exec-status " + (ok ? "exec-pass" : "exec-fail");
        if (ok) {
          passed += 1;
        } else {
          failed += 1;
        }
        summary.textContent = fill(TEXT.summary, { p: passed, f: failed, s: local });
      }
      runAll.disabled = false;
    });
  }

  function init() {
    const boxes = document.querySelectorAll(".exec-run[data-exercise]");
    const container = document.getElementById("exec-catalog");
    if (!boxes.length && !container) return;
    loadCatalog()
      .then((catalog) => {
        const byId = new Map(catalog.exercises.map((exercise) => [exercise.id, exercise]));
        boxes.forEach((box) => {
          const exercise = byId.get(box.dataset.exercise);
          if (exercise) renderBox(box, exercise);
        });
        if (container) renderCatalog(container, catalog);
      })
      .catch((error) => {
        boxes.forEach((box) => { box.textContent = String(error); });
        if (container) container.textContent = String(error);
      });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
