#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "89 89\n19 100\n61 19\n0 0\n"
SAMPLE_OUT = "89 89 2\n19 100 5\n61 19 0\n"
MAXV = 999999999
CYCLE = {89, 145, 42, 20, 4, 16, 37, 58}


def next_value(value):
    total = 0
    while value > 0:
        digit = value % 10
        total += digit * digit
        value //= 10
    return total


def positions(start):
    seen = {}
    value = start
    index = 0
    while value not in seen:
        seen[value] = index
        index += 1
        value = next_value(value)
    return seen


@lru_cache(maxsize=None)
def answer(a, b):
    first = positions(a)
    second = positions(b)
    common = set(first) & set(second)
    if not common:
        return 0
    return min(first[value] + second[value] + 2 for value in common)


def oracle(text):
    tokens = text.split()
    lines = []
    position = 0
    while position + 1 < len(tokens):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        if a == 0 and b == 0:
            break
        lines.append(f"{a} {b} {answer(a, b)}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_OUT
assert answer(89, 89) == 2
assert answer(1, 1) == 2
assert answer(1, 2) == 0
assert answer(61, 19) == 0
assert answer(19, 100) == 5


def sequence(start):
    values = []
    seen = set()
    value = start
    while value not in seen:
        seen.add(value)
        values.append(value)
        value = next_value(value)
    return values


def brute(a, b):
    first = sequence(a)
    second = sequence(b)
    best = 0
    for index, value in enumerate(first):
        if value in second:
            total = index + second.index(value) + 2
            if best == 0 or total < best:
                best = total
    return best


for a in range(1, 100):
    for b in range(1, 100):
        assert answer(a, b) == brute(a, b)
        assert answer(a, b) == answer(b, a)
for a in range(1, 2000):
    assert sequence(a)[-1] in CYCLE | {1}


def document(cases):
    return "".join(f"{a} {b}\n" for a, b in cases) + "0 0\n"


entries = []


def add(cls, label, text, seed="", raw=False):
    entries.append({"cls": cls, "label": label, "text": text,
                    "seed": seed, "raw": raw})


def add_many(cls, items):
    for index, item in enumerate(items):
        if isinstance(item, tuple):
            label, text, raw = item
            add(cls, label, text, raw=raw)
        else:
            add(cls, f"c{index:03d}", item)


add("01_sample", "sample", SAMPLE)

add_many("02_tiny", [
    document([]),
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 4)]),
    document([(89, 58)]),
    document([(19, 82)]),
])

add_many("03_boundary", [
    document([(MAXV, MAXV)]),
    document([(MAXV, MAXV - 1)]),
    document([(1, MAXV)]),
    document([(MAXV, 1)]),
    document([(100000000, MAXV)]),
    document([(99999999, 100000000)]),
    document([(MAXV, 89)]),
    document([(2, MAXV)]),
])

add_many("04_structured", [
    document([(value, value) for value in range(1, 51)]),
    document([(value, 1) for value in range(1, 101)]),
    document([(value, 89) for value in range(1, 101)]),
    document([(value, value + 1) for value in range(1, 101)]),
    document([(2 * value, 2 * value + 2) for value in range(1, 101)]),
])

zero_pairs = [(a, b) for a in range(1, 120) for b in range(1, 120)
              if answer(a, b) == 0][:40]
long_pairs = sorted(((a, b) for a in range(1, 200) for b in range(1, 200)),
                    key=lambda pair: answer(*pair), reverse=True)[:40]
mid_pairs = [(a, b) for a in range(1, 60) for b in range(1, 60)
             if answer(a, b) >= 12][:40]
assert len(zero_pairs) == 40
assert len(mid_pairs) == 40
add_many("05_adversarial", [
    document(zero_pairs),
    document(long_pairs),
    document(mid_pairs),
])

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    cases = [(generator.randint(1, MAXV), generator.randint(1, MAXV))
             for _ in range(20)]
    add("06_random", f"s{seed:02d}", document(cases), seed=seed)

space = [(a, b) for a in range(1, 7) for b in range(1, 7)]
for start in range(0, len(space), 12):
    add("07_exhaustive", f"g{start:03d}", document(space[start:start + 12]))

MAX_INPUT = document([(MAXV, MAXV)] * 100000)
best_partner = max(range(100000000, 1000000000, 997),
                   key=lambda value: (len(f"{MAXV} {value} {answer(MAXV, value)}"),
                                      answer(MAXV, value)))
MAX_OUTPUT = document([(MAXV, best_partner)] * 100000)
add("08_max_input", "many_max_cases", MAX_INPUT)
add("09_max_output", "long_answer", MAX_OUTPUT)

add_many("10_format", [
    " 89   89 \n19\t100\n61 19\n0 0\n",
    "\n\n89 89\n\n19 100\n\n0 0\n\n",
    "1  2\n0 0",
])

add_many("11_state", [
    document([(89, 89), (89, 89)]),
    document([(19, 100), (100, 19)]),
    document([(89, 89), (19, 100), (89, 89)]),
    document([(MAXV, MAXV), (1, 1), (MAXV, MAXV)]),
])

add_many("12_numeric", [
    document([(999999998, 999999997)]),
    document([(1, 999999998)]),
    document([(500000000, 500000001)]),
    document([(123456789, 987654321)]),
    document([(999999997, 999999996)]),
])

add("13_long_run", "many_max_cases", document([(MAXV, MAXV)] * 50000))
add("14_extreme", "combined_maxima",
    document([(MAXV, MAXV - 1), (MAXV - 1, MAXV)] * 10000))

add_many("15_envelope", [
    ("no_final_newline", "89 89\n0 0", True),
    ("tabs", "89\t89\n0 0\n", False),
    ("leading_zeros", "00089 000089\n0 0\n", False),
    ("trailing_spaces", "89 89   \n0 0 \n", False),
    ("crlf", "89 89\r\n0 0\r\n", False),
    ("eof_without_dummy", "89 89\n19 100\n", False),
])

longest = max(range(1, 100000), key=lambda value: len(sequence(value)))
add("16_recursion", "deepest_chain", document([(longest, 1)]))

pos_maps = {value: positions(value) for value in range(1, 200)}
traps = []
for a in range(1, 200):
    for b in range(1, 200):
        first = pos_maps[a]
        second = pos_maps[b]
        common = [value for value in first if value in second]
        if len(common) < 2:
            continue
        best = min(common, key=lambda value: first[value] + second[value])
        if first[common[0]] + second[common[0]] > first[best] + second[best]:
            traps.append((a, b))
assert len(traps) >= 20
add("20_heuristic_trap", "first_intersection_loses", document(traps[:20]))

texts = [entry["text"] for entry in entries]
assert len(set(texts)) == len(texts)

suite = Suite("ACPC10B", oracle, ROOT, level=2,
              max_input_bytes=max(len(entry["text"].encode("utf-8"))
                                  for entry in entries),
              max_output_bytes=max(len(oracle(entry["text"]).encode("utf-8"))
                                   for entry in entries))

suite.skip("17_memory", "constant memory: four fixed 1000-entry integer arrays, no allocation")
suite.skip("18_precision", "all arithmetic is exact integer: digit squares and short prefix lengths")
suite.skip("19_collision", "no hashing or keyed containers; values index fixed arrays below 1000")

for entry in entries:
    suite.add(entry["cls"], entry["label"], entry["text"],
              seed=entry["seed"], raw=entry["raw"])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes, "
      f"max input {report['max_input_bytes']} B, "
      f"max output {report['max_output_bytes']} B")
