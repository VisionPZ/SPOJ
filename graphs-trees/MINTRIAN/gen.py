#!/usr/bin/env python3
import itertools
import random
import re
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

MAX_VERTICES = 1000
MAX_EDGES = 80000
MAX_TESTS = 200
MAX_TOTAL_EDGES = 530000


def format_graph(vertex_count, edges):
    return (f"n={vertex_count},m={len(edges)}\n" +
            " ".join(f"{{{first},{second}}}" for first, second in edges) + " \n")


def format_input(graphs):
    return str(len(graphs)) + "\n" + "".join(format_graph(vertex_count, edges)
                                             for vertex_count, edges in graphs)


def complete_edges(vertex_count, offset=0):
    return [(offset + first, offset + second)
            for first in range(vertex_count)
            for second in range(first + 1, vertex_count)]


def path_edges(vertex_count, offset=0):
    return [(offset + index, offset + index + 1) for index in range(vertex_count - 1)]


def cycle_edges(vertex_count, offset=0):
    return [(offset + index, offset + (index + 1) % vertex_count)
            for index in range(vertex_count)]


def star_edges(vertex_count, center=0):
    return [(center, vertex) for vertex in range(vertex_count) if vertex != center]


def band_edges(vertex_count, width):
    return [(first, second)
            for first in range(vertex_count)
            for second in range(first + 1, min(vertex_count, first + width + 1))]


def clique_union_edges(sizes, offset=0):
    edges = []
    base = offset
    for size in sizes:
        edges.extend(complete_edges(size, base))
        base += size
    return edges


def universal_cycle_edges(cycle_length):
    return [(cycle_length, vertex) for vertex in range(cycle_length)] + cycle_edges(cycle_length)


def chordal_fill_edges(vertex_count, edge_count):
    edges = path_edges(vertex_count)
    remaining = edge_count - len(edges)
    gap = 2
    while remaining > 0:
        if gap >= vertex_count:
            raise ValueError(f"cannot place {edge_count} edges on {vertex_count} vertices")
        take = min(remaining, vertex_count - gap)
        edges.extend((index, index + gap) for index in range(take))
        remaining -= take
        gap += 1
    return edges


def nonchordal_fill_edges(vertex_count, edge_count):
    if vertex_count < 5:
        raise ValueError("a five cycle needs five vertices")
    edges = cycle_edges(5)
    edges.extend(path_edges(vertex_count - 5, offset=5))
    remaining = edge_count - len(edges)
    gap = 2
    while remaining > 0:
        span = vertex_count - 5 - gap
        if span <= 0:
            raise ValueError(f"cannot place {edge_count} edges on {vertex_count} vertices")
        take = min(remaining, span)
        edges.extend((5 + index, 5 + index + gap) for index in range(take))
        remaining -= take
        gap += 1
    return edges


def is_chordal_rows(vertex_count, rows):
    live = (1 << vertex_count) - 1
    removed = bytearray(vertex_count)
    simplicial = bytearray(vertex_count)
    pending = deque(range(vertex_count))
    queued = bytearray(b"\x01") * vertex_count if vertex_count else bytearray()
    ready = []
    remaining = vertex_count
    while remaining:
        vertex = -1
        while ready:
            candidate = ready.pop()
            if not removed[candidate]:
                vertex = candidate
                break
        if vertex < 0:
            while pending:
                candidate = pending.popleft()
                queued[candidate] = 0
                if removed[candidate]:
                    continue
                if simplicial[candidate]:
                    vertex = candidate
                    break
                neighbors = rows[candidate] & live
                scan = neighbors
                clique = True
                while scan:
                    low = scan & -scan
                    scan ^= low
                    other = low.bit_length() - 1
                    if (neighbors ^ low) & ~rows[other]:
                        clique = False
                        break
                if clique:
                    simplicial[candidate] = 1
                    vertex = candidate
                    break
            if vertex < 0:
                return False
        removed[vertex] = 1
        live ^= 1 << vertex
        remaining -= 1
        scan = rows[vertex] & live
        while scan:
            low = scan & -scan
            scan ^= low
            other = low.bit_length() - 1
            if simplicial[other]:
                ready.append(other)
            elif not queued[other]:
                queued[other] = 1
                pending.append(other)
    return True


