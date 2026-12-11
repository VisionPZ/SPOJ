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

SAMPLE = "1 0\n0 1\n41 41\n0 0\n"
LIMIT = 2147483647


def probability(tenCount, fiveCount):
    if tenCount > fiveCount:
        return 0.0
    return (fiveCount - tenCount + 1) / (fiveCount + 1)


def brute(tenCount, fiveCount):
    good = 0
    total = 0
    notes = [10] * tenCount + [5] * fiveCount
    for arrangement in set(itertools.permutations(notes)):
        change = 0
        valid = True
        for note in arrangement:
            if note == 5:
                change += 1
            elif change == 0:
                valid = False
                break
            else:
                change -= 1
        total += 1
        good += valid
    return good / total if total else 1.0


for n in range(0, 5):
    for m in range(0, 5):
        if n + m > 7:
            continue
        assert abs(probability(n, m) - brute(n, m)) < 1e-12, (n, m)


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(0, len(tokens) - 1, 2):
        tenCount = int(tokens[index])
        fiveCount = int(tokens[index + 1])
        if tenCount == 0 and fiveCount == 0:
            break
        lines.append(f"{probability(tenCount, fiveCount):.6f}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "0.000000\n1.000000\n0.023810\n"


def clean(pairs):
    return [pair for pair in pairs if pair != (0, 0)]


def document(pairs):
    return "".join(f"{n} {m}\n" for n, m in pairs) + "0 0\n"


def random_pairs(rng, count):
    pairs = []
    while len(pairs) < count:
        pair = (rng.randint(0, LIMIT), rng.randint(0, LIMIT))
        if pair != (0, 0):
            pairs.append(pair)
    return pairs


generator = random.Random(20261210)
MAX_LINES = 100000
MAX_INPUT = document(random_pairs(generator, MAX_LINES))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, LIMIT)] * MAX_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FUNPROB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 1)]),
    document([(1, 0)]),
    document([(1, 1)]),
    document([(0, 2)]),
])
suite.add_many("03_boundary", [
    document([(LIMIT, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(LIMIT, 0)]),
    document([(0, LIMIT)]),
])
suite.add_many("04_structured", [
    document([(index, 100) for index in range(100)]),
    document([(100 - index, index) for index in range(100)]),
    document([(50, 50)] * 100),
    document(clean([(index % 3, index % 5) for index in range(100)])),
])
suite.add_many("05_adversarial", [
    document([(2, 1)]),
    document([(3, 2), (4, 3), (5, 4)]),
    document([(LIMIT, LIMIT - 1)]),
    document([(1000000, 999999)]),
])
suite.random_cases(lambda rng, count: document(
    random_pairs(rng, rng.randint(1, 30))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [pair for pair in itertools.product(range(5), repeat=2)
             if pair != (0, 0)]
    for index in range(0, len(pairs), 8):
        yield f"g{index:03d}", document(pairs[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_ones", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 0 \n 0 1 \n 41 41 \n 0 0 \n",
    "1\r\n0\r\n0\r\n1\r\n41\r\n41\r\n0\r\n0\r\n",
    "1\t0\n0\t1\n0 0\n",
    "\n\n1 0\n\n0 0\n\n",
])
suite.add_many("11_state", [
    document([(1, 2), (1, 2), (1, 2)]),
    document([(0, LIMIT), (LIMIT, 0), (0, LIMIT)]),
    document([(1000000, 999999), (999999, 1000000)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT - 2), (LIMIT - 2, LIMIT)]),
    document([(1, LIMIT), (LIMIT, 1)]),
    document([(LIMIT - 3, LIMIT), (LIMIT, LIMIT - 3)]),
])
suite.add("13_long_run", "repeat_max", document([(LIMIT, LIMIT)] * 5000))
suite.add("14_extreme", "combined_maxima", document([(LIMIT, LIMIT)] * 20000))
suite.add_many("15_envelope", [
    "0001 0002\n0 0\n",
    "1\t0\n0 1\n41 41\n0 0\n",
    "1 0\r\n0 1\r\n41 41\r\n0 0\r\n",
    "  1   0  \n 0 1 \n0 0\n",
])
suite.add("15_envelope", "eof_without_terminator", "7 8\n8 9", raw=True)
suite.skip("16_recursion", "the solution has no recursion, only a single loop over input lines")
suite.skip("17_memory", "the solution stores two 64-bit integers, not any collection")
suite.add_many("18_precision", [
    document([(1999999, 1999999)]),
    document([(1999997, 1999997)]),
    document([(1, 1999999)]),
    document([(999999, 999999)]),
    document([(2, 1999998)]),
])
suite.skip("19_collision", "no hashing or keyed lookup exists in this arithmetic solution")
suite.add_many("20_heuristic_trap", [
    document([(2, 0)]),
    document([(5, 1)]),
    document([(LIMIT, 1)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
