"use strict";
// Plain-language layer for people who have never read a kundli. Uses helpers from app.js.

const PLANET_MEANS = {
  Sun: "confidence, father, authority", Moon: "mind, feelings, mother", Mars: "energy, courage, property",
  Mercury: "speech, learning, business", Jupiter: "wisdom, luck, children", Venus: "love, marriage, comforts",
  Saturn: "hard work, patience, delays", Rahu: "ambition, sudden change (a shadow point)",
  Ketu: "letting go, spirituality (a shadow point)",
};
const HOUSE_MEANS = ["You: body and personality", "Money, family, speech", "Courage, brothers and sisters",
  "Home, mother, peace of mind", "Children, study, creativity", "Health, debts, competition",
  "Marriage and partners", "Long life, sudden changes", "Luck, father, higher learning",
  "Career and reputation", "Income and friends", "Spending, foreign places, rest"];
const TONE_MEANS = {
  supportive: "a generally helpful time", mixed: "a time with both gains and effort",
  testing: "a time that asks for patience and care",
};

const INTRO = {
  Charts: "A kundli is a map of where the planets were when you were born. The first chart (D1) is the main one. The others zoom in on one area of life each.",
  Planets: "Where each planet was: which sign (one of 12), which star group (nakshatra) and which house (area of life).",
  Panchang: "The Hindu calendar details of your birth moment. Families often ask for these at naming ceremonies, pujas and weddings.",
  "Life reading": "Your personality and your life split into planet periods. Open a period to see its smaller parts.",
  Dashas: "A dasha is a stretch of life ruled by one planet. There is a main period, a sub-period inside it, and a smaller one inside that. The highlighted one is running now.",
  "Yogas & doshas": "A yoga is a planet combination read as a gift. A dosha is one read as a caution. Most charts have some of both, so one item on its own means little.",
  Strength: "Scores for how strong each planet and sign is. In Ashtakavarga, about 28 points is average. In Shadbala, a ratio of 1.00 or more means the planet is strong enough.",
  Transits: "Where the planets are today, compared with your birth chart. This changes over time.",
};
const intro = (name) => INTRO[name] ? `<p class="explain"><b>${t("What is this?")}</b> ${t(INTRO[name])}</p>` : "";

function startPanel() {
  const [asc, moon, , sun] = K.reading.nature;
  const maha = K.reading.history.find((h) => h.state === "current");
  const sub = maha && maha.sub.find((s) => s.state === "current");
  const sade = K.saturn.find((s) => isNow(s));
  const nextSade = K.saturn.find((s) => s.type === "Sade Sati" && s.start > K.transit.date);
  const manglik = K.doshas[0];
  const good = K.yogas.filter((y) => y.kind === "good").length;
  const first = K.ascendant.sign;

  const areas = [["Self and health", 1], ["Money and family", 2], ["Home and mother", 4], ["Study and children", 5],
    ["Marriage", 7], ["Luck and father", 9], ["Career", 10], ["Income and gains", 11]].map(([label, h]) => {
    const pts = K.ashtakavarga.sarva[(first + h - 1) % 12];
    const [word, cls] = pts >= 30 ? ["Strong", "good"] : pts >= 25 ? ["Average", "neutral"] : ["Needs more effort", "hard"];
    return fact(t(label), `${tag(t(word), cls)}<br><small>${t("{n} points (28 is average)", { n: pts })}</small>`);
  }).join("");

  const now = maha && sub ? `<p>${t("You are in the <b>{maha}</b> main period (until {end}), and inside it the <b>{sub}</b> sub-period (until {subend}).", { maha: t(maha.lord), end: day(maha.end), sub: t(sub.lord), subend: day(sub.end) })}</p>
    <p>${t("{planet} stands for {means}. For your chart the main period reads as {tone}, and the current sub-period as {subtone}, with a focus on {themes}.", { planet: t(maha.lord), means: t(PLANET_MEANS[maha.lord]), tone: t(TONE_MEANS[maha.tone]), subtone: t(TONE_MEANS[sub.tone]), themes: sub.themes })}</p>`
    : `<p>${t("No current period could be shown for this birth date.")}</p>`;

  const manglikText = t(manglik.present ? "Yes, by this count." : "No.") + " " + t("It means Mars sits in a spot linked with friction in marriage.") + " " +
    t(manglik.notes.length ? "It is very common, and your chart has a condition that traditionally softens it (see Yogas & doshas)." : "It is very common.");
  const sadeText = sade && sade.type === "Sade Sati"
    ? t("Yes, until {date} for this phase. It is about seven and a half years of Saturn near your Moon, read as a time of responsibility and slow progress, not only bad luck.", { date: day(sade.end) })
    : t("No.") + (nextSade ? " " + t("The next one begins around {date}.", { date: day(nextSade.start) }) : "");

  return `<h2>${t("Start here: your kundli in plain words")}</h2>
    <h3>${t("Who you are")}</h3>
    <p><b>${t("How you come across")}</b> ${t("(your Lagna, the sign rising in the east at birth):")} ${asc.text}</p>
    <p><b>${t("How you feel inside")}</b> ${t("(your Rashi, the Moon's sign):")} ${moon.plain}</p>
    <p><b>${t("What drives you")}</b> ${t("(the Sun's sign):")} ${sun.plain}</p>
    <p class="muted">${t('Indian astrology uses the star-based zodiac, so your sign here is often one before the "Western" sign you know.')}</p>
    <h3>${t("What is going on now")}</h3>${now}
    <h3>${t("Areas of life at a glance")}</h3><div class="facts">${areas}</div>
    <p class="muted">${t("Based only on the Ashtakavarga points of the house for each area. It is one indicator among many.")}</p>
    <h3>${t("Questions people usually ask")}</h3>
    <p><b>${t("Am I Manglik?")}</b> ${manglikText}</p>
    <p><b>${t("Is Sade Sati running?")}</b> ${sadeText}</p>
    <p><b>${t("Do I have good combinations?")}</b> ${good ? t("Yes, {n} favourable yoga(s). See Yogas & doshas.", { n: good }) : t("None of those checked here, which is normal.")}</p>
    <p class="explain">${t("These are traditional beliefs, not predictions that are sure to happen. Please don't make health, money or marriage decisions from them alone.")}</p>`;
}