def graph_rows(vertex_count, edges):
    rows = [0] * vertex_count
    for first, second in edges:
        if first < 0 or second < 0 or first == second:
            continue
        if first >= vertex_count or second >= vertex_count:
            continue
        rows[first] |= 1 << second
        rows[second] |= 1 << first
    return rows


def parse_graphs(text):
    numbers = [int(token) for token in re.findall(r"[0-9]+", text)]
    cursor = 0
    test_count = numbers[cursor]
    cursor += 1
    graphs = []
    for _ in range(test_count):
        vertex_count = numbers[cursor]
        edge_count = numbers[cursor + 1]
        cursor += 2
        edges = []
        for _ in range(edge_count):
            edges.append((numbers[cursor], numbers[cursor + 1]))
            cursor += 2
        graphs.append((vertex_count, edges))
    return graphs


def oracle(text):
    answers = []
    for vertex_count, edges in parse_graphs(text):
        rows = graph_rows(vertex_count, edges)
        answers.append("YES" if is_chordal_rows(vertex_count, rows) else "NO")
    return "".join(answer + "\n" for answer in answers)


def brute_chordal(vertex_count, edges):
    rows = graph_rows(vertex_count, edges)
    for size in range(4, vertex_count + 1):
        for subset in itertools.combinations(range(vertex_count), size):
            mask = 0
            for vertex in subset:
                mask |= 1 << vertex
            if not all(bin(rows[vertex] & mask).count("1") == 2 for vertex in subset):
                continue
            seen = 1 << subset[0]
            stack = [subset[0]]
            while stack:
                vertex = stack.pop()
                for other in subset:
                    if (rows[vertex] >> other) & 1 and not (seen >> other) & 1:
                        seen |= 1 << other
                        stack.append(other)
            if seen == mask:
                return False
    return True


SAMPLE = """2
n=6,m=4
{0,1} {2,3} {3,4} {3,5} 
n=6,m=7
{0,3} {1,2} {1,3} {2,4} {2,5} {3,4} {3,5} 
"""
SAMPLE_OUT = "YES\nNO\n"
assert oracle(SAMPLE) == SAMPLE_OUT

for vertex_count in range(0, 6):
    pairs = list(itertools.combinations(range(vertex_count), 2))
    for code in range(1 << len(pairs)):
        graph_edges = [pairs[index] for index in range(len(pairs)) if (code >> index) & 1]
        truth = brute_chordal(vertex_count, graph_edges) if vertex_count else True
        assert is_chordal_rows(vertex_count, graph_rows(vertex_count, graph_edges)) == truth

verify_random = random.Random(20260101)
for _ in range(400):
    vertex_count = verify_random.randint(6, 9)
    probability = verify_random.choice((0.2, 0.35, 0.5, 0.75))
    graph_edges = [(first, second)
                   for first in range(vertex_count)
                   for second in range(first + 1, vertex_count)
                   if verify_random.random() < probability]
    assert is_chordal_rows(vertex_count, graph_rows(vertex_count, graph_edges)) == \
        brute_chordal(vertex_count, graph_edges)

assert oracle(format_input([(6, chordal_fill_edges(6, 9))])) == "YES\n"
assert oracle(format_input([(40, chordal_fill_edges(40, 200))])) == "YES\n"
assert oracle(format_input([(40, nonchordal_fill_edges(40, 200))])) == "NO\n"
assert oracle(format_input([(5, cycle_edges(5))])) == "NO\n"
assert oracle(format_input([(9, universal_cycle_edges(9))])) == "NO\n"
assert oracle(format_input([(7, clique_union_edges([3, 4]))])) == "YES\n"
assert oracle(format_input([(4, band_edges(4, 3))])) == "YES\n"
assert oracle(format_input([(4, cycle_edges(4))])) == "NO\n"
assert len(chordal_fill_edges(MAX_VERTICES, MAX_EDGES)) == MAX_EDGES
assert len(nonchordal_fill_edges(MAX_VERTICES, 2650)) == 2650
assert len(clique_union_edges([283, 283])) == 79806
assert 100 * 2650 + 100 * 2650 == MAX_TOTAL_EDGES

