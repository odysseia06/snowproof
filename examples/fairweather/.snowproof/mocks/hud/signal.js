(() => {
  // Every reading has its own flag, so it can be told apart by pattern alone.
  const B = "#0a4fa3", Y = "#ffc928", R = "#d5202c", W = "#fdfbf4", K = "#12141a";
  const flag = (inside) => `<svg viewBox="0 0 100 100" aria-hidden="true">${inside}</svg>`;
  const box = (x, y, w, h, f) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}"/>`;
  const split = (text) => { const [, n, u] = text.match(/^([\d.,]+)\s*(.*)$/); return `<span class="big">${n}<span class="unit">${u}</span></span>`; };
  const wind = (v) => `<div class="flag">${flag(box(0, 0, 100, 100, B) + `<g transform="rotate(${v.from} 50 50)"><path d="M50 84L18 40h20V8h24v32h20z" fill="${W}"/></g>`)}<div>${split(v.says[0])}<p>${v.says[1]}</p></div></div>`;
  const speed = (v) => `<div class="flag">${flag([0, 1, 2, 3, 4].map((i) => box(i * 20, 0, 20, 100, i % 2 ? K : Y)).join(""))}<div>${split(v.text)}<p>speed</p></div></div>`;
  const gas = (v) => `<div class="flag">${flag(box(0, 0, 100, 100, v.state === "danger" ? "#7c0e16" : "#3b4150") + box(0, 100 - v.value, 100, v.value, W) + `<path d="M8 47q34-30 64-3l16-13v32l-16-13q-30 27-64-3zM34 68h24v9H37z" fill="${v.state === "danger" ? R : B}"/>`)}
    <div>${split(v.says[0])}<p>gas ${v.trend === "falling" ? `<svg viewBox="0 0 10 10" width="20" style="display:inline" aria-hidden="true"><path d="M0 1h10L5 9z" fill="currentColor"/></svg> ` : ""}${v.says[1]}</p></div></div>`;
  const ballast = (v) => `<div class="flag">${flag(box(0, 0, 100, 100, K) + [...Array(8)].map((_, i) => box(i % 2 ? 52 : 4, 77 - (i >> 1) * 24.5, 44, 20, i < v.value ? Y : "#3b4150")).join(""))}<div>${split(v.text.replace(" of 8", ""))}<p>of 8 sacks</p></div></div>`;
  const post = (v) => { const [town, far, due] = v.says, [n, ...rest] = due.split(" ");
    return `<div class="address">${flag(box(0, 0, 100, 100, W) + `<g transform="rotate(${v.bearing} 50 50)"><path d="M50 6L88 52H64v42H36V52H12z" fill="${R}"/></g>`)}<div class="town">${town}<small>${far}</small></div><div class="due ${v.margin < 0 ? "late" : ""}"><i>${n}</i> <u>${rest.join(" ")}</u></div></div>`; };
  const quarter = flag(box(0, 0, 100, 100, W) + box(0, 0, 50, 50, K) + box(50, 50, 50, 50, K));
  const alarm = (v) => { const [what, more] = v.says.length > 1 ? v.says : [v.says[0].replace(/ in .*/, ""), v.says[0].replace(/^.*? in /, "in ")]; return `<div class="alarm">${quarter}<div><b>${what}</b> <span>${more}</span></div></div>`; };
  const order = (v) => `<div class="order"><kbd>${v.key}</kbd><div><b>${v.text}</b>${v.state === "busy" ? "" : `<span>${v.reason || v.entry.gesture}</span>`}</div>${v.state === "busy" ? `<div class="run" style="padding:0"><i style="width:${v.progress * 100}%"></i></div>` : ""}</div>`;
  const y = (m) => ((2400 - m) / 1900) * 560;
  const height = (v) => `<div class="rail"><svg width="64" height="560" viewBox="0 0 64 560" aria-hidden="true"><path d="M0 0h64v560H0z" fill="${K}"/>${[...Array(15)].map((_, i) => box(5, y(2400 - i * 100) + 5, 54, y(2300) - 5, i % 2 ? W : "#9aa2af")).join("")}
    <path d="M5 ${y(900)}h54v${555 - y(900)}H5z" fill="${B}"/><path d="M5 ${y(760)}h54v22H5zM5 ${y(640)}h54v22H5z" fill="${W}"/></svg><div class="at" style="top:${Math.min(520, Math.max(40, y(v.value)))}px">${split(v.text)}</div></div>`;
  art({ wind, speed, gas, ballast, post, height, tear: alarm, sinking: alarm, patch: order, "drop-ballast": order, "throw-line": order,
    mast: (v) => `<div class="pole"><b>${v.says[0]}</b> <span>${v.says[1]}</span></div>`,
    news: (v) => `<div class="flag">${flag(box(0, 0, 100, 100, Y) + `<path d="M18 52l22 24 42-50" fill="none" stroke="${K}" stroke-width="15"/>`)}<div><b>${v.says[0]}</b>${v.says[1] ? `<p> ${v.says[1]}</p>` : ""}</div></div>` });
})();
