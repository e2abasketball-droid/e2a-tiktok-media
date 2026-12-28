#!/bin/bash
# E2A Graphics Engine V2: small, fast bundle (the full public/ folder is 720 MB; GEV2 needs ~40 MB of it).
#   cd template && scripts/gev2-bundle.sh [out dir] [extra public dirs...]     baked animations: put them in public/gev2/anim or $GEV2_ANIM
set -e
cd "$(dirname "$0")/.."
OUT="${1:-/tmp/gev2/bundle/v2}"; shift || true
PUB="$(mktemp -d /tmp/gev2-pub-XXXX)"
trap 'rm -rf "$PUB"' EXIT
mkdir -p "$PUB/brand" "$PUB/players3d" "$PUB/gev2/anim"
cp public/anton.woff2 public/inter.woff2 "$PUB/"
cp public/brand/e2a-logo-2026.png "$PUB/brand/"
[ -f public/brand/isportcoach-logo.png ] && cp public/brand/isportcoach-logo.png "$PUB/brand/" || true   # client prototype (gitignored, scripts/isportcoach-brand-assets.sh)
cp public/barlow-condensed-800.ttf "$PUB/"   # display face of client houses (brandTheme.ts font), OFL
cp public/players3d/e2a_player_{off,def}_v32_straps.glb "$PUB/players3d/"
cp -r public/gev2/. "$PUB/gev2/"
[ -d "${GEV2_ANIM:-/tmp/gev2/anim}" ] && cp "${GEV2_ANIM:-/tmp/gev2/anim}"/*.json "$PUB/gev2/anim/" 2>/dev/null || true
[ -d "${GEV2_ATHLETES:-/tmp/gev2/athletes}" ] && mkdir -p "$PUB/gev2/athletes" && cp "${GEV2_ATHLETES:-/tmp/gev2/athletes}"/*.{glb,json} "$PUB/gev2/athletes/" 2>/dev/null || true
[ -d "${GEV2_ATHLETES:-/tmp/gev2/athletes}/tex" ] && cp -r "${GEV2_ATHLETES:-/tmp/gev2/athletes}/tex" "$PUB/gev2/athletes/" || true
ls "$PUB"/gev2/athletes/a4_*.glb > /dev/null 2>&1 || echo 'gev2: no A4 athletes found (GEV2_ATHLETES or public/gev2/athletes): specs need "cast": "v32"' >&2
[ -d "${GEV2_SEQ:-/tmp/gev2/seq}" ] && mkdir -p "$PUB/gev2/seq" && cp -rl "${GEV2_SEQ:-/tmp/gev2/seq}/." "$PUB/gev2/seq/" 2>/dev/null || true   # moving pictures of an edit ("still": "gev2/seq/<name>/####.jpg")
for d in "$@"; do cp -r "public/$d" "$PUB/$d"; done
node --input-type=module -e "
import {bundle} from '@remotion/bundler';
import fs from 'node:fs';
const t = Date.now();
// build beside it and swap: a render that starts meanwhile never finds a half-written bundle
const tmp = '$OUT.new-' + process.pid, old = '$OUT.old-' + process.pid;
fs.mkdirSync('$(dirname "$OUT")', {recursive: true});
await bundle({entryPoint: process.cwd() + '/src/gev2/entry.tsx', outDir: tmp, publicDir: '$PUB', onProgress: () => {}});
if (fs.existsSync('$OUT')) fs.renameSync('$OUT', old);
fs.renameSync(tmp, '$OUT');
fs.rmSync(old, {recursive: true, force: true});
console.log('bundle', '$OUT', ((Date.now() - t) / 1000).toFixed(1) + 's');
"
