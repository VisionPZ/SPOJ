#!/usr/bin/env python3
import bisect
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

SAMPLE = "8\nI -1\nI -1\nI 2\nC 0\nK 2\nD -1\nK 1\nK 2\n"


def parse(text):
    tokens = text.split()
    return [(tokens[2 * index + 1], int(tokens[2 * index + 2]))
            for index in range(int(tokens[0]))]


def list_answers(commands):
    values = []
    lines = []
    for kind, parameter in commands:
        if kind == 'I':
            position = bisect.bisect_left(values, parameter)
            if position == len(values) or values[position] != parameter:
                values.insert(position, parameter)
        elif kind == 'D':
            position = bisect.bisect_left(values, parameter)
            if position < len(values) and values[position] == parameter:
                values.pop(position)
        elif kind == 'C':
            lines.append(str(bisect.bisect_left(values, parameter)))
        else:
            lines.append(str(values[parameter - 1]) if parameter <= len(values)
                         else "invalid")
    return lines


def bit_answers(commands, universe):
    size = len(universe)
    tree = [0] * (size + 1)
    present = [False] * (size + 1)

    def add(position, delta):
        while position <= size:
            tree[position] += delta
            position += position & -position

    def prefix(position):
        total = 0
        while position > 0:
            total += tree[position]
            position -= position & -position
        return total

    highest = 1
    while highest * 2 <= size:
        highest *= 2

    def kth(rank):
        position = 0
        step = highest
        while step:
            if position + step <= size and tree[position + step] < rank:
                position += step
                rank -= tree[position]
            step //= 2
        return position + 1

    lines = []
    total = 0
    for kind, parameter in commands:
        if kind in 'IDC':
            position = bisect.bisect_left(universe, parameter) + 1
            if kind == 'I' and not present[position]:
                present[position] = True
                add(position, 1)
                total += 1
            elif kind == 'D' and present[position]:
                present[position] = False
                add(position, -1)
                total -= 1
            elif kind == 'C':
                lines.append(str(prefix(position - 1)))
        else:
            lines.append(str(universe[kth(parameter) - 1]) if parameter <= total
                         else "invalid")
    return lines


def oracle(text):
    commands = parse(text)
    universe = sorted({parameter for kind, parameter in commands if kind in 'IDC'})
    lines = (list_answers(commands) if len(commands) <= 2000
             else bit_answers(commands, universe))
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "1\n2\n2\ninvalid\n"


def document(commands):
    return f"{len(commands)}\n" + "".join(f"{kind} {parameter}\n"
                                         for kind, parameter in commands)


generator = random.Random(20261210)
for trial in range(60):
    rng = random.Random(250 + trial)
    commands = []
    for _ in range(rng.randint(1, 40)):
        kind = rng.choice('IIDDKC')
        parameter = rng.randint(-10, 10) if kind != 'K' else rng.randint(1, 12)
        commands.append((kind, parameter))
    universe = sorted({parameter for kind, parameter in commands if kind in 'IDC'})
    assert list_answers(commands) == bit_answers(commands, universe), commands


def random_commands(rng, count, value_limit):
    commands = []
    for _ in range(count):
        kind = rng.choice('IIDDKC')
        parameter = (rng.randint(-value_limit, value_limit) if kind != 'K'
                     else rng.randint(1, 20))
        commands.append((kind, parameter))
    return commands


MAX_COMMANDS = random_commands(generator, 200000, 10 ** 9)
MAX_INPUT = document(MAX_COMMANDS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
query_heavy = []
for index in range(100000):
    query_heavy.append(('I', index))
    query_heavy.append(('C', index))
MAX_OUTPUT = document(query_heavy)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ORDERSET", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([('I', 1)]),
    document([('I', 1), ('D', 1)]),
    document([('K', 1)]),
    document([('C', 5)]),
])
suite.add_many("03_boundary", [
    document([('I', 10 ** 9), ('K', 1)]),
    document([('I', -10 ** 9), ('K', 1)]),
    document([('I', 0), ('C', 0), ('C', 1), ('C', -1)]),
])
suite.add_many("04_structured", [
    document([('I', index) for index in range(20)] + [('K', 5), ('C', 10)]),
    document([('I', 20 - index) for index in range(20)] + [('K', 5), ('C', 10)]),
    document([('I', index % 3) for index in range(20)] + [('K', 2)]),
])
suite.add_many("05_adversarial", [
    document([('I', 1), ('I', 1), ('D', 1), ('D', 1), ('K', 1)]),
    document([('K', 1000000000)]),
    document([('C', 0)] * 10),
])

suite.random_cases(lambda rng, count: document(random_commands(rng, 30, 50)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    commands = []
    for kind in 'IDC':
        for parameter in (-1, 1, 2):
            commands.append((kind, parameter))
    for parameter in (1, 2, 3):
        commands.append(('K', parameter))
    for start in range(0, len(commands), 4):
        yield f"g{start:03d}", document(commands[start:start + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n I  5 \n K 1 \n",
    "2\r\nI 5\r\nK 1\r\n",
])
suite.add_many("11_state", [
    document([('I', 5), ('I', 5), ('I', 5)]),
    document([('I', 5), ('D', 5), ('I', 5)]),
])
suite.add("12_numeric", "extreme_values",
          document([('I', -10 ** 9), ('I', 10 ** 9), ('K', 1), ('K', 2), ('C', 10 ** 9)]))
suite.add("13_long_run", "many_inserts", document([('I', index) for index in range(50000)]))
suite.add("14_extreme", "combined_maxima",
          document([('I', 10 ** 9 - index) for index in range(1000)] + [('K', 1)] * 1000))
suite.add("15_envelope", "no_final_newline", "2\nI 5\nK 1", raw=True)
suite.add("15_envelope", "tabs", "2\nI\t5\nK\t1\n")
suite.skip("16_recursion", "the Fenwick tree is iterative")
suite.skip("17_memory", "compressed universe of at most two hundred thousand values")
suite.skip("18_precision", "values fit signed 32-bit and counts fit 32-bit")
suite.skip("19_collision", "values are compressed by sorting, never hashed")
suite.skip("20_heuristic_trap", "the order-statistic search is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
