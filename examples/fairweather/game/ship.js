// The rules of Fairweather. Everything the interface may say or offer comes from here.

export const CLOUD_TOP = 900, CEILING = 2400, SACKS = 8, SAFE_SPEED = 3, LINE_REACH = 40, LOWEST_GAS = 25;

export class Ship {
  constructor(state = {}) {
    Object.assign(this, { height: 1240, climb: 0, speed: 9, gas: 86, sacks: SACKS, canvas: 2, torn: false, patching: 0, throwing: 0,
      moored: false, wind: { from: 300, strength: 4 }, mast: 6200, town: "Hollin", due: 14, notice: null,
      events: [] }, state); // What the rules did, for sounds and for the checks.
  }

  gasTrend() { return this.torn ? "falling" : "steady"; }

  /** Seconds until the gas is too low to fly, or null while it holds. */
  gasLeft() { return this.torn ? Math.max(0, (this.gas - LOWEST_GAS) / 0.2) : null; }

  /** Seconds until the ship is in the cloud, or null while it isn't sinking. */
  cloudIn() { return this.climb < -0.5 && this.height > CLOUD_TOP ? (this.height - CLOUD_TOP) / -this.climb : null; }

  /** Minutes early (positive) or late (negative) at the next town, or null without letters for it. */
  margin() { return this.due === null ? null : Math.round(this.due - this.mast / Math.max(this.speed, 1) / 60); }

  /** What the pilot can do now, each with the reason when the ship would refuse. */
  offers() {
    const offers = {};
    if (this.torn) offers.patch = this.canvas ? null : "no-canvas";
    if (this.cloudIn() !== null) offers["drop-ballast"] = this.sacks ? null : "none-left";
    if (this.mast <= LINE_REACH && !this.moored) offers["throw-line"] = this.speed > SAFE_SPEED ? "too-fast" : null;
    return offers;
  }

  dropBallast() {
    if (!("drop-ballast" in this.offers()) || !this.sacks) return false;
    this.sacks -= 1;
    this.events.push("sack dropped");
    this.climb += 1.6;
    return true;
  }

  throwLine(seconds) {
    if (this.offers()["throw-line"] !== null) return (this.throwing = 0);
    this.throwing = Math.min(1, this.throwing + seconds);
    if (this.throwing === 1) {
      Object.assign(this, { moored: true, throwing: 0, speed: 0, notice: { text: "Moored at " + this.town, letters: 12 } });
      this.events.push("moored", "letters handed over");
    }
    return this.throwing;
  }

  patch(seconds) {
    if (this.offers().patch !== null) return (this.patching = 0);
    this.patching = Math.min(1, this.patching + seconds / 4);
    if (this.patching === 1) {
      Object.assign(this, { torn: false, patching: 0, canvas: this.canvas - 1, climb: Math.max(this.climb, -0.2), notice: { text: "The patch holds" } });
      this.events.push("tear patched");
    }
    return this.patching;
  }

  tick(seconds) {
    if (this.torn) { this.gas = Math.max(0, this.gas - 0.2 * seconds); this.climb = Math.max(-6, this.climb - 0.05 * seconds); }
    this.height = Math.min(CEILING, this.height + this.climb * seconds);
    if (this.moored) return;
    this.mast = Math.max(0, this.mast - this.speed * seconds);
    if (this.due !== null) this.due -= seconds / 60;
  }
}
