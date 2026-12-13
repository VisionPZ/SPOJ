#!/usr/bin/env python3
import random
import sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 10000007
PAIRS = [(n, r) for n in range(1, 101) for r in range(1, 101)]


def answer(n, r):
    if r <= 0:
        return 1 if n == 0 else -1
    if n < r:
        return -1
    return comb(n - 1, r - 1) % MOD


def brute(n, r):
    if r == 0:
        return 1 if n == 0 else -1
    if n < r:
        return -1
    total = 0

    def walk(left, friends):
        nonlocal total
        if friends == 1:
            total += 1 if left >= 1 else 0
            return
        for give in range(1, left - (friends - 1) + 1):
            walk(left - give, friends - 1)

    walk(n, r)
    return total % MOD


for small_n in range(1, 13):
    for small_r in range(1, 7):
        assert answer(small_n, small_r) == brute(small_n, small_r), (small_n, small_r)


def document(n, r, separator=" ", ending="\n"):
    return f"{n}{separator}{r}{ending}"


def oracle(text):
    tokens = text.split()
    return f"{answer(int(tokens[0]), int(tokens[1]))}\n"


SAMPLE = document(2, 1)
assert oracle(SAMPLE) == "1\n"
assert oracle(document(4, 2)) == "3\n"

MAX_OUTPUT_PAIR = max(PAIRS, key=lambda pair: len(oracle(document(*pair))))
used = {MAX_OUTPUT_PAIR}
cases = []


def take(n, r):
    assert (n, r) not in used, (n, r)
    used.add((n, r))
    return document(n, r)


def take_many(pairs):
    return [take(n, r) for n, r in pairs if (n, r) not in used]


def add(cls, label, text, raw=False, seed=""):
    cases.append({"class": cls, "label": label, "text": text, "raw": raw, "seed": seed})


def add_many(cls, texts):
    for index, text in enumerate(texts):
        add(cls, f"c{index:03d}", text)


used.add((2, 1))
add_many("02_tiny", take_many([(1, 1), (1, 2), (2, 2), (1, 100)]))
add_many("03_boundary", take_many([(100, 1), (99, 100), (99, 99), (100, 2), (99, 1)]))
add_many("04_structured", take_many([(50, 25), (50, 26), (10, 5), (10, 1), (7, 7), (8, 3)]))
add_many("05_adversarial", take_many([(100, 50), (99, 50), (100, 51)]))


def random_document(rng, count):
    while True:
        pair = (rng.randint(1, 100), rng.randint(1, 100))
        if pair not in used:
            used.add(pair)
            return document(*pair)


for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    add("06_random", f"s{seed:02d}", random_document(rng, 1), seed=seed)


def exhaustive_blocks():
    index = 0
    for n in range(1, 11):
        for r in range(1, 11):
            if (n, r) in used:
                continue
            used.add((n, r))
            index += 1
            yield f"p{index:03d}_{n}_{r}", document(n, r)


for label, text in exhaustive_blocks():
    add("07_exhaustive", label, text)
add("08_max_input", "both_max", document(100, 100))
add("09_max_output", f"pair_{MAX_OUTPUT_PAIR[0]}_{MAX_OUTPUT_PAIR[1]}", document(*MAX_OUTPUT_PAIR))
add_many("10_format", [
    " 3   2 \n",
    "3\t2\n",
    "3 2\r\n",
])
add_many("12_numeric", take_many([(100, 99), (99, 98), (97, 96)]))
add("13_long_run", "max_pair", take(100, 98))
add("14_extreme", "combined_maxima", take(100, 97))
add("15_envelope", "no_final_newline", "4 2", raw=True)
add("15_envelope", "tabs", "5\t3\n")
add("15_envelope", "crlf", "6 4\r\n")
add("15_envelope", "leading_and_trailing_spaces", " 11  7 \n")
add("18_precision", "mod_above_64_bit", take(96, 49))

max_input = max(len(case["text"].encode("ascii")) for case in cases)
max_output = max(len(oracle(case["text"]).encode("ascii")) for case in cases)
suite = Suite("MAY99_4", oracle, ROOT, level=2,
              max_input_bytes=max_input, max_output_bytes=max_output)
suite.sample(SAMPLE)
for case in cases:
    suite.add(case["class"], case["label"], case["text"], raw=case["raw"], seed=case["seed"])
suite.skip("11_state", "a single case per document leaves no state to leak between runs")
suite.skip("16_recursion", "the computation is one iterative 100 by 100 table, with no recursion")
suite.skip("17_memory", "the largest allocation is a 101 by 101 int table, far under any limit")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the solution")
suite.skip("20_heuristic_trap", "the modulus is composite but both prime factors exceed 99, so no inverse heuristic diverges")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
