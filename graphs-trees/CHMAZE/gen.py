#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = (
    "5 5 1\n"
    "00000\n00000\n00000\n00000\n00000\n"
    "5 5 2\n"
    "00000\n00000\n00000\n00000\n00000\n"
    "01110\n01110\n11111\n01110\n01110\n"
    "0 0 0\n"
)
SAMPLE_EXPECTED = (
    "Case 1: Luke and Leia can escape in 8 steps.\n"
    "Case 2: Luke and Leia cannot escape.\n"
)

DIRECTIONS = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))


def shortest(rows, cols, patterns):
    if patterns[0][0][0] != "0":
        return None
    period = len(patterns)
    seen = {(0, 0, 0)}
    pending = deque([(0, 0, 0)])
    while pending:
        row, col, time = pending.popleft()
        if row == rows - 1 and col == cols - 1:
            return time
        nxt = time + 1
        phase = nxt % period
        for dr, dc in DIRECTIONS:
            nr = row + dr
            nc = col + dc
            if nr < 0 or nr >= rows or nc < 0 or nc >= cols:
                continue
            if patterns[phase][nr][nc] != "0" or (nr, nc, phase) in seen:
                continue
            seen.add((nr, nc, phase))
            pending.append((nr, nc, nxt))
    return None


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    case = 0
    while position < len(tokens):
        rows = int(tokens[position])
        cols = int(tokens[position + 1])
        count = int(tokens[position + 2])
        position += 3
        if rows == 0 and cols == 0 and count == 0:
            break
        patterns = []
        for _ in range(count):
            patterns.append(tokens[position:position + rows])
            position += rows
        case += 1
        answer = shortest(rows, cols, patterns)
        if answer is None:
            lines.append(f"Case {case}: Luke and Leia cannot escape.")
        else:
            lines.append(f"Case {case}: Luke and Leia can escape in {answer} steps.")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = ""
    for rows, cols, patterns in cases:
        text += f"{rows} {cols} {len(patterns)}\n"
        for pattern in patterns:
            for row in pattern:
                text += row + "\n"
            text += "\n"
    text += "0 0 0\n"
    return text


def zeros(rows, cols):
    return ["0" * cols for _ in range(rows)]


def walls(rows, cols):
    return ["1" * cols for _ in range(rows)]


def keep_start(pattern):
    pattern = list(pattern)
    pattern[0] = "0" + pattern[0][1:]
    return pattern


def snake(rows, cols):
    grid = [["1"] * cols for _ in range(rows)]
    for i in range(rows):
        if i % 2 == 0:
            for j in range(cols):
                grid[i][j] = "0"
        else:
            j = cols - 1 if ((i - 1) // 2) % 2 == 0 else 0
            grid[i][j] = "0"
    grid[rows - 1][cols - 1] = "0"
    for j in range(cols):
        grid[rows - 1][j] = "0"
    return ["".join(row) for row in grid]


MAX_ROWS = 20
MAX_COLS = 20
MAX_PATTERNS = 10
max_rng = random.Random(20261214)
max_patterns = []
for _ in range(MAX_PATTERNS):
    pattern = ["".join("1" if max_rng.random() < 0.2 else "0" for _ in range(MAX_COLS))
               for _ in range(MAX_ROWS)]
    max_patterns.append(keep_start(pattern))
MAX_CASE = (MAX_ROWS, MAX_COLS, max_patterns)
MAX_INPUT = document([MAX_CASE])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

output_cases = []
for index in range(40):
    cols = 1 + index % 3
    output_cases.append((1, cols, [zeros(1, cols)]))
MAX_OUTPUT = document(output_cases)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CHMAZE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, [zeros(1, 1)])]),
    document([(1, 2, [zeros(1, 2)])]),
    document([(2, 1, [zeros(2, 1)])]),
    document([(2, 2, [zeros(2, 2), ["01", "10"]])]),
    document([(1, 1, [zeros(1, 1) for _ in range(10)])]),
    document([(1, 2, [["00"], ["01"]])]),
])
suite.add_many("03_boundary", [
    document([(20, 20, [zeros(20, 20)])]),
    document([(1, 20, [zeros(1, 20)])]),
    document([(20, 1, [zeros(20, 1)])]),
    document([(20, 20, [zeros(20, 20) for _ in range(10)])]),
    document([(2, 1, [zeros(2, 1) for _ in range(10)])]),
    document([(20, 20, [keep_start(walls(20, 20))])]),
])
checker = ["".join(str((i + j) % 2) for j in range(5)) for i in range(5)]
stripes = ["".join(str(i % 2) for _ in range(5)) for i in range(5)]
suite.add_many("04_structured", [
    document([(5, 5, [zeros(5, 5)])]),
    document([(5, 5, [keep_start(checker)])]),
    document([(5, 5, [keep_start(stripes)])]),
    document([(5, 5, [zeros(5, 5), keep_start(walls(5, 5))])]),
    document([(5, 5, [keep_start(walls(5, 5))])]),
])
suite.add_many("05_adversarial", [
    document([(1, 3, [["000"], ["010"]])]),
    document([(3, 6, [zeros(3, 6), keep_start(
        ["000000", "011111", "000000"])])]),
    document([(2, 3, [zeros(2, 3), keep_start(walls(2, 3)),
                      ["000", "010"]])]),
    document([(4, 4, [zeros(4, 4), ["0000", "1110", "0000", "0111"]])]),
])

