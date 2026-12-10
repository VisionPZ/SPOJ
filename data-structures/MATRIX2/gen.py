#!/usr/bin/env python3
import itertools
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

MAX_SIDE = 1000
MAX_FIRST = 100
BRUTE_CELL_LIMIT = 256
BRUTE_WORK_LIMIT = 40000


def make_row(first_value):
    row = []
    value = first_value
    for _ in range(MAX_SIDE):
        row.append(value)
        value = (value * 71 + 17) % 100 + 1
    return row


ROW_CACHE = {first: make_row(first) for first in range(1, MAX_FIRST + 1)}


def matrix_rows(firsts):
    return [ROW_CACHE[first] for first in firsts]


def prefix_grid(matrix, rows, cols):
    prefix = [[0] * (cols + 1)]
    for row in range(rows):
        running = 0
        current = [0] * (cols + 1)
        previous = prefix[-1]
        source = matrix[row]
        for col in range(cols):
            running += source[col]
            current[col + 1] = previous[col + 1] + running
        prefix.append(current)
    return prefix


def rectangle(prefix, row, col, height, width):
    return (prefix[row + height][col + width] - prefix[row][col + width]
            - prefix[row + height][col] + prefix[row][col])


def window_sum_grid(prefix, rows, cols, height, width):
    grid = []
    for row in range(rows - height + 1):
        line = []
        for col in range(cols - width + 1):
            line.append(rectangle(prefix, row, col, height, width))
        grid.append(line)
    return grid


def sliding_min_rows(grid, window_width):
    result = []
    for row in grid:
        queue = deque()
        line = []
        for index, value in enumerate(row):
            while queue and row[queue[-1]] >= value:
                queue.pop()
            queue.append(index)
            if queue[0] <= index - window_width:
                queue.popleft()
            if index >= window_width - 1:
                line.append(row[queue[0]])
        result.append(line)
    return result


def sliding_min_columns(grid, window_height):
    row_count = len(grid)
    col_count = len(grid[0]) if row_count else 0
    result = [[0] * col_count for _ in range(row_count - window_height + 1)]
    for col in range(col_count):
        queue = deque()
        for row in range(row_count):
            value = grid[row][col]
            while queue and grid[queue[-1]][col] >= value:
                queue.pop()
            queue.append(row)
            if queue[0] <= row - window_height:
                queue.popleft()
            if row >= window_height - 1:
                result[row - window_height + 1][col] = grid[queue[0]][col]
    return result


def solve_fast(n, m, a, b, c, d, firsts):
    matrix = matrix_rows(firsts)
    prefix = prefix_grid(matrix, n, m)
    if c == 0 or d == 0:
        best = None
        for row in range(n - a + 1):
            for col in range(m - b + 1):
                value = rectangle(prefix, row, col, a, b)
                if best is None or value > best:
                    best = value
        return best
    block = window_sum_grid(prefix, n, m, c, d)
    window_rows = a - c - 1
    window_cols = b - d - 1
    vertical = sliding_min_columns(block, window_rows)
    horizontal = sliding_min_rows(vertical, window_cols)
    best = None
    for row in range(n - a + 1):
        for col in range(m - b + 1):
            value = rectangle(prefix, row, col, a, b) - horizontal[row + 1][col + 1]
            if best is None or value > best:
                best = value
    return best


def solve_brute(n, m, a, b, c, d, firsts):
    matrix = matrix_rows(firsts)
    best = None
    for q_row in range(n - a + 1):
        for q_col in range(m - b + 1):
            q_sum = 0
            for row in range(q_row, q_row + a):
                q_sum += sum(matrix[row][q_col:q_col + b])
            if c == 0 or d == 0:
                k_min = 0
            else:
                k_min = None
                for k_row in range(q_row + 1, q_row + a - c):
                    for k_col in range(q_col + 1, q_col + b - d):
                        k_sum = 0
                        for row in range(k_row, k_row + c):
                            k_sum += sum(matrix[row][k_col:k_col + d])
                        if k_min is None or k_sum < k_min:
                            k_min = k_sum
            value = q_sum - k_min
            if best is None or value > best:
                best = value
    return best


