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

SAMPLE_ONE = "1\n5 6 4\n......\n.C....\n..CC..\n...CC.\n......\n"
SAMPLE_TWO = "1\n5 6 3\n......\n......\n..CC..\n..CC..\n......\n"


def solve_case(height, width, limit, rows):
    best = None
    for top in range(height):
        column = [0] * width
        for bottom in range(top, height):
            row = rows[bottom]
            for col in range(width):
                if row[col] == "C":
                    column[col] += 1
            first = {0: 0}
            prefix = 0
            for col in range(width):
                prefix += column[col]
                need = prefix - limit
                if need in first:
                    area = (bottom - top + 1) * (col + 1 - first[need])
                    if best is None or area < best:
                        best = area
                first[prefix] = col + 1
    return -1 if best is None else best


def brute(height, width, limit, rows):
    ps = [[0] * (width + 1) for _ in range(height + 1)]
    for i in range(height):
        for j in range(width):
            ps[i + 1][j + 1] = (ps[i][j + 1] + ps[i + 1][j] - ps[i][j]
                               + (1 if rows[i][j] == "C" else 0))
    best = None
    for r1 in range(height):
        for r2 in range(r1, height):
            for c1 in range(width):
                for c2 in range(c1, width):
                    chips = (ps[r2 + 1][c2 + 1] - ps[r1][c2 + 1]
                             - ps[r2 + 1][c1] + ps[r1][c1])
                    if chips == limit:
                        area = (r2 - r1 + 1) * (c2 - c1 + 1)
                        if best is None or area < best:
                            best = area
    return -1 if best is None else best


