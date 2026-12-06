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

MAX_WIDTH = 8
MAX_HEIGHT = 8
IMPOSSIBLE = "Impossible"

WINDOW_CACHE = {}
OUTCOME_CACHE = {}


def window_counts(width):
    if width in WINDOW_CACHE:
        return WINDOW_CACHE[width]
    rows = []
    for row in range(1 << width):
        rows.append(tuple(
            ((row >> max(column - 1, 0)) & 1)
            + ((row >> column) & 1)
            + ((row >> min(column + 1, width - 1)) & 1)
            for column in range(width)))
    WINDOW_CACHE[width] = rows
    return rows


def outcome_table(width):
    if width in OUTCOME_CACHE:
        return OUTCOME_CACHE[width]
    counts = window_counts(width)
    row_values = 1 << width
    pair_keys = [0] * (row_values * row_values)
    key_index = {}
    sum_keys = []
    for upper in range(row_values):
        upper_counts = counts[upper]
        for middle in range(row_values):
            middle_counts = counts[middle]
            key = tuple(upper_counts[column] + middle_counts[column] for column in range(width))
            index = key_index.get(key)
            if index is None:
                index = len(sum_keys)
                key_index[key] = index
                sum_keys.append(key)
            pair_keys[upper * row_values + middle] = index
    table = [{} for _ in sum_keys]
    for index, key in enumerate(sum_keys):
        buckets = table[index]
        for lower in range(row_values):
            lower_counts = counts[lower]
            filtered = 0
            for column in range(width):
                if key[column] + lower_counts[column] >= 5:
                    filtered |= 1 << column
            buckets.setdefault(filtered, []).append(lower)
    OUTCOME_CACHE[width] = (pair_keys, table)
    return OUTCOME_CACHE[width]


def filter_image(width, height, pixels):
    result = []
    for row in range(height):
        line = []
        for column in range(width):
            ones = 0
            for near_row in (row - 1, row, row + 1):
                used_row = min(max(near_row, 0), height - 1)
                for near_column in (column - 1, column, column + 1):
                    used_column = min(max(near_column, 0), width - 1)
                    ones += pixels[used_row][used_column]
            line.append(1 if ones >= 5 else 0)
        result.append(line)
    return result


def brute(width, height, target_rows):
    cells = width * height
    selectors = []
    for row in range(height):
        for column in range(width):
            selector = []
            for near_row in (row - 1, row, row + 1):
                used_row = min(max(near_row, 0), height - 1)
                for near_column in (column - 1, column, column + 1):
                    used_column = min(max(near_column, 0), width - 1)
                    selector.append(used_row * width + used_column)
            selectors.append(selector)
    target_bits = 0
    for row in range(height):
        for column in range(width):
            if (target_rows[row] >> column) & 1:
                target_bits |= 1 << (row * width + column)
    best_minimum = None
    best_maximum = None
    for code in range(1 << cells):
        filtered = 0
        for index, selector in enumerate(selectors):
            ones = 0
            for source in selector:
                ones += (code >> source) & 1
            if ones >= 5:
                filtered |= 1 << index
        if filtered != target_bits:
            continue
        black = bin(code).count("1")
        if best_minimum is None or black < best_minimum:
            best_minimum = black
        if best_maximum is None or black > best_maximum:
            best_maximum = black
    if best_minimum is None:
        return IMPOSSIBLE
    return str(best_maximum - best_minimum)


