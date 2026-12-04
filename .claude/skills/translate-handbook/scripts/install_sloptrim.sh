#!/usr/bin/env bash
# Clone sloptrim (https://github.com/seyedehsanhadi/sloptrim, Apache-2.0) into
# $REPO/refs/sloptrim at a pinned release, so that its pattern catalogue can be
# read while polishing the English edition. The clone is reference material
# only: refs/ is ignored by git, nothing here is vendored into the repository,
# and nothing in the clone is executed by this script.
#
#   install_sloptrim.sh [REPO]
#
# The pin is v0.9.7. It was chosen because it was already more than 7 days old
# when this skill was written (v0.9.8 was not), like the other tools this
# repository pins. To move the pin, change TAG and COMMIT together.
set -euo pipefail

TAG=v0.9.7
COMMIT=67bb11e3aa3c3fad84c9e3a3a7d7d348749a7067
URL=https://github.com/seyedehsanhadi/sloptrim.git

repo=${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)}
dest=$repo/refs/sloptrim

[ -d "$repo/books" ] || { echo "NG   $repo is not the handbooks repository (no books/)" >&2; exit 1; }

if [ -d "$dest/.git" ]; then
  head=$(git -C "$dest" rev-parse HEAD)
  if [ "$head" = "$COMMIT" ]; then
    echo "ok   sloptrim $TAG already at $dest"
    exit 0
  fi
  echo "NG   $dest is at $head, not $COMMIT ($TAG); remove it and run again" >&2
  exit 1
fi

mkdir -p "$repo/refs"
git clone --quiet --no-checkout "$URL" "$dest"
git -C "$dest" checkout --quiet --detach "$COMMIT"
head=$(git -C "$dest" rev-parse HEAD)
if [ "$head" != "$COMMIT" ]; then
  echo "NG   checked out $head, expected $COMMIT" >&2
  exit 1
fi
echo "new  sloptrim $TAG at $dest"
echo "     read: $dest/SKILL.md  $dest/references/patterns.md"
