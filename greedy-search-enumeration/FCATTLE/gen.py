#!/usr/bin/env python3
import itertools
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_SIDE = 200
SAMPLE = """3 4 6
12 30 12 100 22 -1
30 12 5 3
12 30 100 5
22 3 22 100
3 4 6
2 30 12 100 22 -1
30 12 5 3
12 30 100 5
22 3 22 100
3 4 6
12 30 12 100 22 -1
30 12 5 3
12 30 100 5
22 12 22 100
0 0 0
"""


def oracle_case(rows, columns, area_limit, medicines, grid):
    needed = [Counter()]
    for value in medicines:
        current = needed[-1].copy()
        current[value] += 1
        needed.append(current)
    best = (0, 1, 1, 1, 1)
    for top in range(1, rows + 1):
        for left in range(1, columns + 1):
            for bottom in range(top, rows + 1):
                for right in range(left, columns + 1):
                    if (bottom - top + 1) * (right - left + 1) > area_limit:
                        continue
                    available = Counter()
                    for row in range(top, bottom + 1):
                        for column in range(left, right + 1):
                            available[grid[row - 1][column - 1]] += 1
                    survived = 0
                    for day in range(1, len(medicines) + 1):
                        if all(available[key] >= amount
                               for key, amount in needed[day].items()):
                            survived = day
                        else:
                            break
                    if survived > best[0]:
                        best = (survived, top, left, bottom, right)
    return best


def oracle(text):
    tokens = iter(int(value) for value in text.split())
    lines = []
    while True:
        rows = next(tokens)
        columns = next(tokens)
        area_limit = next(tokens)
        if rows == 0 and columns == 0 and area_limit == 0:
            break
        medicines = []
        while True:
            value = next(tokens)
            if value == -1:
                break
            medicines.append(value)
        grid = [[next(tokens) for _ in range(columns)] for _ in range(rows)]
        best = oracle_case(rows, columns, area_limit, medicines, grid)
        lines.append(" ".join(str(value) for value in best))
    return "\n".join(lines) + "\n"


def render(cases):
    lines = []
    for rows, columns, area_limit, medicines, grid in cases:
        lines.append(f"{rows} {columns} {area_limit}")
        if medicines:
            lines.append(" ".join(str(value) for value in medicines) + " -1")
        else:
            lines.append("-1")
        lines.extend(" ".join(str(value) for value in row) for row in grid)
    lines.append("0 0 0")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == """4 1 1 2 3
0 1 1 1 1
5 1 2 3 3
"""
assert oracle("1 1 2\n-1\n7\n0 0 0\n") == "0 1 1 1 1\n"
assert oracle("1 1 2\n7 -1\n7\n0 0 0\n") == "1 1 1 1 1\n"
assert oracle("1 1 2\n8 -1\n7\n0 0 0\n") == "0 1 1 1 1\n"
assert oracle("2 1 2\n7 7 -1\n7\n7\n0 0 0\n") == "2 1 1 2 1\n"


def flat_grid(rows, columns, value):
    return [[value] * columns for _ in range(rows)]


def heavy_grid(rng, rows=MAX_SIDE, columns=MAX_SIDE, low=1, high=20):
    return [[rng.randint(low, high) for _ in range(columns)] for _ in range(rows)]


heavy_rng = random.Random(11001)
max_input_text = render([(MAX_SIDE, MAX_SIDE, 25, [999], heavy_grid(heavy_rng))])
max_input_answer = "0 1 1 1 1\n"

output_cases = []
for index in range(200):
    output_cases.append((1, 1, 2, [5], [[5]]))
max_output_text = render(output_cases)
max_output_answer = "1 1 1 1 1\n" * 200

