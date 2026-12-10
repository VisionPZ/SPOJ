#!/usr/bin/env python3
import itertools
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

MAX_BEADS = 500000
MAX_COMMANDS = 500000


def circular_parts(colors):
    changes = 0
    for index in range(len(colors)):
        if colors[index] != colors[index - 1]:
            changes += 1
    return changes if changes else 1


def simulate(bead_count, colors, commands):
    beads = list(colors)
    reversed_order = False
    offset = 0
    answers = []

    def physical(position):
        index = (position - 1 - offset) % bead_count
        if reversed_order:
            index = (bead_count - index) % bead_count
        return index

    for command in commands:
        kind = command[0]
        if kind == 'R':
            offset = (offset + command[1]) % bead_count
        elif kind == 'F':
            reversed_order = not reversed_order
            offset = (bead_count - offset) % bead_count
        elif kind == 'S':
            first = physical(command[1])
            second = physical(command[2])
            beads[first], beads[second] = beads[second], beads[first]
        elif kind == 'P':
            first = physical(command[1])
            second = physical(command[2])
            color = command[3]
            if reversed_order:
                first, second = second, first
            second = (second + 1) % bead_count
            span = (list(range(first, bead_count)) + list(range(0, second))
                    if first >= second else range(first, second))
            for index in span:
                beads[index] = color
        elif kind == 'C':
            answers.append(circular_parts(beads))
        else:
            start = command[1]
            finish = command[2]
            collected = []
            position = start
            while True:
                collected.append(beads[physical(position)])
                if position == finish:
                    break
                position = position % bead_count + 1
            parts = 1
            for index in range(1, len(collected)):
                if collected[index] != collected[index - 1]:
                    parts += 1
            answers.append(parts)
    return answers