function howToRead() {
  const rows = K.houses.map((h) => tr([`<b>${h.house}</b>`, t(HOUSE_MEANS[h.house - 1]), t(h.sign), list(h.occupants) || "—"]));
  return `<details class="period"><summary><b>${t("How do I read these charts?")}</b></summary>
    <p><b>${t("North Indian style:")}</b> ${t("the top middle diamond is always house 1 (you). Count houses anti-clockwise from there. The small number is the sign: 1 Aries, 2 Taurus, and so on to 12 Pisces.")}</p>
    <p><b>${t("South Indian style:")}</b> ${t('each box is always the same sign. "Asc" marks house 1; count clockwise from it.')}</p>
    <p><b>${t("Short names:")}</b> ${t("Su Sun, Mo Moon, Ma Mars, Me Mercury, Ju Jupiter, Ve Venus, Sa Saturn, Ra Rahu, Ke Ketu. A small ᴿ means the planet appeared to move backwards (retrograde).")}</p>
    <h3>${t("Your 12 houses")}</h3>${table(head(["House", "What it covers", "Sign", "Planets there"]), rows)}</details>`;
}

const GLOSSARY = [
  ["Lagna (Ascendant)", "The sign rising on the eastern horizon when you were born. It becomes house 1."],
  ["Rashi", "A zodiac sign. 'My rashi' usually means the sign the Moon was in."],
  ["Nakshatra and pada", "The sky is also split into 27 star groups. Each has four quarters, called padas."],
  ["House (Bhava)", "One of 12 areas of life."],
  ["Graha", "Planet. Here it includes the Sun, Moon and the two shadow points Rahu and Ketu."],
  ["Dasha", "A period of life ruled by one planet."],
  ["Gochar (Transit)", "Where planets are now."],
  ["Navamsha (D9)", "The second most important chart, read for marriage and inner strength."],
  ["Exalted / Debilitated", "A planet in its strongest sign / its weakest sign."],
  ["Combust", "So close to the Sun that its effect is thought to be hidden."],
  ["Ayanamsa", "The correction that turns Western sky positions into the star-based ones used in India."],
  ["Ashtakavarga", "A point score for each sign."],
  ["Shadbala", "A six-part strength score for each planet."],
];
function glossaryPanel() {
  return `<h2>${t("Words explained")}</h2>${GLOSSARY.map(([w, m]) => `<h3>${t(w)}</h3><p>${t(m)}</p>`).join("")}
    <h2>${t("What each planet stands for")}</h2>${table(head(["Planet", "Linked with"]), Object.entries(PLANET_MEANS).map(([p, m]) => tr([`<b>${t(p)}</b>`, t(m)])))}`;
}

/* ---------- matching ---------- */
const KOOTA_PLAIN = {
  Varna: ["Do your basic attitudes fit?", "outlook and values"],
  Vashya: ["Will you listen to each other?", "give and take between you"],
  Tara: ["Is the pairing good for well-being?", "health and good fortune together"],
  Yoni: ["Physical and intimate comfort", "physical closeness"],
  "Graha Maitri": ["Can you be friends and think alike?", "friendship and understanding"],
  Gana: ["Do your temperaments suit?", "temper and everyday behaviour"],
  Bhakoot: ["Will love and family life grow?", "emotional bond and family money"],
  Nadi: ["Health and children", "health and children"],
};

function matchSummary() {
  const share = (k) => k.points / k.max;
  const strong = M.kootas.filter((k) => share(k) >= 0.75);
  const weak = M.kootas.filter((k) => share(k) < 0.5);
  const line = (k) => `<li><b>${t(KOOTA_PLAIN[k.name][1])}</b> (${t("{name}: {points} of {max}", { name: t(k.name), points: k.points, max: k.max })})${k.cancellations.length ? " " + t("— a traditional exception applies") : ""}</li>`;
  const headline = t(M.total >= 25 ? "By tradition this is a good match." : M.total >= 18 ? "By tradition this match is acceptable, with some points to talk about." : "By tradition this score is low.");
  const serious = M.kootas.filter((k) => ["Nadi", "Bhakoot"].includes(k.name) && !k.points && !k.cancellations.length).map((k) => t(k.name));
  return `<div class="card"><h2>${t("In plain words")}</h2>
    <p><b>${headline}</b> ${t("You matched {n} of 36 points; 18 is the usual minimum.", { n: M.total })}</p>
    <div class="meter"><span style="width:${M.total / 36 * 100}%"></span><i></i></div>
    ${serious.length ? `<p class="warn">${t("Families usually ask an astrologer to look closer at <b>{doshas} dosha</b>, even when the total is high.", { doshas: serious.join(` ${t("and")} `) })}</p>` : ""}
    ${strong.length ? `<h3>${t("Where you fit well")}</h3><ul>${strong.map(line).join("")}</ul>` : ""}
    ${weak.length ? `<h3>${t("Worth talking about")}</h3><ul>${weak.map(line).join("")}</ul>` : ""}
    <p class="muted">${t("Many happy couples score low and some high scorers struggle. Talk about values, family, money and children directly; this score cannot do that for you.")}</p></div>`;
}
