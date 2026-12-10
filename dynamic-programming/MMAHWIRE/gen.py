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

MAX_SIDE = 9


def parse_cases(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    cases = []
    while cursor < len(tokens):
        height = tokens[cursor]
        width = tokens[cursor + 1]
        cursor += 2
        if height == 0 and width == 0:
            break
        grid = []
        for _ in range(height):
            grid.append(tokens[cursor:cursor + width])
            cursor += width
        cases.append(grid)
    return cases


def brute(height, width, kinds):
    twos = [(r, c) for r in range(height) for c in range(width) if kinds[r][c] == 2]
    threes = [(r, c) for r in range(height) for c in range(width) if kinds[r][c] == 3]
    if len(twos) != 2 or len(threes) != 2:
        return 0
    best = [0]

    def neighbours(cell, forbidden):
        r, c = cell
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < height and 0 <= nc < width and kinds[nr][nc] != 1:
                if (nr, nc) not in forbidden:
                    yield (nr, nc)

    def all_paths(start, target, forbidden):
        paths = []

        def walk(cell, path, used):
            if cell == target:
                paths.append(list(path))
                return
            for nxt in neighbours(cell, forbidden):
                if nxt in used:
                    continue
                if nxt == target:
                    paths.append(list(path) + [nxt])
                    continue
                used.add(nxt)
                path.append(nxt)
                walk(nxt, path, used)
                path.pop()
                used.remove(nxt)

        walk(start, [start], {start})
        return paths

    first_paths = all_paths(twos[0], twos[1], set(threes))
    second_paths = all_paths(threes[0], threes[1], set(twos))
    for first in first_paths:
        used = set(first)
        for second in second_paths:
            if used.isdisjoint(second):
                total = len(first) + len(second) - 2
                if best[0] == 0 or total < best[0]:
                    best[0] = total
    return best[0]


def oracle(text):
    answers = []
    for grid in parse_cases(text):
        answers.append(str(brute(len(grid), len(grid[0]), grid)))
    return "".join(answer + "\n" for answer in answers)


PAIR_LIMIT = 10
COLOR_TWO = 11
COLOR_THREE = 12
UNREACHABLE = 10 ** 9


def canonical_state(state, slot_count):
    mapping = {}
    next_id = 1
    result = []
    for index in range(slot_count):
        code = state[index]
        if 1 <= code <= PAIR_LIMIT:
            if code not in mapping:
                mapping[code] = next_id
                next_id += 1
            result.append(mapping[code])
        else:
            result.append(code)
    return tuple(result)


def partner_slot(state, slot_count, position):
    code = state[position]
    for index in range(slot_count):
        if index != position and state[index] == code:
            return index
    return -1


def path_distance(height, width, kinds, blocked, start, target):
    if blocked[start] or blocked[target]:
        return -1, []
    distance = [-1] * (height * width)
    parent = [-1] * (height * width)
    queue = [start]
    distance[start] = 0
    head = 0
    while head < len(queue):
        cell = queue[head]
        head += 1
        if cell == target:
            break
        row, column = divmod(cell, width)
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = row + dr, column + dc
            if 0 <= nr < height and 0 <= nc < width:
                nxt = nr * width + nc
                if blocked[nxt] or kinds[nr][nc] == 1 or distance[nxt] >= 0:
                    continue
                distance[nxt] = distance[cell] + 1
                parent[nxt] = cell
                queue.append(nxt)
    if distance[target] < 0:
        return -1, []
    path = []
    current = target
    while current != -1:
        path.append(current)
        current = parent[current]
    return distance[target], path


def label_bound(height, width, kinds, twos, threes):
    best = UNREACHABLE
    for order in (0, 1):
        blocked = [kinds[r][c] == 1 for r in range(height) for c in range(width)]
        if order == 0:
            first_start, first_target = twos
            second_start, second_target = threes
            first_forbidden, second_forbidden = threes, twos
        else:
            first_start, first_target = threes
            second_start, second_target = twos
            first_forbidden, second_forbidden = twos, threes
        for cell in first_forbidden:
            blocked[cell] = True
        first_length, first_path = path_distance(
            height, width, kinds, blocked, first_start, first_target)
        if first_length < 0:
            continue
        blocked = [kinds[r][c] == 1 for r in range(height) for c in range(width)]
        for cell in first_path:
            blocked[cell] = True
        for cell in second_forbidden:
            blocked[cell] = True
        second_length, _ = path_distance(
            height, width, kinds, blocked, second_start, second_target)
        if second_length < 0:
            continue
        best = min(best, first_length + second_length)
    return best


def label_dp(height, width, kinds):
    twos = [(r, c) for r in range(height) for c in range(width) if kinds[r][c] == 2]
    threes = [(r, c) for r in range(height) for c in range(width) if kinds[r][c] == 3]
    if len(twos) != 2 or len(threes) != 2:
        return 0
    twos_flat = [r * width + c for r, c in twos]
    threes_flat = [r * width + c for r, c in threes]
    upper = label_bound(height, width, kinds, twos_flat, threes_flat)
    slot_count = width + 1
    empty = tuple([0] * slot_count)
    current = {empty: 0}

    def store(table, state, cost):
        previous = table.get(state)
        if previous is None or cost < previous:
            table[state] = cost

    for row in range(height):
        for column in range(width):
            cell_kind = kinds[row][column]
            right_ok = column + 1 < width
            down_ok = row + 1 < height
            following = {}
            for state, cost in current.items():
                left = state[width]
                up = state[column]
                if cell_kind == 1:
                    if left == 0 and up == 0:
                        store(following, state, cost)
                elif cell_kind == 2 or cell_kind == 3:
                    color = COLOR_TWO if cell_kind == 2 else COLOR_THREE
                    if left != 0 and up != 0:
                        continue
                    if left != 0 or up != 0:
                        code = left if left != 0 else up
                        position = width if left != 0 else column
                        changed = list(state)
                        changed[position] = 0
                        if 1 <= code <= PAIR_LIMIT:
                            changed[partner_slot(state, slot_count, position)] = color
                        elif code != color:
                            continue
                        store(following, canonical_state(changed, slot_count), cost)
                    else:
                        if right_ok and cost + 1 <= upper:
                            changed = list(state)
                            changed[width] = color
                            store(following, canonical_state(changed, slot_count), cost + 1)
                        if down_ok and cost + 1 <= upper:
                            changed = list(state)
                            changed[column] = color
                            store(following, canonical_state(changed, slot_count), cost + 1)
                elif left == 0 and up == 0:
                    store(following, state, cost)
                    if right_ok and down_ok and cost + 2 <= upper:
                        changed = list(state)
                        changed[width] = PAIR_LIMIT
                        changed[column] = PAIR_LIMIT
                        store(following, canonical_state(changed, slot_count), cost + 2)
                elif left != 0 and up != 0:
                    changed = list(state)
                    changed[column] = 0
                    changed[width] = 0
                    left_is_pair = 1 <= left <= PAIR_LIMIT
                    up_is_pair = 1 <= up <= PAIR_LIMIT
                    if left_is_pair and up_is_pair:
                        if left == up:
                            continue
                        changed[partner_slot(state, slot_count, column)] = left
                    elif left_is_pair:
                        if up != COLOR_TWO and up != COLOR_THREE:
                            continue
                        changed[partner_slot(state, slot_count, width)] = up
                    elif up_is_pair:
                        if left != COLOR_TWO and left != COLOR_THREE:
                            continue
                        changed[partner_slot(state, slot_count, column)] = left
                    else:
                        if left != up:
                            continue
                    store(following, canonical_state(changed, slot_count), cost)
                else:
                    code = left if left != 0 else up
                    position = width if left != 0 else column
                    changed = list(state)
                    changed[position] = 0
                    if right_ok and cost + 1 <= upper:
                        moved = list(changed)
                        moved[width] = code
                        store(following, canonical_state(moved, slot_count), cost + 1)
                    if down_ok and cost + 1 <= upper:
                        moved = list(changed)
                        moved[column] = code
                        store(following, canonical_state(moved, slot_count), cost + 1)
            current = following
            if not current:
                return 0
    return current.get(empty, 0)


SAMPLE = """5 5
0 0 0 0 0
0 0 0 3 0
2 0 2 0 0
1 0 1 1 1
0 0 0 0 3
2 3
2 2 0
0 3 3
6 5
2 0 0 0 0
0 3 0 0 0
0 0 0 0 0
1 1 1 0 0
0 0 0 0 0
0 0 2 3 0
0 0
"""
SAMPLE_OUT = "18\n2\n17\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 3\n2 2 0\n0 3 3\n0 0\n") == "2\n"
assert oracle("2 2\n2 1\n3 3\n0 0\n") == "0\n"
assert oracle("2 3\n2 1 0\n3 3 2\n0 0\n") == "0\n"
assert oracle("2 4\n2 0 0 0\n0 0 3 3\n0 0\n") == "0\n"


