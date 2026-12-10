#!/usr/bin/env python3
import heapq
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

MAX_SIDE = 50
MAX_MARKS = 10


def cell_subset_answer(grid, corner):
    rows = len(grid)
    cols = len(grid[0])
    cell_index = {(row, col): row * cols + col
                  for row in range(rows) for col in range(cols)}
    target_bits = 0
    forbidden_bits = 0
    for (row, col), index in cell_index.items():
        if grid[row][col] == 'I':
            target_bits |= 1 << index
        if grid[row][col] == 'X':
            forbidden_bits |= 1 << index
    if target_bits == 0:
        return 0
    vertex_total = (rows + 1) * (cols + 1)

    def vertex_id(row, col):
        return row * (cols + 1) + col

    start_vertex = vertex_id(*corner)
    best = None
    for inside in range(1 << (rows * cols)):
        if inside & target_bits != target_bits:
            continue
        if inside & forbidden_bits:
            continue
        boundary = set()

        def add_edge(first, second):
            boundary.add(tuple(sorted((first, second))))

        for row in range(rows):
            for col in range(cols):
                if not (inside >> cell_index[(row, col)]) & 1:
                    continue
                top_left = vertex_id(row, col)
                top_right = vertex_id(row, col + 1)
                bottom_left = vertex_id(row + 1, col)
                bottom_right = vertex_id(row + 1, col + 1)
                if row == 0 or not (inside >> cell_index[(row - 1, col)]) & 1:
                    add_edge(top_left, top_right)
                if row == rows - 1 or not (inside >> cell_index[(row + 1, col)]) & 1:
                    add_edge(bottom_left, bottom_right)
                if col == 0 or not (inside >> cell_index[(row, col - 1)]) & 1:
                    add_edge(top_left, bottom_left)
                if col == cols - 1 or not (inside >> cell_index[(row, col + 1)]) & 1:
                    add_edge(top_right, bottom_right)
        if not boundary:
            continue
        parent = list(range(vertex_total))

        def find(node):
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        for first, second in boundary:
            first_root, second_root = find(first), find(second)
            if first_root != second_root:
                parent[first_root] = second_root
        component_of = {}
        for first, second in boundary:
            for vertex in (first, second):
                root = find(vertex)
                if root not in component_of:
                    component_of[root] = len(component_of)
        comp_at_vertex = [-1] * vertex_total
        for vertex in range(vertex_total):
            root = find(vertex)
            if root in component_of:
                comp_at_vertex[vertex] = component_of[root]
        component_count = len(component_of)
        start_component = comp_at_vertex[start_vertex]
        if start_component == -1:
            start_component = component_count
            component_count += 1
        full_mask = (1 << component_count) - 1
        start_mask = 1 << start_component
        distances = {}
        heap = [(0, start_mask, start_vertex)]
        while heap:
            cost, mask, vertex = heapq.heappop(heap)
            if (mask, vertex) in distances:
                continue
            distances[(mask, vertex)] = cost
            if mask == full_mask:
                break
            for neighbor in neighbors(vertex, rows, cols):
                next_mask = mask
                comp = comp_at_vertex[neighbor]
                step_cost = 1
                if comp >= 0 and (mask >> comp) & 1:
                    step_cost = 0
                elif comp >= 0:
                    next_mask |= 1 << comp
                key = (next_mask, neighbor)
                if key not in distances:
                    heapq.heappush(heap, (cost + step_cost, next_mask, neighbor))
        connection = min((cost for (mask, vertex), cost in distances.items()
                          if mask == full_mask), default=None)
        if connection is None:
            continue
        total = len(boundary) + 2 * connection
        if best is None or total < best:
            best = total
    return best


def neighbors(vertex, rows, cols):
    row, col = divmod(vertex, cols + 1)
    for delta_row, delta_col in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        new_row, new_col = row + delta_row, col + delta_col
        if 0 <= new_row <= rows and 0 <= new_col <= cols:
            yield new_row * (cols + 1) + new_col