random_texts = set()


def random_case(rng):
    while True:
        rows = rng.randint(1, 20)
        cols = rng.randint(1, 20)
        count = rng.randint(1, 10)
        density = rng.choice([0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5])
        patterns = []
        for k in range(count):
            pattern = ["".join("1" if rng.random() < density else "0"
                               for _ in range(cols)) for _ in range(rows)]
            if k == 0:
                pattern = keep_start(pattern)
            patterns.append(pattern)
        text = document([(rows, cols, patterns)])
        if text not in random_texts:
            random_texts.add(text)
            return text


suite.random_cases(lambda rng, count: random_case(rng), seeds=32, per_seed=1)


def exhaustive_blocks():
    index = 0
    for mask in range(8):
        grid = [
            "0" + str((mask >> 2) & 1),
            str((mask >> 1) & 1) + str(mask & 1),
        ]
        yield f"g{index:03d}", document([(2, 2, [grid])])
        index += 1
    for mask in range(8):
        row = "0" + f"{mask:03b}"
        yield f"g{index:03d}", document([(1, 4, [[row]])])
        index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "dense_patterns", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1  2   1\n00\n\n0 0 0\n",
    "1\t2\t1\n00\n\n0 0 0\n",
    "2 2 2\n00\n00\n11\n10\n1 2 1\n00\n0 0 0\n",
])
suite.add("10_format", "blank_lines", "\n\n1 2 1\n\n00\n\n0 0 0\n\n", raw=True)
suite.add_many("11_state", [
    document([(3, 3, [zeros(3, 3)]), (3, 3, [zeros(3, 3)])]),
    document([(3, 3, [zeros(3, 3)]), (2, 2, [keep_start(walls(2, 2))]),
              (3, 3, [zeros(3, 3)])]),
    document([(2, 2, [zeros(2, 2), keep_start(walls(2, 2))]),
              (2, 2, [keep_start(walls(2, 2)), zeros(2, 2)])]),
])
snake_case = (20, 20, [snake(20, 20)])
suite.add_many("12_numeric", [
    document([snake_case]),
    document([(1, 1, [zeros(1, 1)]) for _ in range(10)]),
])
suite.add("13_long_run", "snake_cycle", document([(20, 20, [snake(20, 20) for _ in range(10)])]))
extreme_patterns = []
extreme_rng = random.Random(777)
for _ in range(10):
    pattern = ["".join("1" if extreme_rng.random() < 0.3 else "0" for _ in range(20))
               for _ in range(20)]
    extreme_patterns.append(keep_start(pattern))
suite.add("14_extreme", "max_everything", document([(20, 20, extreme_patterns)]))
suite.add("15_envelope", "no_final_newline", "1 2 1\n00\n\n0 0 0", raw=True)
suite.add("15_envelope", "crlf", "1 2 1\r\n00\r\n\r\n0 0 0\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "01 02 01\n00\n\n0 0 0\n")
suite.add("15_envelope", "trailing_spaces", "1 2 1   \n00   \n\n0 0 0  \n")
suite.skip("16_recursion", "the search is an iterative BFS over at most 4000 states")
suite.skip("17_memory", "at most 4000 visited states fit in a few kilobytes of memory")
suite.skip("18_precision", "step counts are exact small integers with no floating point")
suite.skip("19_collision", "no hashing is used, only a fixed three-dimensional visited array")
suite.add("20_heuristic_trap", "straight_line_blocked",
          document([(3, 6, [zeros(3, 6), keep_start(["000000", "011110", "000000"])])]))


def trap_blocks():
    patterns = [
        ["0000", "0000", "0000"],
        ["0000", "0010", "0000"],
    ]
    yield "trap_000", document([(3, 4, patterns)])


suite.exhaustive_cases(trap_blocks)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
