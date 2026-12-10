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

SAMPLE = "1\n15 8 3\n3 8\n11 2\n8 6\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        width, height, tower_count = (int(tokens[position]), int(tokens[position + 1]),
                                      int(tokens[position + 2]))
        position += 3
        towers = []
        for _ in range(tower_count):
            towers.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((width, height, towers))
    return cases


def largest_gap(coordinates, limit):
    ordered = sorted([0, limit + 1] + coordinates)
    return max(ordered[index] - ordered[index - 1] - 1
               for index in range(1, len(ordered)))


def oracle(text):
    return "\n".join(str(largest_gap([x for x, _ in towers], width) *
                        largest_gap([y for _, y in towers], height))
                     for width, height, towers in parse(text)) + "\n"


def brute(width, height, towers):
    rows = {y for _, y in towers}
    columns = {x for x, _ in towers}
    best = 0
    for top in range(1, height + 1):
        for bottom in range(top, height + 1):
            for left in range(1, width + 1):
                for right in range(left, width + 1):
                    if any(y in rows for y in range(top, bottom + 1)):
                        continue
                    if any(x in columns for x in range(left, right + 1)):
                        continue
                    best = max(best, (right - left + 1) * (bottom - top + 1))
    return best


assert oracle(SAMPLE) == "12\n"

for trial in range(120):
    generator = random.Random(8800 + trial)
    width = generator.randint(1, 8)
    height = generator.randint(1, 8)
    count = generator.randint(0, min(width, height))
    xs = generator.sample(range(1, width + 1), count)
    ys = generator.sample(range(1, height + 1), count)
    towers = list(zip(xs, ys))
    text = f"1\n{width} {height} {count}\n" + "".join(f"{x} {y}\n" for x, y in towers)
    assert int(oracle(text)) == brute(width, height, towers), (width, height, towers)


def document(cases):
    text = f"{len(cases)}\n"
    for width, height, towers in cases:
        text += f"{width} {height} {len(towers)}\n"
        text += "".join(f"{x} {y}\n" for x, y in towers)
    return text


def random_case(generator, limit):
    width = generator.randint(1, limit)
    height = generator.randint(1, limit)
    count = generator.randint(0, min(width, height))
    xs = generator.sample(range(1, width + 1), count)
    ys = generator.sample(range(1, height + 1), count)
    return width, height, list(zip(xs, ys))


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 40000) for _ in range(10)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(40000, 40000, [])] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DEFKIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, [])]),
    document([(1, 1, [(1, 1)])]),
    document([(2, 2, [(1, 1)])]),
    document([(3, 3, [(2, 2)])]),
])
suite.add_many("03_boundary", [
    document([(40000, 40000, [])]),
    document([(40000, 1, [(1, 1)])]),
    document([(1, 40000, [(1, 1)])]),
    document([(40000, 40000, [(20000, 20000)])]),
])
suite.add_many("04_structured", [
    document([(10, 10, [(index, index) for index in range(1, 11)])]),
    document([(10, 10, [(index, 11 - index) for index in range(1, 11)])]),
    document([(100, 100, [(index * 10, index * 10) for index in range(1, 11)])]),
])
suite.add_many("05_adversarial", [
    document([(10, 10, [(1, 10), (10, 1)])]),
    document([(10, 10, [(5, 5), (6, 6)])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 30) for _ in range(3)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for width in (1, 2, 3):
        for height in (1, 2, 3):
            for count in range(0, min(width, height) + 1):
                xs = list(range(1, count + 1))
                ys = list(range(1, count + 1))
                cases.append((width, height, list(zip(xs, ys))))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", document(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_empty_grids", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 15  8  3 \n 3 8 \n 11 2 \n 8 6 \n",
    "1\r\n15 8 3\r\n3 8\r\n11 2\r\n8 6\r\n",
    "1\n15 8 0",
])
suite.add_many("11_state", [
    document([(5, 5, [(2, 2)]), (5, 5, [(2, 2)])]),
    document([(5, 5, [(2, 2)]), (9, 9, []), (5, 5, [(2, 2)])]),
])
suite.add("12_numeric", "maximum_area", document([(40000, 39999, [])]))
suite.add("13_long_run", "many_cases", document(MAX_CASES * 2))
suite.add("14_extreme", "combined_maxima", document([(40000, 40000, [])] * 10))
suite.add("15_envelope", "no_final_newline", "1\n15 8 0", raw=True)
suite.add("15_envelope", "tabs", "1\n15\t8\t0\n")
suite.skip("16_recursion", "only sorting and a linear scan")
suite.skip("17_memory", "two coordinate arrays of at most 40002 integers")
suite.skip("18_precision", "the area is a product of two small integers, computed in 64 bits")
suite.skip("19_collision", "coordinates are sorted directly, never hashed")
suite.skip("20_heuristic_trap", "the maximum gap product is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