def dp_oracle(width, height, target_rows):
    row_values = 1 << width
    black = [bin(value).count("1") for value in range(row_values)]
    pair_keys, table = outcome_table(width)
    if height == 1:
        possibilities = []
        for row in range(row_values):
            if row in table[pair_keys[row * row_values + row]].get(target_rows[0], ()):
                possibilities.append(black[row])
        if not possibilities:
            return IMPOSSIBLE
        return str(max(possibilities) - min(possibilities))
    state = {}
    first_target = target_rows[0]
    for upper in range(row_values):
        for lower in table[pair_keys[upper * row_values + upper]].get(first_target, ()):
            cost = black[upper] + black[lower]
            key = (upper, lower)
            if key not in state:
                state[key] = [cost, cost]
            else:
                if cost < state[key][0]:
                    state[key][0] = cost
                if cost > state[key][1]:
                    state[key][1] = cost
    if not state:
        return IMPOSSIBLE
    for row_index in range(1, height - 1):
        new_state = {}
        target = target_rows[row_index]
        for (upper, middle), (smallest, largest) in state.items():
            for lower in table[pair_keys[upper * row_values + middle]].get(target, ()):
                cost_minimum = smallest + black[lower]
                cost_maximum = largest + black[lower]
                key = (middle, lower)
                previous = new_state.get(key)
                if previous is None:
                    new_state[key] = [cost_minimum, cost_maximum]
                else:
                    if cost_minimum < previous[0]:
                        previous[0] = cost_minimum
                    if cost_maximum > previous[1]:
                        previous[1] = cost_maximum
        if not new_state:
            return IMPOSSIBLE
        state = new_state
    best_minimum = None
    best_maximum = None
    last_target = target_rows[height - 1]
    for (upper, middle), (smallest, largest) in state.items():
        if middle not in table[pair_keys[upper * row_values + middle]].get(last_target, ()):
            continue
        if best_minimum is None or smallest < best_minimum:
            best_minimum = smallest
        if best_maximum is None or largest > best_maximum:
            best_maximum = largest
    if best_minimum is None:
        return IMPOSSIBLE
    return str(best_maximum - best_minimum)


def encode(rows):
    return [sum((1 << column) for column, char in enumerate(row) if char == "#") for row in rows]


def parse_cases(text):
    tokens = text.split()
    index = 0
    cases = []
    while index + 1 < len(tokens):
        width = int(tokens[index])
        height = int(tokens[index + 1])
        index += 2
        if width == 0 and height == 0:
            break
        rows = tokens[index:index + height]
        index += height
        cases.append((width, height, rows))
    return cases


def oracle(text):
    lines = []
    for number, (width, height, rows) in enumerate(parse_cases(text), 1):
        lines.append(f"Case {number}: {dp_oracle(width, height, encode(rows))}")
    return "\n".join(lines) + "\n" if lines else ""


def case_text(width, height, rows):
    return f"{width} {height}\n" + "".join(row + "\n" for row in rows)


def block(cases):
    parts = []
    for width, height, rows in cases:
        parts.append(case_text(width, height, rows))
    return "".join(parts) + "0 0\n"


SAMPLE_CASES = [
    (5, 5, ["#####"] * 5),
    (4, 4, ["####"] * 4),
    (4, 4, ["#...", "....", "....", "...#"]),
    (4, 4, [".#.#", "#.#.", ".#.#", "#.#."]),
]
SAMPLE_IN = block(SAMPLE_CASES)
SAMPLE_OUT = "Case 1: 10\nCase 2: 6\nCase 3: 2\nCase 4: Impossible\n"

assert dp_oracle(5, 5, encode(SAMPLE_CASES[0][2])) == "10"
assert dp_oracle(4, 4, encode(SAMPLE_CASES[1][2])) == "6"
assert dp_oracle(4, 4, encode(SAMPLE_CASES[2][2])) == "2"
assert dp_oracle(4, 4, encode(SAMPLE_CASES[3][2])) == "Impossible"
assert dp_oracle(1, 1, [0]) == "0"
assert dp_oracle(1, 1, [1]) == "0"
assert dp_oracle(2, 2, [0, 0]) == "1"
assert dp_oracle(2, 2, [3, 3]) == "1"
assert oracle(SAMPLE_IN) == SAMPLE_OUT

for tiny_width in (1, 2):
    for tiny_height in (1, 2):
        for tiny_bits in range(1 << (tiny_width * tiny_height)):
            tiny_rows = [(tiny_bits >> (row * tiny_width)) & ((1 << tiny_width) - 1) for row in range(tiny_height)]
            assert dp_oracle(tiny_width, tiny_height, tiny_rows) == brute(tiny_width, tiny_height, tiny_rows)