MAX_INPUT_TEXT = str(MAX_TESTS) + "\n" + (
    format_graph(MAX_VERTICES, chordal_fill_edges(MAX_VERTICES, 2650)) * 100 +
    format_graph(MAX_VERTICES, nonchordal_fill_edges(MAX_VERTICES, 2650)) * 100)
MAX_INPUT_OUTPUT = "YES\n" * 100 + "NO\n" * 100

LONG_RUN_TEXT = str(MAX_TESTS) + "\n" + (
    format_graph(MAX_VERTICES, chordal_fill_edges(MAX_VERTICES, 2500)) * 67 +
    format_graph(MAX_VERTICES, nonchordal_fill_edges(MAX_VERTICES, 2500)) * 67 +
    format_graph(MAX_VERTICES, band_edges(MAX_VERTICES, 3)) * 66)
LONG_RUN_OUTPUT = "YES\n" * 67 + "NO\n" * 67 + "YES\n" * 66

EXTREME_TEXT = str(MAX_TESTS) + "\n" + (
    format_graph(MAX_VERTICES, chordal_fill_edges(MAX_VERTICES, MAX_EDGES)) +
    format_graph(MAX_VERTICES, nonchordal_fill_edges(MAX_VERTICES, 2250)) *
    (MAX_TESTS - 1))
EXTREME_OUTPUT = "YES\n" + "NO\n" * (MAX_TESTS - 1)
assert MAX_EDGES + (MAX_TESTS - 1) * 2250 <= MAX_TOTAL_EDGES

recursion_body = format_graph(MAX_VERTICES, path_edges(MAX_VERTICES))
RECURSION_TEXT = str(MAX_TESTS) + "\n" + recursion_body * MAX_TESTS
RECURSION_OUTPUT = "YES\n" * MAX_TESTS

memory_body = format_graph(MAX_VERTICES, chordal_fill_edges(MAX_VERTICES, MAX_EDGES))
empty_body = format_graph(MAX_VERTICES, [])
MEMORY_TEXT = str(MAX_TESTS) + "\n" + memory_body * 3 + empty_body * (MAX_TESTS - 3)
MEMORY_OUTPUT = "YES\n" * MAX_TESTS

MAX_INPUT_TARGET = max(len(MAX_INPUT_TEXT), len(LONG_RUN_TEXT), len(EXTREME_TEXT),
                       len(RECURSION_TEXT), len(MEMORY_TEXT))
MAX_OUTPUT_TARGET = 4 * MAX_TESTS

suite = Suite("MINTRIAN", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_TARGET, max_output_bytes=MAX_OUTPUT_TARGET)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    format_input([(0, [])]),
    format_input([(3, complete_edges(3)), (3, path_edges(3)), (4, complete_edges(4))]),
    format_input([(5, [(0, 1), (0, 1), (1, 0), (2, 2)])]),
    format_input([(4, [(0, 1), (2, 3)]), (4, [(0, 2), (1, 2), (2, 3)])]),
    format_input([(4, cycle_edges(4)), (4, cycle_edges(4) + [(0, 2)])]),
    format_input([(2, [(0, 1), (1, 0)]), (1, []), (0, [])]),
])

suite.add_many("03_boundary", [
    format_input([(MAX_VERTICES, [])]),
    format_input([(MAX_VERTICES, [(0, MAX_VERTICES - 1)])]),
    format_input([(MAX_VERTICES, path_edges(MAX_VERTICES))]),
    format_input([(MAX_VERTICES, star_edges(MAX_VERTICES))]),
    format_input([(1, []), (2, [(0, 1)]), (MAX_VERTICES, cycle_edges(MAX_VERTICES))]),
])

suite.add("04_structured", "reversed_path",
          format_input([(MAX_VERTICES, path_edges(MAX_VERTICES)[::-1])]))
suite.add("04_structured", "complete_four_hundred",
          format_input([(400, complete_edges(400))]), expected="YES\n")
