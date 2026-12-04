set -e
git checkout -q -b {{PR_BRANCH}}
cat > docs/changelog.md <<'H'
# Changelog

## 0.2.0

- Notes can be created with messy titles; spaces are tidied.

## 0.1.0

- First release: create and read notes.
H
git add docs/changelog.md
git commit -q -m "Rewrite changelog (PR #{{PR_NUMBER}})"
git checkout -q main
