const { formatPrice } = require("./{{UTIL_FILE}}");

function orderTotal(items) {
  return items.reduce((sum, item) => sum + item.cents * item.qty, 0);
}

function orderSummary(items) {
  return `${items.length} items, total ${formatPrice(orderTotal(items))}`;
}

module.exports = { orderTotal, orderSummary };
