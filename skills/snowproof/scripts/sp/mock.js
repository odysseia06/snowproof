// Draws one surface of a game from its design files. A mockup page calls art({...}) with one function
// per element; where each element stands comes from the approved layout, and what it says comes from
// the moment. Without art() the page is the grey layout itself.
// Opened by hand: left and right change the moment, H hides the interface, L shows the layout's regions, S the next setting.
(() => {
  const S = window.SNOWPROOF, query = new URLSearchParams(location.search), bare = query.has("bare");
  const layout = S.layouts[query.get("layout") || "layout"] || Object.values(S.layouts)[0] || { base: [1920, 1080], regions: {} };
  // Another way of playing, from `settings` in config.yaml: other keys, larger, another language.
  const set = (S.settings || {})[query.get("with")] || {};
  S.keys = { ...S.keys, ...set.keys };
  S.elements = set.elements || S.elements;
  if (set.shows) S.moments.forEach((m) => { m.shows = set.shows[m.name] || m.shows; });
  // For words that only the drawing knows, such as a caption. The same as `word` in store.py.
  function word(text) {
    const words = set.words || {}, number = words["1,234.5"];
    let said = words[text];
    for (const key of said === undefined ? Object.keys(words).filter((k) => k.includes("{}")) : []) {
      const fits = new RegExp(`^${key.split("{}").map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("(.+?)")}$`).exec(text);
      if (fits) { said = fits.slice(1).reduce((form, part) => form.replace("{}", () => part), words[key]); break; }
    }
    said = String(said ?? text);
    if (number) said = said.replace(/\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+/g, (n) => n.replace(/[,.]/g, (c) => number[c === "," ? 1 : 5]));
    if (set.longer > 1) said = said.replace(/\p{L}{3,}/gu, (w) => w + w.at(-1).repeat(Math.max(1, Math.floor(w.length * (set.longer - 1) + 0.5))));
    return said;
  }
  let look = null, hooks = {}, index = Math.max(0, S.moments.findIndex((m) => m.name === query.get("moment")));
  const make = (tag, css = {}, data = {}) => {
    const node = document.createElement(tag);
    Object.assign(node.style, css);
    Object.assign(node.dataset, data);
    return node;
  };

  // The same sums as geometry.py.
  function stage() {
    const [bw, bh] = layout.base || [1920, 1080], W = innerWidth, H = innerHeight;
    const k = ({ height: H / bh, width: W / bw, none: 1 }[layout.scale] || Math.min(W / bw, H / bh)) * (set.scale || 1);
    const w = W / k, h = H / k;
    const [rw, rh] = String(layout.centred || "").split(":").map(Number);
    const used = rh ? Math.min(w, (h * rw) / rh) : w;
    return { k, left: (w - used) / 2, w: used, h };
  }
  function point(moment, name) {
    const at = (moment.world || {})[name];
    if (!at) return null;
    const [pw, ph] = moment.frame_size || [innerWidth, innerHeight], fit = Math.max(innerWidth / pw, innerHeight / ph);
    return [(innerWidth - pw * fit) / 2 + at[0] * pw * fit, (innerHeight - ph * fit) / 2 + at[1] * ph * fit];
  }
  function box(region, s, moment) {
    const safe = layout.safe || 0, [gw, gh] = region.size || ["fill", "fill"], at = String(region.at || "centre");
    const w = gw === "fill" ? s.w - 2 * safe : gw, h = gh === "fill" ? s.h - 2 * safe : gh, [dx, dy] = region.offset || [0, 0];
    if (at === "world") {
      const p = point(moment, region.beside);
      if (!p) return null;
      const side = region.side || "right", px = p[0] / s.k - s.left, py = p[1] / s.k;
      const x = side === "right" ? px + dx : side === "left" ? px - w - dx : px - w / 2 + dx;
      const y = side === "below" ? py + dy : side === "above" ? py - h - dy : py - h / 2 + dy;
      return [Math.min(Math.max(x, safe), s.w - safe - w), Math.min(Math.max(y, safe), s.h - safe - h), w, h];
    }
    const ax = at.includes("left") ? 0 : at.includes("right") ? 1 : 0.5, ay = at.includes("top") ? 0 : at.includes("bottom") ? 1 : 0.5;
    return [safe + (s.w - 2 * safe - w) * ax + dx, safe + (s.h - 2 * safe - h) * ay + dy, w, h];
  }
  const ends = { start: "flex-start", centre: "center", end: "flex-end", stretch: "stretch" };
  function sides(region) {
    const at = String(region.at || "centre"), side = region.side || "right";
    const across = at === "world" ? { right: "start", left: "end" }[side] : at.includes("left") ? "start" : at.includes("right") ? "end" : null;
    const down = at === "world" ? { below: "start", above: "end" }[side] : at.includes("top") ? "start" : at.includes("bottom") ? "end" : null;
    return [across || "centre", down || "centre"];
  }

  // What an element's function gets: the moment's values, the key, and the words of a blocked reason.
  function values(name, given, moment) {
    const entry = S.elements[name] || {}, reason = given.blocked && (entry.blocked || {})[given.blocked];
    const says = [].concat(given.says ?? []);
    return { ...given, name, entry, says, text: says.join(" "), key: entry.input ? S.keys[entry.input] || entry.input : "",
      state: given.blocked ? "blocked" : given.state || "normal", reason: reason ? reason.says : "", word, moment };
  }
  // A look made of finished pictures, from the sheet with the same name as this page. The pictures come from the sheet's folder,
  // and the engine's part is done here: the words, how far something is full, and where a needle points.
  const sheet = (S.sheets || {})[decodeURIComponent(location.pathname.split("/").pop()).replace(/\.html$/, "")];
  function pictured(v, e) {
    const [w, h] = e.size, part = (kind) => (e.files[v.state] || {})[kind] || (e.files.normal || {})[kind], ground = part("base");
    if (!ground) return grey(v);  // Nobody has drawn it yet.
    const node = make("div", { position: "relative", display: "grid", height: `${h}px`, ...(e.slice ? { minWidth: `${w}px`, width: "max-content" } : { width: `${w}px` }) });
    const layer = (src, css) => {
      const picture = make("img", { position: "absolute", inset: 0, width: "100%", height: "100%", ...css });
      picture.src = S.root + src;
      picture.alt = "";
      node.append(picture);
    };
    layer(ground, e.slice && { visibility: "hidden" });
    if (e.slice) {
      const [t, r, b, l] = e.slice, url = `url("${S.root}${ground}")`;
      node.append(make("div", { position: "absolute", inset: 0, borderStyle: "solid", borderColor: "transparent", borderWidth: `${t}px ${r}px ${b}px ${l}px`,
        borderImage: `${url} ${(100 * t) / h}% ${(100 * r) / w}% ${(100 * b) / h}% ${(100 * l) / w}% fill` }));
    }
    const along = ({ of = 100, value = "value" }, [from, to], free) => {
      const share = (v[value] ?? 0) / of;
      return from + (to - from) * (free ? share : Math.min(1, Math.max(0, share)));
    };
    if (e.fill && part("full")) {
      const from = e.fill.from || "left", to = along(e.fill, e.fill.between || { left: [0, w], right: [w, 0], top: [0, h], bottom: [h, 0] }[from]);
      const off = { left: [0, w - to, 0, 0], right: [0, 0, 0, to], top: [0, 0, h - to, 0], bottom: [to, 0, 0, 0] }[from];
      layer(part("full"), { clipPath: `inset(${off.map((n) => `${n}px`).join(" ")})` });
    }
    if (e.turn && part("needle")) {
      const [x, y] = e.turn.about, between = e.turn.between || [0, 360];
      layer(part("needle"), { transformOrigin: `${x}px ${y}px`, transform: `rotate(${along(e.turn, between, Math.abs(between[1] - between[0]) >= 360)}deg)` });
    }
    for (const { name, text, at: [x, y, wide, high], align, css, colours } of e.words) {
      const says = text ? word(text) : name === "key" ? v.key : name === "reason" ? v.reason || v.entry.gesture : v.says[name - 1];
      if (says === undefined || says === "") continue;
      // A picture that stretches grows with its words. The key's place keeps its size.
      const place = !e.slice ? { position: "absolute", left: `${x}px`, top: `${y}px`, width: `${wide}px` }
        : { position: "relative", gridArea: "1 / 1", margin: `${y}px ${w - x - wide}px 0 ${x}px`, whiteSpace: "nowrap", ...(name === "key" ? { justifySelf: "start", width: `${wide}px` } : { minWidth: `${wide}px` }) };
      const spot = make(name === "key" ? "kbd" : "span", { ...place, height: `${high}px`, display: "flex", alignItems: "center", justifyContent: ends[align], textAlign: align === "centre" ? "center" : align,
        overflowX: "clip", lineHeight: 1.15, ...css, color: colours[v.state] || colours.normal });
      spot.textContent = says;
      node.append(spot);
    }
    return node;
  }
  const grey = (v) => `<div class="grey ${v.state}"><small>${v.name}</small>${v.entry.input ? `<kbd>${v.key}</kbd> ` : ""}` +
    `<span>${[v.says.length ? "" : v.entry.verb, ...v.says, v.reason].filter(Boolean).join(" · ") || "&nbsp;"}</span></div>`;

  function draw() {
    const moment = S.moments[index] || { name: "", shows: {} }, s = stage();
    document.querySelectorAll("#world, #stage").forEach((n) => n.remove());
    const world = make("div", { position: "fixed", inset: 0, background: "#3a4048" });
    world.id = "world";
    if (moment.frame) Object.assign(world.style, { backgroundImage: `url("${S.root}${moment.frame}")`, backgroundSize: "cover", backgroundPosition: "center" });
    const root = make("div", { position: "fixed", left: `${s.left * s.k}px`, top: 0, width: `${s.w}px`, height: `${s.h}px`, transform: `scale(${s.k})`, transformOrigin: "0 0" }, { moment: moment.name, scenario: moment.scenario || "", light: moment.light || "" });
    root.id = "stage";
    root.style.setProperty("--grey", (layout.base || [1920, 1080])[1] / 1080);  // The same size on the screen, whatever base the layout uses.
    hooks.before && root.insertAdjacentHTML("beforeend", hooks.before(moment) || "");
    for (const [name, region] of Object.entries(layout.regions || {})) {
      const shown = (region.holds || []).filter((e) => e in moment.shows), at = box(region, s, moment);
      if (!at || (!shown.length && !query.has("regions"))) continue;
      const row = region.flow === "row", stack = region.flow === "stack";
      let [across, down] = sides(region);
      if (region.align && region.align !== "stretch") row ? (down = region.align) : (across = region.align);
      const area = make("div", { position: "absolute", left: `${at[0]}px`, top: `${at[1]}px`, width: `${at[2]}px`, height: `${at[3]}px`, display: "flex",
        justifyContent: ends[across], alignItems: ends[region.align === "stretch" && row ? "stretch" : down] }, { region: name });
      const fill = region.align === "stretch" && !stack;
      const holder = make("div", { display: stack ? "grid" : "flex", flexDirection: row ? "row" : "column", gap: `${region.gap || 0}px`, maxWidth: "100%", maxHeight: "100%",
        alignItems: fill ? "stretch" : ends[row ? down : across], justifyContent: row ? ends[across] : ends[down], ...(fill ? { width: "100%", height: row ? "auto" : "100%" } : {}) });
      if (stack) Object.assign(holder.style, { width: "100%", height: "100%", gridTemplate: "minmax(0, 1fr) / minmax(0, 1fr)", alignItems: region.align === "stretch" ? "stretch" : ends[down], justifyItems: region.align === "stretch" ? "stretch" : ends[across] });
      holder.className = "holder";
      if (query.has("regions")) area.style.outline = "2px dashed #ff5a36";
      else if (!look) area.style.boxShadow = "inset 0 0 0 2px #fff6, inset 0 0 0 4px #0004";  // The room the layout gives it.
      for (const element of shown) {
        const v = values(element, moment.shows[element], moment);
        const node = make("div", stack ? { gridArea: "1 / 1", minWidth: 0, minHeight: 0 } : {}, { ui: `${S.surface}.${element}`, state: v.state });
        node.className = element;
        const made = look ? (look[element] || (sheet ? grey : () => `<b style="color:#f0f">no drawing for ${element}</b>`))(v, moment) : grey(v);
        typeof made === "string" ? (node.innerHTML = made) : node.append(made);
        holder.append(node);
      }
      area.append(holder);
      root.append(area);
    }
    hooks.after && root.insertAdjacentHTML("beforeend", hooks.after(moment) || "");
    document.body.append(world, root);
    hooks.ready && hooks.ready(moment, root);
    if (!bare) bar(moment);
  }
  function bar(moment) {
    let strip = document.getElementById("moment-bar");
    if (!strip) {
      strip = make("div", { position: "fixed", zIndex: 9, left: "50%", top: "8px", transform: "translateX(-50%)", font: "13px/1.4 system-ui", color: "#fff", background: "#000c", padding: "4px 12px", borderRadius: "4px", whiteSpace: "nowrap" });
      strip.id = "moment-bar";
      document.body.append(strip);
    }
    strip.textContent = `${index + 1}/${S.moments.length}  ${moment.name}: ${moment.about}   ← → H L S${query.get("with") ? `   ${query.get("with")}` : ""}`;
  }

  window.art = (parts, more = {}) => {
    const drawn = Object.entries(sheet || {}).map(([name, entry]) => [name, (v) => pictured(v, entry)]);
    look = { ...parts, ...Object.fromEntries(drawn) };  // A picture in the sheet takes the place of what the page would draw.
    hooks = more;
    draw();
  };
  window.snowproof = {
    show: async (name) => {
      index = S.moments.findIndex((m) => m.name === name);
      draw();
      await document.fonts.ready;
      const moment = S.moments[index];
      await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
      if (moment.frame) { const i = new Image(); i.src = S.root + moment.frame; await i.decode(); }
      await new Promise((go) => requestAnimationFrame(() => requestAnimationFrame(go)));
    },
    word,
    hide: (off) => { document.getElementById("stage").style.display = off ? "none" : ""; },
  };
  const style = make("style");
  style.textContent = `html,body{margin:0;height:100%;overflow:hidden;background:#222}*{box-sizing:border-box}
    .grey{font:600 calc(23px*var(--grey))/1.2 system-ui,sans-serif;color:#fff;background:#23272dee;border:2px solid #fff8;padding:calc(3px*var(--grey)) calc(14px*var(--grey)) calc(4px*var(--grey));height:100%}
    .grey small{display:block;font:500 calc(20px*var(--grey))/1.2 system-ui,sans-serif;color:#cfd6de}.grey.blocked{border-style:dashed}.grey.danger{border-width:5px;border-color:#fff}
    .grey kbd{display:inline-block;font:inherit;line-height:1.05;border:2px solid #fff;padding:0 calc(8px*var(--grey))}`;
  style.textContent += S.css || "";  // The approved tokens, as `tokens --as css` writes them. A page's own rules come later and win.
  document.head.prepend(style);
  addEventListener("DOMContentLoaded", () => look || draw());
  addEventListener("resize", draw);
  addEventListener("keydown", (e) => {
    if (bare) return;
    if (e.key === "ArrowRight") index = (index + 1) % S.moments.length;
    else if (e.key === "ArrowLeft") index = (index + S.moments.length - 1) % S.moments.length;
    else if (e.key.toLowerCase() === "h") return snowproof.hide(document.getElementById("stage").style.display !== "none");
    else if (e.key.toLowerCase() === "l") query.has("regions") ? query.delete("regions") : query.set("regions", "1");
    else if (e.key.toLowerCase() === "s") {
      const all = ["", ...Object.keys(S.settings || {})], next = all[(all.indexOf(query.get("with") || "") + 1) % all.length];
      next ? query.set("with", next) : query.delete("with");
      query.set("moment", S.moments[index].name);
      return void (location.search = query);
    } else return;
    draw();
  });
  addEventListener("message", (e) => { if (e.data && e.data.moment) { index = S.moments.findIndex((m) => m.name === e.data.moment); draw(); } });
})();
