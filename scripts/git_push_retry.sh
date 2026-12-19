#!/usr/bin/env bash
# Shared commit+push helper for all Tekron cloud workflows.
# GitHub Actions agents can push at the same time; retry with rebase so a
# concurrent workflow never fails the farm. Usage:
#   COMMIT_MESSAGE="..." bash scripts/git_push_retry.sh path1 path2
set -euo pipefail

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

if [ "$#" -gt 0 ]; then
  git add "$@"
else
  git add -A
fi

if git diff --staged --quiet; then
  echo "No changes to commit."
  exit 0
fi

git commit -m "${COMMIT_MESSAGE:-chore: automated update $(date -u +%F-%H%M)}"

for attempt in 1 2 3 4 5; do
  git pull --rebase origin main
  if git push origin HEAD:main; then
    echo "Pushed successfully on attempt ${attempt}."
    exit 0
  fi
  echo "Push attempt ${attempt} rejected (concurrent writer); rebasing and retrying..."
  sleep $((attempt * 5))
done

echo "Push failed after 5 attempts."
exit 1