def datasets_text(datasets):
    lines = []
    for grid in datasets:
        lines.append(f"{len(grid)} {len(grid[0])}")
        for row in grid:
            lines.append(" ".join(str(value) for value in row))
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def blank_grid(height=MAX_SIDE, width=MAX_SIDE):
    return [[0] * width for _ in range(height)]


def with_cells(cells, height=MAX_SIDE, width=MAX_SIDE):
    grid = blank_grid(height, width)
    for (row, column), value in cells:
        grid[row][column] = value
    return grid


def corridor_grid(rows):
    grid = [[1] * MAX_SIDE for _ in range(MAX_SIDE)]
    for row in rows:
        for column in range(MAX_SIDE):
            grid[row][column] = 0
    grid[rows[0]][0] = 2
    grid[rows[0]][MAX_SIDE - 1] = 2
    grid[rows[-1]][0] = 3
    grid[rows[-1]][MAX_SIDE - 1] = 3
    return grid


def crossed_variant(shift):
    cells = [((0, 0), 2), ((8, 8), 2), ((0, 8), 3), ((8, 0), 3)]
    if shift:
        cells = [((8, 0), 2), ((0, 8), 2), ((0, 0), 3), ((8, 8), 3)]
    return with_cells(cells)


def adjacent_grid():
    return with_cells([((0, 0), 2), ((0, 1), 2), ((8, 7), 3), ((8, 8), 3)])