def solve_case(n, m, a, b, c, d, firsts):
    q_positions = (n - a + 1) * (m - b + 1)
    interior = max(1, a - c - 1) * max(1, b - d - 1) if c and d else 1
    if n * m <= BRUTE_CELL_LIMIT or q_positions * interior <= BRUTE_WORK_LIMIT:
        return solve_brute(n, m, a, b, c, d, firsts)
    return solve_fast(n, m, a, b, c, d, firsts)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        a = int(tokens[position + 2])
        b = int(tokens[position + 3])
        c = int(tokens[position + 4])
        d = int(tokens[position + 5])
        position += 6
        firsts = [int(token) for token in tokens[position:position + n]]
        position += n
        answers.append(str(solve_case(n, m, a, b, c, d, firsts)))
    return "\n".join(answers) + "\n"


def case_block(n, m, a, b, c, d, firsts):
    assert len(firsts) == n, (n, len(firsts))
    assert 1 <= n <= MAX_SIDE and 1 <= m <= MAX_SIDE
    assert 2 <= a <= n and 2 <= b <= m
    assert 0 <= c <= a - 2 and 0 <= d <= b - 2
    lines = [f"{n} {m} {a} {b} {c} {d}"]
    lines.extend(str(value) for value in firsts)
    return "\n".join(lines) + "\n"


def build_input(cases):
    assert 1 <= len(cases) <= 10, len(cases)
    return str(len(cases)) + "\n" + "".join(cases)


def constant_firsts(value, count):
    return [value] * count


def increasing_firsts(count):
    return [index % MAX_FIRST + 1 for index in range(count)]


def decreasing_firsts(count):
    return [(count - index) % MAX_FIRST + 1 for index in range(count)]


def alternating_firsts(count):
    return [1 if index % 2 == 0 else MAX_FIRST for index in range(count)]


def random_firsts(rng, count):
    return [rng.randint(1, MAX_FIRST) for _ in range(count)]


SAMPLE = "1\n3 3 3 3 1 1\n1\n2\n3\n"

assert oracle(SAMPLE) == "260\n"

rng = random.Random(20261210)
for _ in range(200):
    n = rng.randint(2, 9)
    m = rng.randint(2, 9)
    a = rng.randint(2, n)
    b = rng.randint(2, m)
    c = rng.randint(0, a - 2)
    d = rng.randint(0, b - 2)
    firsts = [rng.randint(1, MAX_FIRST) for _ in range(n)]
    expected = solve_brute(n, m, a, b, c, d, firsts)
    got = solve_fast(n, m, a, b, c, d, firsts)
    assert got == expected, (n, m, a, b, c, d, firsts, got, expected)

BEST_FIRST = max(range(1, MAX_FIRST + 1), key=lambda first: sum(ROW_CACHE[first]))

MAX_INPUT = build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE - 2, MAX_SIDE - 2,
               constant_firsts(MAX_FIRST, MAX_SIDE))
    for _ in range(10)
])
MAX_OUTPUT = build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, 0, 0,
               constant_firsts(BEST_FIRST, MAX_SIDE))
    for _ in range(10)
])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MATRIX2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

suite.sample(SAMPLE)

suite.add("02_tiny", "minimal_square", build_input([
    case_block(2, 2, 2, 2, 0, 0, [1, 2]),
]))
suite.add("02_tiny", "wide_minimum", build_input([
    case_block(2, 3, 2, 3, 0, 1, [MAX_FIRST, 1]),
]))
suite.add("02_tiny", "tall_minimum", build_input([
    case_block(3, 2, 3, 2, 1, 0, [1, MAX_FIRST, 50]),
]))
suite.add("02_tiny", "interior_one", build_input([
    case_block(3, 3, 3, 3, 1, 1, [MAX_FIRST, 1, 50]),
]))
suite.add("02_tiny", "empty_k", build_input([
    case_block(2, 2, 2, 2, 0, 0, [MAX_FIRST, MAX_FIRST]),
]))
suite.add("02_tiny", "q_equals_p", build_input([
    case_block(3, 3, 2, 2, 0, 0, [50, 50, 50]),
]))

