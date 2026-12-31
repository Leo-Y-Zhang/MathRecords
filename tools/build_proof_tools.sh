#!/bin/sh
# Builds the three proof tools from pinned upstream files into DIR/bin:
#   kissat      finds each refutation and writes it down (DRAT)
#   drat-trim   checks it and rewrites it with the reason of every step (LRAT)
#   cake_lpr    checks that again; proved correct down to its machine code (CakeML), which is what is fetched
# For Linux on x86-64 with cc, make, git and curl. Usage: sh tools/build_proof_tools.sh DIR
set -eu
mkdir -p "$1/bin"
cd "$1"

fetch() { # address, file, SHA-256
  curl -sSfL -o "$2" "$1"
  echo "$3  $2" | sha256sum -c -
}

# The file vdw/DRAT.md pins by the same hash.
fetch https://raw.githubusercontent.com/marijnheule/drat-trim/2e3b2dc0ecf938addbd779d42877b6ed69d9a985/drat-trim.c \
  drat-trim.c d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee
cc -O2 -o bin/drat-trim drat-trim.c

# Release cake_lpr/v1.0.0. cake_lpr.S is the verified machine code, basis_ffi.c its small unverified wrapper for files.
cake=https://raw.githubusercontent.com/tanyongkiam/cake_lpr/033aad53d1733bd4b8ca41cf6f1b5fb5d84f8de2
fetch $cake/cake_lpr.S cake_lpr.S d20ceae0d8fe973a03a1ba8db623b2594161721ab9091305ae60cd581dcc78f7
fetch $cake/basis_ffi.c basis_ffi.c bd498883fdc0577d734a771fe8197c5ff571f2abdd769b8dc95d46818db5cbbc
cc -O2 -o bin/cake_lpr basis_ffi.c cake_lpr.S

# 4.0.1 made the recorded proofs. A tag can be moved, so its commit is checked as well.
git clone --quiet --depth 1 --branch rel-4.0.1 https://github.com/arminbiere/kissat.git kissat
test "$(git -C kissat rev-parse HEAD)" = 43f02cf3e992cb44653b35e5cb26f93281552ae0
(cd kissat && ./configure && make -C build -j"$(nproc)" kissat)
cp kissat/build/kissat bin/
bin/kissat --version
