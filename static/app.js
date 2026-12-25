"use strict";
// Nothing here uses localStorage, cookies or any outside service.
const $ = (s) => document.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"];
const ABBR = { Sun: "Su", Moon: "Mo", Mars: "Ma", Mercury: "Me", Jupiter: "Ju", Venus: "Ve", Saturn: "Sa", Rahu: "Ra", Ketu: "Ke" };
const SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"];
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const day = (iso) => { const [y, m, d] = iso.slice(0, 10).split("-"); return `${+d} ${t(MONTHS[m - 1])} ${y}`; };
const list = (items) => items.map((x) => t(x)).join(", ");
const shortSign = (s) => (LANG === "hi" ? t(s) : s.slice(0, 3));
const words = (text) => text.split(" ").map((w) => t(w)).join(" ");
const moment = (iso) => iso ? `${day(iso)}, ${iso.slice(11, 16)}` : "—";

async function post(url, body) {
  const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : t("Please check the values entered."));
  return data;
}

/* ---------- forms ---------- */
function setupPerson(box) {
  box.append($("#person-fields").content.cloneNode(true));
  if (!box.hasAttribute("data-gender")) box.querySelector(".gender").remove();
  const q = (sel) => box.querySelector(sel);
  const field = (name) => q(`[name=${name}]`);
  const place = q(".place"), list = q(".suggestions");
  let matches = [], active = -1, timer, seq = 0;

  const choose = (p) => {
    place.value = p.label;
    field("lat").value = p.lat;
    field("lon").value = p.lon;
    field("timezone").value = p.timezone;
    q(".placeinfo").dataset.set = "1";
    q(".placeinfo").textContent = `${(+p.lat).toFixed(4)}°, ${(+p.lon).toFixed(4)}° · ${p.timezone}`;
    list.hidden = true;
  };
  const drawList = () => {
    list.innerHTML = matches.map((p, i) => `<li data-i="${i}" class="${i === active ? "on" : ""}">${esc(p.label)}</li>`).join("");
    list.hidden = !matches.length;
  };
  place.addEventListener("input", () => {
    field("lat").value = field("lon").value = field("timezone").value = "";
    clearTimeout(timer);
    timer = setTimeout(async () => {
      const mine = ++seq;
      const found = place.value.trim().length < 2 ? [] : await post("/api/places", { q: place.value });
      if (mine !== seq) return;
      matches = found; active = 0; drawList();
    }, 200);
  });
  place.addEventListener("keydown", (e) => {
    if (list.hidden) return;
    if (e.key === "ArrowDown") active = (active + 1) % matches.length;
    else if (e.key === "ArrowUp") active = (active + matches.length - 1) % matches.length;
    else if (e.key === "Enter") { e.preventDefault(); choose(matches[active]); return; }
    else if (e.key === "Escape") { list.hidden = true; return; }
    else return;
    e.preventDefault(); drawList();
  });
  list.addEventListener("mousedown", (e) => { const li = e.target.closest("li"); if (li) { e.preventDefault(); choose(matches[li.dataset.i]); } });
  place.addEventListener("blur", () => { list.hidden = true; });
}
document.querySelectorAll(".person").forEach(setupPerson);
document.querySelectorAll(".settings").forEach((s) => s.append($("#setting-fields").content.cloneNode(true)));

function readPerson(box, who) {
  const f = Object.fromEntries([...box.querySelectorAll("[name]")].map((el) => [el.name, el.value]));
  if (f.lat === "" || f.lon === "") throw new Error(who + t("Choose a place from the list, or enter latitude and longitude."));
  return { ...f, lat: +f.lat, lon: +f.lon, timezone: f.timezone || null, utc_offset: f.utc_offset === "" ? null : +f.utc_offset };
}
const readSettings = (form) => ({ ayanamsa: form.querySelector("[name=ayanamsa]").value, node: form.querySelector("[name=node]").value });

