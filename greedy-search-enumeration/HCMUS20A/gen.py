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

MAX_SCHOOLS = 100000
MAX_HAPPINESS = 100000
MIN_HAPPINESS = -100000
MAX_INPUT_BYTES = 1488896
MAX_OUTPUT_BYTES = 12
NEGATIVE_INFINITY = -(1 << 62)

SAMPLE = """6
BWBBBW
6 0 3 -2 100 5
1 2 2 4 4
"""


def parse(text):
    tokens = text.split()
    school_count = int(tokens[0])
    colors = tokens[1]
    happiness = [int(value) for value in tokens[2:2 + school_count]]
    parents = [int(value) for value in tokens[2 + school_count:2 + 2 * school_count - 1]]
    return school_count, colors, happiness, parents


def solve(school_count, colors, happiness, parents):
    color_sign = [1 if color == "B" else -1 for color in colors]
    children = [[] for _ in range(school_count + 1)]
    for child_school in range(2, school_count + 1):
        children[parents[child_school - 2]].append(child_school)

    prefix_sign = [0] * (school_count + 1)
    prefix_weight = [0] * (school_count + 1)
    prefix_sign[1] = color_sign[0]
    prefix_weight[1] = happiness[0]
    visit_order = []
    pending = [1]
    while pending:
        current_school = pending.pop()
        visit_order.append(current_school)
        for child_school in children[current_school]:
            prefix_sign[child_school] = prefix_sign[current_school] + color_sign[child_school - 1]
            prefix_weight[child_school] = prefix_weight[current_school] + happiness[child_school - 1]
            pending.append(child_school)

    balance_tables = [None] * (school_count + 1)
    best_answer = NEGATIVE_INFINITY
    for current_school in reversed(visit_order):
        child_list = children[current_school]
        heavy_child = -1
        heavy_size = -1
        for child_school in child_list:
            table_size = len(balance_tables[child_school])
            if table_size > heavy_size:
                heavy_size = table_size
                heavy_child = child_school
        if heavy_child >= 0:
            table = balance_tables[heavy_child]
            balance_tables[heavy_child] = None
        else:
            table = {}
        own_needed = prefix_sign[current_school] - color_sign[current_school - 1]
        partner_weight = table.get(own_needed)
        if partner_weight is not None:
            candidate = partner_weight - prefix_weight[current_school] + happiness[current_school - 1]
            if candidate > best_answer:
                best_answer = candidate
        existing = table.get(prefix_sign[current_school])
        if existing is None or prefix_weight[current_school] > existing:
            table[prefix_sign[current_school]] = prefix_weight[current_school]
        target_sign = 2 * prefix_sign[current_school] - color_sign[current_school - 1]
        base_weight = 2 * prefix_weight[current_school] - happiness[current_school - 1]
        for child_school in child_list:
            if child_school == heavy_child:
                continue
            incoming = balance_tables[child_school]
            balance_tables[child_school] = None
            for key, value in incoming.items():
                partner_weight = table.get(target_sign - key)
                if partner_weight is not None:
                    candidate = value + partner_weight - base_weight
                    if candidate > best_answer:
                        best_answer = candidate
            for key, value in incoming.items():
                existing = table.get(key)
                if existing is None or value > existing:
                    table[key] = value
        balance_tables[current_school] = table
    return best_answer


def oracle(text):
    school_count, colors, happiness, parents = parse(text)
    return str(solve(school_count, colors, happiness, parents)) + "\n"


