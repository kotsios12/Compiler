const example = document.querySelector('#example');
const source = document.querySelector('#source');
const compileButton = document.querySelector('#compile');
const status = document.querySelector('#status');
const buttons = document.querySelectorAll('[data-format]');
const summaries = {
  square: 'Read an integer, multiply it by itself, and print the result. Entering 7 produces 49.',
  countdown: 'Start at 3 and print each number while it is positive. Each iteration subtracts 1.',
  parameters: 'The function changes both parameters. Only the inout parameter updates the caller’s variable.',
};
const notes = {
  int: 'Numbered instructions split expressions into individual operations and represent control flow with jumps.',
  symb: 'The compiler records names, scope levels, and the storage offsets used for variables and parameters.',
  asm: 'The compiler maps those operations to registers, branches, and memory instructions for RISC-V.',
};
let format = 'int';
let outputs;
let worker;
let timeout;

function render() {
  document.querySelector('#note').textContent = notes[format];
  document.querySelector('#output').textContent = outputs?.[format] ?? '';
  for (const button of buttons) {
    button.setAttribute('aria-pressed', String(button.dataset.format === format));
  }
}

function loadExample() {
  const selected = examples[example.value];
  source.value = selected.ci;
  document.querySelector('#summary').textContent = summaries[example.value];
  outputs = selected;
  status.textContent = 'Edit the source and select Compile to generate new output.';
  render();
}

function finish({ outputs: result, error, reset }) {
  clearTimeout(timeout);
  if (reset) {
    worker?.terminate();
    worker = undefined;
  }
  outputs = result;
  status.textContent = error || 'Compilation complete.';
  source.readOnly = false;
  example.disabled = false;
  compileButton.disabled = false;
  render();
}

compileButton.addEventListener('click', () => {
  if (!source.value.trim()) {
    status.textContent = 'Enter a C-imple program to compile.';
    return;
  }
  try {
    if (!worker) {
      worker = new Worker('compiler-worker.js', { type: 'module' });
      worker.addEventListener('message', ({ data }) => finish(data));
      worker.addEventListener('error', () => {
        finish({ error: 'Could not load the Python runtime. Serve the page over HTTP and try again.', reset: true });
      });
    }
    compileButton.disabled = true;
    example.disabled = true;
    source.readOnly = true;
    status.textContent = 'Compiling… The first run loads Python.';
    timeout = setTimeout(() => {
      finish({ error: 'Compilation timed out. Try again with a shorter program or a faster connection.', reset: true });
    }, 30000);
    worker.postMessage(source.value);
  } catch {
    finish({ error: 'Could not start the compiler. Open the hosted page or serve it over HTTP.', reset: true });
  }
});

example.addEventListener('change', loadExample);
source.addEventListener('input', () => {
  outputs = undefined;
  status.textContent = 'Source changed. Select Compile to update the output.';
  render();
});
for (const button of buttons) {
  button.addEventListener('click', () => {
    format = button.dataset.format;
    render();
  });
}
loadExample();
