(() => {
  const W = 1808, H = 968, TOWNS = { hollin: ["Hollin", 1075, 485], carrow: ["Carrow", 880, 680], brae: ["Saint Brae", 1235, 715], ostrel: ["Ostrel", 630, 171] }, SHIP = [1010, 560], KM = 16;
  const at = ([x, y]) => [x - 16, y - 16];

  // The land: ridged noise, raised around the towns, drawn as a shaded contour map above the cloud.
  const hash = (x, y, s) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
  const smooth = (t) => t * t * t * (t * (t * 6 - 15) + 10);
  const lean = (i, j, s, x, y) => { const a = hash(i, j, s) * 6.2832; return Math.cos(a) * (x - i) + Math.sin(a) * (y - j); };
  const noise = (x, y, s) => { const i = Math.floor(x), j = Math.floor(y), u = smooth(x - i), v = smooth(y - j), a = lean(i, j, s, x, y), b = lean(i + 1, j, s, x, y), c = lean(i, j + 1, s, x, y), d = lean(i + 1, j + 1, s, x, y); return 0.5 + 0.72 * (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v); };
  const ridged = (x, y) => { let sum = 0, amp = 0.55, f = 1, carry = 1; for (let o = 0; o < 6; o++) { const n = 1 - Math.abs(2 * noise(x * f, y * f, o + 3) - 1); sum += n * n * amp * carry; carry = Math.min(1, n * n * 1.5); amp *= 0.5; f *= 2.03; [x, y] = [x * 0.8 - y * 0.6 + 3.1, x * 0.6 + y * 0.8 + 1.7]; } return sum; };
  const hills = [[1090, 452, 92, 0.6], [868, 700, 98, 0.58], [1262, 722, 104, 0.62], [612, 176, 112, 0.66], [705, 470, 92, 0.52], [1150, 190, 150, 0.86], [1235, 300, 105, 0.66], [655, 850, 118, 0.6], [1365, 470, 84, 0.5], [845, 178, 96, 0.6], [1500, 850, 150, 0.7], [300, 620, 130, 0.66], [395, 720, 84, 0.5], [1680, 560, 120, 0.6], [150, 400, 120, 0.6], [1060, 900, 72, 0.48], [1420, 130, 90, 0.5]];
  let sheet;
  function land() {
    if (sheet) return sheet;
    const step = 2, w = W / step + 2, h = H / step + 2, field = new Float32Array(w * h);
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const x = i * step + 16, y = j * step + 16; let m = -0.2;
      for (const [hx, hy, r, a] of hills) { const d = ((x - hx) ** 2 + (y - hy) ** 2) / (r * r); if (d < 8) m += a * Math.exp(-d); }
      const wx = x + (noise(x / 120, y / 120, 31) - 0.5) * 90, wy = y + (noise(x / 120, y / 120, 32) - 0.5) * 90;
      field[j * w + i] = m + (ridged(wx / 175 + 7, wy / 175 + 3) - 0.62) * 0.85 * Math.min(1, 0.22 + Math.max(0, m + 0.2) * 1.5);
    }
    const read = (x, y) => { const fx = x / step, fy = y / step, i = fx | 0, j = fy | 0, u = fx - i, v = fy - j, o = j * w + i; return (field[o] * (1 - u) + field[o + 1] * u) * (1 - v) + (field[o + w] * (1 - u) + field[o + w + 1] * u) * v; };
    sheet = document.createElement("canvas"); sheet.width = W; sheet.height = H;
    const pen = sheet.getContext("2d"), image = pen.createImageData(W, H), px = image.data;
    const tints = [[240, 233, 212], [234, 222, 190], [226, 209, 169], [214, 192, 148], [203, 178, 138], [226, 218, 205], [253, 252, 249]];
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const v = read(x, y), gx = read(Math.min(x + 1.5, W), y) - read(Math.max(x - 1.5, 0), y), gy = read(x, Math.min(y + 1.5, H)) - read(x, Math.max(y - 1.5, 0));
      const slope = Math.hypot(gx, gy) / 3 + 1e-6, grain = (hash(x, y, 9) - 0.5) * 7; let c;
      if (v < 0) { // Cloud: pale blue, lighter toward the coast, with a soft coast line.
        const near = Math.max(0, 1 + v * 7), wave = Math.sin((y + noise(x / 70, y / 40, 21) * 34) * 0.42) > 0.93 && noise(x / 46, y / 11, 22) > 0.55 ? 1 : 0;
        c = [196 + near * 36 - wave * 30, 214 + near * 20 - wave * 21, 226 + near * 9 - wave * 12];
      } else {
        const level = v * 13, t = Math.min(level / 1.7, 5.99), k = t | 0, f = t - k, a = tints[k], b = tints[k + 1] || tints[6], q = f * f * (3 - 2 * f);
        const shade = Math.max(-0.42, Math.min(0.3, (gx + gy) * 9));
        c = a.map((n, i) => (n + (b[i] - n) * q) * (1 + shade * (i === 2 ? 0.75 : 1)));
        const near = Math.abs(level - Math.round(level)) / (slope * 13), heavy = Math.round(level) % 4 === 0, line = Math.max(0, Math.min(1, (heavy ? 1.15 : 0.8) - near)) * (heavy ? 0.62 : 0.4);
        if (Math.round(level) > 0) c = c.map((n, i) => n + ([104, 72, 38][i] - n) * line);
      }
      const coast = Math.max(0, 1.25 - Math.abs(v) / slope); c = c.map((n, i) => n + ([44, 74, 118][i] - n) * Math.min(1, coast) * 0.85 + grain);
      const o = (y * W + x) * 4; px[o] = c[0]; px[o + 1] = c[1]; px[o + 2] = c[2]; px[o + 3] = 255;
    }
    pen.putImageData(image, 0, 0);
    return sheet;
  }

  const wind = (x, y, l, d = 6) => `<g transform="translate(${x} ${y}) rotate(${d})"><path d="M0 0q${l * 0.25}-16 ${l * 0.5} 0t${l * 0.5} 0" /><path d="M${l - 17}-10L${l + 2} 0 ${l - 15} 12"/></g>`;
  const mast = (x, y, chosen) => `<g transform="translate(${x} ${y})"><circle r="${chosen ? 17 : 11}" fill="#f6eedd" stroke="#16264a" stroke-width="${chosen ? 6 : 4.5}"/><circle r="${chosen ? 7 : 4}" fill="${chosen ? "#2257a5" : "#16264a"}"/></g>`;
  const map = (v) => {
    const node = document.createElement("div"), [sx, sy] = at(SHIP), name = (k) => TOWNS[k][0];
    node.className = "sheet";
    const copy = document.createElement("canvas"); copy.width = W; copy.height = H; copy.getContext("2d").drawImage(land(), 0, 0);
    const to = at(TOWNS[v.chosen].slice(1)), same = v.chosen === v.course, now = v.course && !same && at(TOWNS[v.course].slice(1)), far = Math.hypot(to[0] - sx, to[1] - sy), turn = (Math.atan2(to[1] - sy, to[0] - sx) * 180) / Math.PI;
    const miles = [...Array(Math.floor(far / (KM * 5)))].map((_, i) => `<path d="M${(i + 1) * KM * 5}-9v18"/>`).join("");
    const label = (k, dx, dy, anchor = "start") => { const [x, y] = at(TOWNS[k].slice(1)); return `<text x="${x + dx}" y="${y + dy}" text-anchor="${anchor}" font-size="${k === v.chosen ? 38 : 31}" style="text-transform:uppercase">${name(k)}</text>`; };
    node.append(copy);
    node.insertAdjacentHTML("beforeend", `<svg class="over" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
      <g fill="none" stroke="#2c5c96" stroke-width="4.5" stroke-linecap="round" opacity=".62">${wind(560, 560, 130) + wind(1010, 345, 110, 2) + wind(700, 330, 120, 10) + wind(1040, 790, 130, 4) + wind(480, 720, 110, 8) + wind(900, 250, 100, 0) + wind(1290, 590, 90, 5)}</g>
      <circle cx="${sx + 22}" cy="${sy + 3}" r="392" fill="none" stroke="#f6eedd" stroke-width="9" opacity=".75"/><circle cx="${sx + 22}" cy="${sy + 3}" r="392" fill="none" stroke="#16264a" stroke-width="3.5" stroke-dasharray="16 11"/>
      <text class="it" x="${sx + 22}" y="${sy - 403}" text-anchor="middle" font-size="27">${v.word("as far as the gas reaches")}</text>
      ${now ? `<path d="M${sx} ${sy}L${now[0]} ${now[1]}" stroke="#f6eedd" stroke-width="10"/><path d="M${sx} ${sy}L${now[0]} ${now[1]}" stroke="#16264a" stroke-width="4.5" stroke-dasharray="5 8"/>` : ""}
      <g transform="translate(${sx} ${sy}) rotate(${turn})"><path d="M0 0H${far}" stroke="#f6eedd" stroke-width="15" opacity=".9"/><path d="M0 0H${far - 20}" stroke="#2257a5" stroke-width="7"/><g stroke="#2257a5" stroke-width="5">${miles}</g></g>
      ${Object.entries(TOWNS).map(([k, t]) => mast(...at(t.slice(1)), k === v.chosen)).join("")}
      ${label("ostrel", 26, 3)} ${label("hollin", 28, 5)} ${label("carrow", -24, 10, "end")} ${label("brae", -22, 46, "end")}
      <g transform="translate(${sx} ${sy}) rotate(${(v.course ? (Math.atan2(at(TOWNS[v.course].slice(1))[1] - sy, at(TOWNS[v.course].slice(1))[0] - sx) * 180) / Math.PI : turn) + 90})"><path d="M0-44C17-26 17 14 7 32l13 18H-20L-7 32C-17 14-17-26 0-44z" fill="#16264a" stroke="#f6eedd" stroke-width="5"/><path d="M0-34V28" stroke="#f6eedd" stroke-width="2.5"/></g>
      </svg>`);
    return node;
  };

  const sack = (v) => v.rows.length
    ? `<div class="bundle"><h2 class="paper">${v.word("Sack")} <span>${v.says.at(-1)}</span></h2>${v.rows.map((r) => `<div class="tagline ${r.town === v.moment.shows.map.chosen ? "chosen" : ""}"><div><span class="n">${r.letters}</span><b>${r.name}</b><span class="when">${r.due}<i>${r.left}</i></span></div></div>`).join("")}</div>`
    : `<div class="paper none"><b>${v.says[0]}</b> <span class="hand">${v.says[1]}</span></div>`;

  // Each town has its own stamp: the same mast, another mountain.
  const views = { Hollin: ["#86a9cf", "#f8f4ea", "#2257a5", "M0 92L26 46 44 66 66 26 100 84V130H0z", "M26 46l-8 14 8-4 6 5 3-6zM66 26L54 48l10-6 7 9 8-5z"], Carrow: ["#e7b46c", "#f9e9c4", "#8f3a1e", "M0 78L40 50 62 62 82 40 100 60V130H0z", "M82 40l-8 9 8-2 6 5 4-4z"], "Saint Brae": ["#9a8fb8", "#efe6ee", "#3b3566", "M0 96L30 70 52 20 74 64 100 88V130H0z", "M52 20L40 48l10-7 8 10 8-5z"], Ostrel: ["#7fb0a4", "#eef4e6", "#1f5a50", "M0 70L20 52 48 60 70 34 100 72V130H0z", "M70 34L58 46l10-3 7 7 8-3z"] };
  const town = (v) => {
    const name = v.says[0], [sky, glow, rock, ridge, snow] = views[name], short = v.need > v.have - 10, bar = (n) => 3.8 * n;
    return `<div class="card paper"><div class="head"><div><h3>${name}</h3><span class="hand">${v.says.at(-1)}</span></div><div class="view"><svg viewBox="0 0 100 124" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="100" height="130" fill="${sky}"/><circle cx="74" cy="26" r="15" fill="${glow}"/><path d="${ridge}" fill="${rock}"/><path d="${snow}" fill="${glow}"/><path d="M0 104q12-13 25 0t25 0 25 0 25 0v26H0z" fill="${glow}"/><path d="M0 114q12-10 25 0t25 0 25 0 25 0v16H0z" fill="${sky}"/><path d="M22 96V60M16 96L22 60 28 96M15 62h14" stroke="#fffaf0" stroke-width="2.6" fill="none"/></svg></div></div>
      <dl><dt>${v.word("Distance")}</dt><dd>${v.word(v.km)}</dd><dt>${v.word("Flight")}</dt><dd>${v.time}</dd><dt>${v.word("Arrive")}</dt><dd class="${v.late ? "bad" : ""}">${v.word(v.arrive)}</dd></dl>
      <div class="gasbar"><p><span>${v.word("Needs")} <b${short ? ' style="color:#c32b21"' : ""}>${v.need} %</b></span><span>${v.word("Gas")} <b>${v.have} %</b></span></p>
      <svg viewBox="0 0 380 35" aria-hidden="true"><rect x="1.5" y="1.5" width="377" height="31" fill="#fffaf0" stroke="#16264a" stroke-width="3"/><rect x="3" y="3" width="${bar(v.have) - 3}" height="28" fill="#9db6d3"/><path d="M${bar(Math.min(v.need, 99))} 3V31" stroke="${short ? "#c32b21" : "#16264a"}" stroke-width="5"/><rect x="3" y="3" width="${bar(Math.min(v.need, 99)) - 3}" height="28" fill="url(#need${short ? "bad" : ""})"/>
      <defs>${["", "bad"].map((k) => `<pattern id="need${k}" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><path d="M0 0h9" stroke="${k ? "#c32b21" : "#16264a"}" stroke-width="7"/></pattern>`).join("")}</defs></svg></div></div>`;
  };
  const wide = (key) => key.length > 2;
  const small = (v) => `<div class="hint"><kbd>${v.key}</kbd><b>${v.text}</b></div>`;
  const order = (v) => `<div class="order"><div class="stamp ${wide(v.key) ? "wide" : ""}"><kbd>${v.key}</kbd></div>${v.state === "blocked" ? `<svg class="cancel" viewBox="0 0 112 60" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="4"><path d="M0 0q14-11 28 0t28 0 28 0 28 0M0 10q14-11 28 0t28 0 28 0 28 0M0 58q14-11 28 0t28 0 28 0 28 0"/></svg>` : ""}<div class="slip paper"><b>${v.text}</b>${v.reason ? `<span>${v.reason}</span>` : ""}</div></div>`;
  art({ map, sack, town, "set-course": order, choose: small, close: small,
    weather: (v) => `<div class="wire paper"><div class="from"><b>${v.word("Telegram")}</b> <i>${v.word("a forecast")}</i></div><p>${v.says[0]},<br>${v.says[1]}</p></div>` });
})();
