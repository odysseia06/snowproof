// Fairweather, just enough of it to try the interface: a calm morning, a landing and a storm.
import { Ship } from "./ship.js";
import { Post, TOWNS } from "./post.js";
import * as show from "./ui/show.js";
import { speak, word } from "./words.js";

const LETTERS = [{ town: "hollin", letters: 12, due: 822 }, { town: "carrow", letters: 9, due: 850 }, { town: "brae", letters: 6, due: 835 }];
const FLIGHTS = {
  1: { frame: "morning", now: 808, course: "hollin", ship: { height: 1240, gas: 86, sacks: 8, speed: 9, mast: 6200, due: 14, bearing: 12 } },
  2: { frame: "noon", now: 820, course: "hollin", ship: { height: 1840, gas: 78, sacks: 7, speed: 5, mast: 70, due: 2, bearing: 20, wind: { from: 8, strength: 6 } } },
  3: { frame: "storm", now: 827, course: "brae", letters: LETTERS.slice(1), ship: { height: 1900, climb: -2, gas: 74, sacks: 6, canvas: 1, speed: 11, torn: true, mast: 9400, town: "Saint Brae", due: 8, bearing: -30, wind: { from: 160, strength: 17 } } },
};
const KEYS = { use: "KeyE", ballast: "KeyQ", patch: "KeyF", chart: "KeyM", back: "Escape", left: "KeyA", right: "KeyD", faster: "KeyW", slower: "KeyS" };
const WORDS = { Escape: "Esc" };
const INPUTS = { patch: "patch", "drop-ballast": "ballast", "throw-line": "use", choose: ["left", "right"], "set-course": "use", close: "back" };
const REASONS = { "no-canvas": "No canvas left", "none-left": "No sacks left", "too-fast": "Too fast. Slow to 3 m/s", "not-enough-gas": "Not enough gas" };
const GESTURES = { patch: "hold 4 s", "drop-ballast": "press", "throw-line": "hold 1 s", "set-course": "press" };
const REGIONS = {
  hud: { ladder: ["height"], course: ["post"], danger: ["tear", "sinking"], hands: ["patch", "drop-ballast"], ship: ["wind", "speed", "gas", "ballast"], mooring: ["mast", "throw-line"], messages: ["news"] },
  chart: { sheet: ["map"], owed: ["sack"], weighed: ["town", "set-course"], report: ["weather"], keys: ["choose", "close"] },
};
const drawings = window.DRAWINGS, held = new Set(), $ = (query) => document.querySelector(query);
let larger = 1, ship, post, frame, open = false, staged = false, labels = null;

// The letter printed on the player's own key, where the browser can tell.
navigator.keyboard?.getLayoutMap?.().then((map) => { labels = map; });
const label = (input) => [].concat(input).map((i) => WORDS[KEYS[i]] || labels?.get(KEYS[i])?.toUpperCase() || KEYS[i].replace("Key", "")).join(" ");

function begin(flight) {
  ship = new Ship(structuredClone(flight.ship));
  post = new Post({ now: flight.now, gas: ship.gas, letters: flight.letters || LETTERS, chosen: flight.course });
  Object.assign(post, { course: flight.course, forecast: true });
  look(flight.frame);
}
function look(name) {
  frame = { name, mast: window.MASTS[name], size: [2560, 1080] };
  $("#world").style.backgroundImage = `url(../frames/${name}.webp)`;
}

function place() {
  const k = Math.min(innerWidth / 1920, innerHeight / 1080) * larger, h = innerHeight / k, w = Math.min(innerWidth / k, (h * 16) / 9), left = innerWidth / 2 - (w * k) / 2;
  Object.assign($("#stage").style, { left: `${left}px`, width: `${w}px`, height: `${h}px`, transform: `scale(${k})` });
  if (!frame.mast) return;
  const fit = Math.max(innerWidth / frame.size[0], innerHeight / frame.size[1]), at = frame.mast.map((n, i) => ([innerWidth, innerHeight][i] - frame.size[i] * fit) / 2 + n * frame.size[i] * fit);
  Object.assign($("[data-region=mooring]").style, {
    left: `${Math.min(Math.max((at[0] - left) / k + 46, 40), w - 440)}px`, top: `${Math.min(Math.max(at[1] / k, 130), h - 130)}px` });
}

const before = new Map();
function draw(surface, shown) {
  for (const [region, names] of Object.entries(REGIONS[surface])) {
    const area = $(`#${surface} [data-region=${region}]`);
    for (const name of names) {
      const id = `${surface}.${name}`, given = shown[name], now = given ? JSON.stringify([given, labels?.size]) : "";
      if (before.get(id) === now) continue;
      before.set(id, now);
      area.querySelector(`[data-ui="${id}"]`)?.remove();
      if (!given) continue;
      const says = [].concat(given.says).map(word), state = given.blocked ? "blocked" : given.state || "normal";
      const made = drawings[surface][name]({ ...given, says, text: says.join(" "), state, reason: word(REASONS[given.blocked] || ""), word, key: INPUTS[name] ? label(INPUTS[name]) : "", entry: { gesture: word(GESTURES[name] || "") }, moment: { shows: shown } });
      const node = document.createElement("div");
      Object.assign(node.dataset, { ui: id, state });
      node.className = name;
      typeof made === "string" ? (node.innerHTML = made) : node.append(made);
      const next = names.slice(names.indexOf(name) + 1).map((n) => area.querySelector(`[data-ui="${surface}.${n}"]`)).find(Boolean);
      area.insertBefore(node, next || null);
    }
  }
}
function render() {
  const values = show.hud(ship, !!frame.mast);
  draw("hud", open && staged ? {} : values);
  draw("chart", open ? show.chart(post) : {});
  $("#chart").hidden = !open;
  place();
}

