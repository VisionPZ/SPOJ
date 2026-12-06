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

SEPARATOR = "***********************************"


def split_pictures(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    pictures = []
    current = []
    for line in lines:
        if line.endswith("\r"):
            line = line[:-1]
        stripped = line.strip()
        is_separator = bool(stripped) and all(character == "*" for character in stripped)
        if is_separator:
            if current:
                pictures.append(current)
                current = []
            else:
                break
        else:
            current.append(line)
    return pictures


class UnionFind:
    def __init__(self, size):
        self.parent = list(range(size))

    def find(self, node):
        while self.parent[node] != node:
            self.parent[node] = self.parent[self.parent[node]]
            node = self.parent[node]
        return node

    def join(self, first, second):
        first_root = self.find(first)
        second_root = self.find(second)
        if first_root != second_root:
            self.parent[second_root] = first_root


def accepts_right(cell):
    return cell in "-+=o#x01"


def accepts_left(cell):
    return cell in "-+=o#x" or "A" <= cell <= "Z"


def accepts_down(cell):
    return cell in "|+x"


def accepts_up(cell):
    return cell in "|+x"


def evaluate_picture(rows):
    height = len(rows)
    width = max(len(row) for row in rows)
    grid = [row.ljust(width) for row in rows]
    main = [[0] * width for _ in range(height)]
    cross = [[0] * width for _ in range(height)]
    next_node = 0
    for row in range(height):
        for column in range(width):
            main[row][column] = next_node
            cross[row][column] = next_node
            next_node += 1
            if grid[row][column] == "x":
                cross[row][column] = next_node
                next_node += 1
    union = UnionFind(next_node)
    for row in range(height):
        for column in range(width - 1):
            left_cell = grid[row][column]
            right_cell = grid[row][column + 1]
            if left_cell == "#" or right_cell == "#":
                continue
            if left_cell in "01" and right_cell != "=":
                continue
            if "A" <= right_cell <= "Z" and left_cell != "=":
                continue
            if accepts_right(left_cell) and accepts_left(right_cell):
                left_node = cross[row][column] if left_cell == "x" else main[row][column]
                right_node = cross[row][column + 1] if right_cell == "x" else main[row][column + 1]
                union.join(left_node, right_node)
    for row in range(height - 1):
        for column in range(width):
            upper_cell = grid[row][column]
            lower_cell = grid[row + 1][column]
            if upper_cell == "#" or lower_cell == "#":
                continue
            if accepts_down(upper_cell) and accepts_up(lower_cell):
                union.join(main[row][column], main[row + 1][column])
    visited = [[False] * width for _ in range(height)]
    gates = []
    for start_row in range(height):
        for start_column in range(width):
            if grid[start_row][start_column] != "#" or visited[start_row][start_column]:
                continue
            cells = []
            queue = [(start_row, start_column)]
            visited[start_row][start_column] = True
            while queue:
                row, column = queue.pop()
                cells.append((row, column))
                for delta_row, delta_column in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    next_row = row + delta_row
                    next_column = column + delta_column
                    if 0 <= next_row < height and 0 <= next_column < width:
                        if not visited[next_row][next_column] and grid[next_row][next_column] == "#":
                            visited[next_row][next_column] = True
                            queue.append((next_row, next_column))
            min_row = min(row for row, _ in cells)
            max_row = max(row for row, _ in cells)
            min_column = min(column for _, column in cells)
            max_column = max(column for _, column in cells)
            gate_type = "?"
            for inner_row in range(min_row + 1, max_row):
                for inner_column in range(min_column + 1, max_column):
                    if grid[inner_row][inner_column] != " ":
                        gate_type = grid[inner_row][inner_column]
            inputs = []
            outputs = []
            negations = []
            for row in range(min_row, max_row + 1):
                if min_column > 0 and grid[row][min_column - 1] == "=":
                    inputs.append(main[row][min_column - 1])
                if max_column + 1 < width:
                    right_cell = grid[row][max_column + 1]
                    if right_cell == "=":
                        outputs.append(main[row][max_column + 1])
                        negations.append(False)
                    elif right_cell == "o" and max_column + 2 < width:
                        outputs.append(main[row][max_column + 2])
                        negations.append(True)
            gates.append((gate_type, inputs, outputs, negations))
    values = {}
    readers = {}
    for gate_index, (gate_type, inputs, outputs, negations) in enumerate(gates):
        for node in inputs:
            readers.setdefault(union.find(node), []).append(gate_index)
    pending = {}
    queue = deque()
    for gate_index, (gate_type, inputs, outputs, negations) in enumerate(gates):
        pending[gate_index] = len(inputs)
        if pending[gate_index] == 0:
            queue.append(gate_index)
    for row in range(height):
        for column in range(width):
            symbol = grid[row][column]
            if symbol in "01":
                root = union.find(main[row][column])
                value = int(symbol)
                if values.get(root) != value:
                    values[root] = value
                    for gate_index in readers.get(root, []):
                        queue.append(gate_index)
    processed = 0
    while queue:
        gate_index = queue.popleft()
        gate_type, inputs, outputs, negations = gates[gate_index]
        if not all(union.find(node) in values for node in inputs):
            continue
        ones = sum(values[union.find(node)] for node in inputs)
        if gate_type == "1":
            result = 1 if ones > 0 else 0
        elif gate_type == "&":
            result = 1 if ones == len(inputs) else 0
        elif gate_type == "=":
            result = ones % 2
        else:
            result = 0
        for output_node, negated in zip(outputs, negations):
            root = union.find(output_node)
            value = result ^ (1 if negated else 0)
            if values.get(root) != value:
                values[root] = value
                for next_gate in readers.get(root, []):
                    queue.append(next_gate)
        processed += 1
        if processed > 100000:
            raise RuntimeError("evaluation did not settle")
    lines = []
    for row in range(height):
        for column in range(width):
            symbol = grid[row][column]
            if "A" <= symbol <= "Z":
                root = union.find(main[row][column])
                lines.append((symbol, values.get(root, 0)))
    lines.sort()
    return "".join(f"{letter}={value}\n" for letter, value in lines) + "\n"


def evaluate(text):
    return "".join(evaluate_picture(picture) for picture in split_pictures(text))


def pictures_text(pictures):
    return "".join("\n".join(rows) + "\n" + SEPARATOR + "\n" for rows in pictures) + "*\n"


SAMPLE = """       0=+
         |
         | #######
         +=#     #
           # &   #o=--+
  1=------=#     #    |
           #     #    |
           #######    +--=### ###
                      |   #=#=#1#o==X
         1=-----------x--=# # ###
                 1=---x--=###
                      +------------=Y
***********************************
1=A
***
*
"""
SAMPLE_OUT = """X=0
Y=1

A=1

"""


def gate_value(gate_type, first, second):
    if gate_type == "1":
        return first | second
    if gate_type == "&":
        return first & second
    return first ^ second


def single_gate(gate_type, first, second, negate, letter):
    output = "o=" + letter if negate else "=" + letter
    rows = ["     #######",
            f"{first}=--=#     #",
            f"     #  {gate_type}  #{output}",
            f"{second}=--=#     #",
            "     #######"]
    return rows


def simple_output(bit, letter):
    return [f"{bit}={letter}"]


def crossing():
    return ["1=---x---=A", "     |", "0=---+---=B"]


def crossing_flipped():
    return ["0=---x---=A", "     |", "1=---+---=B"]


def zero_input_and():
    return ["###", "#&#=A", "###"]


def chain():
    rows = []

    def put(row, column, text):
        while len(rows) <= row:
            rows.append([" "] * 40)
        for offset, character in enumerate(text):
            rows[row][column + offset] = character

    put(0, 5, "#######")
    put(1, 0, "0=--=#     #=A")
    put(2, 5, "#  1  #=+")
    put(3, 0, "1=--=#     #")
    put(4, 5, "#######")
    for row in range(3, 7):
        put(row, 13, "|")
    put(6, 20, "#######")
    put(7, 13, "+-----=#     #")
    put(8, 20, "#  &  #=C")
    put(9, 16, "1=-=#     #")
    put(10, 20, "#######")
    return ["".join(row).rstrip() for row in rows]


def wide_picture(bit_offset=0):
    return [f"{index % 2 if bit_offset == 0 else (index + 1) % 2}={chr(65 + index)}"
            for index in range(26)]


def tall_picture(height, inner_rows):
    return [""] * (height - len(inner_rows)) + inner_rows


def pad_picture(rows, width):
    return [row.ljust(width) for row in rows]


assert evaluate(SAMPLE) == SAMPLE_OUT
assert evaluate(pictures_text([single_gate("1", 1, 0, False, "Q")])) == "Q=1\n\n"
assert evaluate(pictures_text([crossing()])) == "A=1\nB=0\n\n"
assert evaluate(pictures_text([crossing_flipped()])) == "A=0\nB=1\n\n"
assert evaluate(pictures_text([zero_input_and()])) == "A=1\n\n"
assert evaluate(pictures_text([chain()])) == "A=1\nC=1\n\n"
assert evaluate(pictures_text([wide_picture()])) == "\n".join(
    f"{chr(65 + index)}={index % 2}" for index in range(26)) + "\n\n"

big_pictures = [wide_picture(0) for _ in range(2000)]
MAX_INPUT = pictures_text(big_pictures)
output_pictures = [wide_picture(1) for _ in range(2000)]
MAX_OUTPUT = pictures_text(output_pictures)
MAX_OUTPUT_BYTES = len(evaluate(MAX_OUTPUT).encode())

suite = Suite("CERC07L", evaluate, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode()), max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    pictures_text([simple_output(0, "A")]),
    pictures_text([simple_output(1, "A")]),
    pictures_text([simple_output(0, "Z")]),
    pictures_text([simple_output(0, "A"), simple_output(1, "B")]),
    pictures_text([single_gate("1", 0, 0, False, "A")]),
    pictures_text([single_gate("&", 1, 1, True, "B")]),
])
suite.add_many("03_boundary", [
    pictures_text([tall_picture(200, single_gate("1", 1, 0, False, "A"))]),
    pictures_text([pad_picture(single_gate("1", 1, 0, False, "A"), 200)]),
    pictures_text([tall_picture(199, simple_output(1, "A"))]),
    pictures_text([pad_picture(simple_output(0, "A"), 199)]),
])
suite.add_many("04_structured", [
    pictures_text([single_gate("1", 0, 1, False, "C")]),
    pictures_text([single_gate("&", 0, 1, False, "C")]),
    pictures_text([single_gate("=", 0, 1, False, "C")]),
    pictures_text([single_gate("1", 0, 1, True, "C")]),
    pictures_text([single_gate("&", 0, 1, True, "C")]),
    pictures_text([single_gate("=", 0, 1, True, "C")]),
    pictures_text([crossing()]),
    pictures_text([crossing_flipped()]),
    pictures_text([zero_input_and()]),
    pictures_text([chain()]),
    pictures_text([wide_picture(0)]),
])
suite.add_many("05_adversarial", [
    pictures_text([wide_picture(0)] * 100),
    pictures_text([chain()] * 100),
    pictures_text([single_gate("1", 1, 1, False, chr(65 + index)) for index in range(26)]),
    pictures_text([single_gate("&", 1, 0, index % 2 == 0, chr(65 + index)) for index in range(26)]),
])


