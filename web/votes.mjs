import { norm, voteMember } from "./model.mjs";

const base = "https://coolcode.ca/voterecord/";
let roster;

export function showVotes(name, riding) {
  const box = document.querySelector("#votes");
  box.hidden = norm(name) === "vacant";
  const link = document.createElement("a");
  const note = document.createElement("p");
  link.referrerPolicy = "no-referrer";
  link.href = base;
  link.textContent = "Search House votes";
  note.textContent = "Checking Vote Record for this name and riding…";
  // Replacing both nodes keeps late responses from changing another MP’s link.
  box.replaceChildren(link, note);
  if (box.hidden) return;
  roster ??= fetch(base + "data/members.json", {
    credentials: "omit", referrerPolicy: "no-referrer", signal: globalThis.AbortSignal?.timeout?.(10000),
  }).then(async response => {
    if (!response.ok) throw Error();
    const { profiles } = await response.json();
    if (!Array.isArray(profiles) || !profiles.length) throw Error();
    return profiles;
  });
  roster.then(profiles => {
    const id = voteMember(profiles, name, riding);
    if (!id) {
      note.textContent = "We couldn’t identify one MP with this name and riding in the saved votes. Try the name or another riding in Vote Record. This can happen after boundaries change or for earlier terms.";
      return;
    }
    link.href = base + "#mp=" + id;
    link.textContent = "See how " + name + " voted →";
    note.textContent = "Vote Record matched the member’s name and riding. Browse all available House votes for this MP across dates and ridings, search a bill or read the official roll call. Expense quarters apply only to spending.";
  }).catch(() => {
    note.textContent = "The voting list could not load. Search for " + name + " directly in Vote Record. The spending figures are still available.";
  });
}

const profile = document.querySelector("#votes[data-name]");
if (profile) showVotes(profile.dataset.name, profile.dataset.riding);
