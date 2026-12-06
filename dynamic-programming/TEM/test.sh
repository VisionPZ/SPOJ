#!/run/current-system/sw/bin/bash
set -e

CC=${CC:-g++}
CFLAGS="-O2 -std=c++11 -DNDEBUG"
LIMIT=2316
TL=$(( (LIMIT + 999) / 1000 + 1 ))

guard() {
  local dur=$1
  shift
  timeout -k 1 "$dur" "$@"
}

echo "Compiler: $($CC --version | head -1)"

mkdir -p build
rm -f build/*

guard 600 $CC $CFLAGS -o build/sol solution.cpp
echo "compile OK"

echo "--- 1_sample ---"
guard "$TL" ./build/sol < in/1_sample.txt > build/1_sample_out.txt
if ! cmp -s build/1_sample_out.txt out/1_sample.out; then
  echo "FAIL sample"
  diff build/1_sample_out.txt out/1_sample.out
  exit 1
fi
echo "sample OK"

ALL_OK=true
for infile in in/[0-9]*.txt; do
  base=$(basename "$infile" .txt)
  num="${base%%_*}"
  outbase="out/${base}.out"
  if [ ! -f "$outbase" ]; then
    continue
  fi
  if [ "$num" = "1" ]; then
    continue
  fi
  echo "--- $base ---"
  start=$(date +%s%N)
  guard "$TL" ./build/sol < "$infile" > "build/${base}_out.txt"
  rc=$?
  end=$(date +%s%N)
  elapsed_ms=$(( (end - start) / 1000000 ))
  if [ $rc -ge 124 ]; then
    echo "TIMEOUT killed at ${elapsed_ms}ms / ${LIMIT}ms limit"
    ALL_OK=false
    continue
  fi
  if cmp -s "build/${base}_out.txt" "$outbase"; then
    echo "OK ${elapsed_ms}ms"
  else
    echo "FAIL ${elapsed_ms}ms"
    diff "build/${base}_out.txt" "$outbase"
    ALL_OK=false
  fi
done

echo "--- time gate (worst case) ---"
BEST_MS=999999
for _ in 1 2 3; do
  start=$(date +%s%N)
  guard "$TL" ./build/sol < in/7_wide_large.txt > /dev/null
  end=$(date +%s%N)
  ms=$(( (end - start) / 1000000 ))
  if [ $ms -lt $BEST_MS ]; then BEST_MS=$ms; fi
done
echo "worst case ${BEST_MS}ms / ${LIMIT}ms limit"

echo "--- output gate ---"
BEST_MS=999999
for _ in 1 2 3; do
  start=$(date +%s%N)
  guard "$TL" ./build/sol < in/10_io.txt > build/io_out.txt
  end=$(date +%s%N)
  ms=$(( (end - start) / 1000000 ))
  if [ $ms -lt $BEST_MS ]; then BEST_MS=$ms; fi
done
BYTES=$(wc -c < build/io_out.txt)
echo "output gate ${BEST_MS}ms / ${BYTES} bytes / ${LIMIT}ms limit"
cmp -s build/io_out.txt out/10_io.out
echo "output cmp OK"

if [ "$ALL_OK" = true ]; then
  echo "all OK"
  exit 0
else
  echo "some FAIL"
  exit 1
fi