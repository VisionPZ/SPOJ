#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_INSTRUCTIONS = 120
MAX_CASES = 20
STEP_EPSILON = 1e-14
STEP_CAP = 400000


def label_of(index):
    value = index + 1
    digits = []
    while value:
        value, remainder = divmod(value - 1, 26)
        digits.append(chr(ord("A") + remainder))
    return "".join(reversed(digits))


def fixed_label(index, width=9):
    digits = []
    for _ in range(width):
        digits.append(chr(ord("a") + index % 26))
        index //= 26
    return "".join(reversed(digits))


def probability_text(value):
    text = f"{value:.2f}".rstrip("0")
    if text.endswith("."):
        text += "0"
    return text


def make_file(cases):
    lines = [str(len(cases))]
    for instructions, probability, target in cases:
        text = probability if isinstance(probability, str) else probability_text(probability)
        lines.append(f"{len(instructions)} {text} {target}")
        for label, branch in instructions:
            lines.append(f"{label} {branch}")
    return "\n".join(lines) + "\n"


def parse_cases(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    cases = []
    for _ in range(case_count):
        instruction_count = int(tokens[cursor])
        probability = float(tokens[cursor + 1])
        target = tokens[cursor + 2]
        cursor += 3
        instructions = []
        for _ in range(instruction_count):
            instructions.append((tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        cases.append((instructions, probability, target))
    return cases


def successor_moves(instructions, probability):
    labels = [label for label, _ in instructions]
    position = {label: index for index, label in enumerate(labels)}
    moves = []
    for index, (label, branch) in enumerate(instructions):
        if label == "end":
            moves.append(())
        elif label == "start":
            moves.append(((index + 1, 1.0),))
        else:
            destination = position[branch]
            if destination == index + 1:
                moves.append(((index + 1, 1.0),))
            else:
                moves.append(((destination, probability), (index + 1, 1.0 - probability)))
    return labels, position, moves


def direct_visits(instructions, probability, target):
    labels, position, moves = successor_moves(instructions, probability)
    count = len(labels)
    matrix = [[0.0] * (count + 1) for _ in range(count)]
    for index in range(count):
        matrix[index][index] = 1.0
    for index, edges in enumerate(moves):
        for destination, weight in edges:
            matrix[destination][index] -= weight
    matrix[position["start"]][count] = 1.0
    for column in range(count):
        pivot = column
        for row in range(column + 1, count):
            if abs(matrix[row][column]) > abs(matrix[pivot][column]):
                pivot = row
        if abs(matrix[pivot][column]) < 1e-300:
            raise ValueError(f"singular system for target {target}")
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        for row in range(column + 1, count):
            factor = matrix[row][column] / matrix[column][column]
            if factor == 0.0:
                continue
            for column_index in range(column, count + 1):
                matrix[row][column_index] -= factor * matrix[column][column_index]
    answer = [0.0] * count
    for row in range(count - 1, -1, -1):
        value = matrix[row][count]
        for column_index in range(row + 1, count):
            value -= matrix[row][column_index] * answer[column_index]
        answer[row] = value / matrix[row][row]
    return answer[position[target]]


def expected_visits(instructions, probability, target):
    labels, position, moves = successor_moves(instructions, probability)
    count = len(labels)
    end_index = position.get("end", -1)
    target_index = position[target]
    distribution = {position["start"]: 1.0}
    total = 0.0
    for _ in range(STEP_CAP):
        total += distribution.get(target_index, 0.0)
        live = 0.0
        for index, mass in distribution.items():
            if index != end_index:
                live += mass
        if live < STEP_EPSILON:
            return total
        following = {}
        for index, mass in distribution.items():
            for destination, weight in moves[index]:
                following[destination] = following.get(destination, 0.0) + mass * weight
        distribution = following
    fallback = direct_visits(instructions, probability, target)
    if not 0.0 <= fallback <= 1e10:
        raise ValueError(f"target {target}: expected value {fallback!r} is out of range")
    return fallback


def safe_value(value):
    scaled = value * 100000.0
    if scaled > 0.0 and abs(scaled - int(scaled) - 0.5) < 1e-3:
        return False
    return 0.0 <= value <= 1e10


def oracle(text):
    lines = []
    for instructions, probability, target in parse_cases(text):
        value = expected_visits(instructions, probability, target)
        if not safe_value(value):
            raise ValueError(f"target {target}: value {value!r} is unsafe at five decimals")
        lines.append(f"Expected number of times label {target} is executed is {value:.5f}")
    return "\n".join(lines) + "\n"


def exact_expected(instructions, probability, target):
    labels = [label for label, _ in instructions]
    count = len(labels)
    position = {label: index for index, label in enumerate(labels)}
    matrix = [[Fraction(0) for _ in range(count + 1)] for _ in range(count)]
    for index in range(count):
        matrix[index][index] = Fraction(1)
    for index, (label, branch) in enumerate(instructions):
        if label == "end":
            continue
        if label == "start":
            edges = [(index + 1, Fraction(1))]
        else:
            destination = position[branch]
            weight = Fraction(int(round(probability * 100)), 100)
            edges = [(destination, weight), (index + 1, 1 - weight)]
        for destination, weight in edges:
            matrix[destination][index] -= weight
    matrix[position["start"]][count] = Fraction(1)
    for column in range(count):
        pivot = column
        while pivot < count and matrix[pivot][column] == 0:
            pivot += 1
        if pivot == count:
            raise ValueError("singular system")
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        for row in range(column + 1, count):
            factor = matrix[row][column] / matrix[column][column]
            if factor == 0:
                continue
            for column_index in range(column, count + 1):
                matrix[row][column_index] -= factor * matrix[column][column_index]
    answer = [Fraction(0)] * count
    for row in range(count - 1, -1, -1):
        value = matrix[row][count]
        for column_index in range(row + 1, count):
            value -= matrix[row][column_index] * answer[column_index]
        answer[row] = value / matrix[row][row]
    return answer[position[target]]


def linear_program(count, probability, target_index, step=1):
    labels = ["start"] + [label_of(index) for index in range(count - 2)] + ["end"]
    instructions = [("start", "start")]
    for index in range(1, count - 1):
        instructions.append((labels[index], labels[min(index + step, count - 1)]))
    instructions.append(("end", "end"))
    return instructions, probability, labels[target_index]


def reverse_program(count, probability, target_index):
    labels = ["start"] + [label_of(index) for index in range(count - 2)] + ["end"]
    instructions = [("start", "start")]
    for index in range(1, count - 1):
        instructions.append((labels[index], labels[index - 1]))
    instructions.append(("end", "end"))
    return instructions, probability, labels[target_index]


def skip_chain(count, probability, target_index):
    labels = ["start"] + [label_of(index) for index in range(count - 2)] + ["end"]
    instructions = [("start", "start")]
    for index in range(1, count - 1):
        instructions.append((labels[index], "end"))
    instructions.append(("end", "end"))
    return instructions, probability, labels[target_index]


def uniform_program(count, probability, target_index, branch_index):
    labels = ["start"] + [label_of(index) for index in range(count - 2)] + ["end"]
    instructions = [("start", "start")]
    for index in range(1, count - 1):
        instructions.append((labels[index], labels[branch_index]))
    instructions.append(("end", "end"))
    return instructions, probability, labels[target_index]


def self_loop_program(count, probability, target_index):
    labels = ["start"] + [label_of(index) for index in range(count - 2)] + ["end"]
    instructions = [("start", "start")]
    for index in range(1, count - 1):
        instructions.append((labels[index], labels[index]))
    instructions.append(("end", "end"))
    return instructions, probability, labels[target_index]


def two_node_cycle(probability, first_index=0):
    instructions = [("start", "start"), ("A", "B"), ("B", "A"), ("end", "end")]
    target = "A" if first_index == 0 else "B"
    return instructions, probability, target


def skip_program(probability, target="B", first="A", second="B"):
    instructions = [
        ("start", "start"),
        (first, "end"),
        (second, "end"),
        ("end", "end"),
    ]
    return instructions, probability, target


def random_program(rng, count, probability, forward_only=False):
    end_position = count - 1
    start_position = rng.randrange(0, count - 1)
    middle_positions = [index for index in range(count) if index not in (start_position, end_position)]
    middle_labels = [label_of(index) for index in range(len(middle_positions))]
    rng.shuffle(middle_labels)
    labels = [""] * count
    labels[start_position] = "start"
    labels[end_position] = "end"
    for position, label in zip(middle_positions, middle_labels):
        labels[position] = label
    instructions = []
    for index in range(count):
        if index == start_position:
            instructions.append(("start", "start"))
        elif index == end_position:
            instructions.append(("end", "end"))
        else:
            if forward_only:
                destination = min(index + rng.randint(1, 5), end_position)
            elif rng.random() < 0.7:
                offset = rng.randint(0, 5)
                destination = min(index + offset, end_position)
            else:
                destination = rng.randrange(0, count)
            instructions.append((labels[index], labels[destination]))
    return instructions, probability, rng.choice(labels)


SAMPLE_TEXT = """3
5 .5 B
C start
start start
B C
D C
end end
5 .99 C
start start
A B
B A
C end
end end
3 .5 label
start start
label label
end end
"""

SAMPLE_ONE = [
    ("C", "start"),
    ("start", "start"),
    ("B", "C"),
    ("D", "C"),
    ("end", "end"),
]
SAMPLE_THREE = [("start", "start"), ("label", "label"), ("end", "end")]
SKIP_CASE = skip_program(0.5)[0]
SKIP_TARGET = "B"

assert exact_expected(SAMPLE_ONE, 0.5, "B") == Fraction(4)
assert exact_expected(SAMPLE_THREE, 0.5, "label") == Fraction(2)
assert exact_expected(SKIP_CASE, 0.5, SKIP_TARGET) == Fraction(1, 2)
assert exact_expected([("start", "start"), ("A", "A"), ("end", "end")], 0.99, "A") == Fraction(100)
assert abs(expected_visits(SKIP_CASE, 0.5, SKIP_TARGET) - 0.5) < 1e-12
assert abs(expected_visits([("start", "start"), ("A", "A"), ("end", "end")], 0.99, "A") - 100.0) < 1e-9
assert abs(expected_visits(SAMPLE_ONE, 0.5, "B") - 4.0) < 1e-9

check_rng = random.Random(424242)
for _ in range(8):
    check_count = check_rng.randint(3, 6)
    check_probability = check_rng.choice([0.1, 0.3, 0.5, 0.7, 0.9])
    check_instructions, check_p, check_target = random_program(
        check_rng, check_count, check_probability)
    check_exact = float(exact_expected(check_instructions, check_p, check_target))
    assert abs(expected_visits(check_instructions, check_p, check_target) - check_exact) < 1e-9

max_input_cases = []
for case_index in range(MAX_CASES):
    middles = [fixed_label(index) for index in range(MAX_INSTRUCTIONS - 2)]
    labels = ["start"] + middles + ["end"]
    instructions = [("start", "start")]
    for index in range(1, MAX_INSTRUCTIONS - 1):
        destination = min(index + 1 + case_index % 3, MAX_INSTRUCTIONS - 1)
        instructions.append((labels[index], labels[destination]))
    instructions.append(("end", "end"))
    target = labels[1 + (case_index * 7) % (MAX_INSTRUCTIONS - 2)]
    max_input_cases.append((instructions, 0.5, target))
MAX_INPUT = make_file(max_input_cases)

max_output_cases = []
for _ in range(MAX_CASES):
    max_output_cases.append(([("start", "start"), ("abcdefghi", "abcdefghi"), ("end", "end")],
                             0.99, "abcdefghi"))
MAX_OUTPUT = make_file(max_output_cases)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BPRED", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_TEXT)

suite.add_many("02_tiny", [
    make_file([([("start", "start"), ("A", "end"), ("end", "end")], 0.5, "A")]),
    make_file([([("start", "start"), ("A", "A"), ("end", "end")], 0.5, "A")]),
    make_file([([("start", "start"), ("A", "start"), ("end", "end")], 0.5, "A")]),
    make_file([([("start", "start"), ("A", "end"), ("end", "end")], 0.5, "start")]),
    make_file([([("start", "start"), ("A", "end"), ("end", "end")], 0.5, "end")]),
    make_file([([("start", "start"), ("A", "end"), ("B", "end"), ("end", "end")], 0.01, "B")]),
    make_file([([("start", "start"), ("A", "B"), ("B", "end"), ("end", "end")], 0.5, "A")]),
    make_file([([("start", "start"), ("aa", "end"), ("end", "end")], 0.99, "aa")]),
    make_file([
        ([("start", "start"), ("A", "A"), ("end", "end")], 0.5, "A"),
        ([("start", "start"), ("A", "start"), ("end", "end")], 0.5, "end"),
    ]),
])

boundary_cases = []
for shape in ("end", "start", "self"):
    for target in ("start", "A", "end"):
        for probability in (0.01, 0.99):
            branch = {"end": "end", "start": "start", "self": "A"}[shape]
            boundary_cases.append(
                ([("start", "start"), ("A", branch), ("end", "end")], probability, target))
boundary_cases.extend([
    linear_program(MAX_INSTRUCTIONS, 0.01, MAX_INSTRUCTIONS // 2),
    linear_program(MAX_INSTRUCTIONS, 0.01, MAX_INSTRUCTIONS - 2),
    linear_program(MAX_INSTRUCTIONS, 0.01, 0),
    linear_program(MAX_INSTRUCTIONS, 0.99, MAX_INSTRUCTIONS // 2),
    ([("start", "start"), ("abcdefghi", "end"), ("end", "end")], 0.5, "abcdefghi"),
    ([("start", "start"), ("A", "a"), ("a", "end"), ("end", "end")], 0.5, "a"),
    ([("start", "start"), ("A", "end"), ("B", "end"), ("end", "end")], 0.99, "B"),
])
suite.add_many("03_boundary", [make_file([case]) for case in boundary_cases])

structured = []
structured.append(linear_program(60, 0.5, 30))
structured.append(linear_program(60, 0.5, 58, step=2))
structured.append(reverse_program(40, 0.5, 20))
structured.append(uniform_program(60, 0.5, 30, 59))
structured.append(uniform_program(10, 0.5, 6, 0))
structured.append(self_loop_program(60, 0.5, 30))
restart = [("start", "start")]
for index in range(1, 59):
    branch = "start" if index % 10 == 0 else (label_of(index) if index < 58 else "end")
    restart.append((label_of(index - 1), branch))
restart.append(("end", "end"))
structured.append((restart, 0.5, "M"))
structured.append(uniform_program(60, 0.5, 30, 30))
structured.append(linear_program(40, 0.5, 20, step=3))
structured.append(linear_program(40, 0.5, 20, step=20))
suite.add_many("04_structured", [make_file([case]) for case in structured])

adversarial = []
adversarial.append(skip_program(0.5))
adversarial.append(skip_program(0.99, target="YY", first="XX", second="YY"))
adversarial.append(skip_program(0.5, target="Y", first="X", second="Y"))
adversarial.append(skip_chain(20, 0.5, 10))
adversarial.append(skip_chain(MAX_INSTRUCTIONS, 0.5, MAX_INSTRUCTIONS - 2))
adversarial.append(skip_chain(MAX_INSTRUCTIONS, 0.99, MAX_INSTRUCTIONS - 2))
adversarial.append(([("start", "start"), ("A", "end"), ("B", "B"), ("end", "end")], 0.5, "B"))
adversarial.append(([("start", "start"), ("A", "end"), ("B", "B"), ("end", "end")], 0.99, "B"))
adversarial.append(([("start", "start"), ("A", "A"), ("B", "A"), ("end", "end")], 0.99, "B"))
suite.add_many("05_adversarial", [make_file([case]) for case in adversarial])

for seed in range(32):
    rng = random.Random(20261203 + seed * 7919)
    cases = []
    while len(cases) < 50:
        count = rng.randint(3, 24)
        if seed >= 14:
            probability = rng.choice([0.95, 0.99])
            instructions, case_prob, target = random_program(
                rng, count, probability, forward_only=True)
        else:
            probability = rng.choice([0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9])
            instructions, case_prob, target = random_program(rng, count, probability)
        if not safe_value(expected_visits(instructions, case_prob, target)):
            continue
        cases.append((instructions, case_prob, target))
    for part in range(0, len(cases), MAX_CASES):
        suite.add("06_random", f"s{seed:02d}_{part // MAX_CASES:02d}",
                  make_file(cases[part:part + MAX_CASES]), seed=seed)


def exhaustive_blocks():
    three = []
    for branch in ("start", "A", "end"):
        for target in ("start", "A", "end"):
            for probability in (0.1, 0.5, 0.9):
                three.append(([("start", "start"), ("A", branch), ("end", "end")],
                              probability, target))
    four = []
    for first_branch in ("start", "A", "B", "end"):
        for second_branch in ("start", "A", "B", "end"):
            for target in ("start", "A", "B", "end"):
                four.append(([("start", "start"), ("A", first_branch), ("B", second_branch),
                              ("end", "end")], 0.5, target))
    shifted = []
    for first_branch in ("start", "A", "B", "end"):
        for second_branch in ("start", "A", "B", "end"):
            for target in ("start", "A", "B", "end"):
                shifted.append(([("A", first_branch), ("start", "start"), ("B", second_branch),
                                 ("end", "end")], 0.5, target))
    every = three + four + shifted
    for start in range(0, len(every), MAX_CASES):
        yield f"c{start:03d}", make_file(every[start:start + MAX_CASES])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "twenty", MAX_INPUT)
suite.add("09_max_output", "twenty", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

compact = make_file([([("start", "start"), ("A", "A"), ("end", "end")], 0.5, "A"),
                     ([("start", "start"), ("A", "end"), ("end", "end")], 0.5, "A")])
suite.add_many("10_format", [
    "  2\n  3   0.5   A\n  start   start\n  A   A\n  end   end\n3 0.5 A\nstart start\nA end\nend end\n",
    "1\n3\t0.5\tA\nstart\tstart\nA\tend\nend\tend\n",
    compact.replace("\n", "\r\n"),
    "2\n\n3 .5 A\nstart start\nA A\nend end\n\n3 .5 A\nstart start\nA end\nend end\n\n",
    make_file([([("start", "start"), ("A", "end"), ("end", "end")], ".5", "A")]),
    make_file([([("start", "start"), ("Zz", "end"), ("end", "end")], 0.5, "Zz"),
               ([("start", "start"), ("zZ", "end"), ("end", "end")], 0.5, "zZ")]),
])

long_state = linear_program(MAX_INSTRUCTIONS, 0.5, 60)
short_state = ([("start", "start"), ("A", "A"), ("end", "end")], 0.99, "A")
suite.add_many("11_state", [
    make_file([long_state] * MAX_CASES),
    make_file([short_state] * MAX_CASES),
    make_file([long_state if index % 2 == 0 else short_state for index in range(MAX_CASES)]),
    make_file([linear_program(MAX_INSTRUCTIONS - index, 0.5, 2) for index in range(MAX_CASES)]),
    make_file([short_state if index % 3 == 0 else long_state for index in range(MAX_CASES)]),
])

suite.add_many("12_numeric", [
    make_file([([("start", "start"), ("longlabel", "longlabel"), ("end", "end")], 0.99,
               "longlabel")]),
    make_file([two_node_cycle(0.01)]),
    make_file([two_node_cycle(0.99)]),
    make_file([two_node_cycle(0.3)]),
    make_file([two_node_cycle(0.5, first_index=1)]),
    make_file([([("start", "start"), ("A", "start"), ("B", "A"), ("end", "end")], 0.99, "start")]),
    make_file([linear_program(119, 0.99, 117)]),
    make_file([linear_program(MAX_INSTRUCTIONS, 0.9, 60)]),
    make_file([([("start", "start"), ("A", "A"), ("B", "A"), ("end", "end")], 0.99, "A")]),
    make_file([linear_program(8, 0.9, 6)]),
    make_file([([("start", "start"), ("A", "end"), ("B", "end"), ("end", "end")], 0.5, "B"),
               ([("start", "start"), ("A", "A"), ("end", "end")], 0.5, "A")]),
])

long_run = []
for index in range(MAX_CASES):
    long_run.append(linear_program(MAX_INSTRUCTIONS, 0.5, 1 + index * 5))
suite.add("13_long_run", "many_linear", make_file(long_run))

extreme = []
for index in range(MAX_CASES):
    extreme.append(linear_program(MAX_INSTRUCTIONS, 0.99 if index % 2 == 0 else 0.01,
                                  MAX_INSTRUCTIONS - 1 - index))
suite.add("14_extreme", "combined_maximum", make_file(extreme))

suite.add("15_envelope", "no_final_newline", SAMPLE_TEXT.rstrip("\n"), raw=True)
suite.add("15_envelope", "start_not_first", "1\n3 0.5 A\nA end\nstart start\nend end\n", raw=True)
suite.add("15_envelope", "tabs_crlf", SAMPLE_TEXT.replace("\n", "\r\n").replace(" ", "\t"), raw=True)
suite.skip("16_recursion",
           "Gauss-Jordan elimination is a flat loop over matrix rows and columns with no recursion")
suite.skip("17_memory",
           "the matrix is a fixed 125 by 126 double grid, about 126 KB, far below 1536 MB")
suite.add("18_precision", "long_chain", make_file([
    ([("start", "start")] + [(label_of(index), label_of(index)) for index in range(1, MAX_INSTRUCTIONS - 1)]
     + [("end", "end")], 0.99, label_of(60)),
]))
suite.skip("19_collision", "labels are compared by linear scan over a fixed array, not a hash container")
suite.skip("20_heuristic_trap",
           "the answer is an exact linear solve, so there is no greedy or approximate choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