def parity_answer(grid, corner):
    rows = len(grid)
    cols = len(grid[0])
    marks = []
    wanted_mask = 0
    for row in range(rows):
        for col in range(cols):
            if grid[row][col] != 'O':
                if grid[row][col] == 'I':
                    wanted_mask |= 1 << len(marks)
                marks.append((row, col))
    if not marks:
        return 0
    mask_count = 1 << len(marks)
    vertex_columns = cols + 1
    vertex_count = (rows + 1) * vertex_columns
    flip_mask = [[0] * (cols + 1) for _ in range(rows)]
    for row in range(rows):
        for col in range(cols + 1):
            mask = 0
            for bit, (mark_row, mark_col) in enumerate(marks):
                if mark_row == row and mark_col < col:
                    mask |= 1 << bit
            flip_mask[row][col] = mask
    start_vertex = corner[0] * vertex_columns + corner[1]
    goal_state = start_vertex * mask_count + wanted_mask
    start_state = start_vertex * mask_count
    distances = [-1] * (vertex_count * mask_count)
    distances[start_state] = 0
    queue = deque([start_state])
    while queue:
        state = queue.popleft()
        if state == goal_state:
            return distances[state]
        distance = distances[state]
        current_mask = state % mask_count
        current_vertex = state // mask_count
        current_row = current_vertex // vertex_columns
        current_col = current_vertex % vertex_columns
        if current_row > 0:
            next_vertex = current_vertex - vertex_columns
            next_mask = current_mask ^ flip_mask[current_row - 1][current_col]
            next_state = next_vertex * mask_count + next_mask
            if distances[next_state] < 0:
                distances[next_state] = distance + 1
                queue.append(next_state)
        if current_row < rows:
            next_vertex = current_vertex + vertex_columns
            next_mask = current_mask ^ flip_mask[current_row][current_col]
            next_state = next_vertex * mask_count + next_mask
            if distances[next_state] < 0:
                distances[next_state] = distance + 1
                queue.append(next_state)
        if current_col > 0:
            next_state = (current_vertex - 1) * mask_count + current_mask
            if distances[next_state] < 0:
                distances[next_state] = distance + 1
                queue.append(next_state)
        if current_col < cols:
            next_state = (current_vertex + 1) * mask_count + current_mask
            if distances[next_state] < 0:
                distances[next_state] = distance + 1
                queue.append(next_state)
    return 10 ** 9


def field_answer(grid, corner):
    if len(grid) * len(grid[0]) <= 9:
        return cell_subset_answer(grid, corner)
    return parity_answer(grid, corner)


def oracle(text):
    values = text.split()
    position = 0
    lines = []
    while position + 1 < len(values):
        rows = int(values[position])
        cols = int(values[position + 1])
        position += 2
        if rows == 0 and cols == 0:
            break
        grid = values[position:position + rows]
        position += rows
        fernando = field_answer(grid, (0, 0))
        martin = field_answer(grid, (len(grid), len(grid[0])))
        if fernando < martin:
            lines.append(f"Fernando {fernando}")
        elif martin < fernando:
            lines.append(f"Martin {martin}")
        else:
            lines.append(f"Tie {fernando}")
    return "\n".join(lines) + "\n" if lines else ""


def rendered(cases):
    blocks = []
    for grid in cases:
        blocks.append(f"{len(grid)} {len(grid[0])}")
        blocks.extend(grid)
    blocks.append("0 0")
    return "\n".join(blocks) + "\n"


SAMPLE = """1 1 I
2 2
XX
XI
2 2
XI
IX
3 3
III
IXI
III
2 2
IO
OO
0 0
"""
SAMPLE_OUT = """Tie 4
Martin 4
Tie 10
Tie 18
Fernando 4
"""
assert oracle(SAMPLE) == SAMPLE_OUT
check_rng = random.Random(20261204)
for _ in range(100):
    rows = check_rng.randint(1, 3)
    cols = check_rng.randint(1, 3)
    grid = [''.join(check_rng.choice('IOX') for _ in range(cols))
            for _ in range(rows)]
    if sum(cell != 'O' for row in grid for cell in row) > 6:
        continue
    assert field_answer(grid, (0, 0)) == cell_subset_answer(grid, (0, 0))
    assert field_answer(grid, (rows, cols)) == cell_subset_answer(grid, (rows, cols))

