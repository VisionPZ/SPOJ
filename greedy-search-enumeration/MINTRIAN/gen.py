#!/usr/bin/env python3
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_VERTICES = 1000
MAX_EDGES = 80000
MAX_TESTS = 200


def is_chordal(vertex_count, edges):
    neighbor_bits = [0] * vertex_count
    for first, second in edges:
        if first == second:
            continue
        neighbor_bits[first] |= 1 << second
        neighbor_bits[second] |= 1 << first
    remaining = (1 << vertex_count) - 1
    while remaining:
        scan_bits = remaining
        simplicial_vertex = -1
        while scan_bits:
            low_bit = scan_bits & -scan_bits
            vertex = low_bit.bit_length() - 1
            scan_bits -= low_bit
            neighborhood = neighbor_bits[vertex] & remaining
            check_bits = neighborhood
            is_clique = True
            while check_bits:
                current_bit = check_bits & -check_bits
                other = current_bit.bit_length() - 1
                check_bits -= current_bit
                if (neighborhood & ~neighbor_bits[other]) & ~current_bit:
                    is_clique = False
                    break
            if is_clique:
                simplicial_vertex = vertex
                break
        if simplicial_vertex < 0:
            return False
        remaining &= ~(1 << simplicial_vertex)
    return True


def solve_text(text):
    numbers = [int(value) for value in re.findall(r"\d+", text)]
    cursor = 0
    count = numbers[cursor]
    cursor += 1
    answers = []
    for _ in range(count):
        vertex_count = numbers[cursor]
        edge_count = numbers[cursor + 1]
        cursor += 2
        edges = []
        for _ in range(edge_count):
            edges.append((numbers[cursor], numbers[cursor + 1]))
            cursor += 2
        answers.append("YES" if is_chordal(vertex_count, edges) else "NO")
    return "\n".join(answers) + "\n"


def oracle(text):
    return solve_text(text)


def format_input(graphs):
    lines = [str(len(graphs))]
    for vertex_count, edges in graphs:
        lines.append(f"n={vertex_count},m={len(edges)}")
        lines.append(" ".join(f"{{{first},{second}}}" for first, second in edges) + " ")
    return "\n".join(lines) + "\n"


def complete_edges(vertex_count):
    return [(first, second) for first in range(vertex_count)
            for second in range(first + 1, vertex_count)]


def path_edges(vertex_count):
    return [(index, index + 1) for index in range(vertex_count - 1)]


def star_edges(vertex_count):
    return [(0, index) for index in range(1, vertex_count)]


def cycle_edges(vertex_count):
    return [(index, (index + 1) % vertex_count) for index in range(vertex_count)]


def band_edges(vertex_count, width):
    edges = []
    for first in range(vertex_count):
        for second in range(first + 1, min(vertex_count, first + width + 1)):
            edges.append((first, second))
    return edges


def clique_union_edges(sizes, offset=0):
    edges = []
    base = offset
    for size in sizes:
        for first in range(size):
            for second in range(first + 1, size):
                edges.append((base + first, base + second))
        base += size
    return edges


def universal_cycle(cycle_length, universal_first=True):
    universal = [(cycle_length, vertex) for vertex in range(cycle_length)]
    cycle = cycle_edges(cycle_length)
    edges = universal + cycle if universal_first else cycle + universal
    return cycle_length + 1, edges


SAMPLE = """2
n=6,m=4
{0,1} {2,3} {3,4} {3,5} 
n=6,m=7
{0,3} {1,2} {1,3} {2,4} {2,5} {3,4} {3,5} 
"""
SAMPLE_OUT = "YES\nNO\n"

assert solve_text(SAMPLE) == SAMPLE_OUT
assert is_chordal(4, [(0, 1), (1, 2), (2, 3), (3, 0)]) is False
assert is_chordal(3, complete_edges(3)) is True
assert is_chordal(*universal_cycle(5)) is False
assert len(clique_union_edges([400, 20, 5])) == MAX_EDGES

suite = Suite("MINTRIAN", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    format_input([(1, []), (2, []), (2, [(0, 1)])]),
    format_input([(0, [])]),
    format_input([(3, complete_edges(3)), (3, path_edges(3)), (4, complete_edges(4))]),
    format_input([(5, [(0, 1), (0, 1), (1, 0)])]),
    format_input([(4, [(0, 1), (2, 3)]), (4, [(0, 2), (1, 2), (2, 3)])]),
])

suite.add_many("03_boundary", [
    format_input([(MAX_VERTICES, [])]),
    format_input([(MAX_VERTICES, [(0, MAX_VERTICES - 1)])]),
    format_input([(MAX_VERTICES, path_edges(MAX_VERTICES))]),
    format_input([(MAX_VERTICES, band_edges(MAX_VERTICES, 83))]),
    format_input([(2, [(0, 1)]), (1, []), (3, [])]),
    format_input([(MAX_VERTICES, star_edges(MAX_VERTICES))]),
])