HARD_TERMINALS = [
    [(2, 8), (5, 0), (8, 2), (0, 5)],
    [(7, 0), (2, 2), (7, 7), (5, 0)],
    [(7, 8), (1, 2), (2, 0), (7, 6)],
    [(0, 6), (7, 0), (4, 2), (7, 8)],
    [(8, 1), (4, 0), (7, 0), (6, 6)],
    [(6, 6), (0, 1), (2, 1), (5, 7)],
    [(8, 8), (3, 1), (2, 8), (7, 5)],
    [(2, 1), (8, 5), (8, 0), (6, 5)],
    [(2, 0), (0, 6), (5, 7), (1, 0)],
    [(1, 2), (8, 8), (5, 0), (3, 5)],
    [(6, 1), (8, 7), (7, 1), (1, 4)],
    [(1, 0), (7, 7), (3, 8), (2, 2)],
    [(2, 2), (6, 6), (3, 0), (4, 7)],
    [(7, 3), (0, 0), (2, 1), (5, 8)],
    [(8, 1), (0, 8), (5, 3), (1, 8)],
    [(7, 1), (6, 6), (0, 6), (8, 4)],
    [(1, 6), (7, 3), (5, 3), (7, 7)],
    [(6, 2), (0, 8), (1, 4), (5, 1)],
    [(1, 8), (7, 5), (2, 5), (7, 7)],
    [(8, 3), (4, 5), (3, 2), (8, 5)],
]
HARD_ANSWERS = [0, 24, 23, 22, 24, 22, 20, 19, 31, 20,
                19, 20, 20, 20, 24, 18, 17, 19, 18, 16]
HARD_GRIDS = [with_cells([(terminals[0], 2), (terminals[1], 2),
                          (terminals[2], 3), (terminals[3], 3)])
              for terminals in HARD_TERMINALS]
assert [label_dp(9, 9, grid) for grid in HARD_GRIDS] == HARD_ANSWERS


def random_small(rng):
    height = rng.randint(2, 4)
    width = rng.randint(2, 4)
    grid = [[0] * width for _ in range(height)]
    cells = [(r, c) for r in range(height) for c in range(width)]
    rng.shuffle(cells)
    free_count = 4 + rng.randint(0, min(6, len(cells) - 4))
    free = cells[:free_count]
    for (r, c) in cells[free_count:]:
        grid[r][c] = 1
    for (r, c), value in zip(free[:4], (2, 2, 3, 3)):
        grid[r][c] = value
    return grid


def random_block(rng, count):
    return datasets_text([random_small(rng) for _ in range(count)])


def exhaustive_cases():
    positions = [(r, c) for r in range(2) for c in range(3)]
    cases = []
    for twos in itertools.combinations(positions, 2):
        rest = [cell for cell in positions if cell not in twos]
        for threes in itertools.combinations(rest, 2):
            grid = [[0, 0, 0], [0, 0, 0]]
            for (r, c) in twos:
                grid[r][c] = 2
            for (r, c) in threes:
                grid[r][c] = 3
            cases.append(grid)
    for group in range(0, len(cases), 10):
        yield f"g{group:03d}", datasets_text(cases[group:group + 10])


