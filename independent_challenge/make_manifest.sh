#!/bin/sh
# Regenerates MANIFEST.sha256 (all tracked files of independent_challenge/ except the manifest itself).
# Run from the repository root:  sh independent_challenge/make_manifest.sh
set -e
cd "$(git rev-parse --show-toplevel)"
git ls-files independent_challenge | grep -v '^independent_challenge/MANIFEST.sha256$' | LC_ALL=C sort | while IFS= read -r f; do
  sha256sum "$f"
done > independent_challenge/MANIFEST.sha256
wc -l < independent_challenge/MANIFEST.sha256
