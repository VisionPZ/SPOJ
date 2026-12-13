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

SAMPLE = "1 2 3 4 5 2\n"


def formula(values):
    a, b, c, d, e, w = values
    total = 2 * a + 4 * b + 8 * c + 16 * d + 32 * e
    return "YES" if w % 2 == 0 and w <= total else "NO"


def brute(values):
    a, b, c, d, e, w = values
    start = tuple(sorted([2] * a + [4] * b + [8] * c + [16] * d + [32] * e))
    seen = {start}
    pending = [start]
    while pending:
        state = pending.pop()
        reachable = {0}
        for note in state:
            reachable |= {held + note for held in reachable}
        if w in reachable:
            return "YES"
        for index, note in enumerate(state):
            if note == 2:
                continue
            following = list(state)
            following.pop(index)
            following.extend([note // 2, note // 2])
            following = tuple(sorted(following))
            if following not in seen:
                seen.add(following)
                pending.append(following)
    return "NO"


for trial in range(120):
    generator = random.Random(9100 + trial)
    values = [generator.randint(0, 2) for _ in range(5)] + [generator.randint(0, 20)]
    assert formula(values) == brute(values), values


def oracle(text):
    tokens = [int(token) for token in text.split()]
    lines = []
    for index in range(0, len(tokens) - 5, 6):
        lines.append(formula(tokens[index:index + 6]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\n"


def document(values):
    return " ".join(map(str, values)) + "\n"


MAX_INPUT = document([200000000] * 5 + [10000000])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1, 0, 0, 0, 0, 2])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HMBY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0, 0, 0, 0, 0, 1]),
    document([0, 0, 0, 0, 0, 2]),
    document([1, 0, 0, 0, 0, 1]),
    document([0, 0, 0, 0, 1, 32]),
    document([0, 0, 0, 0, 1, 34]),
    document([2, 0, 0, 0, 0, 2]),
])
suite.add_many("03_boundary", [
    document([1000000000, 0, 0, 0, 0, 10000000]),
    document([1000000000, 0, 0, 0, 0, 9999999]),
    document([0, 0, 0, 0, 312500, 10000000]),
    document([0, 0, 0, 0, 312500, 9999998]),
    document([1, 0, 0, 0, 0, 4]),
    document([0, 0, 0, 0, 0, 10000000]),
])
suite.add_many("04_structured", [
    document([1, 2, 3, 4, 5, 100]),
    document([5, 4, 3, 2, 1, 100]),
    document([1000, 1000, 1000, 1000, 1000, 100000]),
    document([1, 0, 1, 0, 1, 30]),
    document([999, 0, 999, 0, 999, 2000]),
])
suite.add_many("05_adversarial", [
    document([1, 2, 3, 4, 5, 258]),
    document([1, 2, 3, 4, 5, 260]),
    document([1, 2, 3, 4, 5, 256]),
    document([200000000, 200000000, 200000000, 200000000, 200000000, 9999999]),
    document([0, 0, 0, 0, 1, 36]),
    document([0, 2, 0, 0, 0, 6]),
])


def random_block(rng, count):
    if rng.random() < 0.5:
        counts = [rng.randint(0, 200000000) for _ in range(5)]
        w = rng.randint(1, 10000000)
    else:
        counts = [rng.randint(0, 8) for _ in range(5)]
        w = rng.randint(1, 40)
    return document(counts + [w])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for a in range(0, 3):
        for b in range(0, 3):
            for w in range(1, 17):
                yield f"a{a}b{b}w{w:02d}", document([a, b, 1, 0, 0, w])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_counts", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "yes_line", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  2  3  4  5  2 \n",
    "1\r\n2\r\n3\r\n4\r\n5\r\n2\r\n",
    "\t1\t2\t3\t4\t5\t2\t\n",
    "0001 0002 0003 0004 0005 0002\n",
    "\n\n1 2 3 4 5 2\n\n",
])
suite.add_many("11_state", [
    "7 0 0 0 0 14\n",
    "7\n0\n0\n0\n0\n14\n",
    "7\t0\t0\t0\t0\t14\n",
    "7  0  0  0  0  14\n",
    "\n7 0 0 0 0 14",
])
suite.add_many("12_numeric", [
    document([200000001, 199999999, 200000000, 200000000, 200000000, 10000000]),
    document([536870912, 0, 0, 0, 0, 10000000]),
    document([0, 0, 0, 0, 0, 9999998]),
    document([0, 0, 0, 0, 1, 10000000]),
    document([1, 0, 0, 0, 0, 10000000]),
])
suite.add("13_long_run", "half_maximum",
          document([100000000, 100000000, 100000000, 100000000, 100000000, 10000000]))
suite.add("14_extreme", "combined_maxima",
          document([199999999, 200000000, 200000000, 200000000, 200000001, 10000000]))
suite.add("15_envelope", "no_final_newline", "1 2 3 4 5 2", raw=True)
suite.add("15_envelope", "tabs", "\t1\t2\t3\t4\t5\t2\n")
suite.add("15_envelope", "trailing_spaces", "1 2 3 4 5 2   \n")
suite.skip("16_recursion", "there is no recursion or call chain at all; the answer is one flat sum of six integers")
suite.skip("17_memory", "the entire state is six 64-bit counters, so no allocation scales with the input")
suite.skip("18_precision", "every value is an exact integer far below 2^63, with no division or rounding")
suite.skip("19_collision", "the solution uses no hashing, sets or maps, so there are no keys to collide")
suite.add_many("20_heuristic_trap", [
    document([0, 0, 0, 0, 1, 2]),
    document([0, 0, 0, 0, 1, 30]),
    document([0, 1, 0, 0, 0, 2]),
    document([0, 0, 0, 1, 0, 6]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
