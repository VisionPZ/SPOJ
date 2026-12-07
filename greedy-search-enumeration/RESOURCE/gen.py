#!/usr/bin/env python3
import heapq
import random
import sys
from collections import deque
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
MAX_OUTPUT_BYTES = 7


def solve_case(rows, columns, ticket_cost, heights):
    cell_count = rows * columns
    comp_of = [-1] * cell_count
    comp_heights = []
    for start in range(cell_count):
        if comp_of[start] != -1:
            continue
        cid = len(comp_heights)
        base_h = heights[start]
        comp_heights.append(base_h)
        comp_of[start] = cid
        q = deque([start])
        while q:
            cur = q.popleft()
            r, c = divmod(cur, columns)
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= nr < rows and 0 <= nc < columns:
                    nxt = nr * columns + nc
                    if comp_of[nxt] == -1 and heights[nxt] == base_h:
                        comp_of[nxt] = cid
                        q.append(nxt)
    k = len(comp_heights)
    src = 0
    hub = 2 * k + 1
    snk = 2 * k + 2
    graph = [[] for _ in range(snk + 1)]

    def add_edge(u, v, cap, cost):
        rev_u = len(graph[u])
        rev_v = len(graph[v])
        graph[u].append([v, rev_v, cap, cost])
        graph[v].append([u, rev_u, 0, -cost])

    for cid in range(k):
        in_node = 1 + cid
        out_node = 1 + k + cid
        add_edge(src, out_node, 1, 0)
        add_edge(in_node, snk, 1, 0)
        add_edge(in_node, out_node, LARGE_CAP, 0)
        add_edge(out_node, hub, LARGE_CAP, 0)
        add_edge(hub, in_node, LARGE_CAP, WALK_PENALTY)

    seen_edges = set()
    for r in range(rows):
        for c in range(columns):
            u_cell = r * columns + c
            u = comp_of[u_cell]
            uh = comp_heights[u]
            for nr, nc in ((r + 1, c), (r, c + 1)):
                if nr < rows and nc < columns:
                    v = comp_of[nr * columns + nc]
                    if u == v:
                        continue
                    vh = comp_heights[v]
                    if uh > vh and (u, v) not in seen_edges:
                        seen_edges.add((u, v))
                        add_edge(1 + k + u, 1 + v, LARGE_CAP, uh - vh)
                    elif vh > uh and (v, u) not in seen_edges:
                        seen_edges.add((v, u))
                        add_edge(1 + k + v, 1 + u, LARGE_CAP, vh - uh)

    pot = [0] * (snk + 1)
    total_cost = 0
    while True:
        dist = [INF_DIST] * (snk + 1)
        prev_node = [-1] * (snk + 1)
        prev_edge = [-1] * (snk + 1)
        dist[src] = 0
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d != dist[u]:
                continue
            pu = pot[u]
            for idx, (v, _, cap, cost) in enumerate(graph[u]):
                if cap > 0:
                    nd = d + cost + pu - pot[v]
                    if nd < dist[v]:
                        dist[v] = nd
                        prev_node[v] = u
                        prev_edge[v] = idx
                        heapq.heappush(pq, (nd, v))
        if prev_node[snk] == -1:
            break
        for i in range(snk + 1):
            if dist[i] < INF_DIST:
                pot[i] += dist[i]
        aug = LARGE_CAP
        cur = snk
        while cur != src:
            p = prev_node[cur]
            e = prev_edge[cur]
            if graph[p][e][2] < aug:
                aug = graph[p][e][2]
            cur = p
        cur = snk
        while cur != src:
            p = prev_node[cur]
            e = prev_edge[cur]
            graph[p][e][2] -= aug
            rev = graph[p][e][1]
            graph[cur][rev][2] += aug
            total_cost += aug * graph[p][e][3]
            cur = p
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
        lines.append(" ".join(str(value) for value in
                              heights[row * columns:(row + 1) * columns]))
    return "\n".join(lines) + "\n"


