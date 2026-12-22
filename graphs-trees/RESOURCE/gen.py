#!/usr/bin/env python3
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for parent in ROOT.parents:
    found = False
    for candidate in (parent / "skills" / "spoj" / "tools", parent / "bin"):
        if (candidate / "spoj_hardcases.py").exists():
            sys.path.insert(0, str(candidate))
            found = True
            break
    if found:
        break
from spoj_hardcases import Suite

CODE = "RESOURCE"
MAX_SIDE = 15
MAX_HEIGHT = 100
WALK_PENALTY = 10 ** 9
LARGE_CAP = 10 ** 6
INF_DIST = 10 ** 18


def solve_case(rows, columns, ticket_cost, heights):
    cell_count = rows * columns
    src = 0
    hub = 2 * cell_count + 1
    snk = 2 * cell_count + 2
    graph = [[] for _ in range(snk + 1)]

    def add_edge(from_node, to_node, cap, cost):
        rev_from = len(graph[from_node])
        rev_to = len(graph[to_node])
        graph[from_node].append([to_node, rev_to, cap, cost])
        graph[to_node].append([from_node, rev_from, 0, -cost])

    for cell in range(cell_count):
        in_node = 1 + cell
        out_node = 1 + cell_count + cell
        add_edge(src, out_node, 1, 0)
        add_edge(in_node, snk, 1, 0)
        add_edge(in_node, out_node, LARGE_CAP, 0)
        add_edge(out_node, hub, LARGE_CAP, 0)
        add_edge(hub, in_node, LARGE_CAP, WALK_PENALTY)

    for row in range(rows):
        for col in range(columns):
            u_cell = row * columns + col
            u_height = heights[u_cell]
            for next_row, next_col in ((row + 1, col), (row, col + 1)):
                if next_row < rows and next_col < columns:
                    v_cell = next_row * columns + next_col
                    v_height = heights[v_cell]
                    if u_height > v_height:
                        add_edge(1 + cell_count + u_cell, 1 + v_cell, LARGE_CAP, u_height - v_height)
                    elif v_height > u_height:
                        add_edge(1 + cell_count + v_cell, 1 + u_cell, LARGE_CAP, v_height - u_height)

    pot = [0] * (snk + 1)
    total_cost = 0
    while True:
        dist = [INF_DIST] * (snk + 1)
        prev_node = [-1] * (snk + 1)
        prev_edge = [-1] * (snk + 1)
        dist[src] = 0
        pq = [(0, src)]
        while pq:
            cur_dist, u_node = heapq.heappop(pq)
            if cur_dist != dist[u_node]:
                continue
            pu = pot[u_node]
            for edge_idx, (v_node, _, cap, cost) in enumerate(graph[u_node]):
                if cap > 0:
                    next_dist = cur_dist + cost + pu - pot[v_node]
                    if next_dist < dist[v_node]:
                        dist[v_node] = next_dist
                        prev_node[v_node] = u_node
                        prev_edge[v_node] = edge_idx
                        heapq.heappush(pq, (next_dist, v_node))
        if prev_node[snk] == -1:
            break
        for node_idx in range(snk + 1):
            if dist[node_idx] < INF_DIST:
                pot[node_idx] += dist[node_idx]
        aug = LARGE_CAP
        cur = snk
        while cur != src:
            parent = prev_node[cur]
            edge_idx = prev_edge[cur]
            if graph[parent][edge_idx][2] < aug:
                aug = graph[parent][edge_idx][2]
            cur = parent
        cur = snk
        while cur != src:
            parent = prev_node[cur]
            edge_idx = prev_edge[cur]
            graph[parent][edge_idx][2] -= aug
            rev_idx = graph[parent][edge_idx][1]
            graph[cur][rev_idx][2] += aug
            total_cost += aug * graph[parent][edge_idx][3]
            cur = parent
    paths = total_cost // WALK_PENALTY
    effort = total_cost % WALK_PENALTY
    rides = paths - 1
    return rides * ticket_cost, effort


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    lines = []
    while cursor + 2 < len(tokens):
        rows = tokens[cursor]
        columns = tokens[cursor + 1]
        ticket_cost = tokens[cursor + 2]
        cursor += 3
        if rows == 0 and columns == 0 and ticket_cost == 0:
            break
        cell_count = rows * columns
        heights = tokens[cursor:cursor + cell_count]
        cursor += cell_count
        dollars, effort = solve_case(rows, columns, ticket_cost, heights)
        lines.append(f"{dollars} {effort}")
    return "\n".join(lines) + "\n"


