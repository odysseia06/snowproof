// Reads back what is on the page: every element marked data-ui, and every text with its place, size and colour.
// Works on a mockup and on a game that runs in a browser.
(() => {
  const pen = document.createElement("canvas").getContext("2d");
  const seen = (node) => { const s = getComputedStyle(node); return s.display !== "none" && s.visibility !== "hidden" && +s.opacity > 0.05; };
  const places = (r) => [r.left, r.top, r.width, r.height].map((n) => Math.round(n * 10) / 10);
  function told(node) {
    if (node.nodeType === 3) return node.data;
    if (node.nodeType !== 1 || !seen(node) || node.getAttribute("aria-hidden") === "true" || /^(STYLE|SCRIPT|DEFS)$/i.test(node.tagName)) return "";
    if (node.dataset.says) return ` ${node.dataset.says} `;
    if (node.getAttribute("aria-label")) return ` ${node.getAttribute("aria-label")} `;
    return ` ${[...node.childNodes].map(told).join("")} `;
  }
  function colour(text) {
    const n = (text.match(/[\d.]+/g) || [0, 0, 0]).map(Number);
    if (text.startsWith("color(")) { n.splice(0, n.length, ...n.slice(-4).map((v, i) => (i < 3 ? v * 255 : v))); }
    return [Math.round(n[0]), Math.round(n[1]), Math.round(n[2]), n.length > 3 ? n[3] : 1];
  }
  // From the top of the tallest letter to the bottom of the lowest. The browser's own box is as high as the font's line.
  function tight(rect, words, scale) {
    const m = pen.measureText(words), line = (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent) * scale;
    if (Math.abs(rect.height - line) > line * 0.06 + 1) return null; // Turned, or something else than one plain line.
    const top = rect.top + (m.fontBoundingBoxAscent - m.actualBoundingBoxAscent) * scale;
    return { left: rect.left, top, width: rect.width, height: (m.actualBoundingBoxAscent + m.actualBoundingBoxDescent) * scale };
  }
  function texts(root, element) {
    const found = [], walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let node = walk.nextNode(); node; node = walk.nextNode()) {
      const parent = node.parentElement, text = node.data.replace(/\s+/g, " ").trim();
      if (!text || !parent || !parent.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
      const style = getComputedStyle(parent), svg = parent instanceof SVGElement, range = document.createRange();
      range.selectNodeContents(node);
      pen.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
      const letters = pen.measureText("bdfhklgjpqy"), ctm = svg && parent.getScreenCTM();
      const scale = svg ? Math.hypot(ctm.b, ctm.d) : parent.offsetHeight ? parent.getBoundingClientRect().height / parent.offsetHeight : 1;
      const [r, g, b, a] = colour(svg ? style.fill : style.color);
      let alpha = a, cut = false;
      for (let up = parent; up && up !== document.documentElement; up = up.parentElement) alpha *= +getComputedStyle(up).opacity;
      for (const rect of range.getClientRects()) {
        if (rect.width < 1) continue;
        for (let up = parent; up && up !== document.body; up = up.parentElement) {
          const s = getComputedStyle(up);
          if (s.overflowX === "visible" && s.overflowY === "visible") continue;
          const edge = up.getBoundingClientRect();
          cut ||= rect.right > edge.right + 1.5 || rect.left < edge.left - 1.5 || rect.bottom > edge.bottom + rect.height * 0.3 || rect.top < edge.top - rect.height * 0.3;
        }
        const words = style.textTransform === "uppercase" ? text.toUpperCase() : text, ink = tight(rect, words, scale);
        found.push({ element, path: element, text, box: places(ink || rect), turned: !ink, cut, color: [r, g, b, 255], alpha: Math.round(alpha * 100) / 100,
          height: Math.round((letters.actualBoundingBoxAscent + letters.actualBoundingBoxDescent) * scale * 10) / 10,
          outside: rect.left < -1 || rect.top < -1 || rect.right > innerWidth + 1 || rect.bottom > innerHeight + 1 });
      }
    }
    return found;
  }
  // What a mockup writes around its elements. Nothing in the layers knows about it.
  function loose(stage) {
    const found = [], walk = stage && document.createTreeWalker(stage, NodeFilter.SHOW_TEXT);
    for (let node = walk && walk.nextNode(); node; node = walk.nextNode()) {
      const parent = node.parentElement, text = node.data.replace(/\s+/g, " ").trim();
      if (text && !parent.closest("[data-ui], style, script") && parent.checkVisibility({ opacityProperty: true, visibilityProperty: true })) found.push(text);
    }
    return found;
  }
  const nodes = [...document.querySelectorAll("[data-ui]")].filter((n) => n.checkVisibility({ opacityProperty: true, visibilityProperty: true }));
  return {
    size: [innerWidth, innerHeight],
    elements: nodes.map((n) => {
      const key = n.querySelector("kbd");
      return { id: n.dataset.ui, box: places(n.getBoundingClientRect()), state: n.dataset.state || "normal",
        says: told(n).replace(/\s+/g, " ").trim(), key: key ? told(key).trim() : "" };
    }),
    inks: [],
    loose: loose(document.querySelector("#stage[data-moment]")),
    ...(window.snowproof.events ? { events: window.snowproof.events() } : {}),
    texts: nodes.filter((n) => !n.parentElement.closest("[data-ui]")).flatMap((n) => texts(n, n.dataset.ui)),
  };
})();