function onSubmit(form, run) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const err = form.querySelector(".error"), btn = form.querySelector("button[type=submit]"), node = btn.firstChild;
    // Edit the existing text node so the language switch still knows its English original.
    const label = node.textContent;
    err.hidden = true; btn.disabled = true; node.textContent = t("Calculating…");
    try {
      await run(form);
    } catch (ex) {
      err.textContent = ex.message; err.hidden = false;
    } finally {
      btn.disabled = false; node.textContent = label;
    }
  });
}
let lastSingle, lastMatch, tab = 0;
onSubmit($("#form"), async (form) => {
  lastSingle = { ...readPerson(form.querySelector(".person"), ""), ...readSettings(form) };
  tab = 0;
  render(await post("/api/kundli", { ...lastSingle, lang: LANG }));
  $("#result").scrollIntoView({ behavior: "smooth" });
});
onSubmit($("#matchform"), async (form) => {
  const person = (role, label) => readPerson(form.querySelector(`[data-role=${role}]`), `${t(label)}: `);
  lastMatch = { bride: person("bride", "Bride"), groom: person("groom", "Groom"), ...readSettings(form) };
  renderMatch(await post("/api/match", { ...lastMatch, lang: LANG }));
  $("#matchresult").scrollIntoView({ behavior: "smooth" });
});
async function setLanguage(lang) {
  LANG = lang;
  history.replaceState(null, "", lang === "hi" ? "#hi" : location.pathname);
  document.querySelectorAll(".error").forEach((el) => { el.hidden = true; });
  translateStatic();
  // The readings are written by the server, so fetch any open result again.
  if (lastSingle) render(await post("/api/kundli", { ...lastSingle, lang }));
  if (lastMatch) renderMatch(await post("/api/match", { ...lastMatch, lang }));
}
document.querySelector(".lang").addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (b) setLanguage(b.dataset.lang);
});
fetch("/static/hi.json").then((r) => r.json()).then((d) => { HI = d; translateStatic(); });
document.querySelector(".modes").addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  document.querySelectorAll(".modes button").forEach((x) => x.classList.toggle("on", x === b));
  $("#single").hidden = b.dataset.mode !== "single";
  $("#match").hidden = b.dataset.mode !== "match";
});

/* ---------- charts ---------- */
// marks: {signIndex: [labels]} ; asc: sign index of the first house
function northChart(asc, marks) {
  const body = [[200, 92], [100, 38], [40, 100], [100, 200], [40, 300], [100, 366], [200, 310], [300, 366], [360, 300], [300, 200], [360, 100], [300, 38]];
  const num = [[200, 180], [100, 82], [82, 104], [180, 204], [82, 304], [100, 328], [200, 228], [300, 328], [318, 304], [220, 204], [318, 104], [300, 82]];
  const wrap = [3, 3, 2, 3, 2, 3, 3, 3, 2, 3, 2, 3];
  let out = `<rect class="frame" x="2" y="2" width="396" height="396"/><path class="line" d="M2 2L398 398M398 2L2 398M200 2L398 200L200 398L2 200Z"/>`;
  for (let h = 0; h < 12; h++) {
    const sign = (asc + h) % 12, items = marks[sign] || [], [x, y] = body[h];
    out += `<text class="sn" x="${num[h][0]}" y="${num[h][1]}">${sign + 1}</text>`;
    const rows = [];
    for (let i = 0; i < items.length; i += wrap[h]) rows.push(items.slice(i, i + wrap[h]).join(" "));
    rows.forEach((r, i) => { out += `<text x="${x}" y="${y + (i - (rows.length - 1) / 2) * 15 + 4}">${r}</text>`; });
  }
  return `<svg viewBox="0 0 400 400" role="img">${out}</svg>`;
}
function southChart(asc, marks, title) {
  const cell = [[1, 0], [2, 0], [3, 0], [3, 1], [3, 2], [3, 3], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1], [0, 0]];
  let out = "";
  cell.forEach(([cx, cy], sign) => {
    const x = cx * 99 + 2, y = cy * 99 + 2;
    out += `<rect class="frame" x="${x}" y="${y}" width="99" height="99"/><text class="sn" x="${x + 49}" y="${y + 14}">${shortSign(SIGNS[sign])}</text>`;
    const items = [...(sign === asc ? [`<tspan class="asc">${t("Asc")}</tspan>`] : []), ...(marks[sign] || [])];
    for (let i = 0, row = 0; i < items.length; i += 3, row++) out += `<text x="${x + 49}" y="${y + 36 + row * 17}">${items.slice(i, i + 3).join(" ")}</text>`;
  });
  return `<svg viewBox="0 0 400 400" role="img">${out}<text x="200" y="205">${esc(title)}</text></svg>`;
}
function marksFrom(signs, retro) {
  const marks = {};
  for (const [p, s] of Object.entries(signs)) (marks[s] ||= []).push(t(ABBR[p]) + (retro[p] ? t("ᴿ") : ""));
  return marks;
}