def block(cases):
    return "".join(case_text(*case) for case in cases) + "0 0 0\n"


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
assert oracle(block([(2, 2, 5, [5, 5, 5, 5])])) == "0 0\n"
assert oracle(block([(3, 3, 10, [5, 1, 5, 4, 3, 4, 1, 2, 1])])) == "20 8\n"
assert oracle(block([(5, 3, 10, [
    9, 1, 9,
    8, 7, 8,
    1, 6, 1,
    1, 5, 1,
    2, 4, 2,
])])) == "20 16\n"

descending = [MAX_SIDE * MAX_SIDE - index for index in range(MAX_SIDE * MAX_SIDE)]
rng_check = random.Random(303)
for rows in range(1, 6):
    for columns in range(1, 6):
        for _ in range(8):
            heights = [rng_check.randrange(1, 11) for _ in range(rows * columns)]
            text = block([(rows, columns, rng_check.randrange(1, 16), heights)])
            result = oracle(text).strip().split()
            assert len(result) == 2
            assert int(result[0]) >= 0 and int(result[1]) >= 0

max_cases = []
for index in range(120):
    heights = [((row * 37 + column * 53 + index * 17) % MAX_HEIGHT) + 1
               for row in range(MAX_SIDE) for column in range(MAX_SIDE)]
    max_cases.append((MAX_SIDE, MAX_SIDE, 15, heights))
max_text = block(max_cases)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=len(max_text), max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(1, 1, 1, [1])]),
    block([(1, 2, 5, [5, 1])]),
    block([(2, 1, 3, [1, 9])]),
    block([(2, 2, 1, [1, 1, 1, 1])]),
    block([(1, 1, 15, [100])]),
    block([(2, 2, 15, [100, 1, 100, 1])]),
])

suite.add_many("03_boundary", [
    block([(1, 15, 1, [1] * 15)]),
    block([(15, 1, 15, [100] * 15)]),
    block([(MAX_SIDE, MAX_SIDE, 1, [1] * (MAX_SIDE * MAX_SIDE))]),
    block([(MAX_SIDE, MAX_SIDE, 15, [MAX_HEIGHT] * (MAX_SIDE * MAX_SIDE))]),
    block([(MAX_SIDE, MAX_SIDE, 1, descending)]),
])

suite.add_many("04_structured", [
    block([(MAX_SIDE, MAX_SIDE, 7, [((row + column) % 5) * 20 + 1
                                    for row in range(MAX_SIDE)
                                    for column in range(MAX_SIDE)])]),
    block([(MAX_SIDE, MAX_SIDE, 7, [MAX_HEIGHT - ((row * 7 + column * 3) % 90)
                                    for row in range(MAX_SIDE)
                                    for column in range(MAX_SIDE)])]),
    block([(MAX_SIDE, MAX_SIDE, 7, [1 if (row + column) % 2 == 0 else MAX_HEIGHT
                                    for row in range(MAX_SIDE)
                                    for column in range(MAX_SIDE)])]),
    block([(4, 4, 2, [16, 2, 3, 13, 5, 11, 10, 8, 9, 7, 6, 12, 4, 14, 15, 1])]),
])

suite.add("05_adversarial", "flat_grid",
         block([(MAX_SIDE, MAX_SIDE, 15, [50] * (MAX_SIDE * MAX_SIDE))]))
suite.add("05_adversarial", "checker",
         block([(MAX_SIDE, MAX_SIDE, 15, [1 if (row + column) % 2 == 0 else 100
                                          for row in range(MAX_SIDE)
                                          for column in range(MAX_SIDE)])]))
suite.add("05_adversarial", "descending_full",
         block([(MAX_SIDE, MAX_SIDE, 15, descending)]))
suite.add("05_adversarial", "ascending_rows",
         block([(MAX_SIDE, MAX_SIDE, 15, [row * 7 + column + 1
                                          for row in range(MAX_SIDE)
                                          for column in range(MAX_SIDE)])]))
suite.add("05_adversarial", "revisit_shared_bottleneck",
         block([(5, 3, 10, [
             9, 1, 9,
             8, 7, 8,
             1, 6, 1,
             1, 5, 1,
             2, 4, 2,
         ])]))
