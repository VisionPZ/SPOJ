#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "ARCHI"

SAMPLE = """P 17
G N G F
F G C G
F O F K
G M N M
C F C M
I E K E
O C O E
B L B N
J M J E
M O J O
H O C O
L H L I
N F K F
M E O E
N D O D
E C E L
G O G L

ZZZZZZZZZZZZZZZZ 4
A GH ZZZZZZZZZZZZZZZY GH
POLYPROG SELECTION POLYPROG CONTEST
TOBE ORNOT TOBE THATSTHEQUESTION
LEADINGZEROS NO LEADINGAS NO
"""


def base26(value):
    if value == 0:
        return "A"
    digits = []
    while value:
        digits.append(chr(65 + value % 26))
        value //= 26
    return "".join(reversed(digits))


def parse_base26(token):
    value = 0
    for ch in token:
        value = value * 26 + (ord(ch) - 65)
    return value


def room_count(side, walls):
    if side == 0:
        return 0
    x_breaks = {0, side}
    y_breaks = {0, side}
    for x1, y1, x2, y2 in walls:
        x_breaks.add(x1); x_breaks.add(x1 + 1)
        x_breaks.add(x2); x_breaks.add(x2 + 1)
        y_breaks.add(y1); y_breaks.add(y1 + 1)
        y_breaks.add(y2); y_breaks.add(y2 + 1)
    x_breaks = sorted(x_breaks)
    y_breaks = sorted(y_breaks)
    x_index = {value: index for index, value in enumerate(x_breaks)}
    y_index = {value: index for index, value in enumerate(y_breaks)}
    column_count = len(x_breaks) - 1
    row_count = len(y_breaks) - 1
    row_walls = [[] for _ in range(row_count)]
    for x1, y1, x2, y2 in walls:
        if y1 == y2:
            row = y_index[y1]
            lo = x_index[min(x1, x2)]
            hi = x_index[max(x1, x2) + 1]
            row_walls[row].append((lo, hi))
        else:
            column = x_index[x1]
            first_row = y_index[min(y1, y2)]
            last_row = y_index[max(y1, y2) + 1]
            for row in range(first_row, last_row):
                row_walls[row].append((column, column + 1))
    parent = []

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    components = 0
    previous = []
    for row in range(row_count):
        ranges = sorted(row_walls[row])
        free = []
        cursor = 0
        for lo, hi in ranges:
            if lo > cursor:
                free.append((cursor, lo))
            if hi > cursor:
                cursor = hi
        if cursor < column_count:
            free.append((cursor, column_count))
        current = []
        for lo, hi in free:
            node = len(parent)
            parent.append(node)
            components += 1
            current.append((lo, hi, node))
        left = 0
        right = 0
        while left < len(previous) and right < len(current):
            previous_lo, previous_hi, previous_node = previous[left]
            current_lo, current_hi, current_node = current[right]
            if min(previous_hi, current_hi) > max(previous_lo, current_lo):
                root_a = find(previous_node)
                root_b = find(current_node)
                if root_a != root_b:
                    parent[root_a] = root_b
                    components -= 1
            if previous_hi < current_hi:
                left += 1
            else:
                right += 1
        previous = current
    return components


def brute_count(side, walls):
    blocked = set()
    for x1, y1, x2, y2 in walls:
        if x1 == x2:
            for y in range(min(y1, y2), max(y1, y2) + 1):
                blocked.add((x1, y))
        else:
            for x in range(min(x1, x2), max(x1, x2) + 1):
                blocked.add((x, y1))
    seen = set()
    count = 0
    for i in range(side):
        for j in range(side):
            if (i, j) in blocked or (i, j) in seen:
                continue
            count += 1
            queue = deque([(i, j)])
            seen.add((i, j))
            while queue:
                x, y = queue.popleft()
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < side and 0 <= ny < side and (nx, ny) not in blocked and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        queue.append((nx, ny))
    return count


def oracle(text):
    tokens = text.split()
    position = 0
    results = []
    while position < len(tokens):
        side = parse_base26(tokens[position]); position += 1
        if position >= len(tokens):
            break
        wall_total = int(tokens[position]); position += 1
        if side == 0 and wall_total == 0:
            break
        walls = []
        for _ in range(wall_total):
            walls.append((parse_base26(tokens[position]),
                          parse_base26(tokens[position + 1]),
                          parse_base26(tokens[position + 2]),
                          parse_base26(tokens[position + 3])))
            position += 4
        results.append(str(room_count(side, walls)))
    if not results:
        return ""
    return "\n".join(results) + "\n"


def case_text(cases):
    parts = []
    for side, walls in cases:
        parts.append(f"{base26(side)} {len(walls)}\n")
        for x1, y1, x2, y2 in walls:
            parts.append(f"{base26(x1)} {base26(y1)} {base26(x2)} {base26(y2)}\n")
    return "".join(parts)


