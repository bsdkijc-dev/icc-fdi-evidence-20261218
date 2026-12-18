#!/usr/bin/env bash
set -euo pipefail

# Automated publisher for icc-fdi-evidence -> GitHub, GitHub Pages, and Kaggle.
# Usage:
#   KAGGLE_USER=judicialcollege GITHUB_USER=your-github-user REPO_VISIBILITY=private ./publish_icc_fdi.sh
#
# Prerequisites:
#   - GitHub CLI (`gh`) authenticated via `gh auth login` (or GITHUB_TOKEN exported)
#   - Kaggle CLI (`kaggle`) configured via ~/.kaggle/kaggle.json (chmod 600)

REPO_NAME="${REPO_NAME:-icc-fdi-evidence}"
DATASET_SLUG="${DATASET_SLUG:-international-commercial-courts-fdi-evidence}"
KAGGLE_USER="${KAGGLE_USER:-judicialcollege}"
GITHUB_USER="${GITHUB_USER:-}"
REPO_VISIBILITY="${REPO_VISIBILITY:-private}" # "private" or "public"
KAGGLE_PUBLIC="${KAGGLE_PUBLIC:-false}"        # "false" = private, "true" = public
PAGES_MODE="${PAGES_MODE:-workflow}"           # "workflow" (GitHub Actions) or "legacy" (main:/docs)
COMMIT_MSG="${COMMIT_MSG:-Update ICC-FDI evidence package}"

echo "=== [1/6] Checking required tools ==="
for cmd in git python3 gh kaggle; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "ERROR: '$cmd' is not installed or not in PATH." >&2
    exit 1
  fi
done

# Resolve GitHub username from gh CLI if not provided
if [[ -z "$GITHUB_USER" ]]; then
  GITHUB_USER="$(gh api user --jq '.login')"
fi
echo "GitHub owner: $GITHUB_USER | Repo: $REPO_NAME ($REPO_VISIBILITY)"
echo "Kaggle owner: $KAGGLE_USER | Dataset: $DATASET_SLUG (public=$KAGGLE_PUBLIC)"

echo "=== [2/6] Validating dataset locally ==="
python3 src/validate.py --base-dir .

echo "=== [3/6] Updating data/dataset-metadata.json ==="
python3 - << EOF
import json
path = "data/dataset-metadata.json"
with open(path, "r", encoding="utf-8") as f:
    meta = json.load(f)
meta["id"] = "${KAGGLE_USER}/${DATASET_SLUG}"
with open(path, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
print("Updated dataset-metadata.json id ->", meta["id"])
EOF

echo "=== [4/6] Pushing to GitHub ==="
if [[ ! -d .git ]]; then
  git init -b main
fi
git add .
if ! git diff --cached --quiet; then
  git commit -m "$COMMIT_MSG"
fi

if ! gh repo view "${GITHUB_USER}/${REPO_NAME}" >/dev/null 2>&1; then
  gh repo create "${GITHUB_USER}/${REPO_NAME}" "--${REPO_VISIBILITY}" --source=. --remote=origin --push
else
  if ! git remote get-url origin >/dev/null 2>&1; then
    git remote add origin "https://github.com/${GITHUB_USER}/${REPO_NAME}.git"
  fi
  git push -u origin main
fi

echo "=== [5/6] Enabling GitHub Pages ==="
if [[ "$PAGES_MODE" == "workflow" ]]; then
  gh api --method POST "repos/${GITHUB_USER}/${REPO_NAME}/pages" \
    -f build_type="workflow" >/dev/null 2>&1 || \
  gh api --method PUT "repos/${GITHUB_USER}/${REPO_NAME}/pages" \
    -f build_type="workflow" >/dev/null 2>&1 || \
  echo "NOTE: Could not auto-enable GitHub Pages via API (may already be enabled, or private repo requires GitHub Pro/public visibility)."
else
  gh api --method POST "repos/${GITHUB_USER}/${REPO_NAME}/pages" \
    -f build_type="legacy" \
    -F source='{"branch":"main","path":"/docs"}' >/dev/null 2>&1 || \
  echo "NOTE: Could not auto-enable legacy Pages via API (may already be enabled, or private repo requires GitHub Pro/public visibility)."
fi

echo "=== [6/6] Uploading dataset to Kaggle ==="
FULL_DATASET_ID="${KAGGLE_USER}/${DATASET_SLUG}"
if kaggle datasets status "$FULL_DATASET_ID" >/dev/null 2>&1; then
  echo "Dataset exists; creating new version..."
  kaggle datasets version -p data/ -m "$COMMIT_MSG" --dir-mode zip
else
  echo "Creating new Kaggle dataset..."
  if [[ "$KAGGLE_PUBLIC" == "true" ]]; then
    kaggle datasets create -p data/ --dir-mode zip -u
  else
    kaggle datasets create -p data/ --dir-mode zip
  fi
fi

echo ""
echo "=== DONE ==="
echo "GitHub Repo  : https://github.com/${GITHUB_USER}/${REPO_NAME}"
echo "GitHub Pages : https://${GITHUB_USER}.github.io/${REPO_NAME}/"
echo "Kaggle Data  : https://www.kaggle.com/datasets/${FULL_DATASET_ID}"
