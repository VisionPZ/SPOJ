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

SAMPLE = ("1\n6 5\n3 1 7 4 2\n2 1 3 1 1\n1 2 2 1 8\n"
          "2 2 1 5 3\n2 1 4 4 4\n5 2 7 5 1\n")


def parse(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(case_count):
        height = int(tokens[position])
        width = int(tokens[position + 1])
        position += 2
        grid = []
        for _ in range(height):
            grid.append([int(tokens[position + offset]) for offset in range(width)])
            position += width
        cases.append(grid)
    return cases


def oracle(text):
    lines = []
    for grid in parse(text):
        height = len(grid)
        width = len(grid[0])
        best = grid[0][:]
        for y in range(1, height):
            following = []
            for x in range(width):
                choices = [best[x]]
                if x > 0:
                    choices.append(best[x - 1])
                if x + 1 < width:
                    choices.append(best[x + 1])
                following.append(grid[y][x] + max(choices))
            best = following
        lines.append(str(max(best)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "32\n"


def document(cases):
    text = f"{len(cases)}\n"
    for grid in cases:
        text += f"{len(grid)} {len(grid[0])}\n"
        text += "".join(" ".join(str(value) for value in row) + "\n" for row in grid)
    return text


def random_grid(generator, max_side):
    height = generator.randint(1, max_side)
    width = generator.randint(1, max_side)
    return [[generator.randint(0, 100) for _ in range(width)] for _ in range(height)]


generator = random.Random(20261210)
MAX_CASES = [random_grid(generator, 100) for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[[generator.randint(90, 100) for _ in range(100)]
                        for _ in range(100)] for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BYTESM2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[[0]]]),
    document([[[5]]]),
    document([[[1, 2]]]),
    document([[[1], [2]]]),
    document([[[1, 2], [3, 4]]]),
])
suite.add_many("03_boundary", [
    document([[[100] * 100 for _ in range(100)]]),
    document([[[0] * 100 for _ in range(1)]]),
    document([[[index % 101 for index in range(100)]]]),
    document([[[100], [100], [100]]]),
])
suite.add_many("04_structured", [
    document([[[x + y for x in range(100)] for y in range(100)]]),
    document([[[100 - (x + y) % 101 for x in range(100)] for y in range(100)]]),
    document([[[(x * y) % 101 for x in range(50)] for y in range(50)]]),
])
suite.add_many("05_adversarial", [
    document([[[0 if (x + y) % 2 else 100 for x in range(100)] for y in range(100)]]),
    document([[[100 if x == 50 else 0 for x in range(100)] for y in range(100)]]),
    document([[[0] * 99 + [100]] + [[100] + [0] * 99] * 99]),
])


def random_block(generator, count):
    return document([random_grid(generator, 8) for _ in range(4)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in [(0, 0, 0, 0), (1, 2, 3, 4), (0, 1, 1, 0), (5, 0, 0, 5),
                   (1, 100, 100, 1), (100, 1, 1, 100)]:
        cases.append([list(values[:2]), list(values[2:])])
    for start in range(0, len(cases), 2):
        yield f"g{start:03d}", document(cases[start:start + 2])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_max_grids", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  2 \n 1 2 \n 3 4 \n",
    "1\r\n2 2\r\n1 2\r\n3 4\r\n",
    "1\n2 2\n5 6\n7 8",
])
suite.add_many("11_state", [
    document([[[1, 2], [3, 4]], [[1, 2], [3, 4]]]),
    document([[[1, 2], [3, 4]], [[5]], [[1, 2], [3, 4]]]),
    document([[[9]], [[1, 2, 3], [4, 5, 6], [7, 8, 9]]]),
])
suite.add("12_numeric", "maximum_values",
          document([[[100] * 100 for _ in range(100)]] * 2))
suite.add("13_long_run", "many_cases", document(MAX_CASES[:50]))
suite.add("14_extreme", "combined_maxima",
          document([[[100] * 100 for _ in range(100)]] +
                   [[[x for x in range(100)] for _ in range(100)]]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n2\t2\n1\t2\n3\t4\n")
suite.skip("16_recursion", "the dynamic program is a flat pair of loops with no recursion")
suite.skip("17_memory", "two rows of a hundred integers are the whole state")
suite.skip("18_precision", "all values are small integers and the sums are exact")
suite.skip("19_collision", "no hashing is used, only direct grid indexing")
suite.skip("20_heuristic_trap", "the row dynamic program is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
