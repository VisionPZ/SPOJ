#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def make_circuit(rng, input_count, gate_count, output_count):
    total = input_count + gate_count + output_count
    positions = rng.sample(range(100), total)
    cells = []
    for position in positions[:input_count]:
        cells.append((position, "i", []))
    remaining = [rng.choice(("&", "|", "!")) for _ in range(gate_count)]
    for _ in range(output_count):
        remaining.append("o")
    rng.shuffle(remaining)
    if remaining and remaining[-1] != "o":
        remaining[-1] = "o"
    for offset, operation in enumerate(remaining):
        index = input_count + offset
        if operation in ("&", "|"):
            sources = rng.sample(range(index), 2)
        else:
            sources = [rng.randrange(index)]
        cells.append((positions[index], operation, sources))
    targets = {cell[0]: [] for cell in cells}
    for index in range(input_count, total):
        for source_index in cells[index][2]:
            targets[cells[source_index][0]].append(cells[index][0])
    return cells, targets


def circuit_lines(cells, targets):
    lines = []
    for position, operation, _ in cells:
        horizontal, vertical = position // 10, position % 10
        piece = f"{horizontal}{vertical}{operation}"
        if targets[position]:
            piece += " " + " ".join(
                f"{target // 10}{target % 10}" for target in targets[position])
        lines.append(piece + " ..")
    lines.append("end")
    return lines


def parse_circuit(lines):
    operations = {}
    fanout = {}
    input_cells = []
    output_cells = []
    for line in lines:
        tokens = line.split()
        if not tokens or tokens[0] == "end":
            break
        head = tokens[0]
        cell = int(head[0]) * 10 + int(head[1])
        operation = head[2]
        operations[cell] = operation
        fanout[cell] = []
        if operation == "i":
            input_cells.append(cell)
        if operation == "o":
            output_cells.append(cell)
        for token in tokens[1:]:
            if token == "..":
                break
            if len(token) == 2 and token.isdigit():
                fanout[cell].append(int(token[0]) * 10 + int(token[1]))
    sources = {cell: [] for cell in operations}
    for from_cell, targets in fanout.items():
        for target in targets:
            sources.setdefault(target, []).append(from_cell)
    input_index = {cell: index for index, cell in enumerate(input_cells)}
    return operations, sources, input_cells, output_cells, input_index


def evaluate(operations, sources, input_index, bits, cell, memo):
    if cell in memo:
        return memo[cell]
    operation = operations[cell]
    if operation == "i":
        value = bits[input_index[cell]]
    elif operation == "!":
        value = 1 - evaluate(operations, sources, input_index,
                             bits, sources[cell][0], memo)
    elif operation == "&":
        value = evaluate(operations, sources, input_index, bits,
                         sources[cell][0], memo) & evaluate(
                         operations, sources, input_index, bits,
                         sources[cell][1], memo)
    elif operation == "|":
        value = evaluate(operations, sources, input_index, bits,
                         sources[cell][0], memo) | evaluate(
                         operations, sources, input_index, bits,
                         sources[cell][1], memo)
    else:
        value = evaluate(operations, sources, input_index,
                         bits, sources[cell][0], memo)
    memo[cell] = value
    return value


def brute_evaluate(operations, sources, input_index, bits, output_cells):
    values = {cell: 0 for cell in operations}
    for cell, index in input_index.items():
        values[cell] = bits[index]
    for _ in range(40):
        changed = False
        for cell, operation in operations.items():
            if operation == "i":
                value = bits[input_index[cell]]
            elif operation == "!":
                value = 1 - values[sources[cell][0]]
            elif operation == "&":
                value = values[sources[cell][0]] & values[sources[cell][1]]
            elif operation == "|":
                value = values[sources[cell][0]] | values[sources[cell][1]]
            else:
                value = values[sources[cell][0]]
            if values[cell] != value:
                values[cell] = value
                changed = True
        if not changed:
            break
    return [values[cell] for cell in output_cells]


