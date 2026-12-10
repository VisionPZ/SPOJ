#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_CITIES = 8000
BRUTE_CITIES = 9
SAMPLE_INPUT = """2

3 3
1 2
2 3
3 1

4 4
1 2
2 3
3 4
4 1
"""
SAMPLE_OUTPUT = """-1
4
1 2 3 4 1
"""


def brute_cycle(city_count, edges):
    adjacency = [set() for _ in range(city_count)]
    for a, b in edges:
        if a != b:
            adjacency[a].add(b)
            adjacency[b].add(a)
    cycles = set()
    for start in range(city_count):
        stack = [start]
        seen = {start}

        def dfs(u):
            for w in sorted(adjacency[u]):
                if w == start and len(stack) >= 3:
                    cycle = stack[:]
                    smallest = min(cycle)
                    pivot = cycle.index(smallest)
                    rotated = cycle[pivot:] + cycle[:pivot]
                    alternative = [rotated[0]] + rotated[1:][::-1]
                    cycles.add(tuple(min(rotated, alternative)))
                elif w > start and w not in seen:
                    seen.add(w)
                    stack.append(w)
                    dfs(w)
                    stack.pop()
                    seen.discard(w)

        dfs(start)
    best = None
    for cycle in cycles:
        if len(cycle) % 2 == 0 and (best is None or (len(cycle), cycle) < (len(best), best)):
            best = cycle
    return best


def solve_map(city_count, edges):
    cycle = brute_cycle(city_count, edges)
    if cycle is None:
        return "-1"
    return (f"{len(cycle)}\n" + " ".join(str(v + 1) for v in cycle)
            + f" {cycle[0] + 1}")


def parse_maps(text):
    tokens = text.split()
    maps = []
    if not tokens:
        return maps
    map_count = int(tokens[0])
    cursor = 1
    for _ in range(map_count):
        city_count = int(tokens[cursor])
        road_count = int(tokens[cursor + 1])
        cursor += 2
        edges = []
        for _ in range(road_count):
            edges.append((int(tokens[cursor]) - 1, int(tokens[cursor + 1]) - 1))
            cursor += 2
        maps.append((city_count, edges))
    return maps


def oracle(text):
    lines = []
    for city_count, edges in parse_maps(text):
        if city_count > BRUTE_CITIES:
            raise ValueError(f"{city_count} cities is not oracle-safe")
        lines.append(solve_map(city_count, edges))
    return "\n".join(lines) + "\n" if lines else ""


def format_maps(maps):
    parts = [str(len(maps))]
    assert len(maps) <= 5
    for city_count, edges in maps:
        assert 1 <= city_count <= MAX_CITIES
        assert 0 <= len(edges) <= 10000
        parts.append("")
        parts.append(f"{city_count} {len(edges)}")
        parts.extend(f"{a + 1} {b + 1}" for a, b in edges)
    return "\n".join(parts) + "\n"


def cycle_edges(city_count):
    return [(i, (i + 1) % city_count) for i in range(city_count)]


def cycle_expected(city_count):
    return f"{city_count}\n" + " ".join(str(v + 1) for v in range(city_count)) + " 1"


def odd_flower(city_count):
    edges = []
    for base in range(0, city_count - 2, 3):
        edges += [(base, base + 1), (base + 1, base + 2), (base + 2, base)]
        if base + 3 < city_count:
            edges.append((base + 2, base + 3))
    return (city_count, edges)


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("1\n\n4 4\n1 2\n2 3\n3 4\n4 1\n") == "4\n1 2 3 4 1\n"
assert oracle("1\n\n4 6\n1 2\n2 3\n3 4\n4 1\n1 3\n2 4\n") == "4\n1 2 3 4 1\n"
assert oracle("1\n\n5 6\n1 2\n2 3\n3 1\n1 4\n4 5\n5 1\n") == "-1\n"
assert oracle(format_maps([odd_flower(9)])) == "-1\n"


