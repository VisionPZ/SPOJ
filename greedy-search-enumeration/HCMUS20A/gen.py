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

NEG_INF = -(1 << 62)


def parse(text):
    tokens = text.split()
    school_count = int(tokens[0])
    colors = tokens[1]
    happiness = [0] * (school_count + 1)
    for index in range(1, school_count + 1):
        happiness[index] = int(tokens[1 + index])
    parents = [0] * (school_count + 1)
    position = 2 + school_count
    for node in range(2, school_count + 1):
        parents[node] = int(tokens[position])
        position += 1
    return school_count, colors, happiness, parents


def oracle(text):
    school_count, colors, happiness, parents = parse(text)
    sign = [0] * (school_count + 1)
    for index in range(1, school_count + 1):
        sign[index] = 1 if colors[index - 1] == "B" else -1
    children = [[] for _ in range(school_count + 1)]
    for node in range(2, school_count + 1):
        children[parents[node]].append(node)

    prefix_sign = [0] * (school_count + 1)
    prefix_weight = [0] * (school_count + 1)
    prefix_sign[1] = sign[1]
    prefix_weight[1] = happiness[1]
    order = []
    stack = [1]
    while stack:
        node = stack.pop()
        order.append(node)
        for child in children[node]:
            prefix_sign[child] = prefix_sign[node] + sign[child]
            prefix_weight[child] = prefix_weight[node] + happiness[child]
            stack.append(child)

    maps = [None] * (school_count + 1)
    answer = NEG_INF
    for node in reversed(order):
        kids = children[node]
        big = -1
        big_size = -1
        for child in kids:
            size = len(maps[child])
            if size > big_size:
                big_size = size
                big = child
        if big >= 0:
            table = maps[big]
            maps[big] = None
        else:
            table = {}
        need_self = prefix_sign[node] - sign[node]
        other = table.get(need_self)
        if other is not None:
            candidate = other - prefix_weight[node] + happiness[node]
            if candidate > answer:
                answer = candidate
        own = table.get(prefix_sign[node])
        if own is None or prefix_weight[node] > own:
            table[prefix_sign[node]] = prefix_weight[node]
        target_sum = 2 * prefix_sign[node] - sign[node]
        base_weight = 2 * prefix_weight[node] - happiness[node]
        for child in kids:
            if child == big:
                continue
            incoming = maps[child]
            maps[child] = None
            for key, value in incoming.items():
                other = table.get(target_sum - key)
                if other is not None:
                    candidate = value + other - base_weight
                    if candidate > answer:
                        answer = candidate
            for key, value in incoming.items():
                current = table.get(key)
                if current is None or value > current:
                    table[key] = value
        maps[node] = table
    return str(answer) + "\n"


def brute(text):
    school_count, colors, happiness, parents = parse(text)
    sign = [1 if color == "B" else -1 for color in colors]
    adjacency = [[] for _ in range(school_count + 1)]
    for node in range(2, school_count + 1):
        adjacency[node].append(parents[node])
        adjacency[parents[node]].append(node)
    best = None
    for first in range(1, school_count + 1):
        for second in range(first + 1, school_count + 1):
            previous = [0] * (school_count + 1)
            previous[first] = -1
            stack = [first]
            while stack:
                node = stack.pop()
                if node == second:
                    break
                for neighbor in adjacency[node]:
                    if previous[neighbor] == 0:
                        previous[neighbor] = node
                        stack.append(neighbor)
            path = []
            node = second
            while node != -1:
                path.append(node)
                node = previous[node]
            if sum(sign[node - 1] for node in path) != 0:
                continue
            total = sum(happiness[node] for node in path)
            if best is None or total > best:
                best = total
    return best


SAMPLE = """6
BWBBBW
6 0 3 -2 100 5
1 2 2 4 4
"""


def tree_text(colors, happiness, parents):
    school_count = len(colors)
    return (str(school_count) + "\n" + colors + "\n"
            + " ".join(str(value) for value in happiness) + "\n"
            + " ".join(str(value) for value in parents) + "\n")


def chain_parents(school_count):
    return [node - 1 for node in range(2, school_count + 1)]


def star_parents(school_count):
    return [1] * (school_count - 1)


