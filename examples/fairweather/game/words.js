// The game's words in other languages. English stands in the code, and words/<language>.json has the rest.
let words = {};

export async function speak(language) {
  words = language ? await (await fetch(`words/${language}.json`)).json() : {};
}

/** A text in the player's language. {} stands for a number or a name, and "1,234.5" shows how numbers are written. */
export function word(text) {
  let said = words[text];
  for (const key of said === undefined ? Object.keys(words).filter((k) => k.includes("{}")) : []) {
    const [before, after] = key.split("{}");
    if (text.startsWith(before) && text.endsWith(after) && text.length > before.length + after.length) {
      said = words[key].replace("{}", text.slice(before.length, text.length - after.length));
      break;
    }
  }
  const number = words["1,234.5"];
  return number ? (said ?? text).replace(/\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+/g, (n) => n.replace(/[,.]/g, (c) => number[c === "," ? 1 : 5])) : said ?? text;
}
