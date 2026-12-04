import { formatCents } from "../format.js";

export function money(cents) {
  const el = document.createElement("span");
  el.className = "money";
  el.textContent = formatCents(cents);
  return el;
}
