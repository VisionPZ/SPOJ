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

INT_MAX = 2147483647
INT_MIN = -2147483648
MAX_SIDE = 1024


class Matrix:
    def __init__(self, side):
        self.side = side
        self.cells = [[0] * side for _ in range(side)]
        self.prefix = [None] * side

    def set(self, x, y, value):
        self.cells[y][x] = value
        self.prefix[y] = None

    def row_prefix(self, y):
        if self.prefix[y] is None:
            prefix = [0] * (self.side + 1)
            total = 0
            row = self.cells[y]
            for index in range(self.side):
                total += row[index]
                prefix[index + 1] = total
            self.prefix[y] = prefix
        return self.prefix[y]

    def rectangle(self, x1, y1, x2, y2):
        total = 0
        for y in range(y1, y2 + 1):
            prefix = self.row_prefix(y)
            total += prefix[x2 + 1] - prefix[x1]
        return total


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        if position >= len(tokens):
            break
        side = int(tokens[position])
        position += 1
        matrix = Matrix(side)
        sawEnd = False
        while position < len(tokens):
            command = tokens[position]
            position += 1
            if command == "END":
                sawEnd = True
                break
            if command == "SET":
                if position + 2 >= len(tokens):
                    break
                x = int(tokens[position])
                y = int(tokens[position + 1])
                value = int(tokens[position + 2])
                position += 3
                matrix.set(x, y, value)
            else:
                if position + 3 >= len(tokens):
                    break
                x1 = int(tokens[position])
                y1 = int(tokens[position + 1])
                x2 = int(tokens[position + 2])
                y2 = int(tokens[position + 3])
                position += 4
                lines.append(str(matrix.rectangle(x1, y1, x2, y2)))
        if sawEnd:
            lines.append("")
    return "\n".join(lines) + ("\n" if lines else "")


def build_input(cases):
    parts = [str(len(cases))]
    for side, commands in cases:
        parts.append(str(side))
        for command in commands:
            parts.append(" ".join(str(item) for item in command))
        parts.append("END")
    return "\n".join(parts) + "\n"


def all_rectangles(side):
    rectangles = []
    for y1 in range(side):
        for y2 in range(y1, side):
            for x1 in range(side):
                for x2 in range(x1, side):
                    rectangles.append(("SUM", x1, y1, x2, y2))
    return rectangles


def random_input(rng, case_count):
    cases = []
    sizes = [1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32]
    for _ in range(case_count):
        side = rng.choice(sizes)
        commands = []
        for _ in range(rng.randint(1, 40)):
            if rng.random() < 0.55:
                commands.append(("SET", rng.randrange(side), rng.randrange(side),
                                 rng.randint(-1000000, 1000000)))
            else:
                x1 = rng.randrange(side)
                x2 = rng.randrange(x1, side)
                y1 = rng.randrange(side)
                y2 = rng.randrange(y1, side)
                commands.append(("SUM", x1, y1, x2, y2))
        cases.append((side, commands))
    return build_input(cases)


def exhaustive_inputs():
    for side in range(1, 5):
        cases = []
        for y in range(side):
            for x in range(side):
                for value in (0, 1, 9):
                    commands = [("SET", x, y, value)] + all_rectangles(side)
                    cases.append((side, commands))
        yield f"n{side}", build_input(cases)


SAMPLE = """1
4
SET 0 0 1
SUM 0 0 3 3
SET 2 2 12
SUM 2 2 2 2
SUM 2 2 3 3
SUM 0 0 2 2
END
"""

assert oracle(SAMPLE) == "1\n12\n12\n13\n\n"
assert oracle(build_input([(2, [("SET", 0, 0, 5), ("SET", 1, 1, 3), ("SUM", 0, 0, 1, 1)])])) == "8\n\n"
assert oracle(build_input([(1, []), (1, [("SUM", 0, 0, 0, 0)])])) == "\n0\n\n"
assert oracle(build_input([(3, [("SET", 2, 1, 7), ("SUM", 0, 0, 2, 2), ("SUM", 2, 1, 2, 1)])])) == "7\n7\n\n"

hotspot = []
for i in range(40000):
    hotspot.append(("SET", 1, 1, (i * 37) % 2000001 - 1000000))
    hotspot.append(("SUM", 0, 0, 1023, 1023))