suite.add("03_boundary", "max_side_min_q", build_input([
    case_block(MAX_SIDE, MAX_SIDE, 2, 2, 0, 0, constant_firsts(1, MAX_SIDE)),
]))
suite.add("03_boundary", "max_side_max_q", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, 0, 0, constant_firsts(MAX_FIRST, MAX_SIDE)),
]))
suite.add("03_boundary", "max_k_inside_max_q", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE - 2, MAX_SIDE - 2,
               constant_firsts(1, MAX_SIDE)),
]))
suite.add("03_boundary", "zero_k_rows", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, 0, MAX_SIDE - 2,
               constant_firsts(50, MAX_SIDE)),
]))
suite.add("03_boundary", "zero_k_cols", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE - 2, 0,
               constant_firsts(50, MAX_SIDE)),
]))
suite.add("03_boundary", "narrow_tall", build_input([
    case_block(MAX_SIDE, 2, 2, 2, 0, 0, alternating_firsts(MAX_SIDE)),
]))
suite.add("03_boundary", "short_wide", build_input([
    case_block(2, MAX_SIDE, 2, 2, 0, 0, [1, MAX_FIRST]),
]))

suite.add("04_structured", "constant_one", build_input([
    case_block(120, 120, 120, 120, 118, 118, constant_firsts(1, 120)),
]))
suite.add("04_structured", "constant_max", build_input([
    case_block(120, 120, 60, 60, 1, 1, constant_firsts(MAX_FIRST, 120)),
]))
suite.add("04_structured", "increasing", build_input([
    case_block(120, 120, 80, 100, 40, 50, increasing_firsts(120)),
]))
suite.add("04_structured", "decreasing", build_input([
    case_block(120, 120, 80, 100, 40, 50, decreasing_firsts(120)),
]))
suite.add("04_structured", "alternating", build_input([
    case_block(120, 120, 100, 100, 1, 1, alternating_firsts(120)),
]))
suite.add("04_structured", "random_seeded", build_input([
    case_block(120, 120, 90, 70, 20, 30, random_firsts(random.Random(11), 120)),
]))
suite.add("04_structured", "clustered", build_input([
    case_block(120, 120, 64, 64, 8, 8,
               [1 + (index // 10) % 10 * 10 for index in range(120)]),
]))

suite.add("05_adversarial", "full_window_constant_one", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, 1, 1, constant_firsts(1, MAX_SIDE)),
]))
suite.add("05_adversarial", "full_window_constant_max", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, 1, 1, constant_firsts(MAX_FIRST, MAX_SIDE)),
]))
suite.add("05_adversarial", "full_window_alternating", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, 1, 1, alternating_firsts(MAX_SIDE)),
]))
suite.add("05_adversarial", "almost_full_window", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE - 1, MAX_SIDE - 1, 1, 1,
               increasing_firsts(MAX_SIDE)),
]))

def random_input(rng, count):
    cases = []
    for _ in range(count):
        n = rng.randint(2, 18)
        m = rng.randint(2, 18)
        a = rng.randint(2, n)
        b = rng.randint(2, m)
        c = rng.randint(0, a - 2)
        d = rng.randint(0, b - 2)
        cases.append(case_block(n, m, a, b, c, d, random_firsts(rng, n)))
    return build_input(cases)


suite.random_cases(random_input, seeds=32, per_seed=10)


def exhaustive_inputs():
    pending = []
    chunk = 0
    for n in range(2, 4):
        for m in range(2, 4):
            for a in range(2, n + 1):
                for b in range(2, m + 1):
                    for c in range(0, a - 1):
                        for d in range(0, b - 1):
                            for firsts in itertools.product((1, 50, 100), repeat=n):
                                pending.append(case_block(n, m, a, b, c, d, list(firsts)))
                                if len(pending) == 10:
                                    yield f"chunk{chunk:02d}", build_input(pending)
                                    chunk += 1
                                    pending = []
    if pending:
        yield f"chunk{chunk:02d}", build_input(pending)


