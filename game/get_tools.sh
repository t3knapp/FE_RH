#!/bin/sh
# Fetches what build.py compiles with: the headers of the Sacred Stones decomp, and the compiler the game was
# made with. Both at fixed versions, into build/fireemblem8u. Takes about a minute.
set -e
DECOMP_COMMIT=${DECOMP_COMMIT:-9b69898c1e27fa9e17283372aeb46b6bd160ee17}
AGBCC_COMMIT=${AGBCC_COMMIT:-da598c1d918402c42c0c0d7128ba14567f3175e9}

cd "$(dirname "$0")"
mkdir -p build
cd build

fetch() { # address, commit, folder
    rm -rf "$3"
    git init -q "$3"
    git -C "$3" fetch -q --depth 1 "$1" "$2"
    git -C "$3" checkout -q FETCH_HEAD
}

fetch https://github.com/pret/agbcc "$AGBCC_COMMIT" agbcc
(cd agbcc && ./build.sh)
fetch https://github.com/FireEmblemUniverse/fireemblem8u "$DECOMP_COMMIT" fireemblem8u
(cd agbcc && ./install.sh ../fireemblem8u)
rm -rf agbcc fireemblem8u/.git
