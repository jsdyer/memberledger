import { showVotes } from "./votes.mjs";
import { findEntry, keyFor, indexReports, matches, money, total } from "./model.mjs";
const el = (id) => document.getElementById(id);
function node(tag, text) {
  const n = document.createElement(tag);
  n.textContent = text;
  return n;
}
function table(headers, rows, label) {
  const wrap = document.createElement("div");
  wrap.className = "scroll";
  wrap.tabIndex = 0;
  wrap.setAttribute("aria-label", label);
  const t = document.createElement("table");
  t.className = "compact";
  t.append(node("caption", label));
  const head = t.createTHead().insertRow();
  for (const h of headers) {
    const cell = node("th", h);
    cell.scope = "col";
    head.append(cell);
  }
  const body = t.createTBody();
  for (const row of rows) {
    const tr = body.insertRow();
    row.forEach((v, i) => {
      const cell = document.createElement(i ? "td" : "th");
      if (!i) cell.scope = "row";
      if (v instanceof Node) cell.append(v);
      else cell.textContent = v;
      tr.append(cell);
    });
  }
  wrap.append(t);
  return wrap;
}
async function start() {
  const [data, config] = await Promise.all(
    ["data/catalogue.json", "config.json"].map(async (p) => {
      const r = await fetch(p);
      if (!r.ok) throw Error();
      return r.json();
    }),
  );
  const entries = indexReports(data.reports);
  const names = [...entries.values()].sort(
    (a, b) =>
      a.name.localeCompare(b.name, "en-CA") ||
      a.riding.localeCompare(b.riding, "en-CA"),
  );
  const url = new URL(location.href),
    params = url.searchParams;
  const requested = params.has("name") || params.has("riding");
  let current = requested ? findEntry(entries, params.get("name"), params.get("riding")) :
    entries.get(keyFor(...config.default)) ||
    names[0];
  function populate() {
    const candidates = names.filter((e) => matches(e, el("query").value));
    el("member").replaceChildren(
      ...candidates.map((e) => new Option(e.name + " · " + e.riding, e.key)),
    );
    if (current && candidates.some((e) => e.key === current.key))
      el("member").value = current.key;
    el("search").querySelector("button").disabled = !candidates.length;
    el("status").textContent = candidates.length
      ? candidates.length +
        " member and riding combinations. Choose a result, then show its history."
      : "No matching member or constituency. Try part of a name.";
  }
  function share() {
    const u = new URL(location.href);
    u.search = "";
    u.hash = "";
    for (const [k, v] of Object.entries({
      name: current.name,
      riding: current.riding,
      from: el("from").value,
      to: el("to").value,
    }))
      u.searchParams.set(k, v);
    history.replaceState(null, "", u);
  }
  function compare() {
    const find = (id) =>
      current.history.find((h) => h.report.id === el(id).value);
    const a = find("from"),
      b = find("to"),
      difference = total(b.cents) - total(a.cents);
    el("dates").textContent = [a,b].map(({report:r}) =>
      r.label + " covers " + r.start + " to " + r.end).join(". ") + ".";
    el("delta").textContent =
      difference === 0
        ? "The two selected totals are equal."
        : b.report.label +
          " was " +
          money(Math.abs(difference)) +
          (difference > 0 ? " higher" : " lower") +
          " than " +
          a.report.label +
          ".";
    const rows = [...data.categories, "Total"].map((k, i) => {
      const x = i < 4 ? a.cents[i] : total(a.cents),
        y = i < 4 ? b.cents[i] : total(b.cents);
      return [k, money(x), money(y), money(y - x)];
    });
    el("comparison-table").replaceChildren(
      table(
        ["Expense", a.report.label, b.report.label, "Change (CAD)"],
        rows,
        "Quarter-to-quarter change in Canadian dollars",
      ),
    );
  }
  function show(from, to) {
    el("selection").hidden = false;
    showVotes(current.name, current.riding);
    const h = current.history,
      latest = h[0];
    el("selected").textContent = current.name + " · " + current.riding;
    el("summary").textContent =
      h.length +
      " reported quarter" +
      (h.length === 1 ? "" : "s") +
      " from " +
      h.at(-1).report.label +
      " through " +
      latest.report.label +
      ".";
    el("metric").textContent = money(total(latest.cents));
    el("metric-label").textContent =
      "Reported for " + latest.report.label + " ending " + latest.report.end;
    for (const [id, requested, fallback] of [
      ["from", from, h[1] || latest],
      ["to", to, latest],
    ]) {
      el(id).replaceChildren(
        ...h.map((s) => new Option(s.report.label, s.report.id)),
      );
      el(id).value = h.some((s) => s.report.id === requested)
        ? requested
        : fallback.report.id;
    }
    el("compare").hidden = h.length < 2;
    compare();
    const rows = h.map(({ report, caucus, cents }) => {
      const link = node(
        "a",
        report.label + " · " + report.start + " to " + report.end,
      );
      link.href = report.source;
      return [link, caucus || "—", ...cents.map(money), money(total(cents))];
    });
    el("history").replaceChildren(
      table(
        ["House report", "Caucus", ...data.categories, "Total (CAD)"],
        rows,
        "Reported expenses in Canadian dollars",
      ),
    );
  }
  if (!current) {
    el("selection").hidden = true;
    el("query").value = params.get("name") || params.get("riding") || "";
  }
  populate();
  function reveal() {
    el("selected").focus({ preventScroll: true });
    el("selection").scrollIntoView({ block: "start" });
  }
  if (current) {
    show(params.get("from"), params.get("to"));
    if (requested && !location.hash && window.scrollY === 0) reveal();
  } else el("status").textContent =
    "No unique expense history matched that name and riding. Try another published riding or a shorter name, then choose a result.";
  el("query").addEventListener("input", populate);
  el("search").addEventListener("submit", (event) => {
    event.preventDefault();
    if (!entries.has(el("member").value)) return;
    current = entries.get(el("member").value);
    show();
    reveal();
    share();
  });
  for (const id of ["from", "to"])
    el(id).addEventListener("change", () => {
      compare();
      share();
    });
}
start().catch(() => {
  el("status").textContent =
    "The full search could not load. The published member profiles below remain available.";
});