suite.exhaustive_cases(exhaustive_inputs)
suite.add("08_max_input", "ten_full_cases", MAX_INPUT)
suite.add("09_max_output", "ten_best_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add("10_format", "crlf", SAMPLE.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "blank_lines", "2\n\n2 2 2 2 0 0\n1\n2\n\n3 3 3 3 1 1\n1\n2\n3\n\n", raw=True)
suite.add("10_format", "spaced_tokens", "2\n  2   2   2   2   0   0  \n 1   2 \n3 3 3 3 1 1\n 1 \n 2 \n 3 \n", raw=True)
suite.add("10_format", "leading_zeros", "1\n002 002 002 002 000 000\n001\n002\n", raw=True)
suite.add("10_format", "trailing_spaces", "1\n3 3 3 3 1 1\n1   \n2   \n3   \n", raw=True)

suite.add("11_state", "same_case_repeated", build_input([
    case_block(50, 50, 25, 25, 10, 10, increasing_firsts(50))
] * 6))
suite.add("11_state", "shrinking_and_growing", build_input([
    case_block(MAX_SIDE, MAX_SIDE, 500, 500, 100, 100, constant_firsts(70, MAX_SIDE)),
    case_block(2, 2, 2, 2, 0, 0, [1, 2]),
    case_block(500, 500, 500, 500, 0, 0, constant_firsts(30, 500)),
    case_block(3, 3, 3, 3, 1, 1, [1, 2, 3]),
    case_block(MAX_SIDE, MAX_SIDE, 500, 500, 100, 100, constant_firsts(70, MAX_SIDE)),
    case_block(2, 2, 2, 2, 0, 0, [1, 2]),
]))
suite.add("11_state", "mixed_blocks", build_input([
    case_block(16, 16, 16, 16, 14, 14, increasing_firsts(16)),
    case_block(16, 16, 8, 8, 1, 1, decreasing_firsts(16)),
    case_block(16, 16, 16, 16, 14, 14, increasing_firsts(16)),
    case_block(16, 16, 8, 8, 1, 1, decreasing_firsts(16)),
] * 2))

suite.add("12_numeric", "max_side_all_q", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, 0, 0, increasing_firsts(MAX_SIDE)),
]))
suite.add("12_numeric", "max_side_one_q", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, 0, 0, constant_firsts(1, MAX_SIDE)),
]))
suite.add("12_numeric", "max_k_sum", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE - 2, MAX_SIDE - 2,
               constant_firsts(MAX_FIRST, MAX_SIDE)),
]))
suite.add("12_numeric", "min_k_sum", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE - 2, MAX_SIDE - 2,
               constant_firsts(2, MAX_SIDE)),
]))
suite.add("12_numeric", "small_q_max_side", build_input([
    case_block(MAX_SIDE, MAX_SIDE, 2, 2, 0, 0, constant_firsts(MAX_FIRST, MAX_SIDE)),
]))
suite.add("12_numeric", "alternating_extremes", build_input([
    case_block(MAX_SIDE, MAX_SIDE, 500, 500, 250, 250, alternating_firsts(MAX_SIDE)),
]))

suite.add("13_long_run", "ten_full_windows", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, 1, 1,
               [(index * 37 + case_index * 11) % MAX_FIRST + 1 for index in range(MAX_SIDE)])
    for case_index in range(10)
]))

suite.add("14_extreme", "combined_maximum", build_input([
    case_block(MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE, MAX_SIDE - 2, MAX_SIDE - 2,
               [MAX_FIRST if index != case_index else MAX_FIRST - 1
                for index in range(MAX_SIDE)])
    for case_index in range(10)
]))

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n3\t3\t3\t3\t1\t1\n1\n2\n3\n", raw=True)
suite.add("15_envelope", "leading_zeros", "0001\n0003 0003 0003 0003 0001 0001\n0001\n0002\n0003\n", raw=True)
suite.add("15_envelope", "crlf_trailing_spaces", "1\r\n3 3 3 3 1 1 \r\n1 \r\n2 \r\n3 \r\n", raw=True)
suite.add("15_envelope", "blank_only_separators", "1\n\n\n3 3 3 3 1 1\n\n1\n\n2\n\n3\n\n", raw=True)

suite.skip("16_recursion",
           "the algorithm runs two iterative deque sweeps over the matrix with no recursive call")
suite.skip("17_memory",
           "the five fixed 1002 by 1002 integer tables take about 20 MB regardless of the input, far below 1536 MB")
suite.skip("18_precision",
           "every value is an exact integer and the largest sum is 10^8, well inside a signed 32-bit integer")
suite.skip("19_collision",
           "the program uses direct indexed arrays and monotonic deques, never a hash container")
suite.skip("20_heuristic_trap",
           "the window minimum is exact, so there is no greedy or approximate choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
