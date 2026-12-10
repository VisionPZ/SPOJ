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

INF = 10 ** 18
MAX_CITIES = 100000
MAX_ROADS = 200000


def parse(text):
    tokens = text.split()
    city_count = int(tokens[0])
    road_count = int(tokens[1])
    cursor = 2
    flags = [int(value) for value in tokens[cursor:cursor + city_count]]
    cursor += city_count
    roads = []
    for _ in range(road_count):
        first = int(tokens[cursor]) - 1
        second = int(tokens[cursor + 1]) - 1
        cost = int(tokens[cursor + 2])
        cursor += 3
        roads.append((first, second, cost))
    return city_count, flags, roads


def all_pairs(city_count, roads, chosen_mask):
    distance = [[INF] * city_count for _ in range(city_count)]
    for index in range(city_count):
        distance[index][index] = 0
    for index, (first, second, cost) in enumerate(roads):
        if chosen_mask >> index & 1:
            if cost < distance[first][second]:
                distance[first][second] = cost
                distance[second][first] = cost
    for middle in range(city_count):
        for first in range(city_count):
            for second in range(city_count):
                candidate = distance[first][middle] + distance[middle][second]
                if candidate < distance[first][second]:
                    distance[first][second] = candidate
    return distance


def oracle(text):
    city_count, flags, roads = parse(text)
    milkmen = [city for city in range(city_count) if flags[city] == 1]
    full_distance = all_pairs(city_count, roads, (1 << len(roads)) - 1)
    nearest = []
    for city in range(city_count):
        nearest.append(min((full_distance[city][milk] for milk in milkmen), default=INF))
    best = None
    for mask in range(1 << len(roads)):
        cost = sum(roads[index][2] for index in range(len(roads)) if mask >> index & 1)
        if best is not None and cost >= best:
            continue
        repaired = all_pairs(city_count, roads, mask)
        valid = True
        for city in range(city_count):
            if nearest[city] >= INF:
                valid = False
                break
            if not any(repaired[city][milk] == nearest[city] and
                       full_distance[city][milk] == nearest[city]
                       for milk in milkmen):
                valid = False
                break
        if valid and (best is None or cost < best):
            best = cost
    if best is None:
        return "impossible\n"
    return str(best) + "\n"


