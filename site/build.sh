#!/usr/bin/env bash
# Builds the private Quartz website from this vault.
# Output: dist/ (the finished site only; build tools are deleted afterwards).
# Cloudflare Workers: build command "bash site/build.sh", deploy command "npx wrangler deploy" (see wrangler.jsonc).
# Cloudflare Pages: build command "bash site/build.sh", build output directory "dist".
# Local preview: bash site/build.sh --serve
set -euo pipefail

QUARTZ_REPO="https://github.com/jackyzha0/quartz.git"
QUARTZ_REF="d25a6eabf96751ffca56f8a8139272def7a65041"   # Quartz 4.5.2, pinned for reproducible builds

VAULT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="$VAULT/.site-build"
QZ="$BUILD/quartz"

if [ ! -d "$QZ/.git" ] || [ "$(git -C "$QZ" rev-parse HEAD)" != "$QUARTZ_REF" ]; then
  rm -rf "$QZ"
  mkdir -p "$BUILD"
  git init -q "$QZ"
  git -C "$QZ" fetch -q --depth 1 "$QUARTZ_REPO" "$QUARTZ_REF"
  git -C "$QZ" checkout -q FETCH_HEAD
fi
( cd "$QZ" && npm ci --no-audit --no-fund --loglevel=error )

cp "$VAULT/site/quartz.config.ts" "$QZ/quartz.config.ts"
cp "$VAULT/site/quartz.layout.ts" "$QZ/quartz.layout.ts"
# Own additions to Quartz: page title from the first heading, the status line under each title
# (counter + component) and the readability styles.
cp "$VAULT/site/plugins/statusCounter.ts" "$QZ/quartz/plugins/transformers/statusCounter.ts"
cp "$VAULT/site/plugins/titleFromHeading.ts" "$QZ/quartz/plugins/transformers/titleFromHeading.ts"
cp "$VAULT/site/components/StatusBox.tsx" "$QZ/quartz/components/StatusBox.tsx"
cp "$VAULT/site/custom.scss" "$QZ/quartz/styles/custom.scss"

# D&D vault (repo Sheenaan/TST-goes-DND), placed at 2-Areas/dnd-vault at build time. Not a submodule:
# Cloudflare's clone step fails on private submodules. The latest main is fetched with the read-only
# token in build secret DND_REPO_TOKEN; a local clone in 2-Areas/dnd-vault (git-ignored) is used if present.
DND="$VAULT/2-Areas/dnd-vault"
if [ ! -f "$DND/CLAUDE.md" ]; then
  if [ -n "${DND_REPO_TOKEN:-}" ]; then
    rm -rf "$DND"
    AUTH="$(printf 'x-access-token:%s' "$DND_REPO_TOKEN" | base64 | tr -d '\n')"
    GIT_LFS_SKIP_SMUDGE=1 git -c http.extraHeader="Authorization: Basic $AUTH" \
      clone -q --depth 1 --branch main https://github.com/Sheenaan/TST-goes-DND.git "$DND"
    echo "D&D vault fetched: $(git -C "$DND" rev-parse --short HEAD)"
  else
    echo "WARNING: D&D vault not available (no local copy, no DND_REPO_TOKEN); building without it."
  fi
fi

# Copy the vault into Quartz's content folder. Anything not meant for the site is excluded here.
rm -rf "$QZ/content"
mkdir -p "$QZ/content"
( cd "$VAULT" && tar \
    --exclude=./.git --exclude=./.site-build --exclude=./.trash \
    --exclude=./site --exclude=./scripts --exclude=./.github --exclude=./dist --exclude=./templates --exclude=./2-Areas/dnd-vault \
    --exclude=./CLAUDE.md --exclude=./README.md --exclude=./log.md \
    --exclude=./raw --exclude=./4-Archive/tasks-overview.md --exclude='.gitkeep' --exclude='.gitignore' --exclude='.node-version' \
    -cf - . ) | ( cd "$QZ/content" && tar -xf - )

# D&D vault: copy only campaign and player material meant for reading. Left out: copyrighted rulebooks and
# references, player-only private folders, raw transcripts, templates, runbooks and scripts (see that repo's CLAUDE.md).
if [ -f "$DND/CLAUDE.md" ]; then
  mkdir -p "$QZ/content/2-Areas/dnd-vault"
  ( cd "$DND" && tar \
      --exclude=.git --exclude=1-game-resources/rules --exclude=1-game-resources/references \
      --exclude=private --exclude=raw --exclude=transcript.md --exclude=3-sessions/_template \
      --exclude='*.txt' --exclude='*.yaml' --exclude='*.xlsx' \
      --exclude='.git*' --exclude='*.pdf' --exclude='*.epub' --exclude='*.py' --exclude='.gitkeep' \
      -cf - 1-game-resources 2-player-material 3-sessions README.md ) | ( cd "$QZ/content/2-Areas/dnd-vault" && tar -xf - )
fi

# Home page: Quartz needs content/index.md; use the master catalogue.
sed 's/^# Home$/# Second brain/' "$VAULT/3-Resources/MOCs/home-moc.md" > "$QZ/content/index.md"

cd "$QZ"
if [ "${1:-}" = "--serve" ]; then
  npx quartz build --serve
  exit 0
fi
npx quartz build

# Keep only the finished site; Cloudflare must not upload node_modules (25 MB per-file limit).
rm -rf "$VAULT/dist"
mv "$QZ/public" "$VAULT/dist"
cd "$VAULT"
[ "${KEEP_BUILD:-0}" = "1" ] || rm -rf "$BUILD"
echo "Site built in dist/ ($(find dist -type f | wc -l) files)"