def case_text(rows, columns, ticket_cost, heights):
    lines = [f"{rows} {columns} {ticket_cost}"]
    for row in range(rows):
        lines.append(" ".join(str(value) for value in heights[row * columns:(row + 1) * columns]))
    return "\n".join(lines) + "\n"


def block(cases):
    return "".join(case_text(*case) for case in cases) + "0 0 0\n"


def snake_heights(rows, columns, max_height=100):
    grid = [0] * (rows * columns)
    step = 0
    for row in range(rows):
        col_iter = range(columns) if row % 2 == 0 else range(columns - 1, -1, -1)
        for col in col_iter:
            value = max_height - step
            if value < 1:
                value = 1
            grid[row * columns + col] = value
            step += 1
    return grid


SAMPLE = """2 2 1
1 2
4 3
3 3 7
1 2 1
4 5 3
1 2 1
0 0 0
"""
SAMPLE_OUT = "0 3\n21 8\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle(block([(2, 2, 5, [5, 5, 5, 5])])) == "15 0\n"
assert oracle(block([(3, 3, 10, [5, 1, 5, 4, 3, 4, 1, 2, 1])])) == "20 8\n"
assert oracle(block([(5, 3, 10, [
    9, 1, 9,
    8, 7, 8,
    1, 6, 1,
    1, 5, 1,
    2, 4, 2,
])])) == "40 16\n"

descending = [max(1, MAX_HEIGHT - (index * 99) // (MAX_SIDE * MAX_SIDE - 1)) for index in range(MAX_SIDE * MAX_SIDE)]
checker_grid = [1 if (row + col) % 2 == 0 else MAX_HEIGHT for row in range(MAX_SIDE) for col in range(MAX_SIDE)]
checker_case = case_text(MAX_SIDE, MAX_SIDE, 15, checker_grid)
max_out_text = checker_case * 60 + "0 0 0\n"
max_out_expected = "1680 11088\n" * 60

max_cases = []
for index in range(60):
    heights = [((row * 37 + col * 53 + index * 17) % MAX_HEIGHT) + 1
               for row in range(MAX_SIDE) for col in range(MAX_SIDE)]
    max_cases.append((MAX_SIDE, MAX_SIDE, 15, heights))
max_text = block(max_cases)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=len(max_text), max_output_bytes=len(max_out_expected))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(1, 1, 1, [1])]),
    block([(1, 1, 15, [0])]),
    block([(1, 2, 5, [5, 1])]),
    block([(2, 1, 3, [1, 9])]),
    block([(2, 2, 1, [1, 1, 1, 1])]),
    block([(2, 2, 15, [100, 1, 100, 1])]),
])

suite.add_many("03_boundary", [
    block([(1, 15, 1, [1] * 15)]),
    block([(15, 1, 15, [100] * 15)]),
    block([(MAX_SIDE, MAX_SIDE, 1, [0] * (MAX_SIDE * MAX_SIDE))]),
    block([(MAX_SIDE, MAX_SIDE, 15, [MAX_HEIGHT] * (MAX_SIDE * MAX_SIDE))]),
    block([(MAX_SIDE, MAX_SIDE, 1, descending)]),
])

suite.add_many("04_structured", [
    block([(MAX_SIDE, MAX_SIDE, 7, [((row + col) % 5) * 20 + 1
                                    for row in range(MAX_SIDE)
                                    for col in range(MAX_SIDE)])]),
    block([(MAX_SIDE, MAX_SIDE, 7, [MAX_HEIGHT - ((row * 7 + col * 3) % 90)
                                    for row in range(MAX_SIDE)
                                    for col in range(MAX_SIDE)])]),
    block([(MAX_SIDE, MAX_SIDE, 7, checker_grid)]),
    block([(4, 4, 2, [16, 2, 3, 13, 5, 11, 10, 8, 9, 7, 6, 12, 4, 14, 15, 1])]),
])

suite.add("05_adversarial", "flat_grid",
          block([(MAX_SIDE, MAX_SIDE, 15, [50] * (MAX_SIDE * MAX_SIDE))]))
suite.add("05_adversarial", "checker",
          block([(MAX_SIDE, MAX_SIDE, 15, checker_grid)]))
suite.add("05_adversarial", "descending_full",
          block([(MAX_SIDE, MAX_SIDE, 15, descending)]))
suite.add("05_adversarial", "ascending_rows",
          block([(MAX_SIDE, MAX_SIDE, 15, [1 + ((row * 7 + col) % MAX_HEIGHT)
                                           for row in range(MAX_SIDE)
                                           for col in range(MAX_SIDE)])]))
suite.add("05_adversarial", "equal_height_plateaus",
          block([(4, 4, 10, [
              5, 5, 5, 5,
              5, 3, 3, 5,
              5, 3, 3, 5,
              5, 5, 5, 1,
          ])]))