suite.add_many("04_structured", [
    format_input([(MAX_VERTICES, path_edges(MAX_VERTICES)[::-1])]),
    format_input([(200, complete_edges(200))]),
    format_input([(201, star_edges(201))]),
    format_input([(6, cycle_edges(6))]),
    format_input([(6, cycle_edges(6)), (4, cycle_edges(4)), (5, cycle_edges(5))]),
    format_input([(12, band_edges(12, 3)), (12, band_edges(12, 11))]),
    format_input([(60, [(0, index) for index in range(1, 30)] + [(index, index + 30) for index in range(1, 30)])]),
    format_input([(9, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (3, 4), (4, 5), (4, 6), (5, 6), (6, 7), (4, 7)])]),
])

suite.add_many("05_adversarial", [
    format_input([(5, [(0, 1), (0, 2), (0, 3), (0, 4), (1, 3), (1, 4), (2, 3), (2, 4)])]),
    format_input([universal_cycle(5)]),
    format_input([universal_cycle(7)]),
    format_input([universal_cycle(9)]),
    format_input([universal_cycle(999)]),
    format_input([universal_cycle(7, universal_first=False)]),
    format_input([(MAX_VERTICES, clique_union_edges([399, 21, 5], offset=575))]),
    format_input([(10, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 4)])]),
])


def random_edges(rng, vertex_count):
    probability = rng.choice((0.05, 0.12, 0.25, 0.5, 0.85))
    edges = []
    for first in range(vertex_count):
        for second in range(first + 1, vertex_count):
            if rng.random() < probability:
                edges.append((first, second))
    rng.shuffle(edges)
    return edges


def random_block(rng, count):
    graphs = []
    for _ in range(count):
        vertex_count = rng.randint(1, 40)
        if rng.random() < 0.3:
            width = rng.randint(1, max(1, vertex_count - 1))
            edges = band_edges(vertex_count, width)
            rng.shuffle(edges)
        else:
            edges = random_edges(rng, vertex_count)
        graphs.append((vertex_count, edges))
    return format_input(graphs)


suite.random_cases(random_block, seeds=16, per_seed=60)


def exhaustive_blocks():
    for vertex_count in range(1, 6):
        pairs = complete_edges(vertex_count)
        total = 1 << len(pairs)
        for start in range(0, total, MAX_TESTS):
            graphs = []
            for mask in range(start, min(start + MAX_TESTS, total)):
                edges = [pairs[index] for index in range(len(pairs)) if (mask >> index) & 1]
                graphs.append((vertex_count, edges))
            yield f"n{vertex_count}_{start:04d}", format_input(graphs)


suite.exhaustive_cases(exhaustive_blocks)

max_input_graphs = []
for index in range(MAX_TESTS):
    max_input_graphs.append((MAX_VERTICES, band_edges(MAX_VERTICES, 3 if index < 130 else 2)))
suite.add("08_max_input", "bands", format_input(max_input_graphs))

suite.add("09_max_output", "answers", format_input([(2, [(0, 1)]) for _ in range(MAX_TESTS)]))

suite.add_many("10_format", [
    "1\r\nn=3,m=3\r\n{0,1}, {1,2}, {2,0}\r\n",
    "2\nn=4,m=2\n  {0,1},{2,3}  \nn=3,m=3\n{0,1},{1,2},{0,2}\n",
    "\n2\n\nn=5,m=5\n{0,1} {1,2} {2,3} {3,4} {4,0}\n\nn=1,m=0\n \n",
    "2\nn=2,m=0\n \nn=2,m=1\n{1,0}\n",
    "1\nn=1000,m=100\n" + " ".join(f"{{{index},{index + 1}}}" for index in range(99)) + ", {0,999}\n",
])

state_cycle = universal_cycle(5)
suite.add_many("11_state", [
    format_input([state_cycle] * 30),
    format_input([state_cycle if index % 2 == 0 else (3, complete_edges(3))
                  for index in range(40)]),
    format_input([(MAX_VERTICES, band_edges(MAX_VERTICES, 3)) if index % 2 == 0
                  else (4, cycle_edges(4)) for index in range(20)]),
    format_input([(5, cycle_edges(5)), (3, complete_edges(3)),
                  (5, cycle_edges(5)), (3, complete_edges(3))] * 10),
])

suite.add_many("12_numeric", [
    format_input([(425, clique_union_edges([400, 20, 5]))]),
    format_input([(MAX_VERTICES, clique_union_edges([400, 20, 5], offset=575))]),
    format_input([(MAX_VERTICES, [(999, index) for index in range(999)])]),
    format_input([(MAX_VERTICES, [(0, 999), (999, 0), (0, 999)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
