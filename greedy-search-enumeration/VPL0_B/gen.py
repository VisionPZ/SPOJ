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


def render_case(values, unit):
    groups = {}
    for value in values:
        groups.setdefault(value // unit, []).append(value % unit)
    stem_width = len(str(max(groups)))
    lines = []
    for stem in sorted(groups):
        leaves = sorted(groups[stem])
        lines.append(str(stem).rjust(stem_width) + " | " +
                     " ".join(str(leaf) for leaf in leaves))
    return "\n".join(lines) + "\n"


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
        values = [int(token) for token in tokens[position:position + size]]
        position += size
        pieces.append(f"Scenario #{case_number}:\n")
        pieces.append(render_case(values, unit))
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
assert render_case([106, 44, 49], 10) == " 4 | 4 9\n10 | 6\n"
assert render_case([10, 9], 1) == " 9 | 0\n10 | 0\n"

ASCENDING = list(range(1, 1001))
WORST_RNG = random.Random(424242)


def rotated_values(offset):
    return [((index + offset) % 1000) + 1 for index in range(10000)]


def worst_case():
    return [WORST_RNG.randint(1, 1000) for _ in range(10000)]


def random_block(rng, case_count):
    cases = []
    for _ in range(case_count):
        size = rng.randint(1, 300)
        unit = rng.randint(1, 10) if rng.random() < 0.25 else rng.randint(1, 1000)
        cases.append(([rng.randint(1, 1000) for _ in range(size)], unit))
    return block(cases)


def exhaustive_blocks():
    singles = [([value], unit) for value in range(1, 11)
               for unit in range(1, 11)]
    for start in range(0, len(singles), 50):
        yield f"single_{start:03d}", block(singles[start:start + 50])
    base = [1, 2, 3, 10, 11, 100, 101, 999, 1000]
    pairs = []
    for left in range(len(base)):
        for right in range(left, len(base)):
            for unit in (1, 10, 100, 1000):
                pairs.append(([base[left], base[right]], unit))
    for start in range(0, len(pairs), 100):
        yield f"pair_{start:03d}", block(pairs[start:start + 100])


suite = Suite("VPL0_B", oracle, ROOT)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([([1], 1)]),
    block([([1], 1000)]),
    block([([1000], 1000)]),
    block([([23], 23)]),
    block([([1000], 1)]),
    block([([1, 1], 1)]),
    block([([1], 1), ([1000], 1000)]),
])
suite.add_many("03_boundary", [
    block([([1] * 10000, 1)]),
    block([([1, 1000], 1)]),
    block([([999], 99), ([999], 100), ([1000], 100)]),
    block([([10], 1), ([9], 1)]),
    block([([999, 1000], 1000)]),
    block([([1], 1), ([1000], 1)]),
    block([([1000] * 10000, 1)]),
])
suite.add_many("04_structured", [
    block([(ASCENDING, 1)]),
    block([(ASCENDING[::-1], 1)]),
    block([([500] * 100, 7)]),
    block([([1] * 50 + [2] * 50 + [999] * 50, 10)]),
    block([([1, 1000] * 50, 100)]),
    block([(list(range(1, 101)) + list(range(901, 1001)), 50)]),
    block([(list(range(901, 1001)) + list(range(1, 101)), 50)]),
])
suite.add_many("05_adversarial", [
    ("max_random", block([(worst_case(), 1000) for _ in range(100)]), ""),
    ("max_lines", block([(rotated_values(case * 7), 1) for case in range(100)]), ""),
    ("one_stem", block([([500] * 10000, 1000)] * 50), ""),
])
suite.random_cases(random_block, seeds=16, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max",
          block([([1000] * 10000, 1000)] * 100))
suite.add("09_max_output", "full_leaves",
          block([(list(range(1, 1001)) * 10, 1000)] * 100))
suite.add_many("10_format", [
    "2\r\n1 1\r\n5\r\n3 10\r\n10\r\n20\r\n1000\r\n",
    "2\n1 1\n6\n3 10\n10\n20\n999",
    "2\n1    1\n7\n3\t10\n10 20 998\n",
    "3\r\n2 1000\r\n1\r\n1000\r\n1 1\r\n4\r\n1 10\r\n5\r\n",
])
suite.add_many("11_state", [
    block([([1, 500, 1000], 10)] * 100),
    block([([1, 500, 1000], 10), ([999, 1000], 1)] * 50),
    block([([1] * 10000, 1000), ([1000], 1)] * 10),
])
suite.add_many("12_numeric", [
    block([([value], 1) for value in range(1, 101)]),
    block([([1000] * 10, 1)]),
    block([([999, 998, 997], 999)]),
    block([([1000, 999], 997)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(c['class'] for c in report['cases']))} classes")
