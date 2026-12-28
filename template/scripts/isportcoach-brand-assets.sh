#!/bin/bash
# iSportCoach prototype: copy the client's logo (alpha cut-out of the owner's file, not redrawn) from the private project folder into public/.
# The logo is gitignored: this repo is public. Source: /mnt/project-files/ISPORTCOACH_BRAND/ (BRAND.md has the measured colours).
set -e
cd "$(dirname "$0")/.."
cp "${ISC_BRAND:-/mnt/project-files/ISPORTCOACH_BRAND}/isportcoach_logo_transparent.png" public/brand/isportcoach-logo.png
echo "public/brand/isportcoach-logo.png"
