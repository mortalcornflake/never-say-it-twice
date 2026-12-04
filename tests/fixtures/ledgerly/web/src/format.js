// Money arrives from the API as integer cents.
export function formatCents(cents) {
  const sign = cents < 0 ? "-" : "";
  const abs = Math.abs(cents);
  const units = Math.floor(abs / 100);
  const rest = String(abs % 100).padStart(2, "0");
  return sign + "$" + units + "." + rest;
}

export function formatDate(iso) {
  return iso.slice(0, 10);
}
