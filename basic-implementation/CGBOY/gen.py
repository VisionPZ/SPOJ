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

SAMPLE = "5\n3 3.95\n4 4.00\n5 2.56\n1 0.00\n8 3.98\n"
SAMPLE_OUTPUT = "3.99\n4.00\n3.28\n4.00\n3.98\n"


def formula(n, k):
    c = float(f"{k // 100}.{k % 100:02d}")
    return ((n - 1) * c + (9 - n) * 4.0) / 8.0


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        n = int(tokens[position])
        c = float(tokens[position + 1])
        position += 2
        lines.append(f"{((n - 1) * c + (9 - n) * 4.0) / 8.0:.2f}")
    return "\n".join(lines) + "\n"


for n in range(1, 9):
    for k in range(0, 401):
        text = f"{formula(n, k):.2f}"
        whole, fraction = text.split(".")
        hundredths = int(whole) * 100 + int(fraction)
        x = (n - 1) * k + (9 - n) * 400
        low, remainder = divmod(x, 8)
        if remainder == 4:
            assert hundredths in (low, low + 1), (n, k, text)
        elif remainder < 4:
            assert hundredths == low, (n, k, text)
        else:
            assert hundredths == low + 1, (n, k, text)

assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document(cases):
    text = f"{len(cases)}\n"
    for n, k in cases:
        text += f"{n} {k // 100}.{k % 100:02d}\n"
    return text


generator = random.Random(20261210)
MAX_CASES = [(generator.randint(1, 8), generator.randint(0, 400)) for _ in range(1000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(8, 400)] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

assert len(MAX_INPUT.encode("ascii")) == 5 + 1000 * 7
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 1000 * 5

suite = Suite("CGBOY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 0)]),
    document([(8, 400)]),
    document([(1, 400)]),
    document([(8, 0)]),
    document([(2, 4)]),
])
suite.add_many("03_boundary", [
    document([(4, 0)]),
    document([(4, 400)]),
    document([(5, 0)]),
    document([(5, 400)]),
    document([(2, 0)]),
    document([(2, 400)]),
    document([(7, 1)]),
    document([(7, 399)]),
])
suite.add_many("04_structured", [
    document([(index % 8 + 1, index % 401) for index in range(1000)]),
    document([(8 - index % 8, 400 - index % 401) for index in range(1000)]),
    document([(4, 200)] * 1000),
    document([((1, 0) if index % 2 else (8, 400)) for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([(3, 250)]),
    document([(2, 100)]),
    document([(5, 1)]),
    document([(8, 2)]),
    document([(2, 396)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 8), rng.randint(0, 400)) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(n, k) for n in range(1, 9) for k in range(0, 21)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_perfect", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  3.95 \n",
    "2\r\n3 3.95\r\n8 3.98\r\n",
    "1\n1 4\n",
    "1\n2 0.5\n",
    "2\n\n3 3.95\n\n8 3.98\n",
])
suite.add_many("11_state", [
    document([(3, 395), (3, 395)]),
    document([(3, 395), (5, 256)]),
    document([(5, 256), (3, 395)]),
])
suite.add_many("12_numeric", [
    document([(1, 400), (8, 0), (1, 0), (8, 400)]),
    document([(8, 398)]),
    document([(6, 400), (6, 0)]),
    document([(3, 0), (3, 400)]),
    document([(2, 398), (7, 398)]),
])
suite.add("13_long_run", "thousand_same", document([(5, 256)] * 1000))
suite.add("14_extreme", "mixed_maxima", document(
    [(index % 8 + 1, [0, 400, 250, 1, 399][index % 5]) for index in range(1000)]))
suite.add("15_envelope", "no_final_newline", "1\n3 3.95", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t3.95\n")
suite.add("15_envelope", "crlf", "1\r\n3\r\n3.95\r\n")
suite.add("15_envelope", "leading_zeros", "1\n03 03.95\n")
suite.add("15_envelope", "trailing_space", "1\n3 3.95 \n")
suite.add("15_envelope", "blank_lines", "2\n\n5 2.56\n\n1 0.00\n")
suite.skip("16_recursion", "the solution is a closed formula with no recursion or chain")
suite.skip("17_memory", "only a few scalar variables are stored, so memory stays constant")


def precision_blocks():
    ties = [(n, k) for n in range(1, 9) for k in range(0, 401)
            if ((n - 1) * k + (9 - n) * 400) % 8 == 4]
    edges = [(n, k) for n in range(1, 9) for k in range(0, 401)
             if ((n - 1) * k + (9 - n) * 400) % 8 in (3, 5)]
    for index in range(0, len(ties), 10):
        yield f"t{index:03d}", document(ties[index:index + 10])
    for index in range(0, len(edges), 10):
        yield f"e{index:03d}", document(edges[index:index + 10])


for label, text in precision_blocks():
    suite.add("18_precision", label, text)
suite.skip("19_collision", "no hashing, maps or key comparisons appear in this arithmetic")
suite.add_many("20_heuristic_trap", [
    document([(1, 0), (3, 395), (5, 256), (8, 398)]),
    document([(3, 395)]),
    document([(5, 256)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
