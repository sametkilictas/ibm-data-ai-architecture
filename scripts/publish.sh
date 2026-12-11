#!/usr/bin/env bash
# Make gh-pages hold exactly what a browser needs from this commit, and push it if anything changed.
# Run by .github/workflows/publish.yml. Set PUBLISH_DRY_RUN=1 to stop before the push.
set -euo pipefail

FILES="index.html whiteboarding.html designer.html sources.html feed.xml sitemap.xml favicon.svg apple-touch-icon.png og-architecture.png og-whiteboarding.png og-designer.png"
root=$(git rev-parse --show-toplevel)
live=$(mktemp -d)
out=${GITHUB_OUTPUT:-/dev/null}

git -C "$root" fetch --quiet --depth 1 origin gh-pages
git -C "$root" worktree add --quiet --detach "$live" FETCH_HEAD
cd "$live"
git rm -rq --ignore-unmatch .
for f in $FILES; do cp "$root/$f" .; done
cp -r "$root/fonts" .
touch .nojekyll
git add -A

if git diff --cached --quiet; then
  echo "The live pages already match this commit."
  echo "changed=false" >> "$out"
  exit 0
fi
git diff --cached --stat
subject=$(git -C "$root" log -1 --format=%s)
sha=$(git -C "$root" rev-parse --short HEAD)
git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
  commit --quiet -m "Publish $sha: $subject"
if [ "${PUBLISH_DRY_RUN:-}" = "1" ]; then
  echo "Dry run: not pushed."
  echo "changed=false" >> "$out"
  exit 0
fi
git push --quiet origin HEAD:gh-pages
echo "changed=true" >> "$out"