/* ---------- rendering ---------- */
let style = "north", K;

const table = (head, rows) => `<div class="scroll"><table><thead><tr>${head.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table></div>`;
const tr = (cells, cls = "") => `<tr class="${cls}">${cells.map((c) => `<td>${c}</td>`).join("")}</tr>`;
const fact = (k, v) => `<div class="fact"><span>${k}</span><b>${v}</b></div>`;
const tag = (text, cls) => `<span class="tag ${cls}">${text}</span>`;
const isNow = (p) => { const n = K.transit.date.slice(0, 16); return p.start <= n && n < p.end; };

function chartCard(title, about, asc, signs, retro = {}, byHouse = false) {
  const marks = marksFrom(signs, retro);
  return `<div class="chart"><h3>${title}</h3><p>${about}</p>${style === "north" || byHouse ? northChart(asc, marks) : southChart(asc, marks, title.split(" · ")[0])}</div>`;
}

function chartsPanel() {
  const retro = Object.fromEntries(K.planets.map((p) => [p.name, p.retro]));
  const d1 = K.charts[0], moon = d1.planets.Moon, asc = d1.asc;
  // Chalit: put each planet in the sign-slot of the bhava it falls in.
  const chalit = Object.fromEntries(Object.entries(K.chalit).map(([p, h]) => [p, (asc + h - 1) % 12]));
  const tRetro = Object.fromEntries(K.transit.rows.map((r) => [r.name, r.retro]));
  return `<div class="toolbar"><button data-style="north" class="${style === "north" ? "on" : ""}">${t("North Indian")}</button>
    <button data-style="south" class="${style === "south" ? "on" : ""}">${t("South Indian")}</button></div>
    ${howToRead()}<h2>${t("Main charts")}</h2><div class="charts">
    ${chartCard(`D1 · ${t("Rashi (Lagna Kundli)")}`, t("The birth chart, whole-sign houses"), asc, d1.planets, retro)}
    ${chartCard(`D9 · ${t("Navamsha")}`, t("Marriage, dharma, inner strength"), K.charts[5].asc, K.charts[5].planets, retro)}
    ${chartCard(t("Chandra Kundli"), t("Houses counted from the Moon"), moon, d1.planets, retro)}
    ${chartCard(t("Bhava Chalit"), t("Planets by Sripati house; always shown in North Indian form"), asc, chalit, retro, true)}
    ${chartCard(t("Gochar · Transits"), t("Planets on {date} over your ascendant", { date: day(K.transit.date) }), asc, K.transit.planets, tRetro)}
    </div><h2 style="margin-top:28px">${t("All divisional charts (Shodashavarga)")}</h2><div class="charts">
    ${K.charts.map((c) => chartCard(`${c.id} · ${t(c.name)}`, t(c.about), c.asc, c.planets, retro)).join("")}</div>`;
}

const head = (cells) => cells.map((c) => t(c));
const h2 = (text, gap) => `<h2${gap ? ' style="margin-top:24px"' : ""}>${t(text)}</h2>`;

function planetsPanel() {
  const a = K.ascendant;
  const rows = [tr([`<b>${t("Ascendant")}</b>`, t(a.sign_name), a.degree, t(a.nakshatra), a.pada, t(a.nakshatra_lord), 1, 1, "", ""])]
    .concat(K.planets.map((p) => tr([`<b>${t(p.name)}</b>${p.retro ? " " + t("(R)") : ""}${p.combust ? ` <small>${t("combust")}</small>` : ""}`,
      t(p.sign_name), p.degree, t(p.nakshatra), p.pada, t(p.nakshatra_lord), p.house, p.bhava, p.dignity ? t(p.dignity) : "—", t(p.navamsha)])));
  return `${h2("Planetary positions")}${table(head(["Body", "Sign", "Degree", "Nakshatra", "Pada", "Star lord", "House", "Chalit", "Dignity", "Navamsha"]), rows)}
  ${h2("Houses", true)}${table(head(["House", "Sign", "Lord", "Planets", "Bhava madhya"]),
    K.houses.map((h) => tr([h.house, t(h.sign), t(h.lord), list(h.occupants) || "—", words(h.madhya)])))}
  ${h2("Special lagnas and upagrahas", true)}${table(head(["Point", "Sign", "Degree", "Nakshatra", "Pada"]),
    K.special_points.map((p) => tr([t(p.name), t(p.sign_name), p.degree, t(p.nakshatra), p.pada])))}
  ${h2("Jaimini karakas and arudhas", true)}<div class="facts">
  ${K.jaimini.karakas.map((k) => fact(t(k.karaka), t(k.planet))).join("")}</div><h3>${t("Arudha padas")}</h3><div class="facts">
  ${K.jaimini.arudhas.map((x) => fact(t(x.label), t(x.sign))).join("")}</div>`;
}

