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

BRUTE_ROW_LIMIT = 10


def all_bits(rows):
    return (1 << rows) - 1


def random_columns(rows, columns, rng, blue_chance=0.5):
    return [sum(1 << row for row in range(rows) if rng.random() < blue_chance)
            for _ in range(columns)]


def shuffled(columns, rng):
    order = list(columns)
    rng.shuffle(order)
    return order


def parse(text):
    words = text.split()
    position = 0
    block_count = int(words[position])
    position += 1
    blocks = []
    for _ in range(block_count):
        rows = int(words[position])
        columns = int(words[position + 1])
        position += 2
        grids = []
        for _ in range(2):
            column_bits = [0] * columns
            for row in range(rows):
                for column in range(columns):
                    if words[position] == "BLUE":
                        column_bits[column] |= 1 << row
                    position += 1
            grids.append(column_bits)
        blocks.append((rows, grids[0], grids[1]))
    return blocks


def brute_possible(rows, initial, final):
    target = sorted(final)
    for mask in range(1 << rows):
        if sorted(column ^ mask for column in initial) == target:
            return True
    return False


def canonical_keys(columns):
    return frozenset(tuple(sorted(column ^ base for column in columns))
                     for base in columns)


def canonical_possible(initial, final):
    return canonical_keys(initial) == canonical_keys(final)


def block_possible(rows, initial, final):
    if rows <= BRUTE_ROW_LIMIT:
        return brute_possible(rows, initial, final)
    return canonical_possible(initial, final)


def oracle(text):
    answers = []
    for rows, initial, final in parse(text):
        answers.append("YES" if block_possible(rows, initial, final) else "NO")
    return "\n".join(answers) + "\n"


def render(blocks, eol="\n", gap=" ", pad=""):
    lines = [str(len(blocks))]
    for rows, initial, final in blocks:
        columns = len(initial)
        lines.append(f"{rows} {columns}")
        for grid in (initial, final):
            for row in range(rows):
                cells = ["BLUE" if (grid[column] >> row) & 1 else "RED"
                         for column in range(columns)]
                lines.append(pad + gap.join(cells) + pad)
            if grid is initial:
                lines.append("")
    return eol.join(lines) + eol


def render_loose(blocks, eol="\n"):
    lines = [str(len(blocks)), ""]
    for rows, initial, final in blocks:
        columns = len(initial)
        lines.append(f"{rows} {columns}")
        for grid in (initial, final):
            for row in range(rows):
                cells = ["BLUE" if (grid[column] >> row) & 1 else "RED"
                         for column in range(columns)]
                lines.append("  " + "   ".join(cells) + " ")
            lines.append("")
        lines.append("")
    return eol.join(lines) + eol