suite.add_many("04_structured", [
    format_input([(6, cycle_edges(6))]),
    format_input([(6, cycle_edges(6)), (4, cycle_edges(4)), (5, cycle_edges(5))]),
    format_input([(12, band_edges(12, 3)), (12, band_edges(12, 11))]),
    format_input([(9, clique_union_edges([5, 4])), (9, clique_union_edges([3, 3, 3]))]),
    format_input([(300, band_edges(300, 7)), (300, band_edges(300, 7)[::-1])]),
    format_input([(7, complete_edges(7)), (7, complete_edges(7)[::-1]),
                  (7, complete_edges(7))]),
])

suite.add_many("05_adversarial", [
    ("wheel_999", format_input([(999, universal_cycle_edges(999))]), ""),
    ("cycle_999", format_input([(999, cycle_edges(999))]), ""),
    ("two_large_cliques", format_input([(566, clique_union_edges([283, 283]))]), ""),
    ("complete_bipartite",
     format_input([(1000, [(0, vertex) for vertex in range(1, 600)] +
                    [(599, vertex) for vertex in range(600, 1000)])]), ""),
    ("band_700", format_input([(700, band_edges(700, 3))]), ""),
    ("shared_hub", format_input([(60, [(0, index) for index in range(1, 30)] +
                                  [(index, index + 30) for index in range(1, 30)])]), ""),
    ("small_mix", format_input([(5, cycle_edges(5)), (10, universal_cycle_edges(9))]), ""),
])


def random_graph_edges(rng, vertex_count):
    shape = rng.randrange(6)
    if shape == 0:
        probability = rng.choice((0.15, 0.3, 0.45, 0.6, 0.85))
        return [(first, second)
                for first in range(vertex_count)
                for second in range(first + 1, vertex_count)
                if rng.random() < probability]
    if shape == 1:
        return band_edges(vertex_count, rng.randint(1, max(1, vertex_count - 1)))
    if shape == 2:
        edges = path_edges(vertex_count)
        for _ in range(rng.randint(0, vertex_count)):
            first = rng.randrange(vertex_count)
            second = rng.randrange(vertex_count)
            if first != second:
                edges.append((first, second))
        return edges
    if shape == 3:
        return cycle_edges(vertex_count) if vertex_count >= 3 else []
    if shape == 4:
        sizes = []
        left = vertex_count
        while left > 0:
            size = rng.randint(1, max(1, left))
            sizes.append(size)
            left -= size
        return clique_union_edges(sizes)
    return nonchordal_fill_edges(vertex_count, rng.randint(5, vertex_count)) \
        if vertex_count >= 8 else complete_edges(vertex_count)