def brute(text):
    school_count, colors, happiness, parents = parse(text)
    color_sign = [1 if color == "B" else -1 for color in colors]
    adjacency = [[] for _ in range(school_count + 1)]
    for child_school in range(2, school_count + 1):
        parent_school = parents[child_school - 2]
        adjacency[child_school].append(parent_school)
        adjacency[parent_school].append(child_school)
    best_answer = None
    for first_school in range(1, school_count + 1):
        for second_school in range(first_school + 1, school_count + 1):
            previous = [0] * (school_count + 1)
            previous[first_school] = -1
            pending = [first_school]
            while pending:
                current_school = pending.pop()
                if current_school == second_school:
                    break
                for neighbor_school in adjacency[current_school]:
                    if previous[neighbor_school] == 0:
                        previous[neighbor_school] = current_school
                        pending.append(neighbor_school)
            path = []
            current_school = second_school
            while current_school != -1:
                path.append(current_school)
                current_school = previous[current_school]
            if sum(color_sign[school - 1] for school in path) != 0:
                continue
            total = sum(happiness[school - 1] for school in path)
            if best_answer is None or total > best_answer:
                best_answer = total
    return best_answer


def tree_text(colors, happiness, parents):
    return (str(len(colors)) + "\n" + colors + "\n"
            + " ".join(str(value) for value in happiness) + "\n"
            + " ".join(str(value) for value in parents) + "\n")


def chain_parents(school_count):
    return [school - 1 for school in range(2, school_count + 1)]


def star_parents(school_count):
    return [1] * (school_count - 1)


def binary_parents(school_count):
    return [school // 2 for school in range(2, school_count + 1)]


def caterpillar_parents(school_count):
    spine_count = school_count // 2
    parents = []
    for school in range(2, spine_count + 1):
        parents.append(school - 1)
    for leaf in range(spine_count + 1, school_count + 1):
        parents.append(leaf - spine_count)
    return parents


def random_parents(rng, school_count):
    randint = rng.randint
    return [randint(1, school - 1) for school in range(2, school_count + 1)]


def random_colors(rng, school_count):
    colors = "".join(rng.choices("BW", k=school_count))
    if "B" not in colors:
        colors = "B" + colors[1:]
    elif "W" not in colors:
        colors = "W" + colors[1:]
    return colors


def alternating_colors(school_count, first="B"):
    second = "W" if first == "B" else "B"
    return "".join(first if index % 2 == 0 else second for index in range(school_count))


def assert_known_values():
    assert oracle(SAMPLE) == "9\n"
    assert oracle("2\nBW\n5 -2\n1\n") == "3\n"
    assert oracle("3\nBWB\n10 -5 7\n1 1\n") == "5\n"
    assert oracle("4\nBWWB\n-5 10 20 -1\n1 2 3\n") == "24\n"
    crossing = random.Random(4242)
    for _ in range(200):
        school_count = crossing.randint(2, 10)
        colors = random_colors(crossing, school_count)
        happiness = [crossing.randint(-15, 15) for _ in range(school_count)]
        parents = random_parents(crossing, school_count)
        text = tree_text(colors, happiness, parents)
        assert int(oracle(text)) == brute(text), text


assert_known_values()

suite = Suite("HCMUS20A", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)


def add_arrays(cls, label, colors, happiness, parents):
    text = tree_text(colors, happiness, parents)
    expected = str(solve(len(colors), colors, happiness, parents)) + "\n"
    suite.add(cls, label, text, expected=expected)


suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    tree_text("BW", [5, -2], [1]),
    tree_text("WB", [0, 0], [1]),
    tree_text("BWB", [7, -3, 4], [1, 2]),
    tree_text("BWW", [7, -3, 4], [1, 1]),
    tree_text("BBWW", [-1, -2, -3, -4], [1, 2, 3]),
    tree_text("BWBW", [100, -100, 100, -100], [1, 1, 1]),
])
suite.add_many("03_boundary", [
    tree_text("BW", [MAX_HAPPINESS, MAX_HAPPINESS], [1]),
    tree_text("WB", [MIN_HAPPINESS, MIN_HAPPINESS], [1]),
    tree_text("BWB", [MAX_HAPPINESS, MIN_HAPPINESS, MAX_HAPPINESS], [1, 2]),
    tree_text("BWB", [MIN_HAPPINESS, MAX_HAPPINESS, MIN_HAPPINESS], [1, 1]),
    tree_text("BBWW", [0, 0, 0, 0], [1, 1, 2]),
    tree_text("BWWB", [MAX_HAPPINESS, MAX_HAPPINESS, MIN_HAPPINESS, MIN_HAPPINESS], [1, 2, 3]),
])
suite.add_many("04_structured", [
    tree_text(alternating_colors(3000), [3] * 3000, chain_parents(3000)),
    tree_text(alternating_colors(3000), [3] * 3000, star_parents(3000)),
    tree_text(alternating_colors(3000), [3] * 3000, binary_parents(3000)),
    tree_text("B" * 1500 + "W" * 1500, [5] * 3000, chain_parents(3000)),
    tree_text("BW" * 1500, [index - 1500 for index in range(3000)], chain_parents(3000)),
    tree_text("W" * 3000 + "B", [-7] * 3001, binary_parents(3001)),
])

