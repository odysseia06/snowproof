// Towns, letters and what a flight to each town would take.

export const TOWNS = {
  hollin: { name: "Hollin", at: [0.584, 0.485], km: 6.2, gas: 8, refill: true },
  carrow: { name: "Carrow", at: [0.478, 0.68], km: 11, gas: 14, refill: true },
  brae: { name: "Saint Brae", at: [0.671, 0.715], km: 17, gas: 23, refill: false, headwind: true },
  ostrel: { name: "Ostrel", at: [0.293, 0.286], km: 34, gas: 61, refill: true },
};

export class Post {
  constructor({ now, gas, letters, chosen }) { Object.assign(this, { now, gas, letters, chosen }); }

  /** Letters aboard by town, the most urgent first. */
  sack() { return [...this.letters].sort((a, b) => a.due - b.due); }

  /** How far a town is. The one the ship is flying to gets nearer: `ahead` holds what is left of that flight. */
  km(town) { return town === this.course && this.ahead ? this.ahead.km : TOWNS[town].km; }

  /** Minutes the flight takes with today's wind. */
  flight(town) { return town === this.course && this.ahead ? this.ahead.minutes : Math.round(TOWNS[town].km * (TOWNS[town].headwind ? 2.95 : 2.2)); }

  /** Percent of gas the flight takes. */
  need(town) { return Math.round((TOWNS[town].gas * this.km(town)) / TOWNS[town].km); }

  /** Null when the course can be set, otherwise why not. */
  refuses(town) { return this.need(town) > this.gas - 10 ? "not-enough-gas" : null; }

  setCourse() { return this.refuses(this.chosen) ? false : ((this.ahead = null), (this.course = this.chosen)); }

  /** Minutes early (positive) or late (negative) with the letters for a town, or null without any. */
  margin(town) {
    const owed = this.letters.find((l) => l.town === town);
    return owed ? Math.round(owed.due - this.now - this.flight(town)) : null;
  }

  choose(step) {
    const names = Object.keys(TOWNS);
    this.chosen = names[(names.indexOf(this.chosen) + step + names.length) % names.length];
  }
}

/** What the towns have signalled about the weather. A forecast, which can be wrong. */
export const forecast = { from: "west", reaches: "Carrow", about: "15:00" };
