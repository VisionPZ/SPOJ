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

MAX_INPUT_TARGET = 1_000_000
MAX_OUTPUT_TARGET = 100_000


def all_bits(rows):
    return (1 << rows) - 1


def random_columns(rows, columns, rng, blue_chance=0.5):
    return [sum(1 << row for row in range(rows) if rng.random() < blue_chance)
            for _ in range(columns)]


def shuffled(values, rng):
    order = list(values)
    rng.shuffle(order)
    return order


def parse(source):
    words = source.split()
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
                    if words[position][0] in "Bb":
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


def candidate_possible(initial, final):
    if len(initial) != len(final):
        return False
    if not initial:
        return True
    target = sorted(final)
    anchor = initial[0]
    for candidate in final:
        mask = anchor ^ candidate
        if sorted(column ^ mask for column in initial) == target:
            return True
    return False


def oracle(source):
    answers = []
    for rows, initial, final in parse(source):
        answers.append("YES" if candidate_possible(initial, final) else "NO")
    return "\n".join(answers) + "\n"


def render(blocks, eol="\n", gap=" ", pad=""):
    lines = [str(len(blocks))]
    for rows, initial, final in blocks:
        columns = len(initial)
        lines.append(f"{rows} {columns}")
        for grid_index, grid in enumerate((initial, final)):
            for row in range(rows):
                cells = ["BLUE" if (grid[column] >> row) & 1 else "RED"
                         for column in range(columns)]
                lines.append(pad + gap.join(cells) + pad)
            if grid_index == 0:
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


def global_mask_block(rows, columns, rng):
    initial = random_columns(rows, columns, rng)
    mask = 0
    for row in range(rows):
        if row % 3 == 1:
            mask |= 1 << row
    order = shuffled(range(columns), rng)
    return (rows, initial, [initial[column] ^ mask for column in order])


def complement_each_column(rows, columns, rng):
    initial = random_columns(rows, columns, rng)
    final = [column ^ (all_bits(rows) if index % 2 else 0)
             for index, column in enumerate(initial)]
    return (rows, initial, final)


def random_case(rng, count):
    blocks = []
    for index in range(count):
        rows = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 17, 33, 64, 100])
        columns = rng.randint(1, 12)
        mode = rng.random()
        if mode < 0.40:
            blocks.append(global_mask_block(rows, columns, rng))
        elif mode < 0.65:
            blocks.append(complement_each_column(rows, columns, rng))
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


def max_input_case(rng, target_bytes):
    blocks = []
    for index in range(12):
        initial = random_columns(100, 100, rng)
        if index % 2 == 0:
            mask = rng.getrandbits(100)
            order = shuffled(range(100), rng)
            blocks.append((100, initial, [initial[column] ^ mask for column in order]))
        else:
            blocks.append((100, initial, random_columns(100, 100, rng)))
    text = render(blocks)
    while len(text) < target_bytes:
        initial = random_columns(100, 100, rng)
        blocks.append((100, initial, random_columns(100, 100, rng)))
        text = render(blocks)
    return text


def max_output_case(block_count):
    blocks = [(1, [1], [0]) for _ in range(block_count)]
    return render(blocks)


def long_run_case(rng):
    blocks = []
    for index in range(18):
        mask = rng.getrandbits(100)
        initial = random_columns(100, 100, rng)
        order = shuffled(range(100), rng)
        blocks.append((100, initial, [initial[column] ^ mask for column in order]))
    return render(blocks)


def extreme_case(rng):
    full_mask = all_bits(100)
    blocks = [
        (100, [full_mask] * 100, [0] * 100),
        (100, [0] * 100, [full_mask] * 100),
        (100, [full_mask] * 100, [full_mask] * 100),
        (100, [full_mask if column % 2 == 0 else 0 for column in range(100)],
         [0 if column % 2 == 0 else full_mask for column in range(100)]),
        (100, [full_mask if row % 2 == 0 else 0 for row in range(100)],
         [0 if row % 2 == 0 else full_mask for row in range(100)]),
        (100, [1 << 99] * 100, [0] * 99 + [1 << 99]),
        global_mask_block(100, 100, rng),
        (100, random_columns(100, 100, rng), random_columns(100, 100, rng)),
    ]
    return render(blocks)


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
for _ in range(300):
    cross_rows = cross_rng.randint(1, 9)
    cross_columns = cross_rng.randint(1, 6)
    cross_initial = random_columns(cross_rows, cross_columns, cross_rng)
    cross_final = random_columns(cross_rows, cross_columns, cross_rng)
    assert candidate_possible(cross_initial, cross_final) == \
        brute_possible(cross_rows, cross_initial, cross_final)

