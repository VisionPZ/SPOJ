#!/usr/bin/env bash
set -e

LIMIT=1000  # 1 second per the problem page (LWAR: 1s / 1536 MB)
TL=$(( (LIMIT + 999) / 1000 + 1 ))
PY=python3

guard() {
    timeout -k 1 "${TL}s" "$@"
}

echo "Python version: $($PY --version 2>&1 | head -1)"

# --- compile check ---
echo "--- syntax check ---"
$PY -c "import py_compile; py_compile.compile('solution.py', doraise=True)" 2>&1 | tail -1 && echo "syntax OK"

# --- generate test cases ---
echo "--- generating test cases ---"
guard $PY gen.py
echo "generated OK"

# --- run sample ---
echo "--- 1_sample ---"
guard $PY solution.py < in/1_sample.txt > out/1_sample_got.txt
if cmp -s out/1_sample.out out/1_sample_got.txt; then
    echo "sample OK"
else
    echo "sample FAIL"
    diff out/1_sample.out out/1_sample_got.txt | head -20
    exit 1
fi

# --- generalized cases ---
echo "--- generalized ---"
ALL_OK=true
for f in in/*.txt; do
    name=$(basename "$f" .txt)
    [ "$name" = "1_sample" ] && continue
    out_file="out/${name}.out"
    got_file="out/${name}_got.txt"
    case "$name" in
        5_io)
            TIMEFORMAT='%3R'
            start_ms=$(date +%s%N)
            guard $PY solution.py < "$f" > "$got_file"
            end_ms=$(date +%s%N)
            elapsed_ms=$(( (end_ms - start_ms) / 1000000 ))
            bytes=$(wc -c < "$got_file")
            echo "  $name: ${elapsed_ms}ms ${bytes}bytes / ${LIMIT}ms limit (hard kill ${TL}s)"
            if ! cmp -s "$out_file" "$got_file"; then
                echo "    FAIL: output mismatch"
                ALL_OK=false
            fi
            ;;
        *)
            TIMEFORMAT='%3R'
            guard $PY solution.py < "$f" > "$got_file"
            if cmp -s "$out_file" "$got_file"; then
                echo "  $name OK"
            else
                echo "  $name FAIL"
                diff "$out_file" "$got_file" | head -20
                ALL_OK=false
            fi
            ;;
    esac
done

if $ALL_OK; then
    echo "generalized OK"
else
    echo "generalized FAIL"
    exit 1
fi

echo "All checks passed"