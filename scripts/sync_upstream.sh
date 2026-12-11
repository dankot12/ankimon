#!/usr/bin/env bash
# Merge h0tp-ftw/ankimon's main into the current branch.
#
# Sets changed=true in $GITHUB_OUTPUT when there is a new merge commit to push.
# Exits non-zero, leaving the branch as it was, when a person has to do the merge.
set -euo pipefail

UPSTREAM_URL="${UPSTREAM_URL:-https://github.com/h0tp-ftw/ankimon.git}"
OUTPUT="${GITHUB_OUTPUT:-/dev/stdout}"

git fetch --no-tags "$UPSTREAM_URL" main
upstream=$(git rev-parse FETCH_HEAD)

if git merge-base --is-ancestor "$upstream" HEAD; then
  echo "Already up to date with upstream."
  echo "changed=false" >> "$OUTPUT"
  exit 0
fi

before=$(git rev-parse HEAD)
count=$(git rev-list --count "HEAD..$upstream")
if ! git merge --no-ff -m "Sync $count commit(s) from h0tp-ftw/ankimon" "$upstream"; then
  echo "::error::Upstream changes conflict with yours. Merge by hand. Conflicting files:"
  git diff --name-only --diff-filter=U
  git merge --abort
  exit 1
fi

# The token GitHub Actions provides is not allowed to push workflow changes.
if ! git diff --quiet "$before" HEAD -- .github/workflows; then
  echo "::error::Upstream changed files in .github/workflows. Merge by hand:"
  git diff --name-only "$before" HEAD -- .github/workflows
  git reset -q --hard "$before"
  exit 1
fi

echo "Merged $count commit(s) from upstream."
echo "changed=true" >> "$OUTPUT"
