(() => {
  const TOP = 2400, LOW = 500, TALL = 560;
  const y = (metres) => ((TOP - metres) / (TOP - LOW)) * TALL;
  const split = (text) => { const [, n, u] = text.match(/^([\d.,]+)\s*(.*)$/) || [0, text, ""]; return `<span class="big">${n}<span class="unit">${u}</span></span>`; };
  const scallop = (w, top, step, rise) => { let d = `M0 ${TALL}V${top}`; for (let x = 0; x < w; x += step) d += `q${step / 2} ${-rise} ${step} 0`; return d + `V${TALL}z`; };

  const rule = (v) => {
    let marks = "";
    for (let m = LOW; m <= TOP; m += 100) {
      const big = m % 500 === 0, at = y(m);
      if (m > 950 && m < 2400) marks += `<path d="M100 ${at}h${big ? -34 : -18}" stroke="#16264a" stroke-width="${big ? 4 : 2.5}"/>`;
      if (big && m > 950 && m < 2400) marks += `<text x="61" y="${at + 8}" text-anchor="end" font-family="Hewitt" font-weight="700" font-size="24" fill="#16264a">${m}</text>`;
    }
    return `<div class="rule"><div class="strip paper"></div><svg class="strip" viewBox="0 0 100 560" aria-hidden="true">
      <path d="${scallop(100, y(930), 26, 22)}" fill="#c3d3e6"/><path d="${scallop(100, y(820), 34.7, 26)}" fill="#9db6d3"/><path d="${scallop(100, y(690), 26, 20)}" fill="#7797bd"/>
      <path d="M0 ${y(900)}H100" stroke="#2257a5" stroke-width="4"/>${marks}
      <path d="M0 0h100v14H0z" fill="#16264a"/><path d="M0 30l16-16M20 30l16-16M40 30l16-16M60 30l16-16M80 30l16-16" stroke="#16264a" stroke-width="3"/></svg>
      <div class="tag" style="top:${Math.min(526, Math.max(34, y(v.value)))}px"><div>${split(v.text)}</div></div></div>`;
  };

  const hull = "M4 30C14 10 44 2 78 2s70 10 86 22l16-13v38l-16-13C148 50 112 58 78 58S14 50 4 30z";
  const gas = (v) => `<div class="ticket"><span class="caps">${v.word("Gas")}</span><div>${split(v.says[0])}<div class="note">${{ falling: "▾ ", rising: "▴ " }[v.trend] || ""}${v.says[1]}</div></div>
    <svg viewBox="0 0 184 62" width="150" aria-hidden="true"><defs><clipPath id="hull"><path d="${hull}"/></clipPath><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)"><path d="M0 0h7" stroke="currentColor" stroke-width="7.4"/></pattern></defs>
    <g clip-path="url(#hull)"><rect x="${184 * (v.value / 100)}" width="184" height="62" fill="currentColor" opacity=".14"/><rect width="${184 * (v.value / 100)}" height="62" fill="url(#hatch)"/>
    <path d="M44 0q-10 30 0 62M84 0v62M124 0q10 30 0 62" stroke="${v.state === "danger" ? "#b8261d" : "#f6eedd"}" stroke-width="3" fill="none"/></g><path d="${hull}" fill="none" stroke="currentColor" stroke-width="4"/>
    <path d="M62 62l8 12h34l8-12" fill="none" stroke="currentColor" stroke-width="3"/><path d="M70 74h34v9H74z" fill="currentColor"/></svg></div>`;
  const sack = (x, y, full) => `<path transform="translate(${x} ${y})" d="M9 8C2 14 0 22 2 29q9 5 20 0c2-7 0-15-7-21l4-6q-7-4-14 0z" fill="${full ? "currentColor" : "none"}" stroke="currentColor" stroke-width="2.6" ${full ? "" : 'stroke-dasharray="4 3.4"'}/>`;
  const ballast = (v) => `<div class="ticket"><span class="caps">${v.word("Ballast")}</span><div>${split(v.text.match(/^\d+/)[0])}<div class="note">${v.word("of 8")}</div></div>
    <svg viewBox="0 0 116 72" width="122" aria-hidden="true">${[...Array(8)].map((_, i) => sack((i % 4) * 29, i < 4 ? 0 : 37, i < v.value)).join("")}</svg></div>`;
  const wind = (v) => `<div class="ticket"><span class="caps">${v.word("Wind")}</span><div>${split(v.says[0])}<div class="note">${v.says[1]}</div></div>
    <svg viewBox="-46 -46 92 92" width="94" aria-hidden="true"><circle r="43" fill="none" stroke="currentColor" stroke-width="2.5" stroke-dasharray="2 9.25"/>
    <path d="M0-25C9-14 9 8 4 20l7 9H-11l7-9C-9 8-9-14 0-25z" fill="currentColor" opacity=".24"/>
    <g transform="rotate(${v.from})"><path d="M0-44V-6" stroke="#2257a5" stroke-width="7"/><path d="M0 9L-13-13Q0-7 13-13z" fill="#2257a5"/></g></svg></div>`;
  const speed = (v) => `<div class="ticket"><span class="caps">${v.word("Speed")}</span><div>${split(v.text)}<div class="note">${v.word("over ground")}</div></div></div>`;

  const post = (v) => {
    const [town, far, due] = v.says, late = v.margin < 0, words = due.split(" "), owed = v.margin !== null;
    return `<div class="letter paper"><svg viewBox="-46 -46 92 92" width="92" aria-hidden="true"><circle r="42" fill="none" stroke="#16264a" stroke-width="3"/><circle r="35" fill="none" stroke="#16264a" stroke-width="7" stroke-dasharray="1.6 7.56" opacity=".55"/>
      <g transform="rotate(${v.bearing})"><path d="M0-30L12 0 0-6-12 0z" fill="#c32b21"/><path d="M0 30L9 2 0 7-9 2z" fill="#16264a"/></g></svg>
      <div><div class="town">${town}</div><div class="far">${far}${owed ? "" : `, ${due}`}</div></div>${owed ? `<span></span>
      <svg class="mark ${late ? "late" : ""}" viewBox="-77 -77 154 154"><circle r="72" fill="#f6eedd" opacity=".93"/><circle r="70" fill="none" stroke="currentColor" stroke-width="4.5"/><circle r="61" fill="none" stroke="currentColor" stroke-width="2"/>
      <g fill="none" stroke="currentColor" stroke-width="3.4" opacity=".8"><path d="M-136-16q11-9 22 0t22 0 22 0"/><path d="M-138 0q11-9 22 0t22 0 22 0" transform="translate(4)"/><path d="M-136 16q11-9 22 0t22 0 22 0"/></g>
      <text y="6" font-size="56">${words[0]}<tspan font-size="27" dx="7">${words[1] || ""}</tspan></text><text y="35" font-size="${Math.min(27, 140 / (words[2] || "").length)}" style="text-transform:uppercase">${words[2] || ""}</text></svg>` : ""}</div>`;
  };

  const cancel = `<svg class="cancel" viewBox="0 0 112 60" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="4"><path d="M0 0q14-11 28 0t28 0 28 0 28 0M0 10q14-11 28 0t28 0 28 0 28 0M0 58q14-11 28 0t28 0 28 0 28 0"/></svg>`;
  const order = (v) => `<div class="order"><div class="stamp"><kbd>${v.key}</kbd></div>${v.state === "blocked" ? cancel : ""}<div class="slip paper"><b>${v.text}</b>${
    v.state === "busy" ? `<div class="run"><i style="width:${v.progress * 100}%"></i></div>` : `<span>${v.reason || v.entry.gesture}</span>`}</div></div>`;
  const alarm = (v) => { const [what, more] = v.says.length > 1 ? v.says : [v.says[0].replace(/ in .*/, ""), v.says[0].replace(/^.*? in /, "in ")]; return `<div class="alarm"><div><b>${what}</b> <span>${more}</span></div></div>`; };

  art({
    height: rule, gas, ballast, wind, speed, post, patch: order, "drop-ballast": order, "throw-line": order, tear: alarm, sinking: alarm,
    mast: (v) => `<div class="holder-shade"><div class="label"><b>${v.says[0]}</b><span>${v.says[1]}</span></div></div>`,
    news: (v) => `<div class="paper slip2"><svg viewBox="-34 -34 68 68" width="68" aria-hidden="true" style="color:#2257a5" fill="none" stroke="currentColor"><circle r="31" stroke-width="3.5"/><circle r="24" stroke-width="1.8"/><path d="M-13 1l9 9L13-10" stroke-width="6"/></svg><div><b>${v.says[0]}</b>${v.says[1] ? ` <span class="hand">${v.says[1]}</span>` : ""}</div></div>`,
  });
})();
