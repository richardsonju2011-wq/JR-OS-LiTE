"use strict";

const panels = document.querySelectorAll("main > section");
for (const button of document.querySelectorAll("button[data-view]")) {
  button.addEventListener("click", () => {
    const next = document.getElementById(button.dataset.view);
    for (const panel of panels) {
      panel.hidden = panel !== next;
    }
    next.querySelector("h1").focus();
  });
}