def small_random(rng, count):
    maps = []
    for _ in range(min(count, 5)):
        city_count = rng.randint(2, BRUTE_CITIES)
        possible = [(a, b) for a in range(city_count) for b in range(a + 1, city_count)]
        road_count = rng.randint(0, len(possible))
        maps.append((city_count, rng.sample(possible, road_count)))
    return format_maps(maps)


def exhaustive_blocks():
    pairs = [(a, b) for a in range(4) for b in range(a + 1, 4)]
    for mask in range(0, 64, 5):
        maps = []
        for shift in range(5):
            bits = (mask + shift) % 64
            edges = [pairs[i] for i in range(6) if bits >> i & 1]
            maps.append((4, edges))
        yield f"m{mask:02d}", format_maps(maps)


BIG_CYCLE = format_maps([(MAX_CITIES, cycle_edges(MAX_CITIES))])
BIG_CYCLE_EXPECTED = cycle_expected(MAX_CITIES) + "\n"

TREE_N = 8000
TREE_CYCLE = format_maps([(TREE_N, cycle_edges(4000) + [(0, i) for i in range(4000, TREE_N)])])
TREE_CYCLE_EXPECTED = cycle_expected(4000) + "\n"

ODD_FLOWER = format_maps([odd_flower(7500)])

SQUARE_N = 8000
square_edges = ([(0, 1), (1, 2), (2, 3), (3, 0), (0, 4)]
                + [(i, i + 1) for i in range(4, SQUARE_N - 1)] + [(SQUARE_N - 1, 0)])
SQUARE = format_maps([(SQUARE_N, square_edges)])
SQUARE_EXPECTED = "4\n1 2 3 4 1\n"

LONG_RUN = format_maps([(4000, cycle_edges(4000)) for _ in range(2)])
LONG_RUN_EXPECTED = "\n".join(cycle_expected(4000) for _ in range(2)) + "\n"

MIXED_RUN = format_maps([(3000 + 2 * index, cycle_edges(3000 + 2 * index)) for index in range(2)])
MIXED_RUN_EXPECTED = ("\n".join(cycle_expected(3000 + 2 * index) for index in range(2)) + "\n")