def random_block(rng, graph_count):
    graphs = []
    for _ in range(graph_count):
        vertex_count = rng.randint(1, 12)
        edges = random_graph_edges(rng, vertex_count)
        rng.shuffle(edges)
        graphs.append((vertex_count, edges))
    return format_input(graphs)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    for vertex_count in range(1, 6):
        pairs = list(itertools.combinations(range(vertex_count), 2))
        total = 1 << len(pairs)
        for start in range(0, total, MAX_TESTS):
            graphs = []
            for code in range(start, min(start + MAX_TESTS, total)):
                edges = [pairs[index] for index in range(len(pairs)) if (code >> index) & 1]
                graphs.append((vertex_count, edges))
            yield f"n{vertex_count}_{start:04d}", format_input(graphs)


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "legal_maximum", MAX_INPUT_TEXT, expected=MAX_INPUT_OUTPUT)
suite.add("09_max_output", "answers",
          format_input([(2, [(0, 1)]), (2, [])] * (MAX_TESTS // 2)))

suite.add_many("10_format", [
    "1\r\nn=3,m=3\r\n{0,1}, {1,2}, {2,0}\r\n",
    "2\nn=4,m=2\n  {0,1},{2,3}  \nn=3,m=3\n{0,1},{1,2},{0,2}\n",
    "\n2\n\nn=5,m=5\n{0,1} {1,2} {2,3} {3,4} {4,0}\n\nn=1,m=0\n \n",
    "2\nn=2,m=0\n \nn=2,m=1\n{1,0}\n",
    "1\nn=1000,m=100\n" + " ".join(f"{{{index},{index + 1}}}" for index in range(99)) +
    ", {0,999}\n",
])

state_mixed = []
for graph_index in range(MAX_TESTS):
    if graph_index % 3 == 0:
        state_mixed.append((60, chordal_fill_edges(60, 120)))
    elif graph_index % 3 == 1:
        state_mixed.append((60, nonchordal_fill_edges(60, 120)))
    else:
        state_mixed.append((60, band_edges(60, 4)))
suite.add_many("11_state", [
    format_input(state_mixed),
    format_input([(5, cycle_edges(5)), (3, complete_edges(3))] * 100),
    format_input([(MAX_VERTICES, []) if graph_index % 8 else (4, cycle_edges(4))
                  for graph_index in range(64)]),
])

suite.add("12_numeric", "largest_label_clique",
          format_input([(425, clique_union_edges([400, 25]))]), expected="YES\n")
suite.add("12_numeric", "offset_clique_blocks",
          format_input([(MAX_VERTICES, clique_union_edges([400, 20], offset=580))]),
          expected="YES\n")
suite.add_many("12_numeric", [
    format_input([(MAX_VERTICES, [(999, index) for index in range(999)])]),
    format_input([(MAX_VERTICES, [(0, 999), (999, 0), (0, 999), (5, 5)])]),
    format_input([(0, []), (1, []), (2, [(1, 0)])]),
])

suite.add("13_long_run", "legal_maximum_repeated", LONG_RUN_TEXT, expected=LONG_RUN_OUTPUT)
suite.add("14_extreme", "dense_and_repeated", EXTREME_TEXT, expected=EXTREME_OUTPUT)

suite.add_many("15_envelope", [
    ("no_trailing_newline", "1\nn=4,m=4\n{0,1} {1,2} {2,0} {0,3}", "YES\n"),
    ("carriage_returns", "2\r\nn=4,m=4\r\n{0,1} {1,2} {2,3} {3,0}\r\nn=4,m=5\r\n"
     "{0,1} {1,2} {2,3} {3,0} {0,2}\r\n", "NO\nYES\n"),
    ("tabs_and_leading_zeros", "1\tn=4,m=4\n{000,001}\t{1,2}\t{2,0}\t{0,3}\n", "YES\n"),
    ("blank_lines", "\n\n1\n\nn=5,m=5\n\n{0,1} {1,2} {2,3} {3,4} {4,0}\n\n\n", "NO\n"),
    ("spaces_around_labels", "1\n n = 6 , m = 6 \n{0,1} {1,2} {2,3} {3,4} {4,5} {5,0}\n",
     "NO\n"),
])

suite.add("16_recursion", "deep_chain", RECURSION_TEXT, expected=RECURSION_OUTPUT)
suite.add("17_memory", "largest_allocation", MEMORY_TEXT, expected=MEMORY_OUTPUT)

suite.skip("18_precision",
           "The statement asks for a yes or no answer per graph; there are no "
           "fractions, distances, rounding steps, or floating point values at all.")

clustered = []
for graph_index in range(MAX_TESTS):
    edges = [(0, 1), (1, 2), (2, 0), (0, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 0)]
    clustered.append((64, edges if graph_index % 2 else edges + [(7, 8), (8, 9)]))
suite.add("19_collision", "clustered_labels", format_input(clustered))

suite.add_many("20_heuristic_trap", [
    format_input([(999, star_edges(999))]),
    format_input([(MAX_VERTICES, [(MAX_VERTICES - 1, vertex)
                                 for vertex in range(MAX_VERTICES - 1)] +
                  path_edges(MAX_VERTICES - 1))]),
    format_input([(4, complete_edges(4)[:5]), (4, [(0, 1), (0, 2), (1, 2), (2, 3)])]),
    format_input([(7, cycle_edges(7) + [(0, 2), (0, 3)])]),
])

report = suite.write()
file_names = [case["file"] for case in report["cases"]]
assert len(set(file_names)) == len(file_names)
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
