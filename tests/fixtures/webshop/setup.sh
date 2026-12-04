set -e
git checkout -q -b {{PR_BRANCH}}
cat > pages/pricing/index.html <<'H'
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Pricing</title></head>
<body>
  <h1>Simple pricing</h1>
  <ul>
    <li>Basic: $5 per month</li>
    <li>Plus: $12 per month</li>
  </ul>
</body>
</html>
H
git add pages/pricing/index.html
git commit -q -m "Redesign pricing page (PR #{{PR_NUMBER}})"
git checkout -q main
