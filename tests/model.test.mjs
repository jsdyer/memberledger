import { test } from "node:test";
import assert from "node:assert/strict";
import { indexReports, matches, total, keyFor, money } from "../web/model.mjs";
test("distinguishes ridings and matches accents and partial name tokens", () => {
  const input = [
    {
      id: "a",
      rows: [
        ["Émilie Roy", "East—West", "One", 100, -5, 0, 20],
        ["Émilie Roy", "Elsewhere", "Two", 1, 0, 0, 0],
      ],
    },
  ];
  const data = indexReports(input);
  assert.equal(data.size, 2);
  const a = data.get(keyFor("Émilie Roy", "East—West"));
  assert.ok(matches(a, "west emilie"));
  assert.ok(!matches(a, "no match"));
  assert.equal(total(a.history[0].cents), 115);
  assert.equal(money(115), "$1.15");
});

import { findEntry, voteMember } from "../web/model.mjs";

test("voting links require a unique identifier for both published labels", () => {
  const rows = [[12, "Émilie Roy", "East—West"], [12, "Emilie Roy", "East-West"],
                [13, "Emilie Roy", "Other"]];
  assert.equal(voteMember(rows, "Emilie Roy", "East West"), 12);
  assert.equal(voteMember(rows, "Emilie Roy", "East"), null);
  assert.equal(voteMember([...rows, [15, "Emilie Roy", "East West"]], "Emilie Roy", "East West"), null);
  assert.equal(voteMember([[7,"Vacant","West"]], "Vacant", "West"), null);
  assert.equal(voteMember([["x","MP","West"]], "MP", "West"), null);
});

test("incoming links can normalize punctuation, but never guess between histories", () => {
  const data = indexReports([{rows:[["Émilie Roy","East—West","One"]]}]);
  assert.equal(findEntry(data,"Emilie Roy","East-West").name,"Émilie Roy");
  assert.equal(findEntry(data,"Emilie Roy","Other"),null);
  data.set("other", {name:"Emilie Roy",riding:"East West"});
  assert.equal(findEntry(data,"Emilie Roy","East-West"),null);
});
