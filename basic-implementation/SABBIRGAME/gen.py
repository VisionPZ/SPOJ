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

LIMIT = 10000000
SAMPLE = "3\n3\n5 -8 3\n4\n1 2 -3 5\n3\n1 0 3\n"


def formula(values):
    running = 0
    lowest = None
    for value in values:
        running += value
        if lowest is None or running < lowest:
            lowest = running
    return max(0, 1 - lowest)


def brute(values):
    for initial in range(0, 1000):
        life = initial
        alive = True
        for value in values:
            life += value
            if life <= 0:
                alive = False
                break
        if alive:
            return initial
    raise AssertionError(values)


for trial in range(500):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 6)
    values = [generator.randint(-5, 5) for _ in range(count)]
    assert formula(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(formula(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n1\n0\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


MAX_INPUT = document([[-LIMIT] * 1000 for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
OUTPUT_DOCUMENT = [[-LIMIT] * 1000 for _ in range(100)]
OUTPUT_DOCUMENT[0][0] = -LIMIT + 1
MAX_OUTPUT = document(OUTPUT_DOCUMENT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SABBIRGAME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[0]]),
    document([[-1]]),
    document([[1, -1]]),
    document([[-1, 1]]),
    document([[0, 0]]),
    document([[LIMIT]]),
])
suite.add_many("03_boundary", [
    document([[-LIMIT]]),
    document([[0] * 1000]),
    document([[LIMIT] * 1000]),
    document([[-LIMIT] * 1000]),
])
suite.add_many("04_structured", [
    document([list(range(-500, 500))]),
    document([list(range(500, -500, -1))]),
    document([[7] * 1000]),
    document([[index % 5 - 2 for index in range(1000)]]),
    document([[3, 3, 3, 1, 1, 1]]),
])
suite.add_many("05_adversarial", [
    document([[1] * 999 + [-LIMIT]]),
    document([[-LIMIT] + [LIMIT] * 999]),
    document([[LIMIT, -LIMIT] * 500]),
    document([[-2] * 1000]),
])
suite.add_many("10_format", [
    " 3 \n 3 \n 5  -8  3 \n 4 \n 1  2  -3  5 \n 3 \n 1  0  3 \n",
    "3\r\n3\r\n5 -8 3\r\n4\r\n1 2 -3 5\r\n3\r\n1 0 3\r\n",
    "3\n3\n5\t-8\t3\n4\n1\t2\t-3\t5\n3\n1\t0\t3\n",
])
suite.add_many("11_state", [
    document([[5, -8, 3], [5, -8, 3]]),
    document([[5, -8, 3], [3, -8, 5]]),
    document([[-LIMIT] * 1000, [LIMIT] * 1000]),
    document([[LIMIT] * 1000, [-LIMIT] * 1000]),
])
suite.add_many("12_numeric", [
    document([[-LIMIT] * 999 + [-1]]),
    document([[LIMIT] * 999 + [-LIMIT]]),
    document([[-LIMIT, LIMIT]]),
    document([[LIMIT, -LIMIT]]),
    document([[-1] * 1000]),
])
suite.add_many("13_long_run", [
    document([[0] * 1000 for _ in range(100)]),
    document([[1] * 1000 for _ in range(100)]),
])
suite.add("14_extreme", "combined_maxima", document(
    [[(-1) ** index * LIMIT for index in range(1000)] for _ in range(100)]))
suite.add_many("15_envelope", [
    ("no_final_newline", "1\n3\n1 2 3", ""),
    ("tabs", "1\n3\n1\t2\t3\n", ""),
    ("trailing_spaces", "1\n3\n1 2 3 \n", ""),
    ("blank_lines", "1\n\n3\n\n1 2 3\n", ""),
    ("leading_zeros", "1\n3\n001 002 003\n", ""),
])
suite.random_cases(lambda rng, count: document([
    [rng.randint(-rng.choice([1, 100, LIMIT]), rng.choice([1, 100, LIMIT]))
     for _ in range(rng.randint(1, 60))]
    for _ in range(rng.randint(1, 6))
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a] for a in range(-2, 3)]
    cases += [[a, b] for a in range(-2, 3) for b in range(-2, 3)]
    cases += [[a, b, c] for a in range(-1, 2) for b in range(-1, 2)
              for c in range(-1, 2)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.skip("16_recursion", "the solution is one iterative loop with no recursion")
suite.skip("17_memory", "only a running sum and the lowest prefix are stored")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer addition")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the minimum prefix scan is exact, not a heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