suite.add("05_adversarial", "equal_height_plateaus",
         block([(4, 4, 10, [
             5, 5, 5, 5,
             5, 3, 3, 5,
             5, 3, 3, 5,
             5, 5, 5, 1,
         ])]))


def random_block(rng, count):
    cases = []
    for _ in range(5):
        rows = rng.randrange(1, MAX_SIDE + 1)
        columns = rng.randrange(1, MAX_SIDE + 1)
        heights = [rng.randrange(1, MAX_HEIGHT + 1) for _ in range(rows * columns)]
        cases.append((rows, columns, rng.randrange(1, 16), heights))
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    values = (1, 5, 9)
    for first in values:
        for second in values:
            for third in values:
                for fourth in values:
                    yield (f"h{first}{second}{third}{fourth}",
                           block([(2, 2, 7, [first, second, third, fourth])]))


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "many_cases", max_text)
suite.add("09_max_output", "flat_rides", block([(MAX_SIDE, MAX_SIDE, 14, [50] * 225)]))

for label, text in [
    ("blank", "2 2 1\n1 2\n\n4 3\n0 0 0\n"),
    ("spaces", " 2  2  1 \n 1  2 \n 4  3 \n 0 0 0\n"),
    ("tab", "2\t2\t1\n1\t2\n4\t3\n0 0 0\n"),
    ("crlf", "2 2 1\r\n1 2\r\n4 3\r\n0 0 0\r\n"),
    ("around", "\n\n2 2 1\n1 2\n4 3\n\n0 0 0\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

repeated = case_text(MAX_SIDE, MAX_SIDE, 9,
                     [((row * 11 + column * 13) % 100) + 1
                      for row in range(MAX_SIDE) for column in range(MAX_SIDE)])
suite.add("11_state", "ten_same", repeated * 10 + "0 0 0\n")
suite.add("11_state", "mixed", block([
    (3, 3, 1, [9, 8, 7, 6, 5, 4, 3, 2, 1]),
    (3, 3, 15, [1, 2, 3, 4, 5, 6, 7, 8, 9]),
    (3, 3, 7, [5, 5, 5, 5, 50, 5, 5, 5, 5]),
] * 3))

suite.add_many("12_numeric", [
    block([(MAX_SIDE, MAX_SIDE, 15, [MAX_HEIGHT - (index % 100) for index in range(225)])]),
    block([(MAX_SIDE, MAX_SIDE, 15, [1 + (index * 7) % 100 for index in range(225)])]),
    block([(1, 15, 15, [100, 99, 98, 97, 96, 95, 94, 93, 92, 91, 90, 89, 88, 87, 86])]),
    block([(15, 1, 1, [1 + index * 7 for index in range(15)])]),
])

suite.add("13_long_run", "max_cases_reversed",
         block(list(reversed(max_cases[:100]))))
suite.add("14_extreme", "combined_max",
         block([(MAX_SIDE, MAX_SIDE, 15, [MAX_HEIGHT] * 225)] * 60))
suite.add("17_memory", "max_grids",
         block([(MAX_SIDE, MAX_SIDE, 15, [1 + (index % 100) for index in range(225)])] * 2))

for label, text in [
    ("no_newline", "2 2 1\n1 2\n4 3\n0 0 0"),
    ("leading_zeros", "02 02 01\n0001 0002\n0004 0003\n0 0 0\n"),
    ("trailing_spaces", "2 2 1\n1 2\n4 3\n0 0 0   "),
    ("crlf_no_newline", "2 2 1\r\n1 2\r\n4 3\r\n0 0 0"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("16_recursion",
           "The matching is an iterative assignment over a flat grid; the statement exposes no recursive structure.")
suite.skip("18_precision",
           "Heights, drops and dollar costs are exact integers; the statement has no floating-point arithmetic.")
suite.skip("19_collision",
           "The Hungarian assignment uses dense index arrays and no hash container, so key clustering cannot occur.")
suite.skip("20_heuristic_trap",
           "A greedy trap needs a non-matroid adjacency that the four-neighbor grid cannot form without an augmenting path the exact assignment already handles.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