def oracle(text):
    tokens = text.split()
    cursor = 0
    bead_count = int(tokens[cursor])
    cursor += 1
    cursor += 1
    colors = [int(value) for value in tokens[cursor:cursor + bead_count]]
    cursor += bead_count
    command_count = int(tokens[cursor])
    cursor += 1
    commands = []
    for _ in range(command_count):
        kind = tokens[cursor]
        cursor += 1
        if kind == 'R':
            commands.append(('R', int(tokens[cursor])))
            cursor += 1
        elif kind == 'F':
            commands.append(('F',))
        elif kind == 'S':
            commands.append(('S', int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        elif kind == 'P':
            commands.append(('P', int(tokens[cursor]), int(tokens[cursor + 1]),
                             int(tokens[cursor + 2])))
            cursor += 3
        elif kind == 'C':
            commands.append(('C',))
        else:
            commands.append(('CS', int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
    return "".join(str(answer) + "\n" for answer in simulate(bead_count, colors, commands))


SAMPLE = """5 3
1 2 3 2 1
4
C
R 2
P 5 5 2
CS 4 1
"""
SAMPLE_OUT = "4\n1\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("3 2\n1 1 1\n2\nC\nCS 1 3\n") == "1\n1\n"
assert oracle("4 2\n1 2 1 2\n3\nC\nF\nCS 2 4\n") == "4\n3\n"
assert oracle("5 3\n1 2 3 2 1\n3\nR 2\nC\nCS 4 1\n") == "4\n3\n"
assert oracle("6 3\n1 2 3 1 2 3\n3\nP 2 5 3\nC\nCS 5 2\n") == "2\n3\n"


def case_text(bead_count, color_count, colors, commands):
    lines = [f"{bead_count} {color_count}",
             " ".join(str(value) for value in colors),
             str(len(commands))]
    for command in commands:
        lines.append(" ".join(str(part) for part in command))
    return "\n".join(lines) + "\n"


def command_block():
    return [('P', 1, 250000, 2), ('C',), ('R', 12345), ('C',), ('F',), ('C',),
            ('P', 1, 500000, 1), ('C',), ('S', 1, 500000), ('C',)]


def repeated_commands(block, count):
    commands = []
    while len(commands) < count:
        for command in block:
            if len(commands) >= count:
                break
            commands.append(command)
    return commands


def random_commands(rng, bead_count, color_count, count):
    commands = []
    for _ in range(count):
        roll = rng.random()
        if roll < 0.15:
            commands.append(('R', rng.randint(1, bead_count - 1)))
        elif roll < 0.25:
            commands.append(('F',))
        elif roll < 0.4:
            commands.append(('S', rng.randint(1, bead_count), rng.randint(1, bead_count)))
        elif roll < 0.6:
            commands.append(('P', rng.randint(1, bead_count), rng.randint(1, bead_count),
                             rng.randint(1, color_count)))
        elif roll < 0.8:
            commands.append(('C',))
        else:
            commands.append(('CS', rng.randint(1, bead_count), rng.randint(1, bead_count)))
    return commands


def random_block(rng, count):
    bead_count = rng.randint(3, 40)
    color_count = rng.randint(1, 4)
    colors = [rng.randint(1, color_count) for _ in range(bead_count)]
    commands = random_commands(rng, bead_count, color_count, count)
    return case_text(bead_count, color_count, colors, commands)


def exhaustive_cases():
    bead_count = 4
    for mask in range(16):
        colors = [1 + ((mask >> bit) & 1) for bit in range(bead_count)]
        commands = [('C',), ('F',), ('R', 1), ('C',), ('S', 1, 2), ('C',), ('CS', 1, 4)]
        yield f"m{mask:02d}", case_text(bead_count, 2, colors, commands)


small_rng = random.Random(20261204)

suite = Suite("NCKLCE", oracle, ROOT, level=2,
              max_input_bytes=4500000, max_output_bytes=3500000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text(1, 1, [1], [('C',), ('F',), ('P', 1, 1, 1), ('CS', 1, 1), ('C',)]),
    case_text(2, 2, [1, 2], [('C',), ('F',), ('R', 1), ('C',), ('CS', 1, 2)]),
    case_text(3, 1, [1, 1, 1], [('C',), ('CS', 1, 2), ('P', 2, 2, 1), ('C',)]),
    case_text(4, 2, [1, 2, 1, 2], [('C',), ('S', 1, 2), ('C',), ('CS', 4, 1)]),
])
bead_max = MAX_BEADS
colors_random = [small_rng.randint(1, 10 ** 9) for _ in range(bead_max)]
parts_random = circular_parts(colors_random)
suite.add("03_boundary", "max_single",
          case_text(1, 10 ** 9, [10 ** 9], [('C',), ('CS', 1, 1)]))
suite.add("03_boundary", "max_beads",
          case_text(bead_max, 10 ** 9, colors_random, [('C',)]),
          expected=f"{parts_random}\n")
suite.add("03_boundary", "max_commands",
          case_text(2, 2, [1, 2], [('C',)] * 2000))
suite.add_many("04_structured", [
    case_text(20, 2, [1] * 20, [('C',), ('CS', 1, 20), ('P', 5, 15, 2), ('C',)]),
    case_text(20, 2, [1, 2] * 10, [('C',), ('CS', 1, 20), ('F',), ('C',)]),
    case_text(20, 3, [index % 3 + 1 for index in range(20)],
              [('C',), ('S', 1, 10), ('C',), ('CS', 10, 1)]),
    case_text(20, 2, [1] * 19 + [2], [('C',), ('R', 19), ('C',), ('CS', 2, 1)]),
    case_text(20, 2, [1] * 10 + [2] * 10, [('P', 11, 20, 1), ('C',), ('P', 1, 5, 2), ('C',)]),
])
suite.add("05_adversarial", "update_storm",
          case_text(2000, 3, [small_rng.randint(1, 3) for _ in range(2000)],
                    random_commands(small_rng, 2000, 3, 2000)))
suite.add("05_adversarial", "single_paints",
          case_text(2000, 2, [1] * 2000,
                    [('C',)] + [('P', index, index, 1 + index % 2)
                                for index in range(1, 2001)])
          )
suite.add("05_adversarial", "flip_paint",
          case_text(2000, 2, [1] * 2000,
                    [(command) for index in range(200)
                     for command in (('F',), ('P', 1, 2000, 2), ('R', 7), ('C',),
                                     ('P', 1000, 1999, 1), ('CS', 1, 2000))]))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full",
          case_text(bead_max, 10 ** 9, colors_random, [('C',)] * MAX_COMMANDS),
          expected="".join(f"{parts_random}\n" for _ in range(MAX_COMMANDS)))
colors_max_output = [index % 2 + 1 for index in range(bead_max)]
suite.add("09_max_output", "full",
          case_text(bead_max, 2, colors_max_output, [('C',)] * MAX_COMMANDS),
          expected="".join(f"{bead_max}\n" for _ in range(MAX_COMMANDS)))
suite.add_many("10_format", [
    case_text(5, 2, [1, 2, 1, 2, 1], [('C',)]).replace("\n", "\r\n"),
    "\n" + case_text(5, 2, [1, 2, 1, 2, 1], [('C',)]),
    case_text(5, 2, [1, 2, 1, 2, 1], [('C',)]).replace(" ", "\t"),
    case_text(5, 2, [1, 2, 1, 2, 1], [('C',)]).replace(" ", "  "),
    case_text(5, 2, [1, 2, 1, 2, 1], [('C',)]) + "\n",
])
state_colors = [1, 2, 3, 2, 1, 1, 2, 3]
state_commands = [('C',), ('R', 3), ('C',), ('F',), ('CS', 1, 8), ('P', 2, 7, 3), ('C',)]
suite.add("11_state", "repeat",
          case_text(8, 3, state_colors, state_commands * 8),
          expected=oracle(case_text(8, 3, state_colors, state_commands * 8)))
suite.add("11_state", "mixed",
          case_text(8, 3, state_colors,
                    state_commands + [('P', 1, 8, 1), ('C',)] + state_commands * 3))
suite.add("11_state", "blocks",
          case_text(8, 3, state_colors, (state_commands + [('P', 1, 8, 2), ('C',)]) * 5))
suite.add("12_numeric", "same_color",
          case_text(500000, 10 ** 9, [10 ** 9] * 500000, [('C',)]), expected="1\n")
suite.add("12_numeric", "all_one",
          case_text(500000, 1, [1] * 500000, [('C',), ('CS', 1, 500000)]),
          expected="1\n1\n")
suite.add("12_numeric", "one_outlier",
          case_text(500000, 2, [1] * 499999 + [2], [('C',), ('CS', 500000, 1)]),
          expected="2\n2\n")
suite.add("13_long_run", "full",
          case_text(bead_max, 2, [1] * bead_max,
                    repeated_commands(command_block(), MAX_COMMANDS)),
          expected="".join("2\n2\n2\n1\n1\n" for _ in range(MAX_COMMANDS // 10)))
suite.add("14_extreme", "full",
          case_text(bead_max, bead_max, list(range(1, bead_max + 1)),
                    [('C',)] * MAX_COMMANDS),
          expected="".join(f"{bead_max}\n" for _ in range(MAX_COMMANDS)))
suite.add_many("15_envelope", [
    "4\r\n2\r\n1 2 1 2\r\n2\r\nC\r\nCS 1 4",
    "\r\n\r\n4\t2\n1\t2\t1\t2\n1\nC\n",
    "004\n002\n0001 0002 0001 0002\n001\nC\n",
    "4 2\n1 2 1 2\n1\nC\n\n\n",
])
suite.add("17_memory", "full",
          case_text(bead_max, 2, [1] * bead_max, [('C',), ('CS', 1, bead_max)]),
          expected=f"1\n1\n")
suite.skip("16_recursion",
            "the segment tree is range-indexed and its depth is logarithmic, not shaped by the input")
suite.skip("18_precision",
            "all colors and counts are integers and the statement uses no floating-point arithmetic")
suite.skip("19_collision",
            "the statement has no hash container or string keys, only integer colors and positions")
suite.skip("20_heuristic_trap",
            "the part count is maintained exactly and the statement offers no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
