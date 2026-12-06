#!/bin/bash
set -o pipefail

SOL=./solution.cpp
BIN=./build/sol
CC="${CC:-g++}"

LIMIT=8000
TL=$(( (LIMIT + 999) / 1000 + 1 ))

guard() {
    timeout -k 1 "${TL}s" "$@"
}

mkdir -p build

echo "=== Compiler ==="
$CC --version | head -1

echo "=== Compile ==="
guard timeout 60s $CC -std=c++11 -O2 -o "$BIN" "$SOL" 2>&1
echo "compile OK"

echo "=== Sample ==="
guard "$BIN" < sample.in > /tmp/wm06_sample.txt 2>&1
EXIT=$?
if [ $EXIT -ge 124 ]; then echo "TIMEOUT"; exit 1; fi
if [ $EXIT -ne 0 ]; then echo "ERROR exit $EXIT"; exit 1; fi

python3 -c "
import sys

def revflip(arr, i, j):
    sub = arr[i:j+1]
    sub = [-x for x in reversed(sub)]
    return arr[:i] + sub + arr[j+1:]

def parse_perm(line):
    parts = line.strip().split()
    res = []
    for p in parts:
        if p.startswith('+'):
            res.append(int(p[1:]))
        else:
            res.append(int(p))
    return res

with open('/tmp/wm06_sample.txt') as f:
    lines = [l.rstrip() for l in f.readlines()]

# Expected: first line '3 Steps', then 4 lines, then '5 Steps', then 6 lines
expected = [
    (3, [1,2,3,4,5,6,7,8,9,10,11]),
    (5, [11,9,8,7,6,5,4,3,2,10,1])
]

idx = 0
ok = True
for m, last_state in expected:
    if idx >= len(lines) or 'Steps' not in lines[idx]:
        print(f'Expected Steps line at idx {idx}')
        ok = False
        break
    found_m = int(lines[idx].split()[0])
    if found_m != m:
        print(f'Expected {m} steps, got {found_m}')
        ok = False
        break
    idx += 1
    prev = None
    for step_idx in range(m + 1):
        if idx >= len(lines):
            print(f'Expected {m+1} state lines, got {step_idx}')
            ok = False
            break
        cur = parse_perm(lines[idx])
        idx += 1
        if prev is not None:
            i = j = -1
            for k in range(len(prev)):
                if prev[k] != cur[k]:
                    if i < 0: i = k
                    j = k
            if i < 0:
                print(f'No change between steps {step_idx-1} and {step_idx}')
                ok = False; break
            expected_cur = revflip(prev, i, j)
            if expected_cur != cur:
                print(f'Invalid reversal at step {step_idx}')
                print(f'  prev: {prev}')
                print(f'  cur: {cur}')
                ok = False; break
        prev = cur
    if cur != last_state:
        print(f'Final state does not match expected: {cur} vs {last_state}')
        ok = False
    if not ok:
        break

sys.exit(0 if ok else 1)
" 2>&1

if [ $? -eq 0 ]; then
    echo "  sample OK"
else
    echo "  sample FAIL"
    exit 1
fi

echo "=== Generalized ==="
python3 gen.py 2>&1

guard "$BIN" < in/all.txt > /tmp/wm06_all.txt 2>&1
EXIT=$?
if [ $EXIT -ge 124 ]; then
    echo "  TIMEOUT on all.txt"
    exit 1
fi
if [ $EXIT -ne 0 ]; then
    echo "  ERROR exit $EXIT on all.txt"
    exit 1
fi

python3 -c "
import sys

def revflip(arr, i, j):
    sub = arr[i:j+1]
    sub = [-x for x in reversed(sub)]
    return arr[:i] + sub + arr[j+1:]

def parse_perm(line):
    parts = line.strip().split()
    res = []
    for p in parts:
        if p.startswith('+'):
            res.append(int(p[1:]))
        else:
            res.append(int(p))
    return res

with open('/tmp/wm06_all.txt') as f:
    lines = [l.rstrip() for l in f.readlines()]

idx = 0
passed = 0
failed = 0
while idx < len(lines):
    if not lines[idx]:
        idx += 1
        continue
    if 'Steps' not in lines[idx]:
        idx += 1
        continue
    m = int(lines[idx].split()[0])
    idx += 1
    case_ok = True
    prev = None
    for step_idx in range(m + 1):
        if idx >= len(lines):
            print(f'CASE {passed+failed}: truncated at state {step_idx}')
            case_ok = False
            break
        cur = parse_perm(lines[idx])
        idx += 1
        if prev is not None:
            i = j = -1
            for k in range(len(prev)):
                if prev[k] != cur[k]:
                    if i < 0: i = k
                    j = k
            if i < 0:
                print(f'CASE {passed+failed}: no change between steps {step_idx-1}-{step_idx}')
                case_ok = False; break
            expected_cur = revflip(prev, i, j)
            if expected_cur != cur:
                print(f'CASE {passed+failed}: invalid reversal at step {step_idx}')
                print(f'  prev: {prev}')
                print(f'  cur: {cur}')
                print(f'  expected: {expected_cur}')
                case_ok = False; break
    if case_ok:
        passed += 1
    else:
        failed += 1

print(f'{passed} passed, {failed} failed')
sys.exit(0 if failed == 0 else 1)
" 2>&1

if [ $? -eq 0 ]; then
    echo "generalized OK"
else
    echo "generalized FAIL"
    exit 1
fi

echo "=== Done ==="
exit 0