"use strict";
// English sentences are the keys; hi.json holds the Hindi. The choice lives only in the URL (#hi).
let LANG = location.hash === "#hi" ? "hi" : "en";
let HI = {};
const MISSING = new Set();

function t(text, values) {
  let out = text;
  if (LANG === "hi") {
    if (HI[text] !== undefined) out = HI[text];
    else if (/[A-Za-z]/.test(text)) MISSING.add(text);
  }
  return values ? out.replace(/\{(\w+)\}/g, (m, k) => values[k] ?? m) : out;
}

// Translate the fixed parts of the page, remembering the English so it can be switched back.
function translateStatic() {
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let node; (node = walk.nextNode());) {
    if (node.parentElement.closest("script, template, #result, #matchresult, .suggestions, .lang, [data-set]")) continue;
    node.en ??= node.textContent;
    const key = node.en.replace(/\s+/g, " ").trim();
    if (key) node.textContent = node.en.replace(node.en.trim(), () => t(key));
  }
  document.querySelectorAll("[placeholder]").forEach((el) => {
    el.enPlaceholder ??= el.placeholder;
    el.placeholder = t(el.enPlaceholder);
  });
  document.documentElement.lang = LANG;
  document.title = t("Janma Kundli");
  document.querySelectorAll(".lang button").forEach((b) => b.classList.toggle("on", b.dataset.lang === LANG));
}
