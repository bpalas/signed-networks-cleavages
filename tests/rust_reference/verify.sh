#!/usr/bin/env bash
# Run from the repository root with the pinned Julia environment installed.
set -euo pipefail
base=tests/rust_reference
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for threads in 1 2; do
    dest="$tmp/$threads"
    julia --project=julia/SignedRoles -t "$threads" "$base/generate.jl" "$dest"
    DF4_REPS_PCD=51 DF4_SEQ_H=10 julia --project=julia/SignedRoles -t "$threads" \
        julia/df4.jl "$dest/cl1.csv" "$dest/cl1-small.edges.arrow"
    for file in cl1-small.edges.arrow reference.json cl1.csv; do
        cmp "$base/golden/$file" "$dest/$file"
    done
done
