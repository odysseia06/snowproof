// What the interface says, read from the rules. Nothing here decides anything: offers and reasons come from the game.
import { TOWNS, forecast } from "../post.js";

const metres = (m) => `${Math.round(m).toLocaleString("en-US")} m`;
const far = (m) => (m >= 1000 ? `${(m / 1000).toFixed(1)} km` : metres(m));
const due = (margin) => (margin === null ? "no letters" : margin === 0 ? "on time" : `${Math.abs(margin)} min ${margin > 0 ? "early" : "late"}`);
const side = (from) => ["from ahead", "from the right", "from behind", "from the left"][Math.round((((from % 360) + 360) % 360) / 90) % 4];
const long = (min) => (min >= 60 ? `${Math.floor(min / 60)} h ${String(min % 60).padStart(2, "0")}` : `${min} min`);
const clock = (min) => `${Math.floor(min / 60)}:${String(min % 60).padStart(2, "0")}`;

/** The elements of ui/hud/semantics.yaml that are on screen now. */
export function hud(ship, mastInView) {
  const trend = ship.gasTrend(), gas = Math.round(ship.gas), margin = ship.margin(), sinks = ship.cloudIn(), left = ship.gasLeft();
  const shown = {
    height: { says: metres(ship.height), value: ship.height },
    gas: { says: [`${gas} %`, trend], value: gas, trend, state: ship.torn ? "danger" : "normal" },
    ballast: { says: `${ship.sacks} of 8`, value: ship.sacks, state: ship.sacks ? "normal" : "empty" },
    speed: { says: `${Math.round(ship.speed)} m/s` },
    wind: { says: [`${ship.wind.strength} m/s`, side(ship.wind.from)], from: ship.wind.from },
    post: { says: [ship.town, ship.moored ? "moored" : far(ship.mast), due(margin)], bearing: ship.bearing, margin },
  };
  if (left !== null) shown.tear = { says: ["Envelope torn", left >= 60 ? `gas for ${Math.floor(left / 60)} min` : `gas for ${Math.round(left)} s`], state: "danger" };
  if (sinks !== null) shown.sinking = { says: [`Cloud in ${Math.round(sinks)} s`], state: "danger" };
  if (mastInView && !ship.moored) shown.mast = { says: [ship.town, far(ship.mast)] };
  if (ship.notice) shown.news = { says: [ship.notice.text, ...(ship.notice.letters ? [`${ship.notice.letters} letters handed over`] : [])] };
  const words = { patch: ["Patch the tear", ship.patching], "drop-ballast": ["Drop a sack", 0], "throw-line": ["Throw the line", ship.throwing] };
  for (const [name, reason] of Object.entries(ship.offers()))
    shown[name] = { says: words[name][0], blocked: reason, ...(words[name][1] ? { state: "busy", progress: words[name][1] } : {}) };
  return shown;
}

/** The elements of ui/chart/semantics.yaml that are on screen now. */
export function chart(post) {
  const town = TOWNS[post.chosen], margin = post.margin(post.chosen), km = post.km(post.chosen) < 1 ? metres(post.km(post.chosen) * 1000) : `${Math.round(post.km(post.chosen))} km`, time = long(post.flight(post.chosen));
  const arrive = due(margin), rows = post.sack().map((l) => ({ ...l, name: TOWNS[l.town].name, due: clock(l.due), left: long(Math.max(0, Math.round(l.due - post.now))) }));
  const shown = {
    map: { says: Object.values(TOWNS).map((t) => t.name), chosen: post.chosen, course: post.course },
    sack: rows.length ? { says: [`${rows.reduce((sum, r) => sum + r.letters, 0)} letters`], rows, chosen: post.chosen } : { says: ["The sack is empty", "Ask at a town"], rows, state: "empty" },
    town: { says: [town.name, town.refill ? "gas sold here" : "no gas here"], km, time, arrive, need: post.need(post.chosen), have: Math.round(post.gas), late: margin < 0 },
    choose: { says: "Choose a town" }, close: { says: "Back to the ship" },
  };
  if (post.forecast) shown.weather = { says: [`Storm from the ${forecast.from}`, `about ${forecast.about}`] };
  if (post.chosen !== post.course) shown["set-course"] = { says: "Set course", blocked: post.refuses(post.chosen) };
  return shown;
}
