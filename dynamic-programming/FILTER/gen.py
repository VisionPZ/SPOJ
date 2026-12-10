#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for parent in ROOT.parents:
    candidate = parent / "skills" / "spoj" / "tools" / "spoj_hardcases.py"
    if candidate.exists():
        sys.path.insert(0, str(candidate.parent))
        break
from spoj_hardcases import Suite

MAX_SIDE = 8
MAX_INPUT_BYTES = 65536
MAX_OUTPUT_BYTES = 131072
IMPOSSIBLE = "Impossible"

HEIGHT_TABLES = {}
CANDIDATE_CACHE = {}
ANSWER_CACHE = {}


def height_tables(height_value):
    cached = HEIGHT_TABLES.get(height_value)
    if cached is not None:
        return cached
    column_count = 1 << height_value
    vertical = []
    for mask in range(column_count):
        counts = []
        for row in range(height_value):
            upper_row = row - 1 if row > 0 else 0
            lower_row = row + 1 if row + 1 < height_value else height_value - 1
            counts.append(((mask >> upper_row) & 1) + ((mask >> row) & 1) + ((mask >> lower_row) & 1))
        vertical.append(tuple(counts))
    equal_masks = [[0] * 4 for _ in range(height_value)]
    for mask in range(column_count):
        bit = 1 << mask
        for row in range(height_value):
            equal_masks[row][vertical[mask][row]] |= bit
    black_counts = [bin(mask).count("1") for mask in range(column_count)]
    upper_of = [index // column_count for index in range(column_count * column_count)]
    lower_of = [index % column_count for index in range(column_count * column_count)]
    cached = (vertical, equal_masks, black_counts, upper_of, lower_of)
    HEIGHT_TABLES[height_value] = cached
    return cached


def candidate_columns(height_value, target_mask, index):
    key = (height_value << 24) | (target_mask << 16) | index
    cached = CANDIDATE_CACHE.get(key)
    if cached is not None:
        return cached
    vertical, equal_masks, black_counts, upper_of, lower_of = height_tables(height_value)
    column_count = 1 << height_value
    upper_counts = vertical[upper_of[index]]
    lower_counts = vertical[lower_of[index]]
    allowed = (1 << column_count) - 1
    for row in range(height_value):
        need = 5 - upper_counts[row] - lower_counts[row]
        if (target_mask >> row) & 1:
            lowest = need if need > 0 else 0
            row_mask = 0
            for value in range(lowest, 4):
                row_mask |= equal_masks[row][value]
        else:
            highest = need - 1
            row_mask = 0
            if highest >= 0:
                for value in range(0, min(highest, 3) + 1):
                    row_mask |= equal_masks[row][value]
        allowed &= row_mask
        if allowed == 0:
            break
    candidates = []
    remaining = allowed
    while remaining:
        lowest_bit = remaining & -remaining
        candidates.append(lowest_bit.bit_length() - 1)
        remaining ^= lowest_bit
    cached = (allowed, tuple(candidates))
    CANDIDATE_CACHE[key] = cached
    return cached


def solve_columns(height_value, length_value, target_columns):
    vertical, equal_masks, black_counts, upper_of, lower_of = height_tables(height_value)
    column_count = 1 << height_value
    if length_value == 1:
        best_low = None
        best_high = None
        target_mask = target_columns[0]
        for column in range(column_count):
            counts = vertical[column]
            matches = True
            for row in range(height_value):
                if (counts[row] * 3 >= 5) != bool((target_mask >> row) & 1):
                    matches = False
                    break
            if not matches:
                continue
            cost = black_counts[column]
            if best_low is None or cost < best_low:
                best_low = cost
            if best_high is None or cost > best_high:
                best_high = cost
        if best_low is None:
            return IMPOSSIBLE
        return str(best_high - best_low)
    state_low = [-1] * (column_count * column_count)
    state_high = [-1] * (column_count * column_count)
    reachable = []
    first_target = target_columns[0]
    for column in range(column_count):
        allowed, candidates = candidate_columns(height_value, first_target, column * column_count + column)
        if not candidates:
            continue
        base_cost = black_counts[column]
        base_index = column * column_count
        for next_column in candidates:
            index = base_index + next_column
            cost = base_cost + black_counts[next_column]
            state_low[index] = cost
            state_high[index] = cost
            reachable.append(index)
    if not reachable:
        return IMPOSSIBLE
    for step in range(1, length_value - 1):
        next_low = [-1] * (column_count * column_count)
        next_high = [-1] * (column_count * column_count)
        next_reachable = []
        target_mask = target_columns[step]
        for index in reachable:
            low = state_low[index]
            high = state_high[index]
            allowed, candidates = candidate_columns(height_value, target_mask, index)
            if not candidates:
                continue
            base_index = lower_of[index] * column_count
            for next_column in candidates:
                next_index = base_index + next_column
                added = black_counts[next_column]
                candidate_low = low + added
                current_low = next_low[next_index]
                if current_low < 0:
                    next_low[next_index] = candidate_low
                    next_high[next_index] = high + added
                    next_reachable.append(next_index)
                else:
                    if candidate_low < current_low:
                        next_low[next_index] = candidate_low
                    candidate_high = high + added
                    if candidate_high > next_high[next_index]:
                        next_high[next_index] = candidate_high
        if not next_reachable:
            return IMPOSSIBLE
        state_low = next_low
        state_high = next_high
        reachable = next_reachable
    best_low = None
    best_high = None
    target_mask = target_columns[length_value - 1]
    for index in reachable:
        allowed, candidates = candidate_columns(height_value, target_mask, index)
        if not (allowed >> lower_of[index]) & 1:
            continue
        low = state_low[index]
        high = state_high[index]
        if best_low is None or low < best_low:
            best_low = low
        if best_high is None or high > best_high:
            best_high = high
    if best_low is None:
        return IMPOSSIBLE
    return str(best_high - best_low)


def column_masks(width_value, height_value, rows):
    columns = []
    for column in range(width_value):
        mask = 0
        for row in range(height_value):
            if rows[row][column] == "#":
                mask |= 1 << row
        columns.append(mask)
    return columns


def answer_for(width_value, height_value, rows):
    key = (width_value, height_value, tuple(rows))
    cached = ANSWER_CACHE.get(key)
    if cached is not None:
        return cached
    columns = column_masks(width_value, height_value, rows)
    if height_value <= width_value:
        result = solve_columns(height_value, width_value, columns)
    else:
        transposed = []
        for original_row in range(height_value):
            mask = 0
            for original_column in range(width_value):
                if (columns[original_column] >> original_row) & 1:
                    mask |= 1 << original_column
            transposed.append(mask)
        result = solve_columns(width_value, height_value, transposed)
    ANSWER_CACHE[key] = result
    return result


def filter_pixels(pixels, width_value, height_value):
    result = []
    for row in range(height_value):
        line = []
        for column in range(width_value):
            total = 0
            for near_row in (row - 1, row, row + 1):
                used_row = min(max(near_row, 0), height_value - 1)
                for near_column in (column - 1, column, column + 1):
                    used_column = min(max(near_column, 0), width_value - 1)
                    total += pixels[used_row][used_column]
            line.append(1 if total >= 5 else 0)
        result.append(line)
    return result


def full_table(width_value, height_value):
    cells = width_value * height_value
    selectors = []
    for row in range(height_value):
        for column in range(width_value):
            selector = []
            for near_row in (row - 1, row, row + 1):
                used_row = min(max(near_row, 0), height_value - 1)
                for near_column in (column - 1, column, column + 1):
                    used_column = min(max(near_column, 0), width_value - 1)
                    selector.append(used_row * width_value + used_column)
            selectors.append(selector)
    table = {}
    for code in range(1 << cells):
        filtered = 0
        for index, selector in enumerate(selectors):
            total = 0
            for source in selector:
                total += (code >> source) & 1
            if total >= 5:
                filtered |= 1 << index
        black = bin(code).count("1")
        entry = table.get(filtered)
        if entry is None:
            table[filtered] = [black, black]
        else:
            if black < entry[0]:
                entry[0] = black
            if black > entry[1]:
                entry[1] = black
    return table


def rows_of(width_value, height_value, code):
    return ["".join("#" if (code >> (row * width_value + column)) & 1 else "." for column in range(width_value)) for row in range(height_value)]


def brute_answer(width_value, height_value, rows, table):
    code = 0
    for row in range(height_value):
        for column in range(width_value):
            if rows[row][column] == "#":
                code |= 1 << (row * width_value + column)
    pixels = [[1 if rows[row][column] == "#" else 0 for column in range(width_value)] for row in range(height_value)]
    filtered = 0
    for row in range(height_value):
        for column in range(width_value):
            total = 0
            for near_row in (row - 1, row, row + 1):
                used_row = min(max(near_row, 0), height_value - 1)
                for near_column in (column - 1, column, column + 1):
                    used_column = min(max(near_column, 0), width_value - 1)
                    total += pixels[used_row][used_column]
            if total >= 5:
                filtered |= 1 << (row * width_value + column)
    entry = table.get(filtered)
    if entry is None:
        return IMPOSSIBLE
    return str(entry[1] - entry[0])


def parse_cases(text_value):
    tokens = text_value.split()
    index = 0
    case_list = []
    while index + 1 < len(tokens):
        width_value = int(tokens[index])
        height_value = int(tokens[index + 1])
        index += 2
        if width_value == 0 and height_value == 0:
            break
        rows = tokens[index:index + height_value]
        index += height_value
        case_list.append((width_value, height_value, rows))
    return case_list


def oracle(text_value):
    lines = []
    for number, (width_value, height_value, rows) in enumerate(parse_cases(text_value), 1):
        lines.append(f"Case {number}: {answer_for(width_value, height_value, rows)}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def case_text(width_value, height_value, rows):
    return f"{width_value} {height_value}\n" + "".join(row + "\n" for row in rows)


def block(cases):
    parts = []
    for width_value, height_value, rows in cases:
        assert len(rows) == height_value
        for row in rows:
            assert len(row) == width_value
        parts.append(case_text(width_value, height_value, rows))
    return "".join(parts) + "0 0\n"


SAMPLE_CASES = [
    (5, 5, ["#####"] * 5),
    (4, 4, ["####"] * 4),
    (4, 4, ["#...", "....", "....", "...#"]),
    (4, 4, [".#.#", "#.#.", ".#.#", "#.#."]),
]
SAMPLE_IN = block(SAMPLE_CASES)
SAMPLE_OUT = "Case 1: 10\nCase 2: 6\nCase 3: 2\nCase 4: Impossible\n"

assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert answer_for(1, 1, ["#"]) == "0"
assert answer_for(1, 1, ["."]) == "0"

def rows_from_values(values, width_value):
    return ["".join("#" if (value >> column) & 1 else "." for column in range(width_value)) for value in values]


def filtered_rows(width_value, height_value, rows):
    pixels = [[1 if rows[row][column] == "#" else 0 for column in range(width_value)] for row in range(height_value)]
    return ["".join("#" if pixel else "." for pixel in line) for line in filter_pixels(pixels, width_value, height_value)]


for checked_width, checked_height in ((1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 2), (2, 3), (3, 2)):
    checked_table = full_table(checked_width, checked_height)
    for checked_code in range(1 << (checked_width * checked_height)):
        checked_rows = rows_of(checked_width, checked_height, checked_code)
        checked_target = filtered_rows(checked_width, checked_height, checked_rows)
        assert answer_for(checked_width, checked_height, checked_target) == brute_answer(checked_width, checked_height, checked_rows, checked_table)

checked_table = full_table(3, 3)
checked_random = random.Random(4242)
for checked_code in range(1 << 9):
    checked_rows = rows_of(3, 3, checked_code)
    checked_target = filtered_rows(3, 3, checked_rows)
    assert answer_for(3, 3, checked_target) == brute_answer(3, 3, checked_rows, checked_table)
for checked_index in range(40):
    checked_code = checked_random.randrange(1 << 9)
    checked_rows = rows_of(3, 3, checked_code)
    assert (answer_for(3, 3, checked_rows) == IMPOSSIBLE) == (checked_code not in checked_table)

for checked_width, checked_height in ((3, 4), (4, 3), (2, 5), (5, 2)):
    checked_table = full_table(checked_width, checked_height)
    for checked_code in checked_table:
        checked_target = rows_of(checked_width, checked_height, checked_code)
        checked_entry = checked_table[checked_code]
        assert answer_for(checked_width, checked_height, checked_target) == str(checked_entry[1] - checked_entry[0])
    checked_random = random.Random(checked_width * 31 + checked_height)
    for checked_index in range(25):
        checked_code = checked_random.randrange(1 << (checked_width * checked_height))
        if checked_code in checked_table:
            continue
        checked_target = rows_of(checked_width, checked_height, checked_code)
        assert answer_for(checked_width, checked_height, checked_target) == IMPOSSIBLE


def valid_cases(count, seed, width_value, height_value):
    generator = random.Random(seed)
    found = []
    seen = set()
    while len(found) < count:
        source_rows = ["".join(generator.choice("#.") for _ in range(width_value)) for _ in range(height_value)]
        target_rows = filtered_rows(width_value, height_value, source_rows)
        key = tuple(target_rows)
        if key in seen:
            continue
        seen.add(key)
        found.append(target_rows)
    return found


def random_block(generator, count):
    cases = []
    for _ in range(count):
        width_value = generator.randint(1, MAX_SIDE)
        height_value = generator.randint(1, MAX_SIDE)
        rows = ["".join(generator.choice("#.") for _ in range(width_value)) for _ in range(height_value)]
        cases.append((width_value, height_value, rows))
    return block(cases)


def exhaustive_blocks():
    yield "1x1", block([(1, 1, [row]) for row in ("#", ".")])
    for width_value, height_value in ((1, 2), (2, 1), (1, 3), (3, 1), (2, 2), (3, 2), (2, 3)):
        cases = []
        for code in range(1 << (width_value * height_value)):
            cases.append((width_value, height_value, rows_of(width_value, height_value, code)))
        yield f"{width_value}x{height_value}", block(cases)
    cases = []
    for code in range(1 << 9):
        cases.append((3, 3, rows_of(3, 3, code)))
    yield "3x3", block(cases)


heavy_images = valid_cases(3, 20261203, 8, 8)
medium_images = valid_cases(6, 5150, 7, 7)
compact_images = valid_cases(6, 2718, 6, 6)
tiny_images = valid_cases(4, 9091, 5, 5)
checked_rows = ["".join("#" if (row + column) % 2 == 0 else "." for column in range(8)) for row in range(8)]
triangle_rows = ["".join("#" if column >= row else "." for column in range(8)) for row in range(8)]
triangle_transpose = ["".join(row) for row in zip(*triangle_rows)]
stripes = ["########", "........"] * 4
checker_small = ["##..##..", "##..##..", "..##..##", "..##..##"] * 2

suite = Suite("FILTER", oracle, ROOT, level=2, max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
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
        (8, 8, checked_rows),
        (8, 8, stripes),
        (8, 8, [".#.#.#.#"] * 8),
        (8, 8, ["#.#.#.#."] * 8),
        (8, 1, ["#" * 8]),
        (1, 8, ["#"] * 8),
        (7, 8, ["#" * 7] * 8),
        (8, 7, ["#" * 8] * 7),
        (7, 7, ["#" * 7] * 7),
        (7, 7, ["." * 7] * 7),
    ]),
    block([
        (8, 8, ["#" * 8] * 8),
        (6, 6, ["#" * 6] * 6),
        (6, 6, ["." * 6] * 6),
        (5, 5, ["#" * 5] * 5),
        (5, 5, ["." * 5] * 5),
        (4, 4, ["####", ".###", "..##", "...#"]),
        (2, 8, ["##"] * 8),
    ]),
])

