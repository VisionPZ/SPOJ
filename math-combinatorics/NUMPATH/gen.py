#!/usr/bin/env python3
import math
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

SAMPLE = "2\n1 1\n2 2\n"


def ways(r, c):
    return math.comb(r + c - 2, r - 1)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        r = int(tokens[position])
        c = int(tokens[position + 1])
        position += 2
        lines.append(str(ways(r, c)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n2\n"


def document(cases):
    text = f"{len(cases)}\n"
    for r, c in cases:
        text += f"{r} {c}\n"
    return text


generator = random.Random(20261214)
MAX_INPUT = document([[7, 7]] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[7, 6]] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NUMPATH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 1]]),
    document([[1, 2]]),
    document([[2, 1]]),
])
suite.add_many("03_boundary", [
    document([[7, 7]]),
    document([[1, 7]]),
    document([[7, 1]]),
])
suite.add_many("04_structured", [
    document([[i, i] for i in range(1, 8)]),
    document([[1, c] for c in range(1, 8)]),
    document([[r, 8 - r] for r in range(1, 8)]),
    document([[7, c] for c in range(1, 8)]),
])
suite.add_many("05_adversarial", [
    document([[7, 7], [1, 1]]),
    document([[2, 7]] * 25),
    document([[7, 2], [2, 7]] * 12 + [[7, 7]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 7), rng.randint(1, 7)] for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(r, c) for r in range(1, 8) for c in range(1, 8)]
    yield "all_pairs", document(pairs)
    yield "reverse_pairs", document(pairs[::-1])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_sevens", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_seven_six", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  3 \n",
    "1\r\n2 2\r\n",
    "\n1\n1 1\n",
    "2\n 1 1 \n 2 2 \n",
])
suite.add_many("11_state", [
    document([[2, 2], [2, 2], [2, 2]]),
    document([[2, 2], [1, 1], [2, 2]]),
])
suite.add("12_numeric", "largest_answer", document([[7, 7]] * 10))
suite.add("13_long_run", "max_t_repeated", document([[5, 5]] * 50))
suite.add("14_extreme", "combined_maxima",
          document([[7, 7] if index % 2 == 0 else [1, 1] for index in range(50)]))
suite.add("15_envelope", "no_final_newline", "1\n3 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t3\n")
suite.add("15_envelope", "crlf_zeros", "1\r\n07 07\r\n")
suite.skip("16_recursion", "the count is a closed-form binomial, with no recursion")
suite.skip("17_memory", "the whole state is one 32-bit counter per test case")
suite.skip("18_precision", "the largest answer is 924, far inside exact integer range")
suite.skip("19_collision", "no hashing is used anywhere, only exact binomial arithmetic")
suite.skip("20_heuristic_trap", "the binomial count is exact, so no greedy heuristic exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
