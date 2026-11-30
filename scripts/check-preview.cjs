"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const html = fs.readFileSync("preview/index.html", "utf8");
const panels = Array.from(html.matchAll(/<section id="([^"]+)"( hidden)?>/g),
  ([, id, hidden]) => ({
    id, hidden: Boolean(hidden),
    querySelector(selector) {
      assert.equal(selector, "h1");
      return { focus: () => { focused = id; } };
    },
  }));
let focused;
const buttons = Array.from(html.matchAll(/<button type="button" data-view="([^"]+)">([^<]+)/g),
  ([, view, label]) => ({
    label, dataset: { view },
    addEventListener(type, listener) {
      assert.equal(type, "click");
      this.click = listener;
    },
  }));

assert.deepEqual(panels.filter((panel) => !panel.hidden).map((panel) => panel.id), ["welcome"]);
assert.deepEqual(buttons.map((button) => button.label),
  ["Try JR OS", "Install JR OS", "Back", "Back"]);
assert.match(html, /Build 001 has no installation backend/);

vm.runInNewContext(fs.readFileSync("preview/preview.js", "utf8"), {
  document: {
    querySelectorAll: (selector) => selector === "main > section" ? panels : buttons,
    getElementById: (id) => panels.find((panel) => panel.id === id),
  },
});
for (const [index, expected] of [[0, "try"], [2, "welcome"], [1, "install"], [3, "welcome"]]) {
  buttons[index].click();
  assert.deepEqual(panels.filter((panel) => !panel.hidden).map((panel) => panel.id), [expected]);
  assert.equal(focused, expected);
}
console.log("Preview navigation and focus passed.");
