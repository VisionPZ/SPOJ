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

SAMPLE = "2\n3 8 5\n10 18 12\n"
MAX = 10 ** 200


def answer(b, c, d):
    return 2 * c - b - d


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    lines = []
    position = 1
    for _ in range(count):
        b = int(tokens[position])
        c = int(tokens[position + 1])
        d = int(tokens[position + 2])
        position += 3
        if not (0 <= b < c and 0 <= d < c and c <= MAX):
            raise ValueError(f"illegal case {b} {c} {d}")
        value = answer(b, c, d)
        if value != (c - b) + (c - d):
            raise AssertionError((b, c, d))
        lines.append(str(value))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "8\n14\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{b} {c} {d}\n" for b, c, d in values)


MAX_INPUT = document([(MAX - 1, MAX, MAX - 1)] * 300)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, MAX, 0)] * 300)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 181204, len(MAX_INPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 60600, len(MAX_OUTPUT_EXPECTED)

suite = Suite("GEOPROB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(0, 1, 0)]),
    document([(0, 2, 0)]),
    document([(1, 2, 0)]),
    document([(0, 3, 1)]),
    document([(2, 3, 2)]),
])

suite.add_many("03_boundary", [
    document([(0, MAX, 0)]),
    document([(MAX - 1, MAX, MAX - 1)]),
    document([(0, MAX, MAX - 1)]),
    document([(MAX - 1, MAX, 0)]),
    document([(0, MAX - 1, 0)]),
    document([(0, 10 ** 199, 0)]),
])

suite.add_many("04_structured", [
    document([(0, value, 0) for value in range(1, 41)]),
    document([(value % 20, 10 ** 6 - value, value % 10) for value in range(30, 0, -1)]),
    document([(7, 20, 7)] * 40),
    document([(5, 10, 5), (5, 10, 5), (9, 10, 0), (9, 10, 0)]),
    document([(0, 10, 9), (9, 10, 0)] * 15),
])

suite.add_many("05_adversarial", [
    document([(1, MAX, 0)]),
    document([(1, MAX, 1)]),
    document([(0, MAX, 0), (MAX - 1, MAX, MAX - 1)] * 5),
    document([(10 ** 100, MAX, 10 ** 100)]),
    document([(10 ** 100 - 1, MAX, 10 ** 100 + 1)]),
    document([(MAX - 1, MAX, 0), (MAX - 2, MAX, 2)]),
])


def random_block(rng, count):
    values = []
    for _ in range(count):
        digits = rng.randint(1, 201)
        c = rng.randrange(1, min(10 ** digits, MAX) + 1)
        b = rng.randrange(0, c)
        d = rng.randrange(0, c)
        values.append((b, c, d))
    return document(values)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    combos = [(b, c, d) for c in range(1, 13) for b in range(c) for d in range(c)]
    for start in range(0, len(combos), 300):
        yield f"g{start:04d}", document(combos[start:start + 300])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "three_hundred_deep", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "doubled_middle", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 2 \n 3 8 5 \n 10 18 12 \n",
    "2\r\n3 8 5\r\n10 18 12\r\n",
    "2\n\n3 8 5\n\n10 18 12\n",
    "2\t\n3\t8\t5\n10\t18\t12\n",
    "2\n3 8 5 \n 10 18 12\n",
])

suite.add_many("11_state", [
    document([(0, MAX, 0), (0, 1, 0)] * 10),
    document([(MAX - 1, MAX, MAX - 1), (1, 2, 0)] * 10),
    document([(3, 8, 5)] * 5 + [(0, 1, 0)] * 5),
])

suite.add_many("12_numeric", [
    document([(1, MAX, 1), (MAX - 1, MAX, 1), (1, MAX, MAX - 1)]),
    document([(0, MAX, MAX - 1), (MAX - 1, MAX, 0)]),
    document([(10 ** 199, 10 ** 199 + 1, 10 ** 199)]),
    document([(10 ** 200 - 1, 10 ** 200, 1)]),
])

suite.add("13_long_run", "repeated_middle", document([(123456789, 987654321, 456789123)] * 300))
suite.add("14_extreme", "three_hundred_maxima",
          document([(MAX - index, MAX, MAX - index - 1) for index in range(1, 301)]))

suite.add("15_envelope", "no_final_newline", "1\n3 8 5", raw=True)
suite.add("15_envelope", "leading_zeros", "3\n003 008 005\n010 018 012\n000 001 000\n")
suite.add("15_envelope", "tabs", "2\n3\t8\t5\n10\t18\t12\n")
suite.add("15_envelope", "crlf", "1\r\n10 18 12\r\n")
suite.add("15_envelope", "trailing_spaces", "1\n3 8 5   \n")

suite.add_many("18_precision", [
    document([(1, MAX, 1), (MAX - 1, MAX, MAX - 1)]),
    document([(10 ** 200 - 10 ** 100, MAX, 10 ** 100)]),
    document([(10 ** 200 - 2, MAX, 2)]),
])

suite.skip("16_recursion", "no recursion is involved; each case is an independent decimal subtraction")
suite.skip("17_memory", "only three 201-digit strings are held at once, so memory stays constant")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in this problem")
suite.skip("20_heuristic_trap", "the answer is a closed-form subtraction, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