for _ in range(150):
    cross_rows = cross_rng.randint(1, 9)
    cross_columns = cross_rng.randint(1, 6)
    cross_initial = random_columns(cross_rows, cross_columns, cross_rng)
    cross_mask = cross_rng.getrandbits(cross_rows) if cross_rng.random() < 0.6 else 0
    cross_final = [column ^ cross_mask for column in cross_initial]
    if cross_rng.random() < 0.5:
        cross_rng.shuffle(cross_final)
    assert candidate_possible(cross_initial, cross_final)
    assert brute_possible(cross_rows, cross_initial, cross_final)

old_bug_yes = (2, [0b00, 0b11], [0b01, 0b10])
old_bug_no = (2, [0b00, 0b01], [0b00, 0b10])
assert candidate_possible(old_bug_yes[1], old_bug_yes[2])
assert not candidate_possible(old_bug_no[1], old_bug_no[2])
assert brute_possible(2, old_bug_yes[1], old_bug_yes[2])
assert not brute_possible(2, old_bug_no[1], old_bug_no[2])

suite = Suite("PUZZLE2", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_TARGET,
              max_output_bytes=MAX_OUTPUT_TARGET)


def add_cases(class_name, items):
    for label, text in items:
        suite.add(class_name, label, text)


suite.sample(SAMPLE)

add_cases("02_tiny", [
    ("single_red", render([(1, [0], [0])])),
    ("single_blue", render([(1, [0], [1])])),
    ("pair_one_blue", render([(1, [0, 0], [0, 1])])),
    ("pair_swap", render([(1, [0, 1], [1, 0])])),
    ("pair_complement", render([(1, [0, 0], [1, 1])])),
    ("two_rows_one_column", render([(2, [0], [1])])),
    ("two_rows_all_blue", render([(2, [0, 0], [all_bits(2), all_bits(2)])])),
    ("three_rows_mixed", render([(3, [0b000, 0b111, 0b010], [0b111, 0b000, 0b101])])),
])