function panchangPanel() {
  const p = K.panchang, v = K.avakhada;
  const until = (name, end) => `${name}<br><small>${t("until {time}", { time: moment(end) })}</small>`;
  return `${h2("Panchang at birth")}<div class="facts">
    ${fact(t("Vara (sunrise to sunrise)"), `${t(p.vara)} · ${t(p.vara_lord)}`)}
    ${fact(t("Tithi"), until(words(p.tithi), p.tithi_ends))}
    ${fact(t("Nakshatra"), until(t("{star}, pada {pada}", { star: t(p.nakshatra), pada: p.nakshatra_pada }), p.nakshatra_ends))}
    ${fact(t("Yoga"), until(t(p.yoga), p.yoga_ends))}
    ${fact(t("Karana"), until(t(p.karana), p.karana_ends))}
    ${fact(t("Sunrise"), moment(p.sunrise))}${fact(t("Sunset"), moment(p.sunset))}
  </div>${h2("Avakhada chakra", true)}<div class="facts">
    ${fact(t("Varna"), t(v.varna))}${fact(t("Vashya"), t(v.vashya))}${fact(t("Yoni"), t(v.yoni))}${fact(t("Gana"), t(v.gana))}
    ${fact(t("Nadi"), t(v.nadi))}${fact(t("Tatva (element)"), t(v.tatva))}${fact(t("Name syllable"), t(v.name_syllable))}
    ${fact(t("Gandmool nakshatra"), t(v.gandmool ? "Yes" : "No"))}
  </div>`;
}

function periodBlock(p, label, inner) {
  const now = isNow(p);
  return `<details class="period ${now ? "now" : ""}" ${now ? "open" : ""}><summary><b>${label}</b> · ${day(p.start)} – ${day(p.end)}${now ? tag(t("now"), "current") : ""}</summary>${inner}</details>`;
}
function dashaPanel() {
  const v = K.vimshottari;
  const praty = (a) => table(head(["Pratyantardasha", "From", "To"]), a.sub.map((s) => tr([t(s.lord), day(s.start), day(s.end)], isNow(s) ? "hl" : "")));
  return `${h2("Vimshottari Dasha")}<p class="muted">${t("Balance at birth: {lord} {years} years. Year length 365.25 days. Open a period for its sub-periods.", { lord: t(v.balance_lord), years: v.balance_years.toFixed(2) })}</p>
    ${v.periods.map((m) => periodBlock(m, t("{lord} Mahadasha", { lord: t(m.lord) }), m.sub.map((a) => periodBlock(a, `${t(m.lord)} – ${t(a.lord)}`, praty(a))).join(""))).join("")}
    ${h2("Yogini Dasha", true)}${table(head(["Yogini", "Lord", "From", "To"]), K.yogini.map((y) => tr([t(y.yogini), t(y.lord), day(y.start), day(y.end)], isNow(y) ? "hl" : "")))}`;
}