def random_palace(rng, max_side, max_walls):
    side = rng.randint(2, max_side)
    wall_total = rng.randint(0, max_walls)
    walls = []
    for _ in range(wall_total):
        if rng.random() < 0.5:
            y = rng.randrange(side)
            x1 = rng.randrange(side)
            x2 = rng.randrange(side)
            if x1 > x2:
                x1, x2 = x2, x1
            walls.append((x1, y, x2, y))
        else:
            x = rng.randrange(side)
            y1 = rng.randrange(side)
            y2 = rng.randrange(side)
            if y1 > y2:
                y1, y2 = y2, y1
            walls.append((x, y1, x, y2))
    return side, walls


def random_block(rng, per_seed):
    return case_text([random_palace(rng, 30, 10) for _ in range(per_seed)])


def single_wall_space(side):
    configurations = [[]]
    for y in range(side):
        for x1 in range(side):
            for x2 in range(x1, side):
                configurations.append([(x1, y, x2, y)])
    for x in range(side):
        for y1 in range(side):
            for y2 in range(y1, side):
                configurations.append([(x, y1, x, y2)])
    return configurations


def distinct_values(rng, side, count):
    chosen = set()
    while len(chosen) < count:
        chosen.add(rng.randrange(1, side))
    return sorted(chosen)


