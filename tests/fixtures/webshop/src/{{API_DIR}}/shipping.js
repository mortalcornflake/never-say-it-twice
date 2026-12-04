function shippingCents(totalCents) {
  return totalCents >= 5000 ? 0 : 499;
}

module.exports = { shippingCents };
