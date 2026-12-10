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

SAMPLE = "2 3 5\n3 12 113 25714 88888\n"


def parse(text):
    tokens = text.split()
    small, large, count = int(tokens[0]), int(tokens[1]), int(tokens[2])
    return small, large, [int(tokens[index + 3]) for index in range(count)]


def oracle(text):
    small, large, towers = parse(text)
    limit = max(towers)
    table = bytearray(limit + 1)
    for coins in range(1, limit + 1):
        table[coins] = (not table[coins - 1]
                        or (coins >= small and not table[coins - small])
                        or (coins >= large and not table[coins - large]))
    return "".join("A" if table[coins] else "B" for coins in towers) + "\n"


assert oracle(SAMPLE) == "ABAAB\n"

for trial in range(60):
    generator = random.Random(4400 + trial)
    small = generator.randint(2, 6)
    large = generator.randint(small + 1, 9)
    values = [generator.randint(1, 120) for _ in range(generator.randint(3, 6))]
    text = f"{small} {large} {len(values)}\n" + " ".join(map(str, values)) + "\n"
    table = [False] * 121
    for coins in range(1, 121):
        moves = [1] + [move for move in (small, large) if move <= coins]
        table[coins] = any(not table[coins - move] for move in moves)
    expected = "".join("A" if table[value] else "B" for value in values)
    assert oracle(text).strip() == expected, (small, large, values)


def document(small, large, towers):
    return f"{small} {large} {len(towers)}\n" + " ".join(map(str, towers)) + "\n"


generator = random.Random(20261210)
MAX_TOWERS = [generator.randint(1, 1000000) for _ in range(49)]
MAX_INPUT = document(2, 9, MAX_TOWERS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(3, 7, [1000000] * 49)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MCOINS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(2, 3, [1]),
    document(2, 3, [2]),
    document(2, 3, [3]),
    document(2, 3, [1, 2, 3]),
    document(2, 3, [4, 5]),
    document(2, 3, [6]),
])
suite.add_many("03_boundary", [
    document(2, 9, [1000000]),
    document(2, 3, [1000000, 999999, 1]),
    document(9, 10, [1000000]),
])
suite.add_many("04_structured", [
    document(2, 3, list(range(1, 51))),
    document(2, 5, list(range(1, 51))),
    document(3, 4, list(range(1, 51))),
])
suite.add_many("05_adversarial", [
    document(2, 3, [2, 3, 5, 7, 11, 13]),
    document(8, 9, [8, 9, 17, 18, 26]),
    document(2, 9, [1] * 10),
])

suite.random_cases(lambda rng, count: document(
    rng.randint(2, 8), rng.randint(3, 9), [rng.randint(1, 1000) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for small in range(2, 5):
        for large in range(small + 1, 6):
            cases.append((small, large, list(range(1, 11))))
    for start in range(0, len(cases), 3):
        yield f"g{start:03d}", "".join(document(*case) for case in cases[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "forty_nine_towers", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "forty_nine_letters", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  3  5 \n 3 12 113 25714 88888 \n",
    "2 3 5\r\n3 12 113 25714 88888\r\n",
    "2 3 1\n4",
])
suite.add("12_numeric", "largest_tower", document(2, 3, [1000000, 999998]))
suite.add("13_long_run", "repeated_max", document(3, 8, MAX_TOWERS))
suite.add("14_extreme", "combined_maxima", document(8, 9, [1000000] * 49))
suite.add("15_envelope", "no_final_newline", "2 3 1\n5", raw=True)
suite.add("15_envelope", "tabs", "2\t3\t1\n5\n")
suite.skip("11_state", "the input is one game set per run, and the table is local")
suite.skip("16_recursion", "the table is filled iteratively; the oracle recursion is shallow")
suite.skip("17_memory", "one million bytes of boolean table")
suite.skip("18_precision", "positions are exact integers with no arithmetic rounding")
suite.skip("19_collision", "the table is indexed directly by the number of coins")
suite.skip("20_heuristic_trap", "the win table is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
