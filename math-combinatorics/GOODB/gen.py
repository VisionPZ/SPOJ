#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 10**9 + 7
MAX_N = 300
SAMPLE = "3 2 1 0\n"

FACT = [1] * (MAX_N + 1)
for value in range(2, MAX_N + 1):
    FACT[value] = FACT[value - 1] * value % MOD
INV_FACT = [1] * (MAX_N + 1)
INV_FACT[MAX_N] = pow(FACT[MAX_N], MOD - 2, MOD)
for value in range(MAX_N, 0, -1):
    INV_FACT[value - 1] = INV_FACT[value] * value % MOD


def formula(n, w, t, r):
    if min(n, w, t, r) < 0 or w + t + r != n:
        return 0
    return FACT[n] * INV_FACT[w] % MOD * INV_FACT[t] % MOD * INV_FACT[r] % MOD


def brute(n, w, t, r):
    total = 0
    for sequence in itertools.product(range(3), repeat=n):
        counts = [sequence.count(kind) for kind in range(3)]
        if counts == [w, t, r]:
            total += 1
    return total % MOD


for n in range(0, 8):
    for w in range(n + 1):
        for t in range(n - w + 1):
            r = n - w - t
            assert formula(n, w, t, r) == brute(n, w, t, r), (n, w, t, r)


def oracle(text):
    tokens = text.split()
    values = [int(token) for token in tokens[:4]]
    while len(values) < 4:
        values.append(0)
    return f"{formula(*values)}\n"


assert oracle(SAMPLE) == "3\n"


def document(n, w, t, r):
    return f"{n} {w} {t} {r}\n"


entries = []
used = set()


def add(cls, label, text, seed="", raw=False):
    if text in used:
        raise ValueError(f"duplicate {cls} {label}: {text!r}")
    used.add(text)
    entries.append((cls, label, text, seed, raw))


def output_length(text):
    return len(oracle(text).encode("utf-8"))


add("01_sample", "sample", SAMPLE)
for text in ("1 1 0 0\n", "1 0 1 0\n", "1 0 0 1\n", "2 2 0 0\n", "2 0 2 0\n"):
    add("02_tiny", f"t{len(entries):02d}", text)
for text in ("100 100 0 0\n", "100 0 100 0\n", "100 0 0 100\n",
             "101 100 1 0\n", "101 0 100 1\n"):
    add("03_boundary", f"b{len(entries):02d}", text)
for text in ("100 50 50 0\n", "100 0 50 50\n", "100 50 0 50\n", "150 50 50 50\n"):
    add("04_structured", f"s{len(entries):02d}", text)
for text in ("250 100 100 50\n", "200 100 100 0\n", "150 100 50 0\n"):
    add("05_adversarial", f"a{len(entries):02d}", text)

add("08_max_input", "legal_max", document(300, 100, 100, 100))
add("09_max_output", "largest", document(120, 40, 40, 40))
add("10_format", "spaces", " 3   2 1   0 \n")
add("10_format", "leading_zeros", "003 002 001 000\n")
add("11_state", "repeated", "3 2 1 0\n3 2 1 0\n")
add("11_state", "two_lines", "6 2 2 2\n3 1 1 1\n")
add("12_numeric", "n201", document(201, 100, 100, 1))
add("12_numeric", "n102", document(102, 100, 1, 1))
add("12_numeric", "n103", document(103, 100, 2, 1))
add("13_long_run", "max_repeated", document(300, 100, 100, 100) * 256)
add("14_extreme", "combined", document(299, 100, 100, 99))
add("15_envelope", "no_final_newline", "3 2 1 0", raw=True)
add("15_envelope", "tabs", "3\t2\t1\t0\n")
add("15_envelope", "crlf", "3 2 1 0\r\n")

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    while True:
        n = generator.randint(1, 300)
        w = generator.randint(max(0, n - 200), min(100, n))
        t = generator.randint(max(0, n - w - 100), min(100, n - w))
        r = n - w - t
        text = document(n, w, t, r)
        if text not in used:
            break
    add("06_random", f"s{seed:02d}", text, seed=seed)

for w in range(4):
    for t in range(4):
        for r in range(4):
            n = w + t + r
            if not 1 <= n <= 6:
                continue
            text = document(n, w, t, r)
            if text in used:
                continue
            add("07_exhaustive", f"e{w}{t}{r}", text)

target = max(output_length(entry[2]) for entry in entries)
index = next(position for position, entry in enumerate(entries)
             if entry[0] == "09_max_output")
if output_length(entries[index][2]) < target:
    best_text = None
    best_length = 0
    for w in range(101):
        for t in range(101):
            for r in range(101):
                text = document(w + t + r, w, t, r)
                if text in used:
                    continue
                length = output_length(text)
                if length > best_length:
                    best_length = length
                    best_text = text
    if best_length > output_length(entries[index][2]):
        used.discard(entries[index][2])
        entries[index] = ("09_max_output", "largest", best_text, "", False)
        used.add(best_text)

max_input_bytes = max(len(entry[2].encode("utf-8")) for entry in entries)
max_output_bytes = max(output_length(entry[2]) for entry in entries)

suite = Suite("GOODB", oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes,
              max_output_bytes=max_output_bytes)
for cls, label, text, seed, raw in entries:
    suite.add(cls, label, text, seed=seed, raw=raw)

suite.skip("16_recursion", "no recursion exists: the multinomial is a closed form")
suite.skip("17_memory", "the largest state is four 64-bit integers and no table")
suite.skip("18_precision", "every operation is exact modular integer arithmetic")
suite.skip("19_collision", "no hashing is used anywhere in this computation")
suite.skip("20_heuristic_trap", "the multinomial is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
