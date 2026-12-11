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

sys.setrecursionlimit(100000)

SAMPLE = "3\n2 10\n4 4\n20 8\n"


@lru_cache(maxsize=None)
def survival(health, armor, last):
    best = 0
    for place, dh, da in ((0, 3, 2), (1, -5, -10), (2, -20, 5)):
        if place == last:
            continue
        next_health = health + dh
        next_armor = armor + da
        if next_health > 0 and next_armor > 0:
            best = max(best, 1 + survival(next_health, next_armor, place))
    return best


def oracle(text):
    tokens = text.split()
    position = 0
    tests = int(tokens[position])
    position += 1
    lines = []
    for _ in range(tests):
        health = int(tokens[position])
        armor = int(tokens[position + 1])
        position += 2
        lines.append(str(survival(health, armor, -1)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n1\n5\n"


def document(pairs):
    return f"{len(pairs)}\n" + "\n".join(f"{h} {a}" for h, a in pairs) + "\n"


generator = random.Random(20261218)
MAX_INPUT = document([(1000, 1000)] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000, index + 1) for index in range(10)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DIEHARD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2), (2, 1)]),
    document([(3, 3)]),
])
suite.add_many("03_boundary", [
    document([(1, 1), (1000, 1000)]),
    document([(1, 1000)]),
    document([(1000, 1)]),
])
suite.add_many("04_structured", [
    document([(index + 1, 1000) for index in range(20)]),
    document([(1000, index + 1) for index in range(20)]),
    document([(500, 500)] * 10),
    document([(index + 1, index + 1) for index in range(20)]),
])
suite.add_many("05_adversarial", [
    document([(53, 60)] * 10),
    document([(1000, 1000)] * 9 + [(999, 1000)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 1000), rng.randint(1, 1000)) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    pairs = [(h, a) for h in range(1, 4) for a in range(1, 4)]
    for index in range(0, len(pairs), 5):
        yield f"g{index:03d}", document(pairs[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_high_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2  10 \n 4  4 \n",
    "2\r\n2 10\r\n4 4\r\n",
    "2\n\t2\t10\n\t4\t4\n",
])
suite.add_many("11_state", [
    document([(20, 8), (20, 8)]),
    document([(20, 8), (8, 20)]),
])
suite.add("12_numeric", "extreme_pairs", document([(1000, 1000), (1, 1), (1000, 1), (1, 1000)]))
suite.add("13_long_run", "ten_large_pairs", document([(999, 999)] * 10))
suite.add("14_extreme", "combined_maxima", document(
    [(1000, 1000), (1000, 999), (999, 1000), (1000, 998), (998, 1000),
     (1000, 997), (997, 1000), (1000, 996), (996, 1000), (1000, 995)]))
suite.add("15_envelope", "no_final_newline", "2\n2 10\n4 4", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0002 0010\n0004 0004\n")
suite.add("16_recursion", "deepest_search", document([(1000, 1000), (1000, 999)]))
suite.add("17_memory", "largest_memo", document([(1000, 1000), (999, 1000), (1000, 999)]))
suite.skip("18_precision", "health and armor are integers, with no rounding")
suite.skip("19_collision", "the memo key packs the state bits directly, no hash of data")
suite.add("20_heuristic_trap", "air_first_is_wrong", document([(53, 60)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