for trial in range(400):
    generator = random.Random(7100 + trial)
    height = generator.randint(1, 3)
    width = generator.randint(1, 3)
    rows = ["".join(generator.choice("C.") for _ in range(width))
            for _ in range(height)]
    limit = generator.randint(0, height * width + 1)
    assert solve_case(height, width, limit, rows) == brute(height, width, limit, rows), (
        height, width, limit, rows)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        height = int(tokens[position])
        width = int(tokens[position + 1])
        limit = int(tokens[position + 2])
        position += 3
        rows = tokens[position:position + height]
        position += height
        lines.append(str(solve_case(height, width, limit, rows)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE_ONE) == "6\n"
assert oracle(SAMPLE_TWO) == "-1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for height, width, limit, rows in cases:
        text += f"{height} {width} {limit}\n" + "\n".join(rows) + "\n"
    return text


def grid(height, width, rule):
    return ["".join(rule(i, j) for j in range(width)) for i in range(height)]


generator = random.Random(20261215)
max_cases = []
for _ in range(1000):
    height = 30
    width = 30
    density = generator.choice([0.0, 0.2, 0.5, 0.8, 1.0])
    rows = ["".join("C" if generator.random() < density else "." for _ in range(width))
            for _ in range(height)]
    chips = sum(row.count("C") for row in rows)
    limit = generator.choice([0, chips, generator.randint(0, height * width)])
    max_cases.append((height, width, limit, rows))
MAX_INPUT = document(max_cases)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([(30, 1, 30, ["C"] * 30)] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BCAKE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_ONE)
suite.add("01_sample", "sample2", SAMPLE_TWO)

suite.add_many("02_tiny", [
    document([(1, 1, 0, ["."])]),
    document([(1, 1, 0, ["C"])]),
    document([(1, 1, 1, ["C"])]),
    document([(1, 1, 1, ["."])]),
    document([(1, 2, 1, ["C."])]),
    document([(2, 2, 3, ["CC", "C."])]),
])

suite.add_many("03_boundary", [
    document([(1, 30, 30, ["C" * 30])]),
    document([(30, 1, 30, ["C"] * 30)]),
    document([(30, 30, 900, ["C" * 30] * 30)]),
    document([(30, 30, 0, ["C" * 30] * 30)]),
    document([(30, 30, 0, ["." * 30] * 30)]),
    document([(30, 30, 1, ["." * 30] * 30)]),
    document([(30, 30, 899, ["C" * 30] * 30)]),
])

suite.add_many("04_structured", [
    document([(30, 30, 450, grid(30, 30, lambda i, j: "C" if (i + j) % 2 == 0 else "."))]),
    document([(30, 30, 451, grid(30, 30, lambda i, j: "C" if (i + j) % 2 == 1 else "."))]),
    document([(30, 30, 450, grid(30, 30, lambda i, j: "C" if j % 2 == 0 else "."))]),
    document([(30, 30, 450, grid(30, 30, lambda i, j: "C" if i % 2 == 0 else "."))]),
    document([(30, 30, 300, grid(30, 30, lambda i, j: "C" if j < 10 else "."))]),
    document([(12, 9, 12, grid(12, 9, lambda i, j: "C" if (i * 7 + j * 3) % 5 == 0 else "."))]),
])

suite.add_many("05_adversarial", [
    document([(30, 30, 30, grid(30, 30, lambda i, j: "C" if i == j else "."))]),
    document([(30, 30, 1, grid(30, 30, lambda i, j: "C" if i == j else "."))]),
    document([(30, 30, 4, grid(30, 30, lambda i, j: "C" if (i in (0, 29) and j in (0, 29)) else "."))]),
    document([(30, 30, 2, grid(30, 30, lambda i, j: "C" if (i, j) in ((0, 0), (29, 29)) else "."))]),
    document([(2, 4, 3, ["CCC.", "CC.."])]),
    document([(6, 6, 6, grid(6, 6, lambda i, j: "C" if (i // 2 + j // 2) % 2 == 0 and i < 4 and j < 4 else "."))]),
])

def random_case(rng):
    height = rng.choice([1, 1, 2, 3, 5, 8, 13, 30])
    width = rng.choice([1, 2, 3, 5, 8, 13, 30])
    density = rng.choice([0.0, 0.1, 0.3, 0.5, 0.7, 0.9, 1.0])
    rows = ["".join("C" if rng.random() < density else "." for _ in range(width))
            for _ in range(height)]
    chips = sum(row.count("C") for row in rows)
    limit = rng.choice([0, 1, max(0, chips - 1), chips, chips + 1,
                        rng.randint(0, height * width)])
    return (height, width, limit, rows)


suite.random_cases(lambda rng, count: document([random_case(rng) for _ in range(count)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for height in (1, 2):
        for width in (1, 2):
            for mask in range(1 << (height * width)):
                rows = ["".join("C" if (mask >> (i * width + j)) & 1 else "."
                                for j in range(width)) for i in range(height)]
                for limit in range(0, height * width + 2):
                    cases.append((height, width, limit, rows))
    for index in range(0, len(cases), 25):
        yield f"g{index:03d}", document(cases[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_chips", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  2  1 \n C. \n .C \n",
    "1\r\n2 2 1\r\nC.\r\n.C\r\n",
    "1\n2\t2\t1\nC.\n.C\n",
    "1 2 2 1 CC ..",
    "2\n\n1 1 1\nC\n\n1 1 0\n.\n",
])

state_grid = grid(10, 10, lambda i, j: "C" if (i * 10 + j) % 7 == 0 else ".")
suite.add_many("11_state", [
    document([(10, 10, 5, state_grid), (10, 10, 5, state_grid)]),
    document([(10, 10, 5, state_grid), (10, 10, 6, state_grid)]),
    document([(10, 10, 0, state_grid)]),
])

suite.add_many("12_numeric", [
    document([(30, 30, 900, ["C" * 30] * 29 + ["C" * 29 + "."])]),
    document([(30, 30, 900, ["." * 30] * 30)]),
    document([(30, 30, 1, ["C" * 30] * 30)]),
])

suite.add_many("13_long_run", [
    document([(30, 30, 0, ["." * 30] * 30)] * 100),
    document([(1, 1, 1, ["C"])] * 300),
])

suite.add_many("14_extreme", [
    document([(30, 30, 450, ["C" * 30] * 30)]),
    document([(30, 30, 900, grid(30, 30, lambda i, j: "C" if (i + j) % 2 == 0 else "."))]),
    document([(30, 30, 899, grid(30, 30, lambda i, j: "C" if (i // 3 + j // 3) % 2 == 0 else "."))]),
])

suite.add("15_envelope", "no_final_newline", "1\n2 2 1\nC.\n.C", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n01 01 0\n.\n")
suite.add("15_envelope", "trailing_spaces", "1\n2 2 1\nC. \n.C \n")

suite.skip("16_recursion", "the solution and the oracle are iterative, with no recursion")
suite.skip("17_memory", "the whole state is a 30x30 character grid, far below the 1536 MB limit")
suite.skip("18_precision", "all arithmetic is exact integer counting, with no floating point")
suite.skip("19_collision", "no hash table is used; the oracle dictionary keys are small integers")

suite.add_many("20_heuristic_trap", [
    document([(3, 5, 4, ["CCC..", "CC...", "....."])]),
    document([(3, 3, 2, ["C.C", ".C.", "C.C"])]),
    document([(5, 5, 3, ["CC...", "C....", "..C..", "....C", "...CC"])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