adversarial_rng = random.Random(77)
add_arrays("05_adversarial", "binary_max",
           random_colors(adversarial_rng, MAX_SCHOOLS),
           [adversarial_rng.randint(MIN_HAPPINESS, MAX_HAPPINESS) for _ in range(MAX_SCHOOLS)],
           binary_parents(MAX_SCHOOLS))


def random_block(rng, item_count):
    school_count = rng.randint(2, item_count + 2)
    colors = random_colors(rng, school_count)
    happiness = [rng.randint(MIN_HAPPINESS, MAX_HAPPINESS) for _ in range(school_count)]
    parents = random_parents(rng, school_count)
    return tree_text(colors, happiness, parents)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    palette = [4, -3, 2, -1]
    for school_count in range(2, 5):
        happiness = palette[:school_count]
        shape_count = 1
        for school in range(2, school_count + 1):
            shape_count *= school - 1
        for coloring in range(1, (1 << school_count) - 1):
            colors = "".join("B" if (coloring >> bit) & 1 else "W"
                             for bit in range(school_count))
            for shape in range(shape_count):
                value = shape
                parents = []
                for school in range(2, school_count + 1):
                    parents.append(1 + value % (school - 1))
                    value //= school - 1
                yield (f"n{school_count}_c{coloring}_s{shape}",
                       tree_text(colors, happiness, parents))


suite.exhaustive_cases(exhaustive_cases)

add_arrays("08_max_input", "chain_negative_bytes",
           alternating_colors(MAX_SCHOOLS),
           [MIN_HAPPINESS] * MAX_SCHOOLS,
           chain_parents(MAX_SCHOOLS))
add_arrays("09_max_output", "chain_maximum_sum",
           alternating_colors(MAX_SCHOOLS),
           [MAX_HAPPINESS] * MAX_SCHOOLS,
           chain_parents(MAX_SCHOOLS))

format_base = tree_text("BWBW", [1, -2, 3, -4], [1, 2, 3])
suite.add_many("10_format", [
    format_base.replace("\n", "\r\n"),
    "\n" + format_base,
    "  4  \nBWBW\n1  -2   3 -4\n1 2 3\n",
    "\n\n4\nBWBW\n1 -2 3 -4\n\n1 2 3\n\n",
    format_base.replace("\n", "\t\n"),
])

