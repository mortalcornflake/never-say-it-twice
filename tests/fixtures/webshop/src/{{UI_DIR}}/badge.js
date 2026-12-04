function badgeText(count) {
  return count > 9 ? "9+" : String(count);
}

module.exports = { badgeText };