let last = 0;
function loop(at) {
  const seconds = Math.min(0.1, (at - last) / 1000);
  last = at;
  if (!staged) {
    if (!open) {
      if (held.has(KEYS.faster)) ship.speed = Math.min(14, ship.speed + 2 * seconds);
      if (held.has(KEYS.slower)) ship.speed = Math.max(0.6, ship.speed - 2 * seconds);
      held.has(KEYS.patch) ? ship.patch(seconds) : (ship.patching = 0);
      if (!held.has(KEYS.use)) ship.throwing = 0;
      else if (!ship.moored && (ship.throwLine(seconds), ship.moored)) post.letters = post.letters.filter((l) => l.town !== post.course);
    }
    const calm = !ship.cloudIn();
    ship.tick(seconds);
    post.now += seconds / 60;
    if (calm && ship.cloudIn()) open = false; // A new warning closes the chart.
    if (ship.notice) { ship.noticeAge = (ship.noticeAge || 0) + seconds; if (ship.noticeAge > 5) Object.assign(ship, { notice: null, noticeAge: 0 }); }
    $("#world").style.transform = `translate(${Math.sin(at / 2900) * 8}px, ${Math.sin(at / 2100) * 7}px)`;
    render();
  }
  requestAnimationFrame(loop);
}

addEventListener("keydown", (event) => {
  if (event.repeat || staged) return;
  held.add(event.code);
  if (event.code === KEYS.chart) {
    open = !open;
    Object.assign(post, { chosen: post.course, gas: Math.round(ship.gas), ahead: { km: ship.mast / 1000, minutes: Math.round(ship.mast / Math.max(ship.speed, 1) / 60) } });
  }
  else if (open && event.code === KEYS.back) open = false;
  else if (open && event.code === KEYS.left) post.choose(-1);
  else if (open && event.code === KEYS.right) post.choose(1);
  else if (open && event.code === KEYS.use && post.chosen !== post.course && post.setCourse()) {
    const town = TOWNS[post.course], owed = post.letters.find((l) => l.town === post.course);
    // She casts off at the speed the chart counted with, so the postmark and the chart agree.
    Object.assign(ship, { town: town.name, mast: town.km * 1000, speed: (town.km * 1000) / (post.flight(post.course) * 60), due: owed ? owed.due - post.now : null, moored: false });
    open = false;
    held.delete(event.code); // The press that closes the chart must not throw the line.
  } else if (!open && event.code === KEYS.ballast) ship.dropBallast();
  else if (FLIGHTS[event.key]) { open = false; begin(FLIGHTS[event.key]); }
});
addEventListener("keyup", (event) => held.delete(event.code));
addEventListener("blur", () => held.clear());
addEventListener("resize", () => render());

// Snowproof stages its moments here. The state goes into the real rules, and what appears is what the game itself offers.
window.snowproof = {
  async show(name, moment) {
    staged = true;
    $("#title").hidden = true;
    $("#world").style.transform = "";
    open = moment.scenario === "planning";
    const state = structuredClone(moment.state || {}), { scale = 1, words = "" } = moment.with || {};
    larger = scale;
    await speak(words.match(/(\w+)\.json$/)?.[1]);
    before.clear(); // What is on screen may still be in the other language.
    begin(FLIGHTS[1]);
    if (open) {
      Object.assign(post, state, { letters: state.letters || LETTERS, now: 800 });
    } else {
      ship = new Ship();
      for (const step of moment.steps) { // `hold` goes through the rules, like the player's own key.
        const { hold = {}, ...values } = structuredClone(step.state || {});
        Object.assign(ship, values, { events: [] });
        if (hold.use) ship.throwLine(hold.use);
        if (hold.patch) ship.patch(hold.patch);
      }
      look(moment.frame.match(/(\w+)\.webp/)[1]);
      await Object.assign(new Image(), { src: `../frames/${frame.name}.webp` }).decode();
    }
    await document.fonts.ready;
    render();
    await document.fonts.ready;
    await new Promise((go) => requestAnimationFrame(() => requestAnimationFrame(go)));
  },
  hide(off) { $("#stage").style.display = off ? "none" : ""; },
  events: () => ship.events,
};

// The player's settings: ?language=german&size=1.25
const wishes = new URLSearchParams(location.search);
larger = +wishes.get("size") || 1;
await speak(wishes.get("language"));
begin(FLIGHTS[1]);
requestAnimationFrame(loop);
