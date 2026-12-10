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

SAMPLE = "10 10\n5 1\n0 1000\n-1 -1\n"


def brute(girls, boys):
    total = girls + boys
    best = total
    for positions in itertools.combinations(range(total), girls):
        chosen = set(positions)
        run = 0
        longest = 0
        previous = None
        for index in range(total):
            kind = index in chosen
            if kind == previous:
                run += 1
            else:
                run = 1
                previous = kind
            longest = max(longest, run)
        best = min(best, longest)
    return best


def minimum(girls, boys):
    larger = max(girls, boys)
    smaller = min(girls, boys)
    return larger if smaller == 0 else (larger + smaller) // (smaller + 1)


for girls in range(0, 8):
    for boys in range(0, 8):
        if girls + boys == 0:
            continue
        assert brute(girls, boys) == minimum(girls, boys), (girls, boys)


def parse(text):
    pairs = []
    tokens = text.split()
    for index in range(0, len(tokens), 2):
        girls, boys = int(tokens[index]), int(tokens[index + 1])
        if girls == -1 and boys == -1:
            break
        pairs.append((girls, boys))
    return pairs


def oracle(text):
    return "\n".join(str(minimum(girls, boys)) for girls, boys in parse(text)) + "\n"


assert oracle(SAMPLE) == "1\n3\n1000\n"


def document(pairs):
    return "".join(f"{girls} {boys}\n" for girls, boys in pairs) + "-1 -1\n"


generator = random.Random(20261210)
MAX_PAIRS = [(generator.randint(0, 1000), generator.randint(0, 1000)) for _ in range(2000)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000, 1000)] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GIRLSNBS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 1)]),
    document([(1, 0)]),
    document([(1, 1)]),
    document([(2, 1)]),
    document([(0, 0)]),
])
suite.add_many("03_boundary", [
    document([(0, 1000)]),
    document([(1000, 0)]),
    document([(1000, 1000)]),
    document([(999, 1000)]),
    document([(1000, 1)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(0, 20)]),
    document([(index, 1) for index in range(0, 20)]),
    document([(1, index) for index in range(0, 20)]),
])
suite.add_many("05_adversarial", [
    document([(1000, 999), (999, 1000), (1000, 500)]),
    document([(7, 3), (3, 7), (7, 1)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(0, 1000), rng.randint(0, 1000)) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(girls, boys) for girls in range(0, 6) for boys in range(0, 6)]
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "balanced_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10  10 \n 5 1 \n 0 1000 \n -1 -1 \n",
    "10 10\r\n5 1\r\n0 1000\r\n-1 -1\r\n",
    "10 10\n5 1\n0 1000\n-1  -1",
])
suite.add_many("11_state", [
    document([(5, 5), (5, 5), (5, 5)]),
    document([(5, 5), (3, 7), (5, 5)]),
])
suite.add("12_numeric", "thousand_bound", document([(1000, 1000), (1000, 0), (0, 1000)]))
suite.add("13_long_run", "many_pairs", document(MAX_PAIRS[:1000]))
suite.add("14_extreme", "combined_maxima", document([(1000, 1000)] * 500))
suite.add("15_envelope", "no_final_newline", "10 10\n-1 -1", raw=True)
suite.add("15_envelope", "tabs", "10\t10\n-1\t-1\n")
suite.skip("16_recursion", "a direct formula with no recursion")
suite.skip("17_memory", "two integers of state")
suite.skip("18_precision", "integer division only; the ceiling is exact")
suite.skip("19_collision", "no hashing is used, only integer arithmetic")
suite.skip("20_heuristic_trap", "the balancing formula is optimal, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