small_rng = random.Random(20261204)

check_rng = random.Random(20261206)
for _ in range(8):
    check_grid = random_small(check_rng)
    assert label_dp(len(check_grid), len(check_grid[0]), check_grid) == \
        brute(len(check_grid), len(check_grid[0]), check_grid)

suite = Suite("MMAHWIRE", oracle, ROOT, level=2,
              max_input_bytes=len(datasets_text(HARD_GRIDS)),
              max_output_bytes=12)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    datasets_text([[[2, 2], [3, 3]]]),
    datasets_text([[[2, 0], [0, 3]]]),
    datasets_text([[[2, 3], [3, 2]]]),
    datasets_text([[[2, 2, 0], [0, 3, 3]]]),
    datasets_text([[[2, 2, 0], [1, 1, 1], [0, 3, 3]]]),
])
suite.add("03_boundary", "corners",
          datasets_text([with_cells([((0, 0), 2), ((0, 8), 2), ((8, 0), 3), ((8, 8), 3)])]),
          expected="16\n")
suite.add("03_boundary", "adjacent", datasets_text([adjacent_grid()]), expected="2\n")
suite.add("03_boundary", "crossing",
          datasets_text([with_cells([((4, 0), 2), ((4, 8), 2), ((0, 4), 3), ((8, 4), 3)])]),
          expected="0\n")
suite.add("03_boundary", "wide", datasets_text([
    with_cells([((0, 0), 2), ((0, 8), 2), ((1, 0), 3), ((1, 8), 3)], height=2, width=9)]),
          expected="16\n")
suite.add("03_boundary", "tall", datasets_text([
    with_cells([((0, 0), 2), ((8, 0), 2), ((0, 1), 3), ((8, 1), 3)], height=9, width=2)]),
          expected="16\n")
suite.add("04_structured", "corridors",
          datasets_text([corridor_grid([0, 8])]), expected="16\n")
suite.add("04_structured", "blocks",
          datasets_text([with_cells([((0, 0), 2), ((0, 1), 2), ((1, 0), 3), ((1, 1), 3)])]),
          expected="2\n")
suite.add("04_structured", "same_row",
          datasets_text([with_cells([((4, 0), 2), ((4, 1), 2), ((4, 7), 3), ((4, 8), 3)])]),
          expected="2\n")
suite.add("04_structured", "row_ends",
          datasets_text([with_cells([((0, 0), 2), ((0, 1), 2), ((0, 7), 3), ((0, 8), 3)])]),
          expected="2\n")
suite.add("04_structured", "diagonal",
          datasets_text([with_cells([((0, 0), 2), ((1, 1), 2), ((7, 7), 3), ((8, 8), 3)])]),
          expected="4\n")
suite.add("05_adversarial", "crossed",
          datasets_text([crossed_variant(0)]), expected="0\n")
suite.add("05_adversarial", "crossed_swapped",
          datasets_text([crossed_variant(1)]), expected="0\n")
suite.add("05_adversarial", "crossed_obstacle",
          datasets_text([with_cells([((0, 0), 2), ((8, 8), 2), ((0, 8), 3), ((8, 0), 3),
                                     ((4, 4), 1)])]), expected="0\n")
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full",
          datasets_text([adjacent_grid(),
                         with_cells([((0, 0), 2), ((0, 1), 2), ((8, 7), 3), ((8, 8), 3)]),
                         with_cells([((0, 0), 2), ((1, 0), 2), ((0, 8), 3), ((1, 8), 3)]),
                         with_cells([((0, 0), 2), ((0, 1), 2), ((8, 0), 3), ((8, 1), 3)]),
                         with_cells([((4, 4), 2), ((4, 5), 2), ((5, 4), 3), ((5, 5), 3)]),
                         with_cells([((0, 0), 2), ((0, 1), 2), ((2, 2), 3), ((2, 3), 3)]),
                         with_cells([((0, 0), 2), ((0, 1), 2), ((6, 6), 3), ((6, 7), 3)]),
                         with_cells([((0, 0), 2), ((0, 1), 2), ((3, 3), 3), ((3, 4), 3)]),
                         with_cells([((0, 0), 2), ((0, 1), 2), ((7, 7), 3), ((7, 8), 3)]),
                         with_cells([((0, 0), 2), ((0, 1), 2), ((8, 4), 3), ((8, 5), 3)])]),
          expected="2\n" * 10)