suite.add("05_adversarial", "high_plateau_moat",
          block([(5, 5, 15, [
              100, 100, 100, 100, 100,
              100, 1, 50, 1, 100,
              100, 50, 80, 50, 100,
              100, 1, 50, 1, 100,
              100, 100, 100, 100, 100,
          ])]))


def random_block(rng, count):
    cases = []
    for _ in range(5):
        rows = rng.randrange(1, MAX_SIDE + 1)
        columns = rng.randrange(1, MAX_SIDE + 1)
        heights = [rng.randrange(0, MAX_HEIGHT + 1) for _ in range(rows * columns)]
        cases.append((rows, columns, rng.randrange(1, 16), heights))
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    values = (0, 5, 9)
    for first in values:
        for second in values:
            for third in values:
                for fourth in values:
                    yield (f"h{first}{second}{third}{fourth}",
                           block([(2, 2, 7, [first, second, third, fourth])]))


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "many_cases", max_text)
suite.add("09_max_output", "checker_many", max_out_text, expected=max_out_expected)

for label, text in [
    ("blank", "2 2 1\n1 2\n\n4 3\n0 0 0\n"),
    ("spaces", " 2  2  1 \n 1  2 \n 4  3 \n 0 0 0\n"),
    ("tab", "2\t2\t1\n1\t2\n4\t3\n0 0 0\n"),
    ("crlf", "2 2 1\r\n1 2\r\n4 3\r\n0 0 0\r\n"),
    ("around", "\n\n2 2 1\n1 2\n4 3\n\n0 0 0\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

repeated = case_text(MAX_SIDE, MAX_SIDE, 9,
                     [((row * 11 + col * 13) % 100) + 1
                      for row in range(MAX_SIDE) for col in range(MAX_SIDE)])
suite.add("11_state", "ten_same", repeated * 10 + "0 0 0\n")
suite.add("11_state", "mixed", block([
    (3, 3, 1, [9, 8, 7, 6, 5, 4, 3, 2, 1]),
    (3, 3, 15, [1, 2, 3, 4, 5, 6, 7, 8, 9]),
    (3, 3, 7, [5, 5, 5, 5, 50, 5, 5, 5, 5]),
] * 3))

suite.add_many("12_numeric", [
    block([(MAX_SIDE, MAX_SIDE, 15, [MAX_HEIGHT - (index % 101) for index in range(225)])]),
    block([(MAX_SIDE, MAX_SIDE, 15, [1 + (index * 7) % 100 for index in range(225)])]),
    block([(1, 15, 15, [100, 99, 98, 97, 96, 95, 94, 93, 92, 91, 90, 89, 88, 87, 86])]),
    block([(15, 1, 1, [index * 7 for index in range(15)])]),
])

suite.add("13_long_run", "max_cases_reversed",
          block(list(reversed(max_cases))))
suite.add("14_extreme", "combined_max",
          block([(MAX_SIDE, MAX_SIDE, 15, checker_grid)] * 3 + max_cases[:37]))

for label, text in [
    ("no_newline", "2 2 1\n1 2\n4 3\n0 0 0"),
    ("leading_zeros", "02 02 01\n0001 0002\n0004 0003\n0 0 0\n"),
    ("trailing_spaces", "2 2 1\n1 2\n4 3\n0 0 0   "),
    ("crlf_no_newline", "2 2 1\r\n1 2\r\n4 3\r\n0 0 0"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.add("16_recursion", "descending_snake",
          block([(MAX_SIDE, MAX_SIDE, 15, snake_heights(MAX_SIDE, MAX_SIDE, MAX_HEIGHT))]))
suite.add("17_memory", "max_grids",
          block([(MAX_SIDE, MAX_SIDE, 15, [1 + (index % 100) for index in range(225)])] * 2))

suite.add("20_heuristic_trap", "revisit_shared_bottleneck",
          block([(5, 3, 10, [
              9, 1, 9,
              8, 7, 8,
              1, 6, 1,
              1, 5, 1,
              2, 4, 2,
          ])]))
suite.add("20_heuristic_trap", "steep_greedy_fails",
          block([(4, 4, 10, [
              10, 9, 1, 10,
              8, 7, 6, 9,
              1, 5, 4, 8,
              2, 3, 1, 7,
          ])]))

suite.skip("18_precision",
           "Station heights, ride fees D, and slope efforts are exact integers with no floating-point operations in the statement.")
suite.skip("19_collision",
           "The grid has at most 225 stations indexed in dense fixed arrays, so no hash table or key clustering can exist.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