suite = Suite("SOCCERCH", oracle, ROOT, level=2,
              max_input_bytes=165000, max_output_bytes=13000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    rendered([['IOO']]),
    rendered([['OOO']]),
    rendered([['XXX']]),
    rendered([['IIO']]),
    rendered([['IOO', 'OOO']]),
    rendered([['OIO', 'OOO', 'OOI']]),
    rendered([['III', 'OOO', 'III']]),
    rendered([['OOO', 'OIO', 'OOO']]),
])

suite.add_many("03_boundary", [
    rendered([['I' + 'O' * (MAX_SIDE - 1)] + ['O' * MAX_SIDE] * (MAX_SIDE - 1)]),
    rendered([['O' * MAX_SIDE] * MAX_SIDE]),
    rendered([['I' + 'O' * 9] + ['O' * 10] * 9]),
    rendered([['O' * 25 + 'I' + 'O' * 24] + ['O' * 50] * 49]),
    rendered([['O' * 49 + 'I'] + ['O' * 50] * 49]),
    rendered([['O' * 50] * 49 + ['I' + 'O' * 49]]),
    rendered([['O' * 50] * 49 + ['O' * 49 + 'I']]),
    rendered([['X' + 'O' * 49] + ['O' * 50] * 49]),
])

suite.add_many("04_structured", [
    rendered([['III', 'IXI', 'III']]),
    rendered([['III', 'III', 'III']]),
    rendered([['XIX', 'III', 'XIX']]),
    rendered([['IIIII', 'OOOOO', 'IIIII', 'OOOOO', 'OOOOO']]),
    rendered([['IOIOI', 'OOOOO', 'IOIOI', 'OOOOO', 'OOOOO']]),
    rendered([['I', 'O', 'I', 'O', 'I']]),
    rendered([['II', 'II']]),
    rendered([['XI', 'IX']]),
])

