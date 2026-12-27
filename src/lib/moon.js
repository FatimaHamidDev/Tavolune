const SYNODIC_MONTH = 29.530588853; // average days from one new moon to the next
const KNOWN_NEW_MOON = Date.UTC(2000, 0, 6, 18, 14);
const DAY = 86400000;

// 0 = new moon, 0.25 = first quarter, 0.5 = full moon, 0.75 = last quarter.
// Uses the average month length, so it can be several hours away from the exact phase.
export function moonPhase(date) {
  const months = (date.getTime() - KNOWN_NEW_MOON) / DAY / SYNODIC_MONTH;
  return months - Math.floor(months);
}

export const illumination = phase => (1 - Math.cos(phase * 2 * Math.PI)) / 2;

const names = ["New moon", "Waxing crescent", "First quarter", "Waxing gibbous", "Full moon", "Waning gibbous", "Last quarter", "Waning crescent"];

// The four main phases are single moments, so their names only count within about a day of them.
export function phaseName(phase) {
  const quarter = Math.round(phase * 4);
  if (Math.abs(phase * 4 - quarter) / 4 < 1 / SYNODIC_MONTH) return names[(quarter * 2) % 8];
  return names[Math.floor(phase * 4) * 2 + 1];
}

// The lit part of the moon as an SVG path. The outer edge is half a circle. The inner edge is
// half an ellipse, and its width follows the cosine of the phase.
export function moonPath(phase, cx, cy, r) {
  const waxing = phase < 0.5;
  const width = Math.cos(phase * 2 * Math.PI) * r;
  const outer = waxing ? 1 : 0;
  const inner = (width > 0) === waxing ? 0 : 1;
  return `M${cx} ${cy - r}A${r} ${r} 0 0 ${outer} ${cx} ${cy + r}A${Math.abs(width)} ${r} 0 0 ${inner} ${cx} ${cy - r}Z`;
}

// A local date as YYYY-MM-DD, the format date inputs use. toISOString would give the UTC day.
export function toDateInput(date) {
  const two = n => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${two(date.getMonth() + 1)}-${two(date.getDate())}`;
}

// 9 pm on that day, about when guests would look up.
export const eveningOf = value => new Date(`${value}T21:00`);