def random_pictures(rng, count):
    pictures = []
    for _ in range(count):
        mode = rng.randrange(4)
        if mode == 0:
            pictures.append(simple_output(rng.randrange(2), chr(65 + rng.randrange(26))))
        elif mode == 1:
            pictures.append(single_gate(rng.choice("1&="), rng.randrange(2), rng.randrange(2),
                                        rng.randrange(2) == 0, chr(65 + rng.randrange(26))))
        elif mode == 2:
            pictures.append(crossing())
        else:
            pictures.append(chain())
    return pictures


for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}", pictures_text(random_pictures(seed_rng, 10)), seed=seed)


def exhaustive_blocks():
    pictures = []
    for gate_type in "1&=":
        for first in (0, 1):
            for second in (0, 1):
                for negate in (False, True):
                    pictures.append(single_gate(gate_type, first, second, negate, "A"))
    for start in range(0, len(pictures), 12):
        yield f"g{start:02d}", pictures_text(pictures[start:start + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_pictures", MAX_INPUT)
suite.add("09_max_output", "two_thousand_outputs", MAX_OUTPUT)
suite.add_many("10_format", [
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("blank_lines", "\n\n" + SAMPLE.replace("\n", "\n\n"), ""),
    ("trailing_spaces", "\n".join(line + "   " for line in SAMPLE.splitlines()) + "\n", ""),
])
suite.add("10_format", "no_trailing_newline", SAMPLE[:-1], raw=True)
suite.add_many("11_state", [
    ("repeat_gate", pictures_text([single_gate("1", 1, 0, False, "A")] * 100), ""),
    ("repeat_wide", pictures_text([wide_picture(0)] * 50), ""),
    ("mixed", pictures_text([single_gate("1", 1, 0, False, "A"), crossing(), chain()] * 30), ""),
])
suite.add_many("12_numeric", [
    ("all_letters", pictures_text([wide_picture(0)] * 26), ""),
    ("all_gate_types", pictures_text([single_gate(gate, 1, 1, True, "Z") for gate in "1&="]), ""),
])
suite.add("13_long_run", "many_pictures", pictures_text([wide_picture(0)] * 1999))
suite.add("14_extreme", "tall_and_wide", pictures_text(
    [pad_picture(tall_picture(100, [wide_picture(1)[index] for index in range(26)]), 200)] * 10))
suite.add("15_envelope", "final_row_spaces", SAMPLE[:-1] + "   ", raw=True)
suite.add_many("15_envelope", [
    ("crlf_no_final", SAMPLE.replace("\n", "\r\n")[:-2], ""),
    ("leading_blank_rows", "\n\n\n" + SAMPLE, ""),
])
suite.add("17_memory", "maximum_grid", pictures_text(
    [pad_picture(tall_picture(200, single_gate("1", 1, 0, False, "A")), 200)] * 10))
suite.add("19_collision", "many_same_outputs", pictures_text(
    [single_gate("1", 1, 1, False, "A")] * 500))

suite.skip("16_recursion", "Wire grouping and gate discovery use explicit stacks; no recursion exists.")
suite.skip("18_precision", "The circuit value is a single bit, so no floating point value exists.")
suite.skip("20_heuristic_trap", "Gate evaluation is an exact fixed point; the program makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