function strengthPanel() {
  const a = K.ashtakavarga;
  const signHead = ["", ...SIGNS.map(shortSign), t("Total")];
  const line = (label, pts) => tr([`<b>${label}</b>`, ...pts, pts.reduce((x, y) => x + y, 0)]);
  let out = `${h2("Ashtakavarga")}${table(signHead, [...SEVEN.map((p) => line(t(p), a.bhinna[p])), line(t("Sarva (SAV)"), a.sarva)])}
    <p class="muted">${t("A sign with 28 or more in SAV is considered strong for transits.")}</p>`;
  if (!K.shadbala) return out + `<p class="warn">${t("Shadbala needs a sunrise, which does not occur for this place and date.")}</p>`;
  const rows = [["Uccha", "uccha"], ["Saptavargaja", "saptavargaja"], ["Oja-Yugma", "ojayugma"], ["Kendradi", "kendradi"], ["Drekkana", "drekkana"],
    ["Sthana bala", "sthana", 1], ["Dig bala", "dig", 1], ["Natonnata", "natonnata"], ["Paksha", "paksha"], ["Tribhaga", "tribhaga"], ["Year lord", "abda"],
    ["Month lord", "masa"], ["Weekday lord", "vara"], ["Hora lord", "hora"], ["Ayana", "ayana"], ["Yuddha", "yuddha"], ["Kala bala", "kala", 1],
    ["Cheshta bala", "cheshta", 1], ["Naisargika bala", "naisargika", 1], ["Drik bala", "drik", 1], ["Total (virupas)", "total", 1]];
  const max = Math.max(...SEVEN.map((p) => K.shadbala[p].ratio));
  return out + `${h2("Shadbala", true)}
    ${table([...head(["Planet", "Rupas", "Required", "Ratio"]), ""], SEVEN.map((p) => { const s = K.shadbala[p];
      return tr([`<b>${t(p)}</b>`, s.rupas.toFixed(2), s.required.toFixed(1), s.ratio.toFixed(2), `<span class="bar" style="width:${Math.max(0, s.ratio / max * 160)}px"></span>`]); }))}
    <h3>${t("Components (virupas)")}</h3>${table([t("Component"), ...head(SEVEN)], rows.map(([l, k, strong]) => tr([strong ? `<b>${t(l)}</b>` : t(l), ...SEVEN.map((p) => K.shadbala[p][k].toFixed(1))])))}
    <p class="muted">${t("B.V. Raman / BPHS method. Software packages differ slightly in Shadbala conventions.")}</p>`;
}

function yogaPanel() {
  const note = (n) => `<p class="muted">${t("Note:")} ${n}</p>`;
  return `${h2("Doshas")}${K.doshas.map((d) => `<h3>${t(d.name)}${tag(t(d.present ? "Present" : "Absent"), d.present ? "hard" : "good")}</h3><p>${d.detail}</p>${d.notes.map(note).join("")}`).join("")}
    ${h2("Yogas")}${K.yogas.map((y) => `<h3>${y.name}${tag(t(y.kind === "good" ? "favourable" : y.kind === "hard" ? "challenging" : "mixed"), y.kind)}</h3><p>${y.why} <span class="muted">${y.meaning}</span></p>`).join("") || `<p>${t("None of the yogas checked are formed.")}</p>`}
    ${h2("Sade Sati and Dhaiya")}<p class="muted">${t("Saturn's actual sign changes, including retrograde re-entries.")}</p>
    ${table(head(["Type", "Phase", "Saturn in", "From", "To"]), K.saturn.map((s) => tr([t(s.type), t(s.phase), t(s.sign), day(s.start), day(s.end)], isNow(s) ? "hl" : "")))}`;
}

function transitPanel() {
  return `${h2("Current transits")}<p class="muted">${t("Positions on {time} (birthplace time).", { time: moment(K.transit.date) })}</p>
  ${table(head(["Planet", "Sign", "Degree", "Nakshatra", "House from Lagna", "House from Moon", "Own BAV points"]),
    K.transit.rows.map((r) => tr([`<b>${t(r.name)}</b>${r.retro ? " " + t("(R)") : ""}`, t(r.sign_name), r.degree, t(r.nakshatra), r.from_lagna, r.from_moon, r.bindus ?? "—"])))}`;
}

function readingPanel() {
  const r = K.reading;
  const items = (xs) => xs.map((x) => `<h3>${x.title}</h3><p>${x.text}</p>`).join("");
  return `${h2("Your nature")}${items(r.nature)}
    ${h2("Life periods: past, present and ahead", true)}
    <p class="muted">${t("The dates are calculated. The themes are what tradition associates with each period; compare them with what you remember.")}</p>
    ${r.history.map((h) => `<details class="period ${h.state === "current" ? "now" : ""}" ${h.state === "current" ? "open" : ""}>
      <summary><b>${t("{lord} period", { lord: t(h.lord) })}</b> · ${t("age {ages}", { ages: h.ages })} · ${day(h.start)} – ${day(h.end)}${tag(t(h.state), h.state === "current" ? "current" : "neutral")}${tag(t(h.tone), h.tone)}</summary>
      <p>${h.text}</p>${table(head(["Sub-period", "From", "To", "Tone", "Themes added"]), h.sub.map((s) => tr([`<b>${t(s.lord)}</b>`, day(s.start), day(s.end), tag(t(s.tone), s.tone), s.themes], s.state === "current" ? "hl" : "")))}
    </details>`).join("")}
    ${h2("Planets in your houses", true)}${items(r.placements)}`;
}

