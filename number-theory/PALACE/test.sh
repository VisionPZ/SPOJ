#!/usr/bin/env bash
set -e

CC="${CC:-g++}"
STD="${STD:-c++17}"
LIMIT=3000
TL=$(( (LIMIT + 999) / 1000 + 1 ))

guard() {
  timeout -k 1 "${TL}s" "$@"
}

best() {
  local cmd="$1" infile="$2" label="$3" limit="$4"
  local best_ms=999999999
  for trial in 1 2 3; do
    start=$(date +%s%N)
    guard $cmd < "$infile" > /tmp/palace_out.txt 2>/dev/null || {
      echo "$label TIMEOUT killed at ${TL}s wall"
      return 1
    }
    end=$(date +%s%N)
    elapsed=$(( (end - start) / 1000000 ))
    if (( elapsed < best_ms )); then best_ms=$elapsed; fi
  done
  echo "$label $best_ms ms / ${limit}ms limit (hard kill ${TL}s)"
  if (( best_ms > limit )); then return 1; fi
  return 0
}

mkdir -p build
"$CC" --version | head -1
guard "$CC" -O2 -std="$STD" -o build/sol solution.cpp
echo "compile OK"

# Run 1_sample first
guard ./build/sol < in/1_sample.txt > /tmp/palace_out.txt
if ! diff -q /tmp/palace_out.txt out/1_sample.txt; then
  echo "FAIL sample"
  exit 1
fi
echo "sample OK"

# Run remaining cases
ALL_OK=1
for infile in in/*.txt; do
  name=$(basename "$infile" .txt)
  [ "$name" = "1_sample" ] && continue
  guard ./build/sol < "$infile" > /tmp/palace_out.txt
  expected="out/$name.txt"
  if ! diff -q /tmp/palace_out.txt "$expected"; then
    echo "FAIL $name"
    ALL_OK=0
  else
    echo "OK $name"
  fi
done

if [ "$ALL_OK" -eq 0 ]; then
  echo "generalized FAIL"
  exit 1
fi
echo "generalized OK"

# Time gate: worst-case file
best "./build/sol" "in/3_wide.txt" "worst case" "$LIMIT"

# Output gate: max output file
best "./build/sol" "in/4_random.txt" "output gate" "$LIMIT"
wc -c < /tmp/palace_out.txt | xargs echo "output gate bytes"

echo "All OK"
exit 0