state_rng = random.Random(5150)
state_block_colors = random_colors(state_rng, 40)
state_block_happiness = [state_rng.randint(-50, 50) for _ in range(40)]
state_block_parent = [-1] + [index - 1 for index in range(1, 40)]
other_block_colors = random_colors(state_rng, 30)
other_block_happiness = [state_rng.randint(-50, 50) for _ in range(30)]
other_block_parent = [-1] + [index // 2 for index in range(1, 30)]


def repeated_segments(segments):
    colors = []
    happiness = []
    parents = []
    next_school = 2
    for block_colors, block_happiness, block_parent, copies in segments:
        for _ in range(copies):
            base = next_school
            for index in range(len(block_colors)):
                colors.append(block_colors[index])
                happiness.append(block_happiness[index])
                parents.append(1 if block_parent[index] < 0 else base + block_parent[index])
                next_school += 1
    return tree_text("".join(colors), happiness, parents)


suite.add_many("11_state", [
    repeated_segments([(state_block_colors, state_block_happiness, state_block_parent, 1200)]),
    repeated_segments([(state_block_colors, state_block_happiness, state_block_parent, 700),
                       (other_block_colors, other_block_happiness, other_block_parent, 700)]),
    repeated_segments([(state_block_colors[:20], state_block_happiness[:20],
                        [-1] + [index - 1 for index in range(1, 20)], 50)]),
])

add_arrays("12_numeric", "chain_shifted_parity",
           alternating_colors(30000, "W"),
           [MAX_HAPPINESS] * 30000,
           chain_parents(30000))
add_arrays("12_numeric", "star_negative_zero",
           alternating_colors(20000),
           [MIN_HAPPINESS] * 20000,
           star_parents(20000))
suite.add_many("12_numeric", [
    tree_text("BW", [MAX_HAPPINESS, MIN_HAPPINESS], [1]),
    tree_text("BWWBB", [MAX_HAPPINESS, MIN_HAPPINESS, MAX_HAPPINESS,
                        MIN_HAPPINESS, MAX_HAPPINESS], [1, 2, 3, 4]),
])

add_arrays("13_long_run", "caterpillar_repeat",
           random_colors(random.Random(606), MAX_SCHOOLS),
           [MAX_HAPPINESS if index % 2 == 0 else MIN_HAPPINESS for index in range(MAX_SCHOOLS)],
           caterpillar_parents(MAX_SCHOOLS))
add_arrays("14_extreme", "chain_block_colors",
           "B" * (MAX_SCHOOLS // 2) + "W" * (MAX_SCHOOLS // 2),
           [MAX_HAPPINESS] * MAX_SCHOOLS,
           chain_parents(MAX_SCHOOLS))

envelope_colors = random_colors(random.Random(909), 30000)
envelope_happiness = [MAX_HAPPINESS if index % 3 else MIN_HAPPINESS for index in range(30000)]
envelope_parents = binary_parents(30000)
envelope_case = tree_text(envelope_colors, envelope_happiness, envelope_parents)
suite.add("15_envelope", "no_trailing_newline", envelope_case.rstrip("\n"), raw=True)
suite.add_many("15_envelope", [
    tree_text(alternating_colors(5000), [7] * 5000, binary_parents(5000)).replace("\n", "\r\n"),
    "0006\nBWBBBW\n0006 0 0003 -002 100 0005\n001 2 2 4 4\n",
    "\n\n\n6\n\nBWBBBW\n\n6\t0\t3\t-200\t100\t5\n\n1 2 2 4 4\n\n\n",
    "4\nBWBW  \n1 -2 3 -4   \n1 2 3   \n",
])

add_arrays("16_recursion", "deep_chain",
           "B" * (MAX_SCHOOLS - 1) + "W",
           [MAX_HAPPINESS if index % 4 else MIN_HAPPINESS for index in range(MAX_SCHOOLS)],
           chain_parents(MAX_SCHOOLS))
add_arrays("17_memory", "star_maximum",
           alternating_colors(MAX_SCHOOLS),
           [MAX_HAPPINESS] * MAX_SCHOOLS,
           star_parents(MAX_SCHOOLS))

suite.skip("18_precision",
           "every happiness value and answer is an exact integer sum, so the statement has no rounding boundary")
suite.skip("19_collision",
           "the balance table is a plain integer-indexed array, so the statement has no hash keys to collide")

suite.add_many("20_heuristic_trap", [
    tree_text("BWWB", [0, 99999, -100000, 100000], [1, 1, 1]),
    tree_text("WBBW", [0, 100000, -100000, -1], [1, 1, 1]),
    tree_text("BWBWWB", [5, 100, -1000, 5000, -100, 3], [1, 2, 3, 4, 5]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
