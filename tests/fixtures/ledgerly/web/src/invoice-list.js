import { formatCents } from "./format.js";
import { statusBadge } from "./components/status-badge.js";

export function renderInvoiceList(root, invoices) {
  const list = document.createElement("ul");
  for (const inv of invoices) {
    const item = document.createElement("li");
    item.textContent = inv.invoiceNumber + " " + inv.customerName + " " + formatCents(inv.totalCents) + " ";
    item.appendChild(statusBadge(inv.status));
    list.appendChild(item);
  }
  root.appendChild(list);
}
