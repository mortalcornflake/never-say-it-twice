const { formatPrice } = require("../{{API_DIR}}/{{UTIL_FILE}}");

function addItem(cart, item) {
  return [...cart, item];
}

function cartLabel(cart) {
  const cents = cart.reduce((sum, item) => sum + item.cents * item.qty, 0);
  return `Cart (${cart.length}): ${formatPrice(cents)}`;
}

module.exports = { addItem, cartLabel };