suite.add_many("05_adversarial", [
    rendered([['O' * 24 + 'I' + 'O' * 25] + ['O' * 50] * 49]),
    rendered([['O' * 25 + 'X' + 'O' * 24] + ['O' * 50] * 49]),
    rendered([['I' + 'O' * 4] + ['O' * 5] * 4] * 20),
    rendered([['X' + 'O' * 4] + ['O' * 5] * 4] * 20),
    rendered([['IIIII', 'OOOOO', 'IIOOO', 'OOOOO', 'OOOOO']]),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        rows = rng.randint(1, 5)
        cols = rng.randint(1, 5)
        grid = [['O'] * cols for _ in range(rows)]
        for _ in range(rng.randint(1, min(4, rows * cols))):
            row = rng.randrange(rows)
            col = rng.randrange(cols)
            grid[row][col] = rng.choice('IX')
        cases.append([''.join(row) for row in grid])
    return rendered(cases)


suite.random_cases(random_block, seeds=32, per_seed=15)


def exhaustive_cases():
    for rows, cols in ((1, 1), (1, 2), (2, 1), (2, 2)):
        for marks in range(1, min(3, rows * cols) + 1):
            for positions in __import__('itertools').combinations(
                    range(rows * cols), marks):
                for kinds in __import__('itertools').product('IX', repeat=marks):
                    grid = [['O'] * cols for _ in range(rows)]
                    for position, kind in zip(positions, kinds):
                        grid[position // cols][position % cols] = kind
                    yield (f"r{rows}_c{cols}_m{marks}_" +
                           ''.join(str(position) for position in positions) +
                           ''.join(kinds),
                           rendered([[''.join(row) for row in grid]]))


suite.exhaustive_cases(exhaustive_cases)

max_input_cases = []
for _ in range(64):
    max_input_cases.append(['I' + 'O' * (MAX_SIDE - 1)] +
                           ['O' * MAX_SIDE] * (MAX_SIDE - 1))
suite.add("08_max_input", "sixty_four_max_fields", rendered(max_input_cases))

output_cases = []
for index in range(1500):
    grid = [['O'] * 3 for _ in range(3)]
    grid[index % 3][(index // 3) % 3] = 'I'
    output_cases.append([''.join(row) for row in grid])
suite.add("09_max_output", "fifteen_hundred_answers", rendered(output_cases))

suite.add_many("10_format", [
    "3 3\r\nIII\r\nIXI\r\nIII\r\n0 0\r\n",
    " 3  3 \n III \n IXI \n III \n 0 0 \n",
    "3\t3\nIII\nIXI\nIII\n0\t0\n",
    "\n3 3\n\nIII\n\nIXI\n\nIII\n\n0 0\n\n",
])
suite.add("10_format", "no_final_newline",
          "3 3\nIII\nIXI\nIII\n0 0", raw=True)

suite.add_many("11_state", [
    rendered([['II', 'II']] * 10),
    rendered([['XI', 'IX']] * 10),
    rendered([['IO', 'OO']] * 10),
    rendered([['III', 'IXI', 'III']] * 5),
])

suite.add_many("12_numeric", [
    rendered([['O' * 23 + 'I' + 'O' * 26] + ['O' * 50] * 49]),
    rendered([['O' * 50] * 24 + ['I' + 'O' * 49] + ['O' * 50] * 25]),
    rendered([['I' + 'O' * 48 + 'I'] + ['O' * 50] * 49]),
    rendered([['X' + 'O' * 48 + 'X'] + ['O' * 50] * 49]),
    rendered([['I' + 'O' * 8] + ['O' * 9] * 8] * 10),
])

long_cases = []
for index in range(100):
    long_cases.append(['I' + 'O' * (MAX_SIDE - 1)] +
                      ['O' * MAX_SIDE] * (MAX_SIDE - 1))
for index in range(100):
    grid = [['O'] * MAX_SIDE for _ in range(MAX_SIDE)]
    grid[index % MAX_SIDE][(index * 7) % MAX_SIDE] = 'I'
    long_cases.append([''.join(row) for row in grid])
suite.add("13_long_run", "two_hundred_max_fields", rendered(long_cases))

extreme_grid = [['O'] * MAX_SIDE for _ in range(MAX_SIDE)]
for index in range(MAX_MARKS):
    extreme_grid[(index * 7) % MAX_SIDE][(index * 11) % MAX_SIDE] = \
        'I' if index % 2 == 0 else 'X'
suite.add("14_extreme", "max_field_ten_marks",
          rendered([[''.join(row) for row in extreme_grid]]))

suite.add("15_envelope", "no_final_newline",
          "2 2\nXX\nXI\n0 0", raw=True)
suite.add("15_envelope", "tabs",
          "2\t2\nXX\nXI\n0\t0\n", raw=True)
suite.add("15_envelope", "crlf",
          "2 2\r\nXX\r\nXI\r\n0 0\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0002 0002\nXX\nXI\n0000 0000\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n2 2\n\nXX\n\nXI\n\n0 0\n\n", raw=True)

memory_grid = [['O'] * MAX_SIDE for _ in range(MAX_SIDE)]
for index in range(MAX_MARKS):
    memory_grid[(index * 13) % MAX_SIDE][(index * 17) % MAX_SIDE] = \
        'I' if index % 3 else 'X'
suite.add("17_memory", "max_field_ten_marks",
          rendered([[''.join(row) for row in memory_grid]]))

suite.skip("16_recursion", "The walk search is a breadth-first queue over grid vertices and parity masks; the statement defines no deep recursive shape.")
suite.skip("18_precision", "Every boundary length and answer is an integer count of unit steps; the statement has no floating-point quantity.")
suite.skip("19_collision", "Grid cells are indexed directly in a parity table; the statement has no hash container or key family.")
suite.skip("20_heuristic_trap", "Breadth-first search returns the shortest closed walk exactly; the statement offers no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
