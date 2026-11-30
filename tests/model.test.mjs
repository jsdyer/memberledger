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