for sample_width, sample_height in ((3, 3), (3, 2), (2, 3), (3, 4)):
    for sample_seed in range(4):
        sample_rows = [random.Random(sample_width * 1000 + sample_height * 10 + sample_seed).randrange(1 << sample_width) for _ in range(sample_height)]
        assert dp_oracle(sample_width, sample_height, sample_rows) == brute(sample_width, sample_height, sample_rows)


def bucket_sizes(width):
    pair_keys, table = outcome_table(width)
    sizes = [0] * (1 << width)
    for buckets in table:
        for filtered, lowers in buckets.items():
            sizes[filtered] += len(lowers)
    return sizes


def rows_from_values(values, width):
    return ["".join("#" if (value >> column) & 1 else "." for column in range(width)) for value in values]


def filtered_of(width, height, rows):
    pixels = [[1 if char == "#" else 0 for char in row] for row in rows]
    return [sum(pixel << column for column, pixel in enumerate(filtered_row)) for filtered_row in filter_image(width, height, pixels)]


def expensive_images(count, seed):
    sizes = bucket_sizes(MAX_WIDTH)
    ranked = sorted(range(1 << MAX_WIDTH), key=lambda value: -sizes[value])
    rng = random.Random(seed)
    found = {}
    attempts = 0
    while len(found) < count and attempts < 4000:
        attempts += 1
        style = attempts % 4
        if style == 0:
            rows = rows_from_values([rng.choice(ranked[:12]) for _ in range(MAX_HEIGHT)], MAX_WIDTH)
        elif style == 1:
            rows = rows_from_values([rng.choice(ranked[:12])] * MAX_HEIGHT, MAX_WIDTH)
        elif style == 2:
            rows = ["".join(rng.choice("#.") for _ in range(MAX_WIDTH)) for _ in range(MAX_HEIGHT)]
        else:
            rows = rows_from_values([rng.choice(ranked[:40]) for _ in range(MAX_HEIGHT)], MAX_WIDTH)
        filtered = filtered_of(MAX_WIDTH, MAX_HEIGHT, rows)
        key = tuple(filtered)
        if key in found:
            continue
        found[key] = sum(sizes[value] for value in filtered)
    ordered = sorted(found.items(), key=lambda item: -item[1])
    return [rows_from_values(list(key), MAX_WIDTH) for key, _ in ordered[:count]]


suite = Suite("FILTER", oracle, ROOT)
suite.sample(SAMPLE_IN)

suite.add_many("02_tiny", [
    block([(1, 1, ["#"])]),
    block([(1, 1, ["."])]),
    block([(2, 2, ["..", ".."])]),
    block([(2, 2, ["##", "##"])]),
    block([(1, 8, ["#", ".", "#", ".", "#", ".", "#", "."])]),
    block([(8, 1, ["#.#.#.#."])]),
    block([(3, 3, ["...", "...", "..."])]),
])

suite.add_many("03_boundary", [
    block([
        (8, 8, ["." * 8] * 8),
        (8, 8, ["#" * 8] * 8),
        (8, 1, ["#" * 8]),
        (1, 8, ["#"] * 8),
        (7, 8, ["#" * 7] * 8),
        (8, 7, ["#" * 8] * 7),
        (8, 8, ["#" + "." * 7] * 8),
        (8, 8, ["." * 7 + "#"] * 8),
        (8, 8, ["#.#.#.#." if row % 2 == 0 else ".#.#.#.#" for row in range(8)]),
    ]),
    block([
        (8, 8, ["." * 8, "#" * 8, "." * 8, "#" * 8, "." * 8, "#" * 8, "." * 8, "#" * 8]),
        (8, 8, ["#......."] * 8),
        (8, 8, [".......#"] * 8),
    ]),
])

