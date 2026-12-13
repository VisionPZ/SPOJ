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

SAMPLE = "1\n1 6\n"
LIMIT = 545
DISTRIBUTIONS = [[1]]


def distribution(n):
    while len(DISTRIBUTIONS) <= n:
        previous = DISTRIBUTIONS[-1]
        current = [0] * (6 * len(DISTRIBUTIONS) + 1)
        for total, ways in enumerate(previous):
            if ways:
                for face in range(1, 7):
                    current[total + face] += ways
        DISTRIBUTIONS.append(current)
    return DISTRIBUTIONS[n]


def answer(n, k):
    if n > LIMIT or k < n or k > 6 * n:
        return 0
    return (100 * distribution(n)[k]) // (6 ** n)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        n = int(tokens[position])
        k = int(tokens[position + 1])
        position += 2
        lines.append(str(answer(n, k)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "16\n"
assert oracle("1\n545 1907\n") == "1\n"
assert oracle("1\n546 1911\n") == "0\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, k in cases:
        text += f"{n} {k}\n"
    return text


MAX_INPUT = document([(1000000, 1000000)] * 20)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 1)] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("AE2A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(1, 5)]),
    document([(2, 1)]),
    document([(2, 2)]),
    document([(2, 12)]),
])
suite.add_many("03_boundary", [
    document([(1, 1), (1, 6), (1, 7)]),
    document([(545, 545), (545, 3270), (545, 3271)]),
    document([(546, 546), (546, 3276), (546, 3277)]),
    document([(1000000, 1), (1, 1000000)]),
    document([(1000000, 1000000)]),
])
suite.add_many("04_structured", [
    document([(n, 2 * n) for n in range(1, 21)]),
    document([(n, 2 * n) for n in range(20, 0, -1)]),
    document([(10, 35)] * 3),
    document([(n, n + 3) for n in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(545, 1907), (545, 1908), (545, 1906), (545, 1909)]),
    document([(544, 1904), (544, 1905), (544, 1906)]),
    document([(546, 1911), (546, 1912)]),
    document([(545, 817), (545, 1907)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        kind = rng.randrange(5)
        if kind == 0:
            n = rng.randint(1, 600)
            k = rng.randint(max(1, n), min(1000000, 6 * n))
        elif kind == 1:
            n = rng.randint(500, 560)
            k = rng.randint(max(1, n), min(1000000, 6 * n))
        elif kind == 2:
            n = rng.randint(1, 1000000)
            k = rng.randint(1, 1000000)
        elif kind == 3:
            n = rng.randint(1, 30)
            k = rng.randint(1, 6 * n + 2)
        else:
            n = rng.choice([1, 2, 545, 546, 1000000])
            k = rng.randint(1, 1000000)
        cases.append((n, k))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(n, k) for n in range(1, 7) for k in range(1, 6 * n + 2)]
    for index in range(0, len(cases), 20):
        yield f"g{index:03d}", document(cases[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_maximum_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_two_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  6 \n",
    "1\n1\t6\n",
    "2\n1 1\n1 6\n",
])
suite.add_many("11_state", [
    document([(545, 1907), (545, 1907), (545, 1907)]),
    document([(545, 1907), (545, 1908), (545, 1907)]),
    document([(2, 7), (7, 2), (2, 7)]),
])
suite.add_many("12_numeric", [
    document([(1, 1000000), (1000000, 1), (545, 1000000)]),
    document([(545, 3270), (546, 3276), (1000000, 1000000)]),
    document([(545, 545), (546, 546)]),
    document([(2, 12), (12, 2)]),
])
suite.add("13_long_run", "twenty_boundary_queries", document([(545, 1907), (545, 1908)] * 10))
suite.add("14_extreme", "combined_maxima", document([
    (1000000, 1000000), (545, 1907), (545, 1908), (1, 1), (1, 6),
    (545, 3270), (546, 1911), (2, 7), (2, 12), (1000000, 999999),
    (999999, 1000000), (545, 1906), (545, 1909), (544, 1904),
    (546, 1912), (1, 2), (3, 10), (10, 35), (545, 2725), (546, 2730),
]))
suite.add("15_envelope", "no_final_newline", "1\n1 6", raw=True)
suite.add("15_envelope", "crlf", "1\r\n545 1907\r\n", raw=True)
suite.add("15_envelope", "tabs", "1\n545\t1907\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n000545 01907\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n545 1907   \n", raw=True)
suite.skip("16_recursion", "the DP is iterative; there is no recursion or call chain to deepen")
suite.skip("17_memory", "two rows of at most 3271 doubles are the whole allocation")
suite.add_many("18_precision", [
    document([(545, 1906), (545, 1907), (545, 1908), (545, 1909)]),
    document([(546, 1910), (546, 1911), (546, 1912), (546, 1913)]),
    document([(544, 1903), (544, 1904), (544, 1905)]),
])
suite.skip("19_collision", "no hashing or keyed lookup is used; the oracle counts exactly")
suite.add_many("20_heuristic_trap", [
    document([(545, 1907)]),
    document([(545, 1907), (546, 1911)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
