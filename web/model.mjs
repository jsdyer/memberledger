export const keyFor = (name, riding) => JSON.stringify([name, riding]);
export const norm = (text) =>
  text
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim();
export const total = (cents) => cents.reduce((a, b) => a + b, 0);
export const money = (cents) =>
  new Intl.NumberFormat("en-CA", { style: "currency", currency: "CAD" }).format(
    cents / 100,
  );
export function indexReports(reports) {
  const histories = new Map();
  for (const report of [...reports].reverse()) {
    for (const [name, riding, caucus, ...cents] of report.rows) {
      const key = keyFor(name, riding);
      if (!histories.has(key))
        histories.set(key, { key, name, riding, history: [] });
      histories.get(key).history.push({ report, caucus, cents });
    }
  }
  return histories;
}
export function matches(entry, query) {
  const text = norm(entry.name + " " + entry.riding);
  return norm(query)
    .split(" ")
    .every((word) => text.includes(word));
}
