import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

async function initialize() {
  const python = await loadPyodide();
  for (const file of ["compiler.py", "browser_compiler.py"]) {
    const response = await fetch(new URL(file, import.meta.url));
    if (!response.ok) throw new Error(`Could not load ${file}.`);
    python.FS.writeFile(file, await response.text());
  }
  return python.runPython("from browser_compiler import compile_source\ncompile_source");
}

let ready;
self.addEventListener("message", async ({ data: source }) => {
  try {
    ready ??= initialize();
    const compile = await ready;
    self.postMessage(JSON.parse(compile(source)));
  } catch (error) {
    self.postMessage({ error: error.message, reset: true });
  }
});
