#!/usr/bin/env python3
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

SAMPLE = "2\n3\n4\n"
SAMPLE_OUT = "-2 2\n-2 -2\n"
MAX_N = 1000000000
MAX_T = 100


def position(turns):
    blocks, remainder = divmod(turns, 4)
    x = -2 * blocks
    y = -2 * blocks
    if remainder >= 1:
        x += 4 * blocks + 1
    if remainder >= 2:
        y += 4 * blocks + 2
    if remainder >= 3:
        x -= 4 * blocks + 3
    return x, y


def brute(turns):
    x = 0
    y = 0
    for step in range(1, turns + 1):
        direction = (step - 1) % 4
        if direction == 0:
            x += step
        elif direction == 1:
            y += step
        elif direction == 2:
            x -= step
        else:
            y -= step
    return x, y


for turns in range(1, 2001):
    assert position(turns) == brute(turns), turns
for turns in (MAX_N - 3, MAX_N - 2, MAX_N - 1, MAX_N):
    blocks, remainder = divmod(turns, 4)
    if remainder == 0:
        assert position(turns) == (-2 * blocks, -2 * blocks)
    if remainder == 1:
        assert position(turns) == (2 * blocks + 1, -2 * blocks)
    if remainder == 2:
        assert position(turns) == (2 * blocks + 1, 2 * blocks + 2)
    if remainder == 3:
        assert position(turns) == (-2 * blocks - 2, 2 * blocks + 2)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        x, y = position(int(tokens[1 + index]))
        lines.append(f"{x} {y}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_OUT


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{turns}\n" for turns in cases)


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
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([5]),
    document([1, 2, 3, 4]),
])

add_many("03_boundary", [
    document([MAX_N]),
    document([MAX_N - 1]),
    document([MAX_N - 2]),
    document([MAX_N - 3]),
    document([1, MAX_N]),
    document([MAX_N, 1]),
    document([MAX_N // 2]),
    document([MAX_N // 2 + 1]),
])

add_many("04_structured", [
    document([4 * block for block in range(1, 101)]),
    document([4 * block + 1 for block in range(1, 101)]),
    document([4 * block + 2 for block in range(1, 101)]),
    document([4 * block + 3 for block in range(1, 101)]),
])

add_many("05_adversarial", [
    document([10 ** power for power in range(1, 10)]),
    document([10 ** power - 1 for power in range(1, 10)]),
    document([10 ** power + 1 for power in range(1, 10)]),
    document([MAX_N - offset for offset in range(8)]),
    document([4 * (MAX_N // 4) + offset for offset in range(4)]),
    document([999999999, 999999997, 999999998, 1000000000]),
])

MAX_INPUT = document([MAX_N - index for index in range(MAX_T)])
MAX_OUTPUT = document([1000000000 - 4] * MAX_T)

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    cases = [generator.randint(1, MAX_N) for _ in range(generator.randint(1, MAX_T))]
    add("06_random", f"s{seed:02d}", document(cases), seed=seed)

exhaustive = list(range(1, 201))
for start in range(0, len(exhaustive), 10):
    add("07_exhaustive", f"g{start:03d}", document(exhaustive[start:start + 10]))

add("08_max_input", "many_max_cases", MAX_INPUT)
add("09_max_output", "all_max_blocks", MAX_OUTPUT)

add_many("10_format", [
    " 2 \n 3 \n 4 \n",
    "2\r\n3\r\n4\r\n",
    "2\t\n3\t\n4\t\n",
    "2\n\n3\n\n4\n",
    "2 3 4\n",
])

add_many("11_state", [
    document([3, 3, 3]),
    document([3, 4, 3]),
    document([MAX_N, 1, MAX_N]),
    document([1, MAX_N, 1]),
])

add_many("12_numeric", [
    document([MAX_N, MAX_N - 1, MAX_N - 2, MAX_N - 3]),
    document([MAX_N - 4, MAX_N - 5, MAX_N - 6, MAX_N - 7]),
    document([500000000, 500000001, 500000002, 500000003]),
    document([4, 8, 12, 16]),
    document([MAX_N] * 2),
])

add("13_long_run", "many_cases", document([MAX_T] * MAX_T))
add("14_extreme", "combined_maxima", document([999999999 - 2 * index for index in range(MAX_T)]))

add_many("15_envelope", [
    ("no_final_newline", "1\n7", True),
    ("crlf", "1\r\n7\r\n", False),
    ("tabs", "1\t\n7\t\n", False),
    ("leading_zeros", "1\n000000007\n", False),
    ("trailing_spaces", "1  \n7  \n", False),
])

add_many("20_heuristic_trap", [
    document([4, 5, 6, 7]),
    document([4 * 249999998 + offset for offset in range(4)]),
    document([999999996, 999999997, 999999998, 999999999]),
    document([2, 6, 10, 14]),
    document([3, 7, 11, 15]),
])

suite = Suite("NINJA4", oracle, ROOT, level=2,
              max_input_bytes=max(len(entry["text"].encode("utf-8"))
                                  for entry in entries),
              max_output_bytes=max(len(oracle(entry["text"]).encode("utf-8"))
                                   for entry in entries))

suite.skip("16_recursion", "the solution is a closed-form formula with no recursion")
suite.skip("17_memory", "constant memory: one block count, one remainder and two coordinates")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer; there is no rounding")
suite.skip("19_collision", "no hashing or containers; each test case is independent")

for entry in entries:
    suite.add(entry["cls"], entry["label"], entry["text"],
              seed=entry["seed"], raw=entry["raw"])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
