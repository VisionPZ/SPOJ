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

SAMPLE = "4\n1 1\n2 2\n3 1\n3 3\n"
LIMIT = 10 ** 9


def simulate(rows, columns):
    visited = [[False] * columns for _ in range(rows)]
    moves = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    names = "RDLU"
    x = y = 0
    facing = 0
    visited[0][0] = True
    remaining = rows * columns - 1
    last = names[facing]
    while remaining:
        dx, dy = moves[facing]
        nx, ny = x + dx, y + dy
        if 0 <= nx < rows and 0 <= ny < columns and not visited[nx][ny]:
            x, y = nx, ny
            visited[x][y] = True
            remaining -= 1
            last = names[facing]
        else:
            facing = (facing + 1) % 4
    return last


def formula(rows, columns):
    layers = min((rows - 1) // 2, (columns - 1) // 2)
    rows -= 2 * layers
    columns -= 2 * layers
    if rows == 1:
        return 'R'
    if columns == 1:
        return 'D'
    if rows == 2:
        return 'L'
    return 'U'


for rows in range(1, 31):
    for columns in range(1, 31):
        assert formula(rows, columns) == simulate(rows, columns), (rows, columns)


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(1, 2 * int(tokens[0]) + 1, 2):
        lines.append(formula(int(tokens[index]), int(tokens[index + 1])))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "R\nL\nD\nR\n"


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


generator = random.Random(20261210)
MAX_PAIRS = [(generator.randint(1, LIMIT), generator.randint(1, LIMIT)) for _ in range(10000)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(LIMIT, LIMIT)] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TRGRID", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 1)]),
    document([(2, 2)]),
    document([(1, 3)]),
])
suite.add_many("03_boundary", [
    document([(LIMIT, LIMIT)]),
    document([(LIMIT, 1)]),
    document([(1, LIMIT)]),
    document([(LIMIT, LIMIT - 1)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(1, 21)]),
    document([(index, 100 - index) for index in range(1, 21)]),
    document([(1, index) for index in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(LIMIT, LIMIT)] * 10),
    document([(LIMIT - 1, LIMIT)] * 10),
    document([(1, LIMIT), (LIMIT, 1)] * 5),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, LIMIT), rng.randint(1, LIMIT)) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(rows, columns) for rows in range(1, 16) for columns in range(1, 16)]
    for start in range(0, len(pairs), 15):
        yield f"g{start:03d}", document(pairs[start:start + 15])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "corner_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  3 \n",
    "1\r\n3 3\r\n",
    "1\n3 3",
])
suite.add("12_numeric", "largest_pair", document([(LIMIT, LIMIT), (LIMIT - 1, LIMIT)]))
suite.add("13_long_run", "many_pairs", document(MAX_PAIRS[:5000]))
suite.add("14_extreme", "combined_maxima", document([(LIMIT, 2)] * 100))
suite.add("15_envelope", "no_final_newline", "1\n3 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t3\n")
suite.skip("11_state", "each run processes independent pairs")
suite.skip("16_recursion", "the layer reduction is a closed form")
suite.skip("17_memory", "two 64-bit scalars are the whole state")
suite.skip("18_precision", "row and column counts fit 64 bits with margin")
suite.skip("19_collision", "no hashing is used, only arithmetic on dimensions")
suite.skip("20_heuristic_trap", "the layer argument is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