SAMPLE = """2
3 4
BLUE RED BLUE RED
RED BLUE BLUE RED
BLUE BLUE BLUE BLUE

BLUE RED BLUE RED
RED RED BLUE BLUE
BLUE BLUE BLUE BLUE
2 2
BLUE BLUE
BLUE RED

RED RED
RED RED
"""
SAMPLE_OUT = """YES
NO
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle(render([(1, [0], [1])])) == "YES\n"
assert oracle(render([(2, [0], [0b01])])) == "YES\n"
assert oracle(render([(2, [0b01, 0b00], [0b01, 0b11])])) == "NO\n"

cross_rng = random.Random(20261203)
for _ in range(400):
    cross_rows = cross_rng.randint(1, 9)
    cross_columns = cross_rng.randint(1, 6)
    cross_initial = random_columns(cross_rows, cross_columns, cross_rng)
    cross_mask = cross_rng.getrandbits(cross_rows) if cross_rng.random() < 0.6 else 0
    cross_final = [column ^ cross_mask for column in cross_initial]
    if cross_rng.random() < 0.5:
        cross_rng.shuffle(cross_final)
    assert brute_possible(cross_rows, cross_initial, cross_final) == \
        canonical_possible(cross_initial, cross_final)


def complement_each_column(rows, columns, rng):
    initial = random_columns(rows, columns, rng)
    final = [column ^ (all_bits(rows) if index % 2 else 0)
             for index, column in enumerate(initial)]
    return (rows, initial, final)


def global_mask_block(rows, columns, rng):
    initial = random_columns(rows, columns, rng)
    mask = 0
    for row in range(rows):
        if row % 3 == 1:
            mask |= 1 << row
    return (rows, initial, [initial[index] ^ mask
                            for index in shuffled(range(columns), rng)])


def random_case(rng, count):
    blocks = []
    for index in range(count):
        rows = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 17, 33, 64])
        columns = rng.randint(1, 10)
        mode = rng.random()
        if mode < 0.40:
            mask = rng.getrandbits(rows)
            initial = random_columns(rows, columns, rng)
            order = list(range(columns))
            rng.shuffle(order)
            blocks.append((rows, initial, [initial[index] ^ mask for index in order]))
        elif mode < 0.70:
            initial = random_columns(rows, columns, rng)
            blocks.append((rows, initial,
                           [column ^ (all_bits(rows) if rng.random() < 0.5 else 0)
                            for column in initial]))
        else:
            blocks.append((rows, random_columns(rows, columns, rng),
                           random_columns(rows, columns, rng)))
    return render(blocks)


def exhaustive_two_by_two():
    grids = [[bits & 3, (bits >> 2) & 3] for bits in range(16)]
    return render([(2, left, right) for left in grids for right in grids])


def exhaustive_one_by_three():
    blocks = []
    for left in range(8):
        for right in range(8):
            blocks.append((1, [(left >> column) & 1 for column in range(3)],
                           [(right >> column) & 1 for column in range(3)]))
    return render(blocks)


def max_input_case(rng):
    blocks = []
    for index in range(20):
        rows = 100
        columns = 100
        initial = random_columns(rows, columns, rng)
        if index % 2 == 0:
            mask = rng.getrandbits(rows)
            order = list(range(columns))
            rng.shuffle(order)
            blocks.append((rows, initial, [initial[column] ^ mask for column in order]))
        else:
            blocks.append((rows, initial, random_columns(rows, columns, rng)))
    return render(blocks)


def max_output_case(rng):
    blocks = []
    for index in range(500):
        rows = (1, 2, 5)[index % 3]
        columns = (1, 2)[index % 2]
        initial = random_columns(rows, columns, rng)
        if index % 4 == 0:
            final = [column ^ rng.getrandbits(rows) for column in initial]
        else:
            final = list(initial)
        blocks.append((rows, initial, final))
    return render(blocks)


suite = Suite("PUZZLE2", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([(1, [0], [0])]),
    render([(1, [0], [1])]),
    render([(1, [0, 0], [0, 1])]),
    render([(1, [0, 1], [1, 0])]),
    render([(1, [0, 0], [1, 1])]),
    render([(2, [0], [1])]),
    render([(2, [0, 0], [all_bits(2), all_bits(2)])]),
    render([(3, [0b000, 0b111, 0b010], [0b111, 0b000, 0b101])]),
])

suite.add_many("03_boundary", [
    render([(100, [0], [0])]),
    render([(100, [all_bits(100)], [0])]),
    render([(1, [0] * 100, [1] * 100)]),
    render([(100, [all_bits(100)] * 100, [0] * 100)]),
    render([(100, [0] * 100, [1] + [0] * 99)]),
    render([(100, [0] * 100, [0] * 99 + [all_bits(100)])]),
    render([(100, [0] * 100, [0] * 99 + [1])]),
])

structured_rows = 37
structured_columns = 23
all_blue_structured = [all_bits(structured_rows)] * structured_columns
all_red_structured = [0] * structured_columns
checker_structured = [sum(1 << row for row in range(structured_rows)
                          if (row + column) % 2 == 0)
                      for column in range(structured_columns)]
stripe_structured = [all_bits(structured_rows) if column % 2 == 0 else 0
                     for column in range(structured_columns)]
cluster_structured = [[0, 0b0011, 0b1100, 0b1111][column % 4] for column in range(structured_columns)]
structured_rng = random.Random(20260404)
suite.add_many("04_structured", [
    render([(structured_rows, all_blue_structured, all_red_structured)]),
    render([(structured_rows, checker_structured, shuffled(checker_structured, structured_rng))]),
    render([(structured_rows, stripe_structured, [column ^ all_bits(structured_rows)
                                                  for column in stripe_structured])]),
    render([(structured_rows, [checker_structured[0]] * structured_columns,
             [checker_structured[0] ^ all_bits(structured_rows)] * structured_columns)]),
    render([(structured_rows, cluster_structured,
             shuffled(cluster_structured, structured_rng))]),
    render([(structured_rows, cluster_structured,
             [column ^ 0b1010 for column in cluster_structured])]),
    render([(structured_rows, all_red_structured,
             [0] * (structured_columns - 1) + [1])]),
    render([(structured_rows, all_red_structured,
             [1 << structured_rows] + [0] * (structured_columns - 1))]),
])

adversarial_rng = random.Random(20260505)
adversarial_blocks = [
    (2, [0b01, 0b00], [0b01, 0b11]),
    (2, [0], [0b01]),
    complement_each_column(100, 100, adversarial_rng),
    global_mask_block(100, 100, adversarial_rng),
    complement_each_column(64, 64, adversarial_rng),
    global_mask_block(64, 64, adversarial_rng),
    complement_each_column(17, 33, adversarial_rng),
    global_mask_block(17, 33, adversarial_rng),
]
assert oracle(render([adversarial_blocks[0]])) == "NO\n"
assert oracle(render([adversarial_blocks[1]])) == "YES\n"
assert oracle(render([adversarial_blocks[2]])) == "NO\n"
assert oracle(render([adversarial_blocks[3]])) == "YES\n"
assert oracle(render([adversarial_blocks[4]])) == "NO\n"
assert oracle(render([adversarial_blocks[5]])) == "YES\n"
suite.add("05_adversarial", "mixed", render(adversarial_blocks))

suite.random_cases(random_case, seeds=16, per_seed=50)
suite.exhaustive_cases(lambda: [("pairs2x2", exhaustive_two_by_two()),
                                ("pairs1x3", exhaustive_one_by_three())])
suite.add("08_max_input", "blocks", max_input_case(random.Random(20260808)))
suite.add("09_max_output", "lines", max_output_case(random.Random(20260909)))

format_blocks = [(2, [0b01, 0b10], [0b10, 0b01]),
                 (1, [0], [1]),
                 (3, [0b101, 0b010], [0b010, 0b101])]
suite.add_many("10_format", [
    render(format_blocks, eol="\r\n"),
    render(format_blocks, gap="  ", pad=" "),
    render_loose(format_blocks),
])

state_yes = (2, [0b01, 0b10], [0b10, 0b01])
state_no = (2, [0b01, 0b00], [0b01, 0b11])
state_rng = random.Random(20261111)
state_large = global_mask_block(100, 100, state_rng)
state_small = (1, [0], [1])
state_stripe = (5, [0b10101, 0b01010], [0b01010, 0b10101])
suite.add_many("11_state", [
    render([state_yes] * 40),
    render([state_yes, state_no] * 20),
    render([state_large, state_small, state_stripe, state_no] * 5),
])

full_100 = all_bits(100)
suite.add_many("12_numeric", [
    render([(100, [full_100] * 8, [0] * 8)]),
    render([(100, [1 << 63, 0], [1 << 64, 0])]),
    render([(100, [1 << 63], [0])]),
    render([(100, [1 << 64], [0])]),
    render([(64, [1 << 63], [0])]),
    render([(65, [1 << 64], [0])]),
    render([(100, [0] * 100, [full_100] * 100)]),
    render([(100, [full_100, 0, full_100, 0], [0, full_100, 0, full_100])]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
