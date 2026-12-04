const test = require("node:test");
const assert = require("node:assert");
const { orderTotal, orderSummary } = require("../src/{{API_DIR}}/orders");

test("orderTotal adds up items", () => {
  assert.strictEqual(orderTotal([{ cents: 250, qty: 2 }, { cents: 100, qty: 1 }]), 600);
});

test("orderSummary mentions the total", () => {
  assert.strictEqual(orderSummary([{ cents: 100, qty: 1 }]), "1 items, total $1.00");
});
