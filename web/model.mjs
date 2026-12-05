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

// House expense labels can differ typographically from the recorded divisions.
// Two published people can share a name. Never resolve on name alone.
export function samePair(name, riding, otherName, otherRiding) {
  return !!norm(name) && !!norm(riding) &&
    norm(name) === norm(otherName) && norm(riding) === norm(otherRiding);
}
export function findEntry(entries, name, riding) {
  if (!name || !riding) return null;
  const exact = entries.get(keyFor(name, riding));
  if (exact) return exact;
  const candidates = [...entries.values()].filter(e =>
    samePair(name, riding, e.name, e.riding));
  return candidates.length === 1 ? candidates[0] : null;
}
export function voteMember(profiles, name, riding) {
  if (norm(name) === "vacant") return null;
  const ids = new Set(profiles
    .filter(([, n, r]) => samePair(name, riding, n, r))
    .map(([id]) => id));
  const [id] = ids;
  return ids.size === 1 && Number.isSafeInteger(id) && id > 0 ? id : null;
}