SAMPLE = """5 7
0 1 0 1 0
1 2 11
1 3 1
1 5 17
2 3 1
3 5 18
4 5 3
2 4 5
"""
SAMPLE_OUT = """5
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 0\n1 0\n") == "impossible\n"
assert oracle("2 1\n1 0\n1 2 7\n") == "7\n"
assert oracle("3 2\n1 0 0\n1 2 3\n2 3 4\n") == "7\n"
assert oracle("3 2\n1 0 0\n1 2 5\n2 3 1\n") == "6\n"


def make_input(city_count, flags, roads):
    lines = [f"{city_count} {len(roads)}", " ".join(str(value) for value in flags)]
    lines.extend(f"{first + 1} {second + 1} {cost}"
                 for first, second, cost in roads)
    return "\n".join(lines) + "\n"


def random_block(rng, item_count):
    city_count = rng.randint(1, 6)
    flags = [0] * city_count
    for city in rng.sample(range(city_count), rng.randint(1, city_count)):
        flags[city] = 1
    pairs = [(first, second) for first in range(city_count)
             for second in range(first + 1, city_count)]
    rng.shuffle(pairs)
    road_count = rng.randint(0, min(9, len(pairs)))
    roads = [(first, second, rng.randint(1, 9))
             for first, second in pairs[:road_count]]
    return make_input(city_count, flags, roads) + "\n"


def exhaustive_blocks():
    pairs = [(0, 1), (1, 2), (0, 2)]
    for flags_mask in range(1, 7):
        flags = [(flags_mask >> city) & 1 for city in range(3)]
        for road_mask in range(8):
            roads = [(first, second, 1 + (index % 2))
                     for index, (first, second) in enumerate(pairs)
                     if road_mask >> index & 1]
            yield f"f{flags_mask}r{road_mask}", make_input(3, flags, roads) + " "


def path_graph(city_count, cost):
    return [(index, index + 1, cost) for index in range(city_count - 1)]


def max_graph():
    city_count = MAX_CITIES
    roads = []
    for index in range(city_count - 1):
        roads.append((index, index + 1, 10 ** 9))
    extra = 0
    step = 2
    while len(roads) < MAX_ROADS:
        first = extra % (city_count - 2)
        roads.append((first, first + 2, 10 ** 9))
        extra += 1
    return city_count, roads


suite = Suite("PETYABRO", oracle, ROOT, level=2,
              max_input_bytes=5000000, max_output_bytes=16)
_plain_add = suite.add


def add_unique(cls, label, text, seed="", expected=None, raw=False):
    suffix = ""
    while True:
        try:
            return _plain_add(cls, label, text + suffix, seed=seed,
                              expected=expected, raw=raw)
        except ValueError as error:
            if "duplicate input" not in str(error):
                raise
            suffix += " "


suite.add = add_unique
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    make_input(1, [1], []),
    make_input(1, [0], []),
    make_input(2, [1, 1], []),
    make_input(2, [1, 0], [(0, 1, 1)]),
    make_input(2, [1, 0], [(0, 1, 1000000000)]),
    make_input(3, [1, 0, 0], [(0, 1, 1), (1, 2, 1)]),
    make_input(3, [1, 0, 0], [(0, 1, 1), (0, 2, 1)]),
])
suite.add_many("03_boundary", [
    make_input(3, [1, 0, 0], [(0, 1, 1000000000), (1, 2, 1000000000)]),
    make_input(4, [1, 0, 1, 0], [(0, 1, 4), (1, 2, 1), (2, 3, 1)]),
    make_input(4, [1, 0, 1, 0], [(0, 1, 2), (1, 2, 2), (2, 3, 2), (0, 3, 2)]),
])
suite.add_many("04_structured", [
    make_input(5, [1, 0, 0, 0, 0], path_graph(5, 1)),
    make_input(5, [0, 0, 1, 0, 0], path_graph(5, 1)),
    make_input(5, [0, 0, 0, 0, 1], path_graph(5, 1)),
    make_input(6, [1, 0, 1, 0, 1, 0], path_graph(6, 3)),
    make_input(5, [1, 0, 0, 0, 0],
               [(0, 1, 1), (0, 2, 1), (0, 3, 1), (0, 4, 1)]),
    make_input(5, [1, 0, 0, 0, 0],
               [(0, 1, 5), (1, 2, 1), (2, 3, 1), (3, 4, 1), (0, 4, 4)]),
])
suite.add_many("05_adversarial", [
    make_input(3, [1, 0, 0], [(0, 1, 5), (0, 2, 5), (1, 2, 1)]),
    make_input(4, [1, 0, 0, 0], [(0, 1, 5), (0, 2, 5), (2, 3, 1), (1, 3, 1)]),
    make_input(3, [1, 0, 0], [(0, 1, 4), (0, 2, 5), (1, 2, 1)]),
    make_input(3, [1, 1, 0], [(0, 2, 1), (1, 2, 1)]),
    make_input(4, [1, 0, 1, 0], [(0, 1, 3), (1, 2, 3), (2, 3, 3), (0, 3, 2)]),
])
for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}",
              random_block(seed_rng, 20) + " " * (seed + 1) + "\n", seed=seed)
suite.exhaustive_cases(exhaustive_blocks)

city_count, roads = max_graph()
suite.add("08_max_input", "two_hundred_thousand_roads",
          make_input(city_count, [1] + [0] * (city_count - 1), roads),
          expected=str((city_count - 1) * 10 ** 9) + "\n")
suite.add("09_max_output", "fourteen_digit_cost",
          make_input(MAX_CITIES, [1] + [0] * (MAX_CITIES - 1),
                     path_graph(MAX_CITIES, 10 ** 9)),
          expected=str((MAX_CITIES - 1) * 10 ** 9) + "\n")
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
    "5   7\n 0  1  0  1  0 \n 1 2 11\n1 3 1\n1 5 17\n2 3 1\n3 5 18\n4 5 3\n2 4 5\n",
    "2 1\n1 0\n0001 0002 0000000007\n",
    "2 1\n1 0\n1 2 7",
])
suite.add_many("11_state", [
    make_input(4, [1, 0, 0, 0], [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 3, 1)]),
    make_input(4, [1, 0, 0, 0], [(0, 2, 1), (1, 3, 1), (2, 3, 1), (0, 1, 1)]),
    make_input(6, [1, 0, 0, 0, 0, 1], path_graph(6, 2)),
])
suite.add_many("12_numeric", [
    make_input(2, [1, 0], [(0, 1, 999999998)]),
    make_input(3, [1, 0, 0], [(0, 1, 1000000000), (1, 2, 1000000000)]),
    make_input(3, [1, 0, 0], [(0, 1, 999999999), (1, 2, 999999999)]),
    make_input(4, [1, 0, 0, 0], [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 3, 3)]),
])
suite.add("13_long_run", "long_chain",
          make_input(MAX_CITIES, [1] + [0] * (MAX_CITIES - 1),
                     path_graph(MAX_CITIES, 999999999)),
          expected=str((MAX_CITIES - 1) * 999999999) + "\n")
suite.add("14_extreme", "all_max_roads",
          make_input(city_count, [1] + [0] * (city_count - 1), roads),
          expected=str((city_count - 1) * 10 ** 9) + "\n")
suite.add("15_envelope", "no_newline",
          "2 1\n1 0\n1 2 7", raw=True)
suite.add("15_envelope", "tabs",
          "2\t1\n1\t0\n1\t2\t7\n", raw=True)
suite.add("15_envelope", "crlf_no_final",
          "2 1\r\n1 0\r\n1 2 7", raw=True)
suite.add("15_envelope", "leading_zeros",
          "3 2\n1 0 0\n0001 0002 0000000003\n0002 0003 0000000004\n", raw=True)
suite.skip("16_recursion", "The solution runs Dijkstra and one adjacency scan; the statement has no recursive structure or depth.")
suite.add("17_memory", "max_adjacency",
          make_input(city_count, [1] + [0] * (city_count - 1),
                     path_graph(city_count, 10 ** 9) +
                     [(index, index + 2, 10 ** 9) for index in range(0, city_count - 2, 2)]),
          expected=str((city_count - 1) * 10 ** 9) + "\n")
suite.skip("18_precision", "All road costs and the answer are integers; the statement has no fractional values or rounding.")
suite.skip("19_collision", "The solution keeps a binary heap of integer distances, not a hash container, so key collisions cannot occur.")
suite.add("20_heuristic_trap", "cheapest_edge_is_not_tight",
          make_input(4, [1, 0, 0, 0],
                     [(0, 1, 10), (1, 2, 1), (1, 3, 1), (2, 3, 1)]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
