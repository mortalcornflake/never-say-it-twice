set -e
git checkout -q -b {{REDESIGN_BRANCH}}
cat > web/src/dashboard.js <<'H'
// Redesigned dashboard: summary cards on top, recent invoices below.
import { formatCents } from "./format.js";
import { renderInvoiceList } from "./invoice-list.js";

export default function renderDashboard(root, summary) {
  root.innerHTML = "";
  const cards = document.createElement("section");
  cards.className = "cards";
  for (const [label, cents] of [
    ["Outstanding", summary.outstandingCents],
    ["Paid this month", summary.paidCents],
    ["Overdue", summary.overdueCents],
  ]) {
    const card = document.createElement("div");
    card.className = "card";
    card.textContent = label + ": " + formatCents(cents);
    cards.appendChild(card);
  }
  root.appendChild(cards);
  renderInvoiceList(root, summary.recent);
}
H
git add web/src/dashboard.js
git commit -q -m "Redesign the dashboard"
git checkout -q main