suite = Suite("FCATTLE", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(max_output_answer.encode()))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render([(1, 1, 2, [], [[7]])]),
    render([(1, 1, 2, [7], [[7]])]),
    render([(1, 1, 2, [8], [[7]])]),
    render([(2, 1, 2, [7, 7], [[7], [7]])]),
    render([(1, 2, 2, [1, 2], [[1, 2]])]),
    render([(2, 2, 3, [1, 2], [[1, 2], [2, 1]])]),
])
suite.add_many("03_boundary", [
    render([(1, 1, 2, [], [[0]])]),
    render([(1, 1, 2, [0], [[0]])]),
    render([(1, 1, 2, [1000000000], [[1000000000]])]),
    render([(MAX_SIDE, MAX_SIDE, 2, [7], flat_grid(MAX_SIDE, MAX_SIDE, 1))]),
    render([(MAX_SIDE, MAX_SIDE, 2, [1], flat_grid(MAX_SIDE, MAX_SIDE, 1))]),
])
suite.add_many("04_structured", [
    render([(4, 4, 16, [1, 1, 1, 1], flat_grid(4, 4, 1))]),
    render([(4, 4, 16, [1, 2, 1, 2], [[1 if (r + c) % 2 == 0 else 2
                                        for c in range(4)] for r in range(4)])]),
    render([(1, 8, 8, [1, 2, 3], [[1, 1, 2, 2, 3, 3, 1, 2]])]),
    render([(8, 1, 8, [3, 2, 1], [[1], [2], [3], [1], [2], [3], [1], [1]])]),
    render([(3, 3, 9, [1, 2, 3, 1], [[1, 2, 3], [3, 2, 1], [2, 1, 3]])]),
])
suite.add_many("05_adversarial", [
    render([(5, 5, 25, [7, 7, 7, 7, 7],
             [[1, 1, 1, 1, 1], [1, 1, 1, 1, 1], [1, 1, 1, 1, 1],
              [1, 1, 1, 1, 1], [1, 1, 1, 1, 7]])]),
    render([(5, 5, 2, [7], [[7, 1, 1, 1, 1]] + [[1] * 5 for _ in range(4)])]),
    render([(6, 6, 9, [1, 2, 3, 4, 5, 6],
             [[1, 2, 3, 4, 5, 6]] + [[6, 5, 4, 3, 2, 1] for _ in range(5)])]),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(max(1, per_seed // 100)):
        rows = rng.randint(1, 6)
        columns = rng.randint(1, 6)
        area_limit = rng.randint(2, max(2, rows * columns))
        length = rng.randint(0, 6)
        medicines = [rng.randint(1, 5) for _ in range(length)]
        grid = [[rng.randint(1, 5) for _ in range(columns)] for _ in range(rows)]
        cases.append((rows, columns, area_limit, medicines, grid))
    return render(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    counter = 0
    grids = []
    for values in itertools.product((1, 2), repeat=4):
        grids.append([[values[0], values[1]], [values[2], values[3]]])
    sequences = [[]]
    for length in (1, 2):
        sequences.extend(list(sequence) for sequence in
                         itertools.product((1, 2), repeat=length))
    for grid in grids:
        for sequence in sequences:
            yield f"g{counter:03d}", render([(2, 2, 4, sequence, grid)])
            counter += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_grid_absent", max_input_text,
          expected=max_input_answer)
suite.add("09_max_output", "many_lines", max_output_text,
          expected=max_output_answer)

format_rng = random.Random(11002)
format_cases = [(3, 3, 6, [rng_value], [[rng_value] * 3 for _ in range(3)])
                for rng_value in [1, 2]]
format_text = render(format_cases)
format_answer = oracle(format_text)
suite.add("10_format", "extra_spaces", format_text.replace(" ", "   "),
          expected=format_answer)
suite.add("10_format", "blank_lines", format_text.replace("\n", "\n\n"),
          expected=format_answer)
suite.add("10_format", "crlf", format_text.replace("\n", "\r\n"),
          expected=format_answer)
suite.add("10_format", "tabs", format_text.replace(" ", "\t"),
          expected=format_answer)
suite.add("10_format", "leading_zeros",
          "1 1 0002\n0005 -1\n0005\n0 0 0\n", raw=True,
          expected="1 1 1 1 1\n")

state_rng = random.Random(11003)
state_case = (3, 3, 6, [1, 2], [[1, 2, 1], [2, 1, 2], [1, 1, 2]])
state_answer = " ".join(str(value) for value in
                        oracle_case(*state_case)) + "\n"
extra_case = (2, 2, 3, [2], [[1, 1], [1, 2]])
extra_answer = " ".join(str(value) for value in oracle_case(*extra_case)) + "\n"
suite.add("11_state", "repeated_cases",
          render([state_case] * 3 + [extra_case] + [state_case] * 2),
          expected=state_answer * 3 + extra_answer + state_answer * 2)

numeric_cases = [
    (2, 2, 4, [1000000000], [[1000000000, 1], [1, 1]]),
    (2, 2, 4, [0, 0], [[0, 0], [0, 0]]),
    (1, 4, 3, [1000000000, 1], [[1000000000, 1, 1000000000, 1]]),
]
suite.add_many("12_numeric", [render([case]) for case in numeric_cases])

corner_grid = flat_grid(MAX_SIDE, MAX_SIDE, 1)
corner_grid[MAX_SIDE - 1][MAX_SIDE - 1] = 7
suite.add("13_long_run", "corner_need",
          render([(MAX_SIDE, MAX_SIDE, 25, [7], corner_grid)]),
          expected="1 176 200 200 200\n")

extreme_rng = random.Random(11004)
suite.add("14_extreme", "max_area",
          render([(MAX_SIDE, MAX_SIDE, MAX_SIDE * MAX_SIDE, [999],
                   heavy_grid(extreme_rng))]),
          expected="0 1 1 1 1\n")

envelope_rng = random.Random(11005)
envelope_case = (3, 3, 5, [1, 2], [[1, 2, 1], [2, 1, 2], [1, 2, 1]])
envelope_text = render([envelope_case])
envelope_answer = oracle(envelope_text)
suite.add("15_envelope", "no_newline", envelope_text.rstrip("\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "blank_only", "\n\n" + envelope_text + "\n\n", raw=True,
          expected=envelope_answer)

memory_grid = flat_grid(MAX_SIDE, MAX_SIDE, 1)
memory_grid[0][0] = 7
suite.add("17_memory", "full_table",
          render([(MAX_SIDE, MAX_SIDE, 25, [7], memory_grid)]),
          expected="1 1 1 1 1\n")

suite.skip("16_recursion", "Rectangle enumeration and the segment tree are iterative loops; the statement has no recursion.")
suite.skip("18_precision", "Every herb, medicine and rectangle area is an integer; the statement has no floating-point value.")
suite.skip("19_collision", "The solution compares herb values in flat arrays and never hashes them, so no key set can collide.")
suite.skip("20_heuristic_trap", "The program enumerates every legal rectangle exactly; it makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