def oracle(text):
    lines = text.split("\n")
    cursor = 0
    case_count = int(lines[cursor]); cursor += 1
    answers = []
    for _ in range(case_count):
        description = []
        while lines[cursor].strip() != "end":
            description.append(lines[cursor])
            cursor += 1
        cursor += 1
        operations, sources, _, output_cells, input_index = parse_circuit(description)
        test_count = int(lines[cursor]); cursor += 1
        for _ in range(test_count):
            bits = [int(char) for char in lines[cursor] if char in "01"]
            cursor += 1
            memo = {}
            values = [evaluate(operations, sources, input_index, bits,
                               cell, memo) for cell in output_cells]
            answers.append("".join(str(value) for value in values))
        answers.append("")
    return "\n".join(answers) + "\n"


def write(name, blocks):
    lines = [str(len(blocks))]
    for description, tests in blocks:
        lines.extend(description)
        lines.append(str(len(tests)))
        lines.extend("".join(str(bit) for bit in test) for test in tests)
    input_text = "\n".join(lines) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


SAMPLE_IN = (
    "1\n00i 11 13 ..\n02i 11 13 ..\n11& 21 ..\n21o ..\n"
    "13| 23 ..\n23o ..\nend\n4\n00\n01\n10\n11\n"
)
SAMPLE_OUT = "00\n01\n01\n11\n\n"

assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("1\n00i 11 ..\n11o ..\nend\n2\n0\n1\n") == "0\n1\n\n"
rng = random.Random(2011)
for _ in range(30):
    cells, targets = make_circuit(rng, 2, rng.randint(1, 5), rng.randint(1, 3))
    description = circuit_lines(cells, targets)
    operations, sources, input_cells, output_cells, input_index = parse_circuit(description)
    for _ in range(4):
        bits = [rng.randint(0, 1) for _ in input_cells]
        memo = {}
        fast = [evaluate(operations, sources, input_index, bits, cell, memo)
                for cell in output_cells]
        slow = brute_evaluate(operations, sources, input_index, bits, output_cells)
        assert fast == slow

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_IN)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUT)

edge_blocks = [
    (["00i 11 ..", "11o ..", "end"], [[0], [1]]),
    (["00i 11 ..", "11! 21 ..", "21o ..", "end"], [[0], [1]]),
    (["00i 11 12 ..", "02i 11 12 ..", "11& 21 ..", "12| 22 ..",
      "21o ..", "22o ..", "end"], [[0, 0], [0, 1], [1, 0], [1, 1]]),
    (["00i 11 ..", "11o 21 ..", "21! 31 ..", "31o ..", "end"],
     [[0], [1]]),
    (["00i 11 12 ..", "02i 11 12 ..", "11& 21 ..", "12| 22 ..", "end"],
     [[0, 0], [1, 1]]),
    (["00i 11 31 ..", "11! 21 ..", "21& 31 ..", "31o ..", "end"],
     [[0], [1]]),
]
write("2_edges", edge_blocks)

wide_cells, wide_targets = make_circuit(random.Random(77), 10, 60, 30)
wide_tests = [[rng.randint(0, 1) for _ in range(10)] for _ in range(2000)]
write("3_wide", [(circuit_lines(wide_cells, wide_targets), wide_tests)])

random_blocks = []
for index in range(30):
    circuit_rng = random.Random(3000 + index)
    input_count = circuit_rng.randint(2, 6)
    cells, targets = make_circuit(circuit_rng, input_count,
                                  circuit_rng.randint(2, 12),
                                  circuit_rng.randint(1, 6))
    tests = [[circuit_rng.randint(0, 1) for _ in range(input_count)]
             for _ in range(20)]
    random_blocks.append((circuit_lines(cells, targets), tests))
write("4_random", random_blocks)

io_cells, io_targets = make_circuit(random.Random(99), 10, 50, 40)
io_tests = [[rng.randint(0, 1) for _ in range(10)] for _ in range(20000)]
write("5_io", [(circuit_lines(io_cells, io_targets), io_tests)])

print("generated", len(io_tests), "output tests")