suite.add_many("04_structured", [
    block([(8, 8, triangle_rows)]),
    block([(8, 8, triangle_transpose)]),
    block([(6, 6, ["###..."] * 6)]),
    block([(6, 6, ["...###"] * 6)]),
    block([(5, 7, ["#....", ".###.", ".###.", ".###.", ".###.", ".###.", "....#"])]),
    block([(8, 8, checker_small)]),
    block([(7, 7, medium_images[0]), (6, 6, compact_images[0]), (5, 5, tiny_images[0])]),
])

suite.add_many("05_adversarial", [block([(8, 8, heavy_images[index])]) for index in range(3)] + [
    block([(8, 8, heavy_images[0]), (8, 8, heavy_images[1])]),
    block([(8, 1, ["########"]), (1, 8, ["#"] * 8)]),
    block([(2, 8, ["##"] * 8)]),
    block([(8, 2, ["########"] * 2)]),
    block([(7, 7, medium_images[1])]),
])

suite.random_cases(random_block, seeds=32, per_seed=8)
suite.exhaustive_cases(exhaustive_blocks)

max_generator = random.Random(7717)
max_cases = [(8, 8, heavy_images[0]), (8, 8, heavy_images[2]), (7, 7, medium_images[2])]
max_text = block(max_cases)
fill_count = (MAX_INPUT_BYTES * 96 // 100 - len(max_text)) // 10 + 1
max_cases.extend((2, 2, rows_from_values([max_generator.randrange(4), max_generator.randrange(4)], 2)) for _ in range(fill_count))
max_text = block(max_cases)
suite.add("08_max_input", "mixed_2x2_padded_8x8", max_text)

output_total = MAX_OUTPUT_BYTES * 96 // 100
output_length = 0
output_cases = []
case_index = 1
while output_length < output_total:
    rows = "#" if case_index % 2 == 1 else "."
    output_cases.append((1, 1, [rows]))
    output_length += 9 + len(str(case_index))
    case_index += 1
output_text = block(output_cases)
suite.add("09_max_output", "many_lines", output_text)

suite.add_many("10_format", [
    block([(5, 5, ["#####"] * 5)]).replace("\n", "\r\n"),
    block([(3, 3, ["#.#", ".#.", "#.#"])]).rstrip("\n"),
    "  4   4 \n####\n####\n####\n####\n0 0\n",
    "\n\n2 2\n##\n##\n0 0",
])

suite.add_many("11_state", [
    block([(4, 4, ["####", "#..#", "#..#", "####"])] * 20),
    block([(8, 8, heavy_images[1]), (1, 1, ["#"]), (3, 3, ["#.#", ".#.", "#.#"]), (8, 1, ["#.#.#.#."])] * 4),
    block([(6, 6, compact_images[2]), (7, 7, medium_images[3])] * 3),
])

suite.add_many("12_numeric", [
    block([(8, 8, heavy_images[2]), (7, 7, ["#.#.#.#"] * 7), (7, 7, [".#.#.#."] * 7)]),
    block([(8, 8, ["########", "########", "........", "........"] * 2)]),
    block([(6, 6, compact_images[3]), (6, 6, ["######", "######", "......", "......", "######", "######"])]),
])

long_run_cases = []
for long_index in range(30):
    long_run_cases.append((8, 8, heavy_images[long_index % 3]))
    long_run_cases.append((6, 6, compact_images[long_index % 6]))
    long_run_cases.append((4, 4, ["####", "#..#", "#..#", "####"]))
suite.add("13_long_run", "repeated_mixed", block(long_run_cases))

extreme_generator = random.Random(31415)
extreme_cases = [
    (8, 8, heavy_images[0]),
    (8, 8, ["#." * 4] * 8),
    (8, 8, [".#" * 4] * 8),
    (1, 8, ["#"] * 8),
    (8, 1, ["#" * 8]),
    (7, 7, medium_images[4]),
    (6, 6, compact_images[4]),
]
extreme_cases.extend((7, 7, rows_from_values([extreme_generator.randrange(128) for _ in range(7)], 7)) for _ in range(10))
suite.add("14_extreme", "combined_limits", block(extreme_cases))

suite.add_many("15_envelope", [
    block([(5, 5, ["#####"] * 5)]).rstrip("\n"),
    block([(4, 4, ["####", "####", "####", "####"])]).replace("\n", "\r\n") + "0 0\r\n",
    " 1  1 \n # \n 0 0 \n",
])

suite.skip("16_recursion", "The program fills flat transition tables with counted loops; the statement has no recursive structure.")
suite.add("17_memory", "largest_tables", block([(8, 8, heavy_images[index % 3]) for index in range(6)] + [(7, 7, medium_images[5])] + [(8, 8, ["#" * 8] * 8)]))
suite.skip("18_precision", "Every value is a pixel count bounded by sixty four; the statement has no fractions or floating point.")
suite.skip("19_collision", "States are dense row masks used as array indices; the statement has no hash keys or string keys.")
suite.add("20_heuristic_trap", "trap_mixed", block([
    (8, 8, heavy_images[1]),
    (8, 8, ["#..#..#.", ".#..#..#", "#..#..#.", ".#..#..#", "#..#..#.", ".#..#..#", "#..#..#.", ".#..#..#"]),
    (6, 6, ["##.##.", "##.##.", "..##..", "##.##.", "##.##.", "..##.."]),
    (7, 7, medium_images[0]),
]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