checked_rows = ["".join("#" if (row + column) % 2 == 0 else "." for column in range(8)) for row in range(8)]
triangle_rows = ["".join("#" if column >= row else "." for column in range(8)) for row in range(8)]
triangle_transpose = ["".join(row) for row in zip(*triangle_rows)]
suite.add_many("04_structured", [
    block([(8, 8, checked_rows)]),
    block([(8, 8, triangle_rows)]),
    block([(8, 8, triangle_transpose)]),
    block([(6, 6, ["###..."] * 6)]),
    block([(6, 6, ["...###"] * 6)]),
    block([(5, 7, ["#....", ".###.", ".###.", ".###.", ".###.", ".###.", "....#"])]),
    block([(8, 8, ["########", "........"] * 4)]),
    block([(8, 8, ["##..##..", "##..##..", "..##..##", "..##..##"] * 2)]),
])

adversarial = expensive_images(6, 20261203)
suite.add_many("05_adversarial", [block([(8, 8, rows)]) for rows in adversarial] + [
    block([(8, 1, ["########"]), (1, 8, ["#"] * 8)]),
    block([(2, 8, ["##"] * 8)]),
    block([(8, 2, ["########"] * 2)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        width = rng.randint(1, MAX_WIDTH)
        height = rng.randint(1, MAX_HEIGHT)
        rows = ["".join(rng.choice("#.") for _ in range(width)) for _ in range(height)]
        cases.append((width, height, rows))
    return block(cases)


def exhaustive_blocks():
    yield "1x1", block([(1, 1, [row]) for row in ("#", ".")])
    for width, height in ((1, 2), (2, 1), (1, 3), (3, 1)):
        cases = []
        for bits in range(1 << (width * height)):
            rows = ["".join("#" if (bits >> (row * width + column)) & 1 else "." for column in range(width)) for row in range(height)]
            cases.append((width, height, rows))
        yield f"{width}x{height}", block(cases)
    squares = []
    for bits in range(1 << 4):
        rows = ["".join("#" if (bits >> (row * 2 + column)) & 1 else "." for column in range(2)) for row in range(2)]
        squares.append((2, 2, rows))
    yield "2x2", block(squares)
    cubes = []
    for bits in range(1 << 9):
        rows = ["".join("#" if (bits >> (row * 3 + column)) & 1 else "." for column in range(3)) for row in range(3)]
        cubes.append((3, 3, rows))
    yield "3x3", block(cubes)


suite.random_cases(random_block, seeds=16, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)

rng_max = random.Random(7717)
max_cases = [(8, 8, adversarial[index]) for index in range(6)]
max_cases.append((8, 8, ["#" * 8] * 8))
max_cases.append((8, 8, ["." * 8] * 8))
max_cases.extend((8, 8, ["".join(rng_max.choice("#.") for _ in range(8)) for _ in range(8)]) for _ in range(992))
suite.add("08_max_input", "mixed_8x8", block(max_cases))

output_cases = [(1, 1, [row]) for row in ["#", "."] * 4000]
suite.add("09_max_output", "many_lines", block(output_cases))

suite.add_many("10_format", [
    block([(5, 5, ["#####"] * 5)]).replace("\n", "\r\n"),
    block([(3, 3, ["#.#", ".#.", "#.#"])]).rstrip("\n"),
    "  4   4 \n####\n####\n####\n####\n0 0\n",
])

suite.add_many("11_state", [
    block([(4, 4, ["####", "#..#", "#..#", "####"])] * 20),
    block([(8, 8, ["#.#.#.#.", ".#.#.#.#"] * 4), (1, 1, ["#"]), (3, 3, ["#.#", ".#.", "#.#"]), (8, 1, ["#.#.#.#."])] * 5),
    block([(8, 8, ["#" * 8] * 8), (8, 8, ["." * 8] * 8)] * 2),
])

suite.add_many("12_numeric", [
    block([(8, 8, ["#" * 8] * 8), (8, 8, ["." * 8] * 8), (8, 8, ["#.#.#.#."] * 8)]),
    block([(8, 8, ["########", "########", "........", "........"] * 2)]),
    block(output_cases[:400]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
