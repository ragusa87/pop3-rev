#!/usr/bin/env bash
# Ranges behind open-populous docs/specs/level-design.md. Per-level output only ever goes to the scratch folder given.
set -euo pipefail
out=${1:?usage: run.sh SCRATCH_FOLDER}
here=$(cd "$(dirname "$0")" && pwd)
levels=${LEVELS:-$HOME/.wine/drive_c/GOG Games/Populous 3/levels}
export LEVELS=$levels CARGO_TARGET_DIR=$out/target PYTHONDONTWRITEBYTECODE=1
mkdir -p "$out"
cargo build -q --release --manifest-path "$here/Cargo.toml"
cd "$out"
python3 "$here/level_files.py" > tribes.txt
"$out/target/release/lvstats" "$levels" > sim.jsonl
python3 "$here/geo.py" > per_level.txt
python3 "$here/agg.py"