const TABS = [["Start here", startPanel], ["Charts", chartsPanel], ["Life areas", areasPanel], ["Life reading", readingPanel], ["Planets", planetsPanel], ["Panchang", panchangPanel],
  ["Dashas", dashaPanel], ["Yogas & doshas", yogaPanel], ["Strength", strengthPanel], ["Transits", transitPanel], ["Words explained", glossaryPanel]];

function show(i) {
  tab = i;
  document.querySelectorAll("#tabs [data-tab]").forEach((b) => b.classList.toggle("on", +b.dataset.tab === i));
  document.querySelectorAll(".panel").forEach((p, j) => { p.hidden = i !== j; });
}

function render(data) {
  K = data;
  const i = K.input, m = K.meta, moonP = K.planets[1];
  const off = m.utc_offset, mins = Math.round(Math.abs(off) * 60);
  const offset = `${off < 0 ? "−" : "+"}${Math.floor(mins / 60)}:${String(mins % 60).padStart(2, "0")}`;
  const now = K.vimshottari.periods.find(isNow), antar = now && now.sub.find(isNow);
  const lim = (v) => v === null ? t("over 6 h") : v < 1 ? t("under 1 min") : t("{n} min", { n: Math.floor(v) });
  $("#summary").innerHTML = `<h2>${esc(i.name) || t("Birth chart")}</h2>
    <p>${t("{date} at {time}", { date: day(i.date), time: esc(i.time) })} · ${esc(i.place) || `${i.lat}, ${i.lon}`} · ${esc(i.timezone)} (UTC${offset})</p>
    ${K.warnings.map((w) => `<p class="warn">${esc(w)}</p>`).join("")}
    <div class="facts">${fact(t("Lagna (ascendant)"), `${t(K.ascendant.sign_name)} ${K.ascendant.degree}`)}
    ${fact(t("Rashi (Moon sign)"), t(moonP.sign_name))}${fact(t("Nakshatra"), t("{star}, pada {pada}", { star: t(moonP.nakshatra), pada: moonP.pada }))}
    ${fact(t("Sun sign (sidereal)"), t(K.planets[0].sign_name))}${fact(t("Current dasha"), now ? `${t(now.lord)}${antar ? " – " + t(antar.lord) : ""}` : "—")}
    ${fact(t(m.ayanamsa), `${m.ayanamsa_value}<br><small>${t(m.node)} · ${m.utc}</small>`)}</div>
    <details><summary>${t("How sensitive is this chart to the birth time?")}</summary>
    ${table(["", t("Sign"), t("Changes if born earlier by"), t("or later by")], K.stability.map((s) => tr([t(s.label), t(s.sign), lim(s.earlier_min), lim(s.later_min)])))}
    </details>`;
  $("#tabs").innerHTML = TABS.map(([n], j) => `<button type="button" data-tab="${j}">${t(n)}</button>`).join("") + `<button type="button" id="print">${t("Print / PDF")}</button>`;
  $("#panels").innerHTML = TABS.map(([n, fn]) => `<div class="panel card" data-name="${n}">${intro(n)}${fn()}</div>`).join("");
  $("#result").hidden = false;
  show(tab);
}

$("#result").addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.tab !== undefined) show(+b.dataset.tab);
  else if (b.dataset.style) { style = b.dataset.style; $("#panels [data-name=Charts]").innerHTML = intro("Charts") + chartsPanel(); }
  else if (b.id === "print") window.print();
});

