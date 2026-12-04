// Dashboard: a plain list of totals.
import { formatCents } from "./format.js";
import { renderInvoiceList } from "./invoice-list.js";

export default function renderDashboard(root, summary) {
  root.innerHTML = "";
  const heading = document.createElement("h1");
  heading.textContent = "Outstanding: " + formatCents(summary.outstandingCents);
  root.appendChild(heading);
  renderInvoiceList(root, summary.recent);
}
