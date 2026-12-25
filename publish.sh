#!/usr/bin/env bash
# Run from your normal authenticated terminal, once per new site.
set -euo pipefail
cd "$(dirname "$0")"
repo=venkeythemonkey/python-learning-venkat
url="https://github.com/$repo.git"
owner=$(gh api user --jq '.login')
if [[ "$owner" != "venkeythemonkey" ]]; then echo "Switch gh to venkeythemonkey first."; exit 1; fi
git rev-parse --verify main >/dev/null
if git remote get-url origin >/dev/null 2>&1; then
  [[ "$(git remote get-url origin)" == "$url" ]] || { echo 'Unexpected origin. No changes made.'; exit 1; }
else
  gh repo create "$repo" --public --description "Python Learning | Python for Data Engineering"
  git remote add origin "$url"
fi
echo "Repository: https://github.com/$repo"
if ! gh api "repos/$repo/pages" --silent 2>/dev/null; then
  gh api --method POST "repos/$repo/pages" -f build_type=workflow --silent ||
    echo 'Retrying Pages activation after first push.'
fi
git -c 'credential.https://github.com.helper=!gh auth git-credential' push --set-upstream origin main
if ! gh api "repos/$repo/pages" --silent 2>/dev/null; then
  gh api --method POST "repos/$repo/pages" -f build_type=workflow --silent
  gh workflow run pages.yml --repo "$repo" --ref main
fi
echo "Deployment status: https://github.com/$repo/actions"
echo "After the deployment turns green: https://venkeythemonkey.github.io/python-learning-venkat/"
