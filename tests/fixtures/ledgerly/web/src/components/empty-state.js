export function emptyState(message) {
  const el = document.createElement("p");
  el.className = "empty";
  el.textContent = message || "Nothing here yet.";
  return el;
}
