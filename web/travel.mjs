const input = document.querySelector('#travel-filter');
const rows = Array.from(document.querySelectorAll('#trips tbody tr'));
document.querySelector('#travel-control').hidden = false;
function filter() {
  const terms = input.value.trim().toLocaleLowerCase().split(/\s+/);
  let count = 0;
  for (const row of rows) {
    const text = Array.from(row.cells).slice(0, 4).map(cell => cell.textContent.toLocaleLowerCase()).join(' ');
    row.hidden = !terms.every(term => text.includes(term));
    if (!row.hidden) count++;
  }
  document.querySelector('#travel-count').textContent = `${count} of ${rows.length} trips shown`;
}
input.addEventListener('input', filter);
filter();
