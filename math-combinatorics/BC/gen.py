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

SAMPLE = "2\n1 1 3\n2 2 2\n"


def cuts_for(length):
    cuts = 0
    size = 1
    while size < length:
        size *= 2
        cuts += 1
    return cuts


def brute_cuts(length):
    start = (length,)
    seen = {start}
    frontier = [start]
    depth = 0
    while frontier:
        next_frontier = []
        for state in frontier:
            if all(piece == 1 for piece in state):
                return depth
            options = []
            for piece in state:
                if piece == 1:
                    options.append([None])
                else:
                    options.append([(split, piece - split)
                                    for split in range(1, piece)])
            for combo in itertools.product(*options):
                following = []
                for choice in combo:
                    if choice is None:
                        following.append(1)
                    else:
                        following.extend(choice)
                following = tuple(sorted(following))
                if following not in seen:
                    seen.add(following)
                    next_frontier.append(following)
        frontier = next_frontier
        depth += 1
    return -1


for length in range(1, 11):
    assert cuts_for(length) == brute_cuts(length), length


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for index in range(1, case_count + 1):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        k = int(tokens[position + 2])
        position += 3
        lines.append(f"Case #{index}: {n * m * k - 1} "
                     f"{cuts_for(n) + cuts_for(m) + cuts_for(k)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case #1: 2 2\nCase #2: 7 3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, m, k in cases:
        text += f"{n} {m} {k}\n"
    return text


MAX_CASES = [(2000, 2000, 2000)] * 10000
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(2000, 2000, 1999)] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(1, 1, 2)]),
    document([(1, 2, 1)]),
    document([(2, 1, 1)]),
    document([(2, 2, 1)]),
    document([(1, 1, 1), (1, 1, 1)]),
    document([(1, 2, 3)]),
    document([(3, 1, 2)]),
])
suite.add_many("03_boundary", [
    document([(2000, 2000, 2000)]),
    document([(1, 1, 2000)]),
    document([(1, 2000, 1)]),
    document([(2000, 1, 1)]),
    document([(1024, 1024, 1024)]),
    document([(1025, 1, 1)]),
    document([(1, 2000, 2000)]),
    document([(1999, 1999, 1999)]),
])
suite.add_many("04_structured", [
    document([(1, 2, 3), (3, 2, 1), (2, 1, 3), (2, 3, 1)]),
    document([(5, 5, 5)]),
    document([(7, 7, 3)]),
    document([(2, 4, 8), (8, 4, 2)]),
    document([(value, value, value) for value in range(1, 21)]),
    document([(10, 1, 10), (1, 10, 10), (10, 10, 1)]),
])
suite.add_many("05_adversarial", [
    document([(1025, 1025, 1025)]),
    document([(2000, 1025, 1)]),
    document([(1024, 1025, 2000)]),
    document([(1, 1, 1025)]),
    document([(129, 257, 513)]),
    document([(1024, 2000, 1023)]),
])
suite.random_cases(lambda rng, per_seed: document(
    [(rng.randint(1, 2000), rng.randint(1, 2000), rng.randint(1, 2000))
     for _ in range(rng.randint(1, 30))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(n, m, k) for n in range(1, 5) for m in range(1, 5) for k in range(1, 5)]
    for index in range(0, len(cases), 16):
        yield f"g{index:03d}", document(cases[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_near_max", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  1  3 \n 2 2 2 \n",
    "2\r\n1 1 3\r\n2 2 2\r\n",
    "2\n\t1\t1\t3\n\t2\t2\t2\n",
    "\n2\n\n1 1 3\n\n2 2 2\n\n",
    "0002\n0001 0001 0003\n0002 0002 0002\n",
])
suite.add_many("11_state", [
    document([(1, 1, 1), (2000, 2000, 2000), (1, 1, 1)]),
    document([(2000, 2000, 2000), (1, 1, 1), (2000, 2000, 2000)]),
    document([(2000, 2000, 2000), (2000, 2000, 2000)]),
])
suite.add_many("12_numeric", [
    document([(2000, 2000, 2000), (2, 2, 2)]),
    document([(1999, 2000, 2000), (1, 1, 1)]),
    document([(2000, 2000, 1), (1, 2000, 2000)]),
    document([(2000, 1, 2000), (1024, 1024, 1024)]),
])
suite.add("13_long_run", "ten_thousand_ones", document([(1, 1, 1)] * 10000))
suite.add("14_extreme", "alternating_max_min",
          document([(2000, 2000, 2000), (1, 1, 1)] * 5000))
suite.add("15_envelope", "no_final_newline", "2\n1 1 3\n2 2 2", raw=True,
          expected=oracle("2\n1 1 3\n2 2 2\n"))
suite.add("15_envelope", "trailing_spaces", "2\n1 1 3   \n2 2 2 \n")
suite.skip("16_recursion", "The answer is a closed-form arithmetic formula, so nothing recurses.")
suite.skip("17_memory", "One 64-bit product and three counters is the whole state, so memory is constant.")
suite.skip("18_precision", "All arithmetic is integer and the largest product 8*10^9 is exact in 64 bits.")
suite.skip("19_collision", "The code uses no hashing or key set, only plain integer arithmetic.")
suite.add_many("20_heuristic_trap", [
    document([(1023, 1023, 1023), (1024, 1024, 1024), (1025, 1025, 1025)]),
    document([(2000, 2000, 2000), (1024, 1024, 1024)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
