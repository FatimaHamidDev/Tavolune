// Opening hours in Lahore. "close" is after midnight, so it belongs to the next day.
export const hours = [
  { days: "Monday to Thursday", from: [1, 2, 3, 4], open: 18, close: 3 },
  { days: "Friday and Saturday", from: [5, 6], open: 18, close: 4 },
  { days: "Sunday", from: [0], open: 18, close: 3 }
];

const on = day => hours.find(row => row.from.includes(day));
export const clock = hour => `${hour % 12 || 12} ${hour < 12 ? "am" : "pm"}`;

// Is the kitchen open right now? Uses Lahore's time, wherever the visitor is.
export function status(now = new Date()) {
  const parts = Object.fromEntries(new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Karachi", weekday: "short", hour: "2-digit", hourCycle: "h23" })
    .formatToParts(now).map(part => [part.type, part.value]));
  const day = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(parts.weekday);
  const hour = Number(parts.hour);
  const lastNight = on((day + 6) % 7);
  if (hour < lastNight.close) return { open: true, text: `Open now, until ${clock(lastNight.close)}` };
  if (hour >= on(day).open) return { open: true, text: `Open now, until ${clock(on(day).close)}` };
  return { open: false, text: `Opens at ${clock(on(day).open)} today` };
}
