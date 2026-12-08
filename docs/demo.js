const example = document.querySelector('#example');
const source = document.querySelector('#source');
const compileButton = document.querySelector('#compile');
const status = document.querySelector('#status');
const buttons = document.querySelectorAll('[data-format]');
const summaries = {
  fibonacci: 'Generate the Fibonacci sequence with a loop. Enter 8 to generate 0, 1, 1, 2, 3, 5, 8, and 13.',
  'recursive-fibonacci': 'Compute a Fibonacci number with two recursive calls and a base case. Inspect the RISC-V output to see the stack frame, arguments, and return values.',
  gcd: 'Use Euclid’s algorithm to find the greatest common divisor of two positive integers. For 48 and 18, the result is 6.',
  square: 'Read an integer, multiply it by itself, and print the result. Entering 7 produces 49.',
  countdown: 'Start at 3 and print each number while it is positive. Each iteration subtracts 1.',
  parameters: 'The function changes both parameters. Only the inout parameter updates the caller’s variable.',
};
const notes = {
  int: 'Numbered instructions split expressions into individual operations and represent control flow with jumps.',
  symb: 'The compiler records names, scope levels, and the storage offsets used for variables and parameters.',
  asm: 'The compiler maps those operations to registers, branches, and memory instructions for RISC-V.',
  c: 'The C generator uses labels and goto statements to preserve the control flow of the intermediate instructions.',
};
let format = 'int';
let outputs;
let worker;
let timeout;

function render() {
  document.querySelector('#note').textContent = format === 'c' && outputs && !outputs.c
    ? 'The C generator does not support function calls. Choose RISC-V to inspect this program’s generated code.'
    : notes[format];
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
