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

SAMPLE = ("3\n5 3 10 5\n0 2 5 6 7\n1 1 1 1 4\n5 3 10 5\n0 2 3 5 7\n"
          "2 1 1 1 4\n5 3 10 5\n0 2 3 4 7\n2 1 1 1 4\n")


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        n, k, b, t = (int(tokens[position + offset]) for offset in range(4))
        position += 4
        xs = [int(tokens[position + offset]) for offset in range(n)]
        position += n
        vs = [int(tokens[position + offset]) for offset in range(n)]
        position += n
        cases.append((k, b, t, xs, vs))
    return cases


def solve(k, barn, time_limit, positions, speeds):
    swaps = 0
    reached = 0
    blocking = 0
    for index in range(len(positions) - 1, -1, -1):
        if reached == k:
            break
        if barn - positions[index] <= speeds[index] * time_limit:
            reached += 1
            swaps += blocking
        else:
            blocking += 1
    return "IMPOSSIBLE" if reached < k else str(swaps)


def oracle(text):
    lines = []
    for index, (k, barn, time_limit, xs, vs) in enumerate(parse(text), 1):
        lines.append(f"Case #{index}: {solve(k, barn, time_limit, xs, vs)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case #1: 0\nCase #2: 2\nCase #3: IMPOSSIBLE\n"


def document(cases):
    text = f"{len(cases)}\n"
    for k, barn, time_limit, xs, vs in cases:
        text += f"{len(xs)} {k} {barn} {time_limit}\n"
        text += " ".join(map(str, xs)) + "\n"
        text += " ".join(map(str, vs)) + "\n"
    return text


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(100):
    count = 50
    positions = sorted(generator.sample(range(0, 1000000000), count))
    speeds = [generator.randint(1, 100) for _ in range(count)]
    MAX_CASES.append((generator.randint(0, count), 1000000000, generator.randint(1, 1000),
                      positions, speeds))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(25, 1000000000, 1000, list(range(0, 50)), [100] * 50)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GCJ101BB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 10, 5, [0], [1])]),
    document([(1, 10, 5, [0], [1])]),
    document([(1, 10, 5, [9], [1])]),
    document([(1, 10, 5, [0], [2])]),
    document([(1, 10, 5, [5], [2])]),
    document([(2, 10, 5, [0, 5], [1, 2])]),
    document([(2, 10, 5, [0, 9], [1, 2])]),
])
suite.add_many("03_boundary", [
    document([(50, 1000000000, 1000, list(range(0, 50)), [100] * 50)]),
    document([(0, 1, 1, [0], [1])]),
    document([(1, 1000000000, 1, [0], [1])]),
])
suite.add_many("04_structured", [
    document([(index, 20, 10, list(range(0, 10 * index + 1, 10 // max(1, index) if index else 10)) or [0], [1] * (index + 1)) for index in range(1)])
    if False else document([(3, 20, 10, [0, 5, 10], [1, 2, 3])]),
    document([(2, 20, 10, [0, 5, 10, 15], [3, 2, 1, 1])]),
])
suite.add_many("05_adversarial", [
    document([(2, 10, 1, [0, 1, 2], [100, 1, 1])]),
    document([(3, 10, 1, [0, 1, 2], [1, 1, 1])]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(0, 8), 10, rng.randint(1, 4),
      sorted(rng.sample(range(0, 10), 8)),
      [rng.randint(1, 4) for _ in range(8)])]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for positions in ([0], [0, 5], [0, 5, 9]):
        for k in (0, 1, len(positions)):
            cases.append((k, 10, 2, positions, [1] * len(positions)))
    for index in range(0, len(cases), 5):
        yield f"g{index:03d}", document(cases[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "half_chicks", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  1  10  5 \n 0  5 \n 1  2 \n",
    "1\r\n2 1 10 5\r\n0 5\r\n1 2\r\n",
])
suite.add_many("11_state", [
    document([(1, 10, 5, [0, 5], [1, 2]), (1, 10, 5, [0, 5], [1, 2])]),
    document([(1, 10, 5, [0, 5], [1, 2]), (2, 10, 5, [0, 5], [1, 2])]),
])
suite.add("12_numeric", "large_barn", document([(1, 1000000000, 1000, [0], [1])]))
suite.add("13_long_run", "many_positions", document([(24, 1000000000, 999, list(range(0, 50)), [100] * 50)]))
suite.add("14_extreme", "combined_maxima", document([(49, 1000000000, 1000, list(range(0, 50)), [100] * 50)]))
suite.add("15_envelope", "no_final_newline", "1\n1 1 10 5\n0\n2", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t1\t10\t5\n0\n2\n")
suite.skip("16_recursion", "the greedy scan is a loop")
suite.skip("17_memory", "two arrays of at most fifty chicks")
suite.skip("18_precision", "distances use 64 bits, well above the 32-bit limits")
suite.skip("19_collision", "positions are scanned in order, never hashed")
suite.skip("20_heuristic_trap", "the right-to-left greedy is the proven optimum")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