suite.add("09_max_output", "full",
          datasets_text([with_cells([((0, 0), 2), ((0, 1), 2), ((8, 8), 3), ((8, 7), 3)]),
                         with_cells([((0, 0), 2), ((1, 1), 2), ((8, 8), 3), ((7, 7), 3)]),
                         with_cells([((0, 0), 2), ((0, 2), 2), ((8, 0), 3), ((8, 2), 3)]),
                         with_cells([((0, 0), 2), ((0, 1), 2), ((1, 0), 3), ((1, 1), 3)]),
                         with_cells([((4, 0), 2), ((4, 1), 2), ((4, 4), 3), ((4, 5), 3)]),
                         with_cells([((0, 0), 2), ((0, 1), 2), ((8, 8), 3), ((8, 7), 3)])]),
          expected="2\n4\n4\n2\n2\n2\n")
suite.add_many("10_format", [
    datasets_text([[[2, 2], [3, 3]]]).replace("\n", "\r\n"),
    "\n" + datasets_text([[[2, 2], [3, 3]]]),
    datasets_text([[[2, 2], [3, 3]]]).replace(" ", "\t"),
    datasets_text([[[2, 2], [3, 3]]]).replace(" ", "  "),
    "2 2\n2 2\n3 3\n\n0 0\n",
])
suite.add("11_state", "repeat_adjacent",
          datasets_text([adjacent_grid()] * 8), expected="2\n" * 8)
suite.add("11_state", "mixed",
          datasets_text([crossed_variant(0), adjacent_grid(), crossed_variant(0), adjacent_grid()]),
          expected="0\n2\n0\n2\n")
suite.add("11_state", "repeat_small",
          datasets_text([with_cells([((0, 0), 2), ((0, 1), 2), ((2, 2), 3), ((2, 3), 3)])] * 6),
          expected="2\n" * 6)
suite.add("12_numeric", "corners",
          datasets_text([with_cells([((0, 0), 2), ((0, 8), 2), ((4, 0), 3), ((4, 8), 3)])]),
          expected="16\n")
suite.add("12_numeric", "row_middle",
          datasets_text([with_cells([((2, 2), 2), ((2, 3), 2), ((6, 6), 3), ((6, 7), 3)])]),
          expected="2\n")
suite.add("12_numeric", "rows_apart",
          datasets_text([with_cells([((0, 4), 2), ((0, 5), 2), ((8, 4), 3), ((8, 5), 3)])]),
          expected="2\n")
suite.add("13_long_run", "full",
          datasets_text([crossed_variant(0), crossed_variant(1),
                         with_cells([((0, 0), 2), ((8, 8), 2), ((0, 8), 3), ((8, 0), 3),
                                     ((5, 5), 1)]),
                         adjacent_grid(), adjacent_grid()]),
          expected="0\n0\n0\n2\n2\n")
suite.add("13_long_run", "many_hard",
          datasets_text(HARD_GRIDS),
          expected="".join(f"{value}\n" for value in HARD_ANSWERS))
suite.add("14_extreme", "full",
          datasets_text([with_cells([((0, 0), 2), ((0, 8), 2), ((8, 0), 3), ((8, 8), 3)]),
                         corridor_grid([0, 8])]),
          expected="16\n16\n")
suite.add_many("15_envelope", [
    "2\r\n2\r\n2 2\r\n3 3\r\n0 0",
    "\r\n\r\n2\t2\n2\t2\n3\t3\n0 0\n",
    "002\n002\n0002 0002\n0003 0003\n0 0\n",
    "2 2\n2 2\n3 3\n\n\n0 0\n\n",
])
suite.add("17_memory", "full",
          datasets_text([with_cells([((0, 0), 2), ((8, 8), 2), ((8, 0), 3), ((0, 8), 3),
                                     ((3, 3), 1)])]), expected="0\n")
suite.add("20_heuristic_trap", "greedy",
          datasets_text([[[0, 0, 0, 2, 0],
                          [0, 0, 1, 0, 3],
                          [0, 0, 0, 0, 1],
                          [0, 3, 2, 0, 0],
                          [0, 0, 0, 0, 0]]]), expected="13\n")
suite.skip("16_recursion",
            "the grid is at most nine by nine and both the frontier DP and its BFS bound are iterative")
suite.skip("18_precision",
            "the grid stores small integers and the answer is a cell-edge count with no floating point")
suite.skip("19_collision",
            "the statement has no hash container or string keys, only a small integer grid")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