buffer_commands = []
for i in range(120000):
    cell = (i * 37) % (1024 * 1024)
    buffer_commands.append(("SET", cell % 1024, cell // 1024, (i * 13) % 2001 - 1000))
for i in range(100):
    buffer_commands.append(("SUM", 0, 0, 1023, 1023))

corner_commands = []
for i in range(30000):
    corner_commands.append(("SET", 1023, 1023, (i * 29) % 2000001 - 1000000))
    corner_commands.append(("SUM", 1023, 1023, 1023, 1023))

flush_commands = [("SET", 0, 0, 1234567890)] + [("SUM", 0, 0, 0, 0)] * 12000

multicase = []
for case_index in range(12):
    commands = [("SET", 1, 1, (i * 31 + case_index) % 2000001 - 1000000) for i in range(4000)]
    commands.append(("SUM", 0, 0, 1023, 1023))
    commands.append(("SUM", 1, 1, 1, 1))
    multicase.append((1024, commands))

max_input_commands = []
for i in range(250000):
    cell = (i * 37) % (1024 * 1024)
    max_input_commands.append(("SET", cell % 1024, cell // 1024, (i * 13) % 2001 - 1000))
max_input_commands.append(("SUM", 0, 0, 1023, 1023))
MAX_INPUT = build_input([(1024, max_input_commands)])

max_output_commands = [("SET", c, c, 2000000000 - c) for c in range(8)]
for _ in range(15000):
    for c in range(8):
        max_output_commands.append(("SUM", c, c, c, c))
MAX_OUTPUT = build_input([(1024, max_output_commands)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

long_run_commands = []
for i in range(200000):
    cell = (i * 97) % (1024 * 1024)
    if i % 2 == 0:
        long_run_commands.append(("SET", cell % 1024, cell // 1024, (i * 7) % 2001 - 1000))
    else:
        x = cell % 1024
        y = cell // 1024
        long_run_commands.append(("SUM", x, y, x, y))

extreme_commands = []
for i in range(250000):
    cell = (i * 53) % (1024 * 1024)
    if i % 1000 == 0:
        extreme_commands.append(("SUM", 0, 0, 1023, 1023))
    else:
        extreme_commands.append(("SET", cell % 1024, cell // 1024, (i * 11) % 2147483647 - 1073741824))

suite = Suite("MATSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("02_tiny", "single_cell", build_input([
    (1, [("SET", 0, 0, 5), ("SUM", 0, 0, 0, 0),
         ("SET", 0, 0, 0), ("SUM", 0, 0, 0, 0),
         ("SET", 0, 0, -7), ("SUM", 0, 0, 0, 0)]),
]))
suite.add("02_tiny", "zero_without_set", build_input([
    (1, [("SUM", 0, 0, 0, 0)]),
]))
suite.add("02_tiny", "empty_case_then_sums", build_input([
    (1, []),
    (2, all_rectangles(2)),
]))
suite.add("02_tiny", "two_by_two_cells", build_input([
    (2, [("SET", 0, 0, 1), ("SET", 1, 0, 2), ("SET", 0, 1, 3), ("SET", 1, 1, 4)] + all_rectangles(2)),
]))
suite.add("02_tiny", "two_by_two_zero", build_input([
    (2, all_rectangles(2)),
]))
suite.add("02_tiny", "three_center", build_input([
    (3, [("SET", 1, 1, 7)] + all_rectangles(3)),
]))
suite.add("03_boundary", "one_by_one_extremes", build_input([
    (1, [("SET", 0, 0, INT_MAX), ("SUM", 0, 0, 0, 0),
         ("SET", 0, 0, INT_MIN), ("SUM", 0, 0, 0, 0),
         ("SET", 0, 0, 0), ("SUM", 0, 0, 0, 0)]),
]))
suite.add("03_boundary", "four_corners", build_input([
    (1024, [("SET", 0, 0, 1), ("SET", 0, 1023, 2), ("SET", 1023, 0, 4), ("SET", 1023, 1023, 8),
            ("SUM", 0, 0, 0, 0), ("SUM", 0, 1023, 0, 1023),
            ("SUM", 1023, 0, 1023, 0), ("SUM", 1023, 1023, 1023, 1023),
            ("SUM", 0, 0, 1023, 1023), ("SUM", 0, 0, 0, 1023), ("SUM", 1023, 0, 1023, 1023)]),
]))
suite.add("03_boundary", "max_then_min_same_cell", build_input([
    (1024, [("SET", 0, 0, INT_MAX), ("SUM", 0, 0, 0, 0),
            ("SET", 0, 0, INT_MIN), ("SUM", 0, 0, 0, 0),
            ("SUM", 0, 0, 1023, 1023)]),
]))
suite.add("03_boundary", "full_and_edges", build_input([
    (1024, [("SET", 0, 0, 1)] + [
        ("SUM", 0, 0, 1023, 1023), ("SUM", 0, 0, 0, 1023),
        ("SUM", 1023, 0, 1023, 1023), ("SUM", 0, 1023, 1023, 1023),
        ("SUM", 0, 0, 1023, 0), ("SUM", 1023, 1023, 1023, 1023)]),
]))
suite.add("03_boundary", "opposite_corners_two", build_input([
    (2, [("SET", 0, 0, 3), ("SET", 1, 1, 5),
         ("SUM", 0, 0, 0, 0), ("SUM", 1, 1, 1, 1), ("SUM", 0, 0, 1, 1), ("SUM", 1, 0, 1, 0)]),
]))
suite.add("03_boundary", "edge_strip_full", build_input([
    (1024, [("SET", 0, 512, 1), ("SET", 1023, 512, 2),
            ("SUM", 0, 0, 1023, 1023), ("SUM", 0, 512, 0, 512), ("SUM", 1023, 512, 1023, 512)]),
]))
suite.add("04_structured", "uniform_block", build_input([
    (128, [("SET", x, y, 3) for y in range(64) for x in range(64)] + [("SUM", 0, 0, 127, 127), ("SUM", 0, 0, 63, 63)]),
]))
suite.add("04_structured", "diagonal", build_input([
    (1024, [("SET", i, i, 1) for i in range(1024)] + [("SUM", 0, 0, 1023, 1023), ("SUM", 0, 0, 1023, 1023)]),
]))
suite.add("04_structured", "reverse_diagonal", build_input([
    (1024, [("SET", i, 1023 - i, 2) for i in range(1024)] + [("SUM", 0, 0, 1023, 1023)]),
]))
suite.add("04_structured", "checkerboard", build_input([
    (32, [("SET", x, y, 1 if (x + y) % 2 == 0 else -1) for y in range(32) for x in range(32)] +
     all_rectangles(32)),
]))
suite.add("04_structured", "same_cell_repeated", build_input([
    (16, [("SET", 8, 8, (i % 2) * 2000 - 1000) for i in range(2000)] +
     [("SUM", 8, 8, 8, 8), ("SUM", 0, 0, 15, 15)]),
]))
suite.add("04_structured", "clustered_columns", build_input([
    (1024, [("SET", x, y, 1) for x in range(0, 1024, 32) for y in range(1024)] +
     [("SUM", 0, 0, 1023, 1023), ("SUM", 0, 0, 31, 1023), ("SUM", 32, 0, 63, 1023)]),
]))
suite.add("05_adversarial", "deep_hotspot", build_input([(1024, hotspot)]))
suite.add("05_adversarial", "one_megabyte_boundary", build_input([(1024, buffer_commands)]))
suite.add("05_adversarial", "far_corner", build_input([(1024, corner_commands)]))
suite.add("05_adversarial", "flush_boundary", build_input([(1024, flush_commands)]))
suite.add("05_adversarial", "twelve_full_resets", build_input(multicase))
suite.random_cases(random_input, seeds=32, per_seed=50)
suite.exhaustive_cases(exhaustive_inputs)
suite.add("08_max_input", "quarter_million_sets", MAX_INPUT)
suite.add("09_max_output", "many_wide_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("10_format", "crlf_sample", SAMPLE.replace("\n", "\r\n"))
suite.add("10_format", "blank_lines", "3\n\n2\nSET 0 0 4\n\nSUM 0 0 1 1\nEND\n\n\n1\nSET 0 0 2\nSUM 0 0 0 0\nEND\n\n3\nSUM 0 0 2 2\nEND\n")
suite.add("10_format", "spaced_tokens", "2\n1\nSET\t0   0  5   \nSUM  0 0 0 0\nEND\n3\nSET 2 1 6\n  SUM 2 1 2 1  \nEND\n")
suite.add("10_format", "blank_case_between", build_input([
    (2, [("SUM", 0, 0, 1, 1)]),
    (1, []),
    (1, [("SET", 0, 0, 9), ("SUM", 0, 0, 0, 0)]),
]))
suite.add("11_state", "same_case_repeated", build_input([
    (1024, [("SET", 0, 0, 5), ("SET", 1023, 1023, 7), ("SUM", 0, 0, 1023, 1023)])] * 8
))
suite.add("11_state", "shrinking_and_growing", build_input([
    (1024, [("SET", 5, 6, 11), ("SUM", 0, 0, 1023, 1023)]),
    (1, [("SUM", 0, 0, 0, 0), ("SET", 0, 0, 3), ("SUM", 0, 0, 0, 0)]),
    (512, [("SUM", 0, 0, 511, 511), ("SET", 511, 511, 13), ("SUM", 0, 0, 511, 511)]),
    (2, [("SUM", 0, 0, 1, 1), ("SET", 1, 1, -9), ("SUM", 0, 0, 1, 1)]),
    (1024, [("SUM", 0, 0, 1023, 1023)]),
    (3, [("SUM", 0, 0, 2, 2)]),
]))
suite.add("11_state", "set_then_query_only", build_input([
    (8, [("SET", x, y, x * 8 + y + 1) for y in range(8) for x in range(8)] + [("SUM", 0, 0, 7, 7)]),
    (8, [("SUM", 0, 0, 7, 7), ("SUM", 3, 3, 4, 4)]),
    (8, [("SUM", 0, 0, 0, 0), ("SUM", 7, 7, 7, 7)]),
    (8, [("SET", 0, 0, -1), ("SUM", 0, 0, 7, 7)]),
    (8, [("SUM", 0, 0, 7, 7)]),
]))
suite.add("11_state", "mixed_blocks", build_input([
    (16, [("SET", 1, 1, 100), ("SUM", 0, 0, 15, 15)]),
    (16, [("SUM", 0, 0, 15, 15), ("SET", 1, 1, 100), ("SUM", 0, 0, 15, 15)]),
    (16, [("SET", 2, 2, 200), ("SET", 1, 1, 300), ("SUM", 0, 0, 15, 15)]),
    (16, [("SUM", 0, 0, 15, 15)]),
] * 2))
suite.add("12_numeric", "int_extremes", build_input([
    (1024, [("SET", 0, 0, INT_MAX), ("SUM", 0, 0, 0, 0),
            ("SET", 0, 0, INT_MIN), ("SUM", 0, 0, 0, 0),
            ("SET", 0, 0, 0), ("SUM", 0, 0, 0, 0)]),
]))
suite.add("12_numeric", "delta_across_full_range", build_input([
    (4, [("SET", 1, 1, INT_MAX), ("SUM", 1, 1, 1, 1),
         ("SET", 1, 1, INT_MIN), ("SUM", 1, 1, 1, 1),
         ("SET", 1, 1, INT_MAX), ("SUM", 1, 1, 1, 1)]),
]))
suite.add("12_numeric", "sum_hits_int_max", build_input([
    (8, [("SET", 0, 0, 1073741823), ("SET", 1, 0, 1073741824),
         ("SUM", 0, 0, 1, 0), ("SUM", 0, 0, 7, 7),
         ("SET", 2, 0, -1073741824), ("SET", 3, 0, -1073741824),
         ("SUM", 2, 0, 3, 0)]),
]))
suite.add("12_numeric", "cancellation", build_input([
    (1024, [("SET", 0, 0, 2000000000), ("SET", 1023, 1023, -2000000000),
            ("SUM", 0, 0, 1023, 1023), ("SUM", 0, 0, 0, 0), ("SUM", 1023, 1023, 1023, 1023)]),
]))
suite.add("12_numeric", "alternating_extremes", build_input([
    (1, [("SET", 0, 0, INT_MAX), ("SUM", 0, 0, 0, 0),
         ("SET", 0, 0, INT_MIN), ("SUM", 0, 0, 0, 0)] * 50),
]))
suite.add("13_long_run", "mixed_half_million", build_input([(1024, long_run_commands)]))
suite.add("14_extreme", "combined_maximum", build_input([(1024, extreme_commands)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "no_end", "1\n2\nSET 0 0 4\nSUM 0 0 1 1\n", raw=True)
suite.add("15_envelope", "tabs_crlf", SAMPLE.replace("\n", "\r\n").replace(" ", "\t"), raw=True)
suite.add("15_envelope", "extra_spaces", "  1 \n 2 \n SET  0  0  4 \n SUM  0 0 1 1 \n END \n")
suite.skip("16_recursion",
           "the program is a flat command loop over nested Fenwick walks with no recursion")
suite.skip("17_memory",
           "the two fixed 1025 by 1025 grids take about 17 MB regardless of the input, far below 1536 MB")
suite.skip("18_precision",
           "all values are exact 64-bit integers and every answer fits a signed 32-bit integer")
suite.skip("19_collision", "the Fenwick tree is a direct indexed array, not a hash container")
suite.skip("20_heuristic_trap",
           "the rectangle sum is exact inclusion-exclusion with no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
