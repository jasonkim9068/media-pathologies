#!/usr/bin/env bash
# Creates the GitHub repo, pushes, sets topics, opens the issues in ISSUES.md and makes the release.
# Needs: gh logged in as vinay-tr, a clean work tree on main. Safe to run again after a failure.
set -euo pipefail
cd "$(dirname "$0")"

owner=vinay-tr
repo=$owner/media-pathologies
tag=v1.0.0
about="Generate small video files with known defects, each with a JSON sidecar of expected ffprobe facts"

die() { echo "publish.sh: $*" >&2; exit 1; }

user=$(gh api user --jq .login) || die "gh is not logged in"
[ "$user" = "$owner" ] || die "gh is logged in as $user, expected $owner"
[ "$(git branch --show-current)" = main ] || die "not on main"
[ -z "$(git status --porcelain)" ] || die "uncommitted changes"
python3 -m unittest || die "tests failed"

if gh repo view "$repo" >/dev/null 2>&1; then
  git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$repo.git"
  git push -u origin main
else
  gh repo create "$repo" --public --description "$about" --source . --remote origin --push
fi

gh repo edit "$repo" --add-topic ffmpeg,ffprobe,video,testing,test-fixtures
gh api --method PUT "repos/$repo/private-vulnerability-reporting" --silent

existing=$(gh issue list --repo "$repo" --state all --limit 200 --json title --jq '.[].title')
tmp=$(mktemp -d)
trap 'rm -rf -- "${tmp:?}"' EXIT
# One file per "## " section: the first line is the title, the rest is the body.
awk -v dir="$tmp" '/^## /{n++; f=sprintf("%s/%02d", dir, n); print substr($0, 4) > f; next} n{print > f}' ISSUES.md
for file in "$tmp"/*; do
  title=$(head -n 1 "$file")
  if grep -Fxq -- "$title" <<<"$existing"; then
    echo "issue exists: $title"
    continue
  fi
  tail -n +2 "$file" | sed '1{/^$/d}' | gh issue create --repo "$repo" --title "$title" --label "good first issue" --body-file -
done

if gh release view "$tag" --repo "$repo" >/dev/null 2>&1; then
  echo "release exists: $tag"
else
  gh release create "$tag" --repo "$repo" --target main --title "$tag" \
    --notes "First release: 14 generated media files with known defects, a sidecar of expected ffprobe facts for each, and a verify command."
fi
echo "done: https://github.com/$repo"
