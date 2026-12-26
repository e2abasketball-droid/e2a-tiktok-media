#!/bin/bash
# The engine at the present commit as one ZIP: code, models, textures, plays, tools, tests, guides (docs/graphics-engine-v2/PAQUETE.md is its LEEME). No node_modules, no
# baked bodies, no voice, no films.        tools/gev2/pack.sh <out.zip>
set -e
[ -n "$1" ] || { echo "usage: tools/gev2/pack.sh <out.zip>"; exit 1; }
OUT="$(realpath -m "$1")"; cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
[ -z "$(git status --porcelain -- template/src template/scripts template/public/gev2 tools docs/graphics-engine-v2)" ] || echo "pack: there are changes that are not committed; the ZIP holds the commit, not them" >&2
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
git rev-parse HEAD > "$TMP/COMMIT.txt"; git show HEAD:docs/graphics-engine-v2/PAQUETE.md > "$TMP/LEEME.md"
mapfile -t PLAYS < <(git ls-tree -r --name-only HEAD template/tactical/plays | grep gev2)
rm -f "$OUT"
git archive --format=zip --prefix=E2A_GRAPHICS_ENGINE_V3/ --add-file="$TMP/LEEME.md" --add-file="$TMP/COMMIT.txt" -o "$OUT" HEAD \
  template/src template/scripts template/public/gev2 template/public/brand template/public/anton.woff2 template/public/inter.woff2 template/public/players3d template/public/sfx/e2a \
  template/package.json template/package-lock.json template/tsconfig.json tools docs/graphics-engine-v2 music/README.md music/cinematic/library.json music/cinematic/cine-09.mp3 music/cinematic/cine-10.mp3 "${PLAYS[@]}"
ls -la "$OUT" | awk '{print $5, $9}'
