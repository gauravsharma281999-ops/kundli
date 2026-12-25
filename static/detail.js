"use strict";
// Detailed views: life areas of one chart, and the full picture for a couple.
const LEVELS = { good: "Good", mixed: "Mixed", care: "Needs care" };
const badge = (level) => tag(t(LEVELS[level]), level === "good" ? "good" : level === "care" ? "hard" : "neutral");
const reasonList = (items) => `<ul class="reasons">${items.map((r) => `<li><b>${r.sign}</b>${r.text}</li>`).join("")}</ul>`;

function areasPanel() {
  const block = (a) => {
    const times = a.times.length ? table([t("Period"), t("From"), t("To"), ""], a.times.map((x) => tr([
      x.period.split(" – ").map((p) => t(p)).join(" – "), day(x.start), day(x.end),
      (x.running ? tag(t("now"), "current") : "") + (x.strong ? tag(t("stronger"), "good") : "")])))
      : `<p class="muted">${t("No sub-period in the next 15 years is tied to this area in particular.")}</p>`;
    return `<details class="period"><summary><b>${a.title}</b>${badge(a.level)}<br><small>${a.covers}</small></summary>
      <p>${a.summary}</p>
      <p class="muted">${t("House {h}: {sign}, ruled by {lord}. Planets there: {planets}.", { h: a.house, sign: t(a.sign), lord: t(a.lord), planets: a.occupants.length ? list(a.occupants) : t("none") })}</p>
      <h3>${t("Why")}</h3>${reasonList(a.reasons)}<h3>${t("When this area is likely to be active")}</h3>${times}</details>`;
  };
  return `<h2>${t("Your life areas in detail")}</h2>
    <p class="explain">${t("Open an area to see the verdict, every reason behind it (+ helps, − hinders) and the coming periods that bring it forward. The verdict is a simple point count made for this app, not a classical formula.")}</p>
    ${K.areas.map(block).join("")}`;
}

/* ---------- couple ---------- */
function overview() {
  const of = (level) => M.perspectives.filter((p) => p.level === level).map((p) => `<li>${p.title}</li>`).join("");
  const column = (level) => of(level) ? `<div><h3>${badge(level)}</h3><ul>${of(level)}</ul></div>` : "";
  return `<div class="card"><h2>${t("The full picture at a glance")}</h2>
    <p class="muted">${t("The 36 points look only at the Moon. These views use the whole of both charts.")}</p>
    <div class="couple">${column("good")}${column("mixed")}${column("care")}</div></div>`;
}

function perspectiveCards() {
  const connections = M.connections.length ? `<ul>${M.connections.map((c) => `<li>${c}</li>`).join("")}</ul>` : `<p>${t("No special cross-links between the two charts. Many good marriages have none.")}</p>`;
  return `<div class="card"><h2>${t("Compatibility from every side")}</h2>
    ${M.perspectives.map((p) => `<details class="period"><summary><b>${p.title}</b>${badge(p.level)}<br><small>${p.about}</small></summary>
      ${reasonList(p.reasons)}<p class="explain"><b>${t("Talk about:")}</b> ${p.talk}</p><p class="muted">${p.rule}</p></details>`).join("")}
    <h3>${t("Special links between your charts")}</h3>${connections}
    <h3>${t("Balance of harsh planets (Papa Samyam)")}${tag(t(M.papa.balanced ? "Balanced" : "Uneven"), M.papa.balanced ? "good" : "hard")}</h3>
    <p>${M.papa.text} <span class="muted">${t("Bride {a}, groom {b}.", { a: M.papa.bride, b: M.papa.groom })}</span></p></div>`;
}

function doshaBoard() {
  const status = (d) => !d.present ? tag(t("Absent"), "good") : d.eased ? tag(t("Present, but eased"), "neutral") : tag(t("Present"), "hard");
  return `<div class="card"><h2>${t("Every dosha in one place")}</h2>
    ${M.doshas.map((d) => `<h3>${t(d.name)}${status(d)}</h3><p>${d.meaning}${d.suggestion ? `<br><span class="muted">${d.suggestion}</span>` : ""}</p>`).join("")}
    <p class="explain">${t("Be careful of anyone who frightens you about a dosha and then asks for a lot of money to remove it.")}</p></div>`;
}

function yearsAhead(who) {
  const cell = (row, role) => {
    const p = row[role];
    if (!p) return "—";
    return `<span class="cell">${t(p.maha)} – ${t(p.sub)} ${tag(t(p.tone), p.tone)}${row[role + "_sade"] ? tag(t("Sade Sati"), "hard") : ""}</span>`;
  };
  const sandhi = M.sandhi.length
    ? `<p class="warn">${t("Both of you change your main period within a year of each other around {when}. Tradition calls this Dasha Sandhi: plan big changes calmly then.", { when: M.sandhi.map((s) => day(s.bride)).join(", ") })}</p>`
    : `<p class="muted">${t("Your main periods do not change at the same time in the next 20 years (no Dasha Sandhi).")}</p>`;
  return `<div class="card"><h2>${t("Your next ten years together")}</h2>
    <p class="muted">${t("Each partner's running period in the middle of the year.")}</p>
    ${table([t("Year"), who("bride", "Bride"), who("groom", "Groom"), t("Together")], M.timeline.map((r) => tr([`<b>${r.year}</b>`, cell(r, "bride"), cell(r, "groom"), badge(r.level)])))}
    ${sandhi}</div>`;
}

function talkList() {
  const order = { care: 0, mixed: 1, good: 2 };
  const questions = [...M.perspectives].sort((a, b) => order[a.level] - order[b.level]).map((p) => `<li>${p.talk}</li>`).join("");
  return `<div class="card"><h2>${t("Questions to discuss before deciding")}</h2>
    <p class="muted">${t("Ordered so that the areas needing care come first.")}</p><ol>${questions}</ol>
    <h3>${t("What no kundli can check")}</h3><ul>
      <li>${t("Whether you both truly want this marriage.")}</li><li>${t("Honesty about health, debts and past commitments.")}</li>
      <li>${t("Kindness and respect, especially during disagreements.")}</li></ul></div>`;
}