def binary_parents(school_count):
    return [node // 2 for node in range(2, school_count + 1)]


def random_parents(rng, school_count):
    return [rng.randint(1, node - 1) for node in range(2, school_count + 1)]


def random_colors(rng, school_count):
    colors = [rng.choice("BW") for _ in range(school_count)]
    if len(set(colors)) == 1:
        colors[school_count // 2] = "W" if colors[0] == "B" else "B"
    return "".join(colors)


def alternating_colors(school_count):
    return "".join("BW"[index % 2] for index in range(school_count))


def assert_known_values():
    assert oracle(SAMPLE) == "9\n"
    assert oracle("2\nBW\n5 -2\n1\n") == "3\n"
    assert oracle("3\nBWB\n10 -5 7\n1 1\n") == "5\n"
    assert oracle("4\nBWWB\n-5 10 20 -1\n1 2 3\n") == "24\n"
    rng = random.Random(4242)
    for _ in range(120):
        school_count = rng.randint(2, 9)
        colors = random_colors(rng, school_count)
        happiness = [rng.randint(-15, 15) for _ in range(school_count)]
        parents = random_parents(rng, school_count)
        text = tree_text(colors, happiness, parents)
        assert int(oracle(text)) == brute(text), text


assert_known_values()

MAX_SCHOOLS = 100000

suite = Suite("HCMUS20A", oracle, ROOT)
suite.sample(SAMPLE)

tiny = [
    tree_text("BW", [5, -2], [1]),
    tree_text("WB", [0, 0], [1]),
    tree_text("BWB", [7, -3, 4], [1, 2]),
    tree_text("BWW", [7, -3, 4], [1, 1]),
    tree_text("BBWW", [-1, -2, -3, -4], [1, 2, 3]),
    tree_text("BWBW", [100, -100, 100, -100], [1, 1, 1]),
]
suite.add_many("02_tiny", tiny)

boundary_rng = random.Random(20261203)
max_chain_colors = alternating_colors(MAX_SCHOOLS)
max_chain_happiness = [100000 if index % 2 == 0 else -100000
                       for index in range(MAX_SCHOOLS)]
suite.add_many("03_boundary", [
    tree_text("BW", [100000, 100000], [1]),
    tree_text("BW", [-100000, -100000], [1]),
    tree_text("BWB", [100000, -100000, 100000], [1, 2]),
    tree_text(max_chain_colors, max_chain_happiness, chain_parents(MAX_SCHOOLS)),
    tree_text(random_colors(boundary_rng, 1000),
              [100000] * 1000, star_parents(1000)),
])

suite.add_many("04_structured", [
    tree_text(alternating_colors(2000), [3] * 2000, chain_parents(2000)),
    tree_text(alternating_colors(2000), [3] * 2000, star_parents(2000)),
    tree_text(alternating_colors(2000), [3] * 2000, binary_parents(2000)),
    tree_text("B" * 1000 + "W" * 1000, [5] * 2000, chain_parents(2000)),
    tree_text("BW" * 1000, list(range(2000)), chain_parents(2000)),
    tree_text("W" * 2000 + "B", [-7] * 2001, binary_parents(2001)),
])

adversarial_rng = random.Random(77)
adversarial = [
    tree_text(random_colors(adversarial_rng, MAX_SCHOOLS),
              [adversarial_rng.randint(-100000, 100000) for _ in range(MAX_SCHOOLS)],
              binary_parents(MAX_SCHOOLS)),
    tree_text(random_colors(adversarial_rng, MAX_SCHOOLS),
              [adversarial_rng.randint(-100000, 100000) for _ in range(MAX_SCHOOLS)],
              chain_parents(MAX_SCHOOLS)),
    tree_text(random_colors(adversarial_rng, MAX_SCHOOLS),
              [adversarial_rng.randint(-100000, 100000) for _ in range(MAX_SCHOOLS)],
              star_parents(MAX_SCHOOLS)),
    tree_text(random_colors(adversarial_rng, MAX_SCHOOLS),
              [adversarial_rng.randint(-100000, 100000) for _ in range(MAX_SCHOOLS)],
              random_parents(adversarial_rng, MAX_SCHOOLS)),
]
suite.add_many("05_adversarial", adversarial)

for seed in range(24):
    rng = random.Random(20260000 + seed * 7919)
    school_count = rng.randint(2, 60) + seed * 13
    colors = random_colors(rng, school_count)
    happiness = [rng.randint(-100000, 100000) for _ in range(school_count)]
    parents = random_parents(rng, school_count)
    suite.add("06_random", f"s{seed:02d}", tree_text(colors, happiness, parents), seed=seed)


def exhaustive_cases():
    palette = [4, -3, 2, -1]
    for school_count in range(2, 5):
        happiness = palette[:school_count]
        shape_count = 1
        for node in range(2, school_count + 1):
            shape_count *= node - 1
        for coloring in range(1, (1 << school_count) - 1):
            colors = "".join("B" if (coloring >> bit) & 1 else "W"
                             for bit in range(school_count))
            for shape in range(shape_count):
                value = shape
                parents = []
                for node in range(2, school_count + 1):
                    parents.append(1 + value % (node - 1))
                    value //= node - 1
                yield (f"n{school_count}_c{coloring}_s{shape}",
                       tree_text(colors, happiness, parents))


suite.exhaustive_cases(exhaustive_cases)

max_input_colors = random_colors(random.Random(303), MAX_SCHOOLS)
max_input_happiness = [-100000 if index % 3 == 0 else 100000
                       for index in range(MAX_SCHOOLS)]
suite.add("08_max_input", "chain",
          tree_text(max_input_colors, max_input_happiness, chain_parents(MAX_SCHOOLS)))
suite.add("09_max_output", "wide",
          tree_text(alternating_colors(MAX_SCHOOLS),
                    [100000] * MAX_SCHOOLS, binary_parents(MAX_SCHOOLS)))
suite.add_many("10_format", [
    tree_text("BWBW", [1, -2, 3, -4], [1, 2, 3]).replace("\n", "\r\n"),
    "\n" + tree_text("BWBW", [1, -2, 3, -4], [1, 2, 3]),
    "  4  \nBWBW\n1  -2   3 -4\n1 2 3\n",
    tree_text("BWBW", [1, -2, 3, -4], [1, 2, 3]),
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

suite.add_many("12_numeric", [
    tree_text(alternating_colors(MAX_SCHOOLS), [100000] * MAX_SCHOOLS,
              chain_parents(MAX_SCHOOLS)),
    tree_text(alternating_colors(MAX_SCHOOLS), [-100000] * MAX_SCHOOLS,
              chain_parents(MAX_SCHOOLS)),
    tree_text("BW", [-100000, 100000], [1]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