def maximal_palace(side, rng, line_count=98, extra_count=304):
    top = side - 1
    columns = distinct_values(rng, side, line_count)
    rows = distinct_values(rng, side, line_count)
    walls = []
    for x in columns:
        walls.append((x, 0, x, top))
    for y in rows:
        walls.append((0, y, top, y))
    for _ in range(extra_count):
        if rng.random() < 0.5:
            x = columns[rng.randrange(len(columns))]
            a = rng.randrange(side)
            b = rng.randrange(side)
            walls.append((x, min(a, b), x, max(a, b)))
        else:
            y = rows[rng.randrange(len(rows))]
            a = rng.randrange(side)
            b = rng.randrange(side)
            walls.append((min(a, b), y, max(a, b), y))
    return walls


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=25000, max_output_bytes=2000)

    assert oracle(SAMPLE) == "4\n2\n"

    for side in range(2, 9):
        for trial in range(12):
            rng = random.Random(side * 100 + trial)
            _, walls = random_palace(rng, side, 6)
            assert brute_count(side, walls) == room_count(side, walls), (side, walls)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_cell", case_text([(1, [])]))
    suite.add("02_tiny", "one_cell_walled", case_text([(1, [(0, 0, 0, 0)])]))
    suite.add("02_tiny", "two_by_two_empty", case_text([(2, [])]))
    suite.add("02_tiny", "two_by_two_split", case_text([(2, [(0, 1, 1, 1)])]))
    suite.add("02_tiny", "zero_wall_cases", case_text([(3, []), (4, []), (5, [])]))

    suite.add("03_boundary", "max_square_empty", case_text([(675, [])]))
    suite.add("03_boundary", "one_below_max", case_text([(674, [])]))
    suite.add("03_boundary", "huge_square_empty", case_text([(26 ** 16 - 1, [])]))
    suite.add("03_boundary", "corner_walls", case_text([(5, [(0, 0, 0, 0), (4, 4, 4, 4), (0, 4, 4, 4), (4, 0, 4, 4)])]))

    suite.add("04_structured", "nested_rings", case_text([(9, [
        (1, 1, 7, 1), (7, 1, 7, 7), (7, 7, 1, 7), (1, 7, 1, 1),
        (3, 3, 5, 3), (5, 3, 5, 5), (5, 5, 3, 5), (3, 5, 3, 3)])]))
    suite.add("04_structured", "comb", case_text([(8, [
        (0, 0, 7, 0), (0, 7, 7, 7), (0, 0, 0, 7), (7, 0, 7, 7),
        (2, 0, 2, 5), (4, 2, 4, 7), (6, 0, 6, 5)])]))
    suite.add("04_structured", "crossing_lines", case_text([(10, [
        (0, 5, 9, 5), (5, 0, 5, 9), (2, 2, 2, 8), (8, 2, 8, 8)])]))
    suite.add("04_structured", "all_duplicates", case_text([(6, [(2, 2, 2, 2)] * 8)]))

    suite.add("05_adversarial", "full_grid_98", case_text([(26 ** 16 - 1,
        [(x, 0, x, 26 ** 16 - 2) for x in range(1, 99)] +
        [(0, y, 26 ** 16 - 2, y) for y in range(1, 99)])]))
    suite.add("05_adversarial", "long_serpentine", case_text([(40, [
        (1, 1, 38, 1), (38, 1, 38, 4), (38, 4, 1, 4), (1, 4, 1, 7),
        (1, 7, 38, 7), (38, 7, 38, 10), (38, 10, 1, 10), (1, 10, 1, 13),
        (1, 13, 38, 13), (38, 13, 38, 16), (38, 16, 1, 16), (1, 16, 1, 19),
        (1, 19, 38, 19), (38, 19, 38, 22), (38, 22, 1, 22), (1, 22, 1, 25),
        (1, 25, 38, 25), (38, 25, 38, 28), (38, 28, 1, 28), (1, 28, 1, 31),
        (1, 31, 38, 31), (38, 31, 38, 34), (38, 34, 1, 34), (1, 34, 1, 38)])]))
    suite.add("05_adversarial", "dense_short_walls", case_text([(12, [
        (x, y, x, y) for x in range(1, 11) for y in range(1, 11) if (x + y) % 2 == 0])]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    for side in (1, 2, 3):
        suite.add("07_exhaustive", f"all_single_walls_{side}",
                  case_text([(side, walls) for walls in single_wall_space(side)]))

    rng = random.Random(424242)
    big_side = 26 ** 16 - 1
    big_walls = maximal_palace(big_side, rng)
    suite.add("08_max_input", "maximal_letters", case_text([(big_side, big_walls)]))

    many_cases = []
    for index in range(1200):
        case_rng = random.Random(7000 + index)
        many_cases.append(random_palace(case_rng, 8, 5))
    suite.add("09_max_output", "twelve_hundred_cases", case_text(many_cases))

    suite.add("10_format", "blank_lines",
              "\nP 2\n\nA A A B\n\nA B A B\n\n\nC 1\nB B B B\n\n")
    suite.add("10_format", "carriage_returns",
              "P 2\r\nA A A B\r\nA B A B\r\nC 1\r\nB B B B\r\n")
    suite.add("10_format", "tabs_and_spaces",
              "  P\t2 \n A\tA A B \n A\tB A B\n C\t1\n B B B B \n")
    suite.add("10_format", "repeated_cases",
              case_text([(7, [(0, 3, 6, 3)]), (7, [(0, 3, 6, 3)]), (7, [(0, 3, 6, 3)])]))

    suite.add("11_state", "same_twice", case_text([(9, [(2, 4, 6, 4), (4, 2, 4, 6)])] * 2))
    suite.add("11_state", "mixed_blocks", case_text([
        (9, [(2, 4, 6, 4)]), (5, [(1, 1, 3, 1)]), (9, [(2, 4, 6, 4)]), (5, [])]))
    suite.add("11_state", "repeat_many", case_text([(6, [(1, 1, 4, 1), (3, 0, 3, 5)])] * 10))

    suite.add("12_numeric", "top_coordinates", case_text([(big_side, [
        (0, big_side - 1, big_side - 1, big_side - 1),
        (big_side - 1, 0, big_side - 1, big_side - 1)])]))
    suite.add("12_numeric", "one_room_left", case_text([(2, [
        (0, 0, 1, 0), (0, 1, 0, 1), (0, 0, 0, 0)])]))
    suite.add("12_numeric", "boundary_overflow_probe", case_text([
        (26, [(25, 0, 25, 25), (0, 25, 25, 25)]),
        (27, [(26, 26, 26, 26)])]))

    suite.add("13_long_run", "max_palaces_repeated", case_text(
        [(big_side, maximal_palace(big_side, random.Random(100 + index), extra_count=100))
         for index in range(6)] +
        [random_palace(random.Random(900 + index), 40, 40) for index in range(40)]))

    extreme_cases = [(big_side, maximal_palace(big_side, random.Random(555), extra_count=200))]
    for index in range(300):
        extreme_cases.append(random_palace(random.Random(3000 + index), 12, 8))
    extreme_cases.append((big_side, [(0, big_side - 10, big_side - 1, big_side - 10)]))
    suite.add("14_extreme", "combined_maxima", case_text(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "P 1\nA A A B", raw=True)
    suite.add("15_envelope", "leading_zero_tokens",
              "AAAAAP 1\nAAAAAA AAAAAA AAAAAA AAAAAA\n")
    suite.add("15_envelope", "crlf_tabs",
              "P\t1\r\nA A A B\r\n")
    suite.add("15_envelope", "trailing_spaces",
              "P 1   \nA A A B   \n")
    suite.add("15_envelope", "blank_only_separators",
              "\n\n\nP 1\n\n\nA A A B\n\n\n")
    suite.add("15_envelope", "huge_single_token",
              "YYYYYYYYYYYYYYYY 1\nA A A A\n")

    suite.add("17_memory", "widest_compression", case_text([(big_side, [
        (index * 7 + 1, index * 11 + 3, index * 7 + 5, index * 11 + 3)
        for index in range(499)])]))

    suite.skip("16_recursion",
               "the flood fill uses an explicit queue, there is no recursive call")
    suite.skip("18_precision",
               "coordinates are exact integers, the problem has no floating point")
    suite.skip("19_collision",
               "cells are indexed by compressed position in arrays, no hash container")
    suite.skip("20_heuristic_trap",
               "the room count is exact, no greedy or approximate choice is made")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
