#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for parent in ROOT.parents:
    for candidate in (parent / "skills" / "spoj" / "tools", parent / "bin"):
        if (candidate / "spoj_hardcases.py").exists():
            sys.path.insert(0, str(candidate))
            break
    else:
        continue
    break
from spoj_hardcases import Suite

from collections import Counter

MAX_INPUT_BYTES = 5001104
MAX_OUTPUT_BYTES = 4001800
CASE_LIMIT = 100
SIZE_LIMIT = 10000
VALUE_LIMIT = 1000


def render_counts(counts, unit):
    groups = {}
    for value, count in counts.items():
        groups.setdefault(value // unit, []).append((value, count))
    stem_width = len(str(max(groups)))
    lines = []
    for stem in sorted(groups):
        leaves = []
        for value, count in sorted(groups[stem]):
            leaves.extend([str(value - stem * unit)] * count)
        lines.append(str(stem).rjust(stem_width) + " | " + " ".join(leaves))
    return "\n".join(lines) + "\n"


def render_case(values, unit):
    return render_counts(Counter(values), unit)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    pieces = []
    for case_number in range(1, case_count + 1):
        size = int(tokens[position])
        unit = int(tokens[position + 1])
        position += 2
        values = Counter(map(int, tokens[position:position + size]))
        position += size
        pieces.append(f"Scenario #{case_number}:\n")
        if values:
            pieces.append(render_counts(values, unit))
        pieces.append("\n")
    return "".join(pieces)


def case_text(values, unit):
    return f"{len(values)} {unit}\n" + "\n".join(map(str, values)) + "\n"


def block(cases):
    return str(len(cases)) + "\n" + "".join(
        case_text(values, unit) for values, unit in cases)


SAMPLE = """2
17 10
44
46
47
49
63
64
66
68
68
72
72
75
76
81
84
88
106
5 23
1
9
127
23
73
"""
SAMPLE_OUT = """Scenario #1:
 4 | 4 6 7 9
 6 | 3 4 6 8 8
 7 | 2 2 5 6
 8 | 1 4 8
10 | 6

Scenario #2:
0 | 1 9
1 | 0
3 | 4
5 | 12

"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 1\n1\n") == "Scenario #1:\n1 | 0\n\n"
assert oracle("1\n3 23\n23\n1\n127\n") == "Scenario #1:\n0 | 1\n1 | 0\n5 | 12\n\n"
assert oracle("1\n2 100\n1\n1000\n") == "Scenario #1:\n 0 | 1\n10 | 0\n\n"
assert oracle("1\n2 1000\n1000\n1\n") == "Scenario #1:\n0 | 1\n1 | 0\n\n"
assert oracle("1\n2 10\n1\n1000\n") == "Scenario #1:\n  0 | 1\n100 | 0\n\n"
assert render_case([106, 44, 49], 10) == " 4 | 4 9\n10 | 6\n"
assert render_case([10, 9], 1) == " 9 | 0\n10 | 0\n"


def brute_case(values, unit):
    stems = sorted({value // unit for value in values})
    width = len(str(stems[-1]))
    return "".join(
        str(stem).rjust(width) + " | " + " ".join(
            str(leaf) for leaf in
            sorted(value % unit for value in values if value // unit == stem)
        ) + "\n"
        for stem in stems)


CHECK_RNG = random.Random(77)
for _ in range(200):
    check_size = CHECK_RNG.randint(1, 40)
    check_unit = CHECK_RNG.randint(1, VALUE_LIMIT)
    check_values = [CHECK_RNG.randint(1, VALUE_LIMIT) for _ in range(check_size)]
    assert oracle(block([(check_values, check_unit)])) == (
        "Scenario #1:\n" + brute_case(check_values, check_unit) + "\n")

ASCENDING = list(range(1, VALUE_LIMIT + 1))
RANDOM_SOURCE = random.Random(20261207)


def spread_values(width):
    return [(index % VALUE_LIMIT) + 1 for index in range(width)]


def leaf_values(step, width):
    return [100 + (index * step) % 900 for index in range(width)]


def random_values(rng, width, top=VALUE_LIMIT):
    return [rng.randint(1, top) for _ in range(width)]


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 120)
        unit = rng.randint(1, 10) if rng.random() < 0.25 else rng.randint(1, VALUE_LIMIT)
        cases.append((random_values(rng, size), unit))
    return block(cases)


def maximum_input_block():
    return block([([VALUE_LIMIT] * SIZE_LIMIT, VALUE_LIMIT)] * CASE_LIMIT)


def maximum_output_block():
    return block([(leaf_values(1, SIZE_LIMIT), VALUE_LIMIT)] * CASE_LIMIT)


def exhaustive_blocks():
    singles = [([value], unit) for value in range(1, 13) for unit in range(1, 13)]
    for start in range(0, len(singles), 50):
        yield f"single_{start:03d}", block(singles[start:start + 50])
    base = [1, 2, 3, 9, 10, 11, 99, 100, 101, 999, 1000]
    pairs = []
    for left in range(len(base)):
        for right in range(left, len(base)):
            for unit in (1, 10, 100, 1000):
                pairs.append(([base[left], base[right]], unit))
    for start in range(0, len(pairs), 100):
        yield f"pair_{start:03d}", block(pairs[start:start + 100])


suite = Suite("VPL0_B", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([([1], 1)]),
    block([([1], VALUE_LIMIT)]),
    block([([VALUE_LIMIT], VALUE_LIMIT)]),
    block([([23], 23)]),
    block([([VALUE_LIMIT], 1)]),
    block([([1, 1], 1)]),
    block([([1], 1), ([VALUE_LIMIT], VALUE_LIMIT)]),
    block([([9, 10], 1)]),
])
suite.add_many("03_boundary", [
    block([([1] * SIZE_LIMIT, 1)]),
    block([([1, VALUE_LIMIT], 1)]),
    block([([999], 99), ([999], 100), ([VALUE_LIMIT], 100)]),
    block([([9], 1), ([10], 1)]),
    block([([99], 1), ([100], 1)]),
    block([([999], 1), ([VALUE_LIMIT], 1)]),
    block([([999, VALUE_LIMIT], VALUE_LIMIT)]),
    block([([VALUE_LIMIT] * SIZE_LIMIT, 1)]),
])
suite.add_many("04_structured", [
    block([(ASCENDING, 1)]),
    block([(ASCENDING[::-1], 1)]),
    block([([500] * 100, 7)]),
    block([([1] * 50 + [2] * 50 + [999] * 50, 10)]),
    block([([1, VALUE_LIMIT] * 50, 100)]),
    block([(list(range(1, 101)) + list(range(901, 1001)), 50)]),
    block([(list(range(901, 1001)) + list(range(1, 101)), 50)]),
    block([(ASCENDING * 10, 1000)]),
])
suite.add_many("05_adversarial", [
    ("wide_stems", block([(spread_values(SIZE_LIMIT), 1) for _ in range(20)]), ""),
    ("wide_single", block([([500] * SIZE_LIMIT, VALUE_LIMIT)] * 20), ""),
    ("scatter", block([(random_values(RANDOM_SOURCE, SIZE_LIMIT), 1)
                       for _ in range(20)]), ""),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "largest_values", maximum_input_block())
suite.add("09_max_output", "largest_leaves", maximum_output_block())
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "2\n1\t1\n5\n3    10\n10\t20 998\n",
    "3\n\n2 1000\n1\n1000\n\n1 1\n4\n\n1 10\n5\n",
    "2\r\n1 1\r\n5\r\n\r\n3 10\r\n10\r\n20\r\n1000\r\n",
])
suite.add_many("11_state", [
    block([([1, 500, VALUE_LIMIT], 10)] * CASE_LIMIT),
    block([([1, 500, VALUE_LIMIT], 10), ([999, VALUE_LIMIT], 1)] * 50),
    block([([1] * SIZE_LIMIT, VALUE_LIMIT), ([VALUE_LIMIT], 1)] * 10),
])
suite.add_many("12_numeric", [
    block([([value], 1) for value in range(1, 101)]),
    block([([VALUE_LIMIT] * 10, 1)]),
    block([([997, 998, 999], 997)]),
    block([([VALUE_LIMIT, 999], 999)]),
    block([([1, 2], VALUE_LIMIT), ([999, VALUE_LIMIT], VALUE_LIMIT)]),
])
suite.add("13_long_run", "stem_sweep",
          block([(spread_values(SIZE_LIMIT), 1)] * CASE_LIMIT))
suite.add("14_extreme", "combined",
          block([(spread_values(SIZE_LIMIT), 13)] * CASE_LIMIT))
suite.add("15_envelope", "no_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf_blank_lines",
          "2\r\n\r\n2 10\r\n1\r\n1000\r\n\r\n1 1\r\n7\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "1\n4 10\n007\n0010\n0001\n0100\n", raw=True)
suite.skip("16_recursion", "the render walk is a flat loop over one sorted array, so no recursion depth exists")
suite.add("17_memory", "single_allocation",
          block([(spread_values(SIZE_LIMIT), VALUE_LIMIT)] * CASE_LIMIT))
suite.skip("18_precision", "every quantity is an exact integer, the statement has no fractions or rounding")
suite.skip("19_collision", "ordering is one comparison sort without hashing, and leaves are emitted by value")
suite.add_many("20_heuristic_trap", [
    ("sparse_stems", block([([1, VALUE_LIMIT], 10)]), ""),
    ("gap_stems", block([(list(range(1, 10)) + list(range(991, 1000)), 10)]), ""),
    ("wide_padding", block([([1, 10, 100, VALUE_LIMIT], 1)]), ""),
    ("dup_leaves", block([([11, 11, 21, 21, 21], 10)]), ""),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(c['class'] for c in report['cases']))} classes")
