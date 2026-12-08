const example = document.querySelector('#example');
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

function render() {
  const selected = examples[example.value];
  document.querySelector('#summary').textContent = summaries[example.value];
  document.querySelector('#source').textContent = selected.ci;
  document.querySelector('#note').textContent = notes[format];
  document.querySelector('#output').textContent = selected[format];
  for (const button of buttons) {
    button.setAttribute('aria-pressed', String(button.dataset.format === format));
  }
}

example.addEventListener('change', render);
for (const button of buttons) {
  button.addEventListener('click', () => {
    format = button.dataset.format;
    render();
  });
}
render();
