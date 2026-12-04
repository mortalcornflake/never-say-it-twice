const test = require("node:test");
const assert = require("node:assert");
const { addItem, cartLabel } = require("../src/{{UI_DIR}}/cart");

test("addItem appends", () => {
  assert.strictEqual(addItem([], { cents: 100, qty: 1 }).length, 1);
});

test("cartLabel shows count and price", () => {
  assert.strictEqual(cartLabel([{ cents: 500, qty: 1 }]), "Cart (1): $5.00");
});