add_cases("03_boundary", [
    ("rows100_one_column", render([(100, [0], [0])])),
    ("rows100_all_blue", render([(100, [all_bits(100)], [0])])),
    ("one_row_columns100", render([(1, [0] * 100, [1] * 100)])),
    ("all_blue_vs_red", render([(100, [all_bits(100)] * 100, [0] * 100)])),
    ("last_column_single", render([(100, [0] * 100, [1] + [0] * 99)])),
    ("high_word_column", render([(100, [0] * 100, [all_bits(100)] * 99 + [1 << 64])])),
    ("top_bit_only", render([(100, [0] * 100, [0] * 99 + [1])])),
    ("rows100_columns100", render([(100, random_columns(100, 100, random.Random(1)),
                                    random_columns(100, 100, random.Random(2)))])),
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
cluster_structured = [[0, 0b0011, 0b1100, 0b1111][column % 4]
                      for column in range(structured_columns)]
structured_rng = random.Random(20260404)
add_cases("04_structured", [
    ("uniform_shift", render([(structured_rows, all_blue_structured, all_red_structured)])),
    ("checker_permuted", render([(structured_rows, checker_structured,
                                  shuffled(checker_structured, structured_rng))])),
    ("stripes_complement", render([(structured_rows, stripe_structured,
                                    [column ^ all_bits(structured_rows)
                                     for column in stripe_structured])])),
    ("repeated_column_pair", render([(structured_rows,
                                      [checker_structured[0]] * structured_columns,
                                      [checker_structured[0] ^ all_bits(structured_rows)]
                                      * structured_columns)])),
    ("cluster_permuted", render([(structured_rows, cluster_structured,
                                  shuffled(cluster_structured, structured_rng))])),
    ("cluster_masked", render([(structured_rows, cluster_structured,
                                [column ^ 0b1010 for column in cluster_structured])])),
    ("all_red_extra_bit", render([(structured_rows, all_red_structured,
                                   [0] * (structured_columns - 1) + [1])])),
    ("all_red_high_bit", render([(structured_rows, all_red_structured,
                                  [1 << (structured_rows - 1)]
                                  + [0] * (structured_columns - 1))])),
])

adversarial_rng = random.Random(20260505)
adversarial_blocks = [
    old_bug_yes,
    old_bug_no,
    (3, [0b000, 0b011, 0b101], [0b010, 0b100, 0b111]),
    complement_each_column(100, 100, adversarial_rng),
    global_mask_block(100, 100, adversarial_rng),
    complement_each_column(64, 64, adversarial_rng),
    global_mask_block(64, 64, adversarial_rng),
    complement_each_column(17, 33, adversarial_rng),
    global_mask_block(17, 33, adversarial_rng),
]
suite.add("05_adversarial", "mixed", render(adversarial_blocks))

suite.random_cases(random_case, seeds=32, per_seed=60)
suite.exhaustive_cases(lambda: [("all_pairs_2x2", exhaustive_two_by_two()),
                                ("all_pairs_1x3", exhaustive_one_by_three())])
suite.add("08_max_input", "blocks", max_input_case(random.Random(20260808),
                                                   MAX_INPUT_TARGET))
suite.add("09_max_output", "lines", max_output_case(MAX_OUTPUT_TARGET // 4))

format_blocks = [(2, [0b01, 0b10], [0b10, 0b01]),
                 (1, [0], [1]),
                 (3, [0b101, 0b010], [0b010, 0b101])]
add_cases("10_format", [
    ("crlf", render(format_blocks, eol="\r\n")),
    ("double_spaces", render(format_blocks, gap="  ", pad=" ")),
    ("loose_blank_lines", render_loose(format_blocks)),
    ("mixed_padding", render(format_blocks, gap="\t", pad="  ")),
])

state_yes = (2, [0b01, 0b10], [0b10, 0b01])
state_no = (2, [0b01, 0b00], [0b01, 0b11])
state_rng = random.Random(20261111)
state_large = global_mask_block(100, 100, state_rng)
state_small = (1, [0], [1])
state_stripe = (5, [0b10101, 0b01010], [0b01010, 0b10101])
add_cases("11_state", [
    ("repeat_yes", render([state_yes] * 40)),
    ("alternating", render([state_yes, state_no] * 20)),
    ("mixed_sizes", render([state_large, state_small, state_stripe, state_no] * 5)),
])

full_100 = all_bits(100)
add_cases("12_numeric", [
    ("full_vs_empty", render([(100, [full_100] * 8, [0] * 8)])),
    ("word_boundary", render([(100, [1 << 63, 0], [1 << 64, 0])])),
    ("low_word_top", render([(100, [1 << 63], [0])])),
    ("high_word_bottom", render([(100, [1 << 64], [0])])),
    ("rows64_edge", render([(64, [1 << 63], [0])])),
    ("rows65_edge", render([(65, [1 << 64], [0])])),
    ("all_columns_full", render([(100, [0] * 100, [full_100] * 100)])),
    ("alternating_full", render([(100, [full_100, 0, full_100, 0],
                                  [0, full_100, 0, full_100])])),
])

suite.add("13_long_run", "max_grid_repeated",
          long_run_case(random.Random(20261313)))
suite.add("14_extreme", "combined_maxima", extreme_case(random.Random(20261414)))

envelope_blocks = [(3, [0b101, 0b010], [0b010, 0b101]),
                   (2, [0b01, 0b10], [0b10, 0b01])]
envelope_base = render(envelope_blocks)
suite.add("15_envelope", "no_newline", envelope_base.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf", envelope_base.replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n2 2\n\tBLUE\tRED\n\tRED\tBLUE\n\n\tBLUE\tRED\n\tRED\tBLUE\n",
          raw=True)
suite.add("15_envelope", "leading_zeros", "001\n002 002\nBLUE RED\nRED BLUE\n\nRED BLUE\nBLUE RED\n",
          raw=True)
suite.add("15_envelope", "padded_loose", render_loose(envelope_blocks), raw=True)

clustered_rows = 64
clustered_columns = 40
suite.add("19_collision", "duplicate_columns",
          render([(clustered_rows, [0b1010] * clustered_columns,
                   [0b1010] * clustered_columns)]))
single_bit_columns = [1 << row for row in range(clustered_rows)]
suite.add("19_collision", "single_bit_cluster",
          render([(clustered_rows, single_bit_columns,
                   shuffled(single_bit_columns, random.Random(1919)))]))
suite.add("19_collision", "near_duplicate_keys",
          render([(clustered_rows,
                   [0b0, 0b1, 0b10, 0b11] * (clustered_columns // 4),
                   [0b1, 0b0, 0b11, 0b10] * (clustered_columns // 4))]))

suite.add("20_heuristic_trap", "independent_complement_yes",
          render([old_bug_yes]))
suite.add("20_heuristic_trap", "independent_complement_no",
          render([old_bug_no]))
suite.add("20_heuristic_trap", "sorted_canonical_pair",
          render([(2, [0b00, 0b11], [0b10, 0b01])]))

suite.skip("16_recursion", "Grid scanning is a pair of nested loops over rows and columns, so no recursion exists.")
suite.skip("17_memory", "The statement caps rows and columns at 100, so the largest grid is 10000 pebbles and memory stays small.")
suite.skip("18_precision", "The statement has two colors and integer bounds only, so no floating point value ever appears.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