EXTREME_N = 8000
extreme_edges = cycle_edges(4000) + [(4000 + i, 4000 + (i - 1) // 2) for i in range(1, 4000)]
EXTREME = format_maps([(EXTREME_N, extreme_edges)])
EXTREME_EXPECTED = cycle_expected(4000) + "\n"

STAR_N = 4000
STAR = format_maps([(STAR_N, [(0, i) for i in range(1, STAR_N)])])

PATH_N = 4000
PATH = format_maps([(PATH_N, [(i, i + 1) for i in range(PATH_N - 1)])])

MAX_INPUT = BIG_CYCLE
MAX_OUTPUT = LONG_RUN_EXPECTED

suite = Suite("FTOUR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT.encode("ascii")))
suite.sample(SAMPLE_INPUT)
suite.add_many("02_tiny", [
    format_maps([(2, [])]),
    format_maps([(2, [(0, 1)])]),
    format_maps([(3, [(0, 1), (1, 2)])]),
    format_maps([(3, [(0, 1), (1, 2), (2, 0)])]),
    format_maps([(4, [(0, 1), (1, 2), (2, 3), (3, 0)])]),
    format_maps([(1, [])]),
])
suite.add_many("03_boundary", [
    format_maps([(2, [(0, 1)])] * 5),
    format_maps([(9, [(a, b) for a in range(9) for b in range(a + 1, 9)])]),
    format_maps([(9, cycle_edges(9))]),
    format_maps([(9, [(0, i) for i in range(1, 9)])]),
    format_maps([(8, cycle_edges(8) + [(0, 4)])]),
])
suite.add_many("04_structured", [
    format_maps([(9, cycle_edges(9))] * 5),
    format_maps([(9, [(0, i) for i in range(1, 9)] + [(1, 2), (3, 4)])] * 3),
    format_maps([(6, [(a, b) for a in range(6) for b in range(a + 1, 6)])]),
    format_maps([(9, [(a, b) for a in range(9) for b in range(a + 1, 9) if (a + b) % 3 == 0])]),
])
suite.add_many("05_adversarial", [
    format_maps([(4, [(a, b) for a in range(4) for b in range(a + 1, 4)])]),
    format_maps([(5, [(0, 1), (1, 2), (2, 0), (0, 3), (3, 4), (4, 0)])]),
    format_maps([(6, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (0, 3)])]),
    format_maps([(7, cycle_edges(7) + [(0, 3), (1, 4), (2, 5)])]),
])
suite.random_cases(small_random, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "big_cycle", BIG_CYCLE, expected=BIG_CYCLE_EXPECTED)
suite.add("09_max_output", "five_cycles", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add_many("10_format", [
    SAMPLE_INPUT.replace("\n", "\r\n"),
    "  2  \n\n  3   3 \n 1  2 \n2 3\n3 1\n\n4 4\n1 2\n2 3\n3 4\n4 1\n",
    "\n\n2\n\n3 3\n1 2\n2 3\n3 1\n\n4 4\n1 2\n2 3\n3 4\n4 1\n\n\n",
])
suite.add_many("11_state", [
    format_maps([(4, [(0, 1), (1, 2), (2, 3), (3, 0)])] * 5),
    format_maps([(5, [(0, 1), (1, 2), (2, 0), (0, 3), (3, 4), (4, 0)])] * 5),
    format_maps([(3, [(0, 1), (1, 2), (2, 0)]), (4, [(0, 1), (1, 2), (2, 3), (3, 0)])] * 2),
])
suite.add("12_numeric", "star_4000", STAR, expected="-1\n")
suite.add("12_numeric", "path_4000", PATH, expected="-1\n")
suite.add("12_numeric", "cycle_7998", format_maps([(7998, cycle_edges(7998))]),
          expected=cycle_expected(7998) + "\n")
suite.add("13_long_run", "five_mixed_cycles", MIXED_RUN, expected=MIXED_RUN_EXPECTED)
suite.add("14_extreme", "cycle_forest", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", SAMPLE_INPUT.rstrip("\n"), raw=True)
suite.add("15_envelope", "no_blank_line", "2\n3 3\n1 2\n2 3\n3 1\n4 4\n1 2\n2 3\n3 4\n4 1\n", raw=True)
suite.add("15_envelope", "tabs_crlf", SAMPLE_INPUT.replace("\n", "\r\n").replace(" ", "\t"), raw=True)
suite.add("15_envelope", "zero_roads", "2\n\n5 0\n\n3 0\n")
suite.add("16_recursion", "deep_cycle", "1\n\n400 400\n" + "".join(
    f"{i + 1} {(i + 1) % 400 + 1}\n" for i in range(400)), expected=cycle_expected(400) + "\n")
suite.skip("17_memory",
           "the program keeps one input buffer and O(N + M) integer arrays, far below the 1536 MB limit")
suite.skip("18_precision", "the answer is an integer road count and a vertex list with no floating point")
suite.skip("19_collision", "the search uses arrays and a depth-first walk, not a hash container")
suite.add_many("20_heuristic_trap", [
    format_maps([(4, [(a, b) for a in range(4) for b in range(a + 1, 4)][::-1])]),
    format_maps([(5, [(0, 3), (3, 4), (4, 0), (0, 1), (1, 2), (2, 0)])]),
    format_maps([(6, [(0, 3), (3, 4), (4, 5), (5, 3), (0, 1), (1, 2), (2, 0)])]),
    format_maps([(7, [(0, 3), (1, 4), (2, 5)] + cycle_edges(7))]),
])
suite.add("20_heuristic_trap", "odd_flower_big", ODD_FLOWER, expected="-1\n")
suite.add("20_heuristic_trap", "square_far_away", SQUARE, expected=SQUARE_EXPECTED)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