/* ---------- Kundli Milan ---------- */
let M;
function renderMatch(data) {
  if (data) M = data;
  const roles = [["bride", "Bride"], ["groom", "Groom"]];
  const who = (role, label) => esc(M[role].name) || t(label);
  const points = (n) => Number.isInteger(n) ? n : n.toFixed(1);
  const person = ([role, label]) => {
    const p = M[role];
    return `<div class="card"><h2>${who(role, label)}</h2><p>${t(label)} · ${t("{date} at {time}", { date: day(p.date), time: esc(p.time) })} · ${esc(p.place)}</p>
      ${p.warnings.map((w) => `<p class="warn">${esc(w)}</p>`).join("")}
      <div class="facts">${fact(t("Moon sign"), t(p.moon_sign))}${fact(t("Nakshatra"), t("{star}, pada {pada}", { star: t(p.nakshatra), pada: p.pada }))}${fact(t("Lagna"), t(p.lagna))}</div></div>`;
  };
  const kootaRows = M.kootas.map((k) => tr([`<b>${t(k.name)}</b><br><small>${t(KOOTA_PLAIN[k.name][0])}</small><br><small class="meaning">${k.meaning}</small>`, t(k.bride), t(k.groom),
    `<b>${points(k.points)}</b> / ${k.max}`,
    k.points === 0 ? tag(t(k.cancellations.length ? "dosha, with exception" : "dosha"), k.cancellations.length ? "neutral" : "hard") : ""]));
  const exceptions = M.kootas.filter((k) => k.cancellations.length)
    .map((k) => `<p class="warn"><b>${t("{name} exception:", { name: t(k.name) })}</b> ${k.cancellations.join(" ")} ${t("Tradition treats the dosha as reduced or cancelled; the score above is unchanged.")}</p>`).join("");
  const manglik = roles.map(([role, label]) => `<h3>${who(role, label)}${tag(t(M.manglik[role].present ? "Manglik" : "Not Manglik"), M.manglik[role].present ? "hard" : "good")}</h3>
    <p>${M.manglik[role].detail}</p>${M.manglik[role].notes.map((n) => `<p class="muted">${t("Note:")} ${n}</p>`).join("")}`).join("");
  const charts = [0, 1].map((i) => roles.map(([role, label]) => {
    const c = M[role].charts[i];
    return chartCard(`${c.id} · ${t(c.name)}`, who(role, label), c.asc, c.planets, M[role].retro);
  }).join("")).join("");
  $("#matchresult").innerHTML = `
    <div class="card total"><h2>${t("{points} / {max} gunas", { points: points(M.total), max: M.max })}</h2><p><b>${M.verdict}</b></p><p>${M.manglik.summary}</p></div>
    ${matchSummary()}
    ${overview()}
    <div class="couple">${roles.map(person).join("")}</div>
    ${perspectiveCards()}
    <div class="card"><h2>${t("Ashtakoota Guna Milan")}</h2><p class="explain"><b>${t("What is this?")}</b> ${t("Eight questions, each worth some points, all worked out from where the Moon was at each birth. The higher the total out of 36, the better tradition rates the match.")}</p>${table([t("Koota"), who("bride", "Bride"), who("groom", "Groom"), t("Points"), ""], kootaRows)}${exceptions}</div>
    ${doshaBoard()}
    <div class="card"><h2>${t("Manglik matching")}</h2><p class="explain">${t("Manglik describes where Mars sits. Tradition prefers that both partners have it, or neither does.")}</p><p>${M.manglik.summary}</p>${manglik}</div>
    <div class="card"><h2>${t("Additional checks (not part of the 36)")}</h2>${M.extra.map((x) => `<h3>${t(x.name)}${tag(t(x.good ? "favourable" : "unfavourable"), x.good ? "good" : "hard")}</h3><p>${x.detail}</p>`).join("")}</div>
    ${yearsAhead(who)}
    ${talkList()}
    <div class="card"><div class="toolbar"><button type="button" data-style="north" class="${style === "north" ? "on" : ""}">${t("North Indian")}</button>
      <button type="button" data-style="south" class="${style === "south" ? "on" : ""}">${t("South Indian")}</button>
      <button type="button" data-print>${t("Print / PDF")}</button></div><div class="pairs">${charts}</div></div>
    <p class="muted">${t("Guna Milan is a traditional screening based only on the Moon. It cannot tell you how a relationship will go. Tables differ a little between traditions, especially Vashya.")}</p>`;
  $("#matchresult").hidden = false;
}
$("#matchresult").addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.style) { style = b.dataset.style; renderMatch(); }
  else if (b.hasAttribute("data-print")) window.print();
});

// Open every collapsed section while printing so the report is complete.
window.addEventListener("beforeprint", () => document.querySelectorAll("details:not([open])").forEach((d) => { d.open = true; d.dataset.printed = "1"; }));
window.addEventListener("afterprint", () => document.querySelectorAll("details[data-printed]").forEach((d) => { d.open = false; delete d.dataset.printed; }));
