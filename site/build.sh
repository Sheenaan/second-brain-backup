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

# Copy the vault into Quartz's content folder. Anything not meant for the site is excluded here.
rm -rf "$QZ/content"
mkdir -p "$QZ/content"
( cd "$VAULT" && tar \
    --exclude=./.git --exclude=./.obsidian --exclude=./.site-build --exclude=./.trash \
    --exclude=./site --exclude=./templates \
    --exclude=./CLAUDE.md --exclude=./README.md --exclude=./log.md \
    --exclude=./raw --exclude=./2-Areas/tasks-overview.md --exclude='.gitkeep' --exclude='.gitignore' --exclude='.node-version' \
    -cf - . ) | ( cd "$QZ/content" && tar -xf - )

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
