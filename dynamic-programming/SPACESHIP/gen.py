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

INFINITY = 1 << 60


def build_distances(nodes):
    node_count = len(nodes)
    distances = [[0] * node_count for _ in range(node_count)]
    for first in range(node_count):
        for second in range(first + 1, node_count):
            delta = [nodes[first][axis] - nodes[second][axis] for axis in range(3)]
            value = delta[0] * delta[0] + delta[1] * delta[1] + delta[2] * delta[2]
            distances[first][second] = value
            distances[second][first] = value
    return distances


def oracle(text):
    tokens = [int(value) for value in text.split()]
    required = tokens[0]
    start = (tokens[1], tokens[2], tokens[3])
    shop_count = tokens[4]
    cursor = 5
    shops = []
    for _ in range(shop_count):
        shop = (tokens[cursor], tokens[cursor + 1], tokens[cursor + 2])
        parts = (min(tokens[cursor + 3], required),
                 min(tokens[cursor + 4], required),
                 min(tokens[cursor + 5], required))
        cursor += 6
        shops.append((shop, parts))
    nodes = [start] + [shop[0] for shop in shops]
    distances = build_distances(nodes)
    supplies = [shop[1] for shop in shops]
    mask_count = 1 << shop_count
    totals = [[0, 0, 0] for _ in range(mask_count)]
    for mask in range(1, mask_count):
        low = mask & (-mask)
        index = low.bit_length() - 1
        previous = mask ^ low
        for axis in range(3):
            totals[mask][axis] = min(required, totals[previous][axis] + supplies[index][axis])
    if any(totals[mask_count - 1][axis] < required for axis in range(3)):
        return "-1\n"

    def route_cost(order):
        cost = 0
        current = 0
        for shop_index in order:
            cost += distances[current][shop_index + 1]
            current = shop_index + 1
        return cost

    best = [INFINITY]
    nearest_order = []
    current = 0
    unvisited = list(range(shop_count))
    while unvisited:
        unvisited.sort(key=lambda shop_index: distances[current][shop_index + 1])
        chosen = unvisited.pop(0)
        nearest_order.append(chosen)
        current = chosen + 1
    best[0] = route_cost(nearest_order)
    best[0] = min(best[0], route_cost(list(range(shop_count))))

    def search(current, cost, mask):
        if cost >= best[0]:
            return
        if (mask == mask_count - 1) or all(totals[mask][axis] >= required for axis in range(3)):
            best[0] = cost
            return
        remaining = (mask_count - 1) ^ mask
        candidates = []
        scan = remaining
        while scan:
            low = scan & (-scan)
            shop_index = low.bit_length() - 1
            scan ^= low
            if all(totals[mask][axis] + totals[remaining][axis] >= required for axis in range(3)):
                candidates.append((distances[current][shop_index + 1], shop_index))
        candidates.sort()
        for step_cost, shop_index in candidates:
            next_cost = cost + step_cost
            if next_cost < best[0]:
                search(shop_index + 1, next_cost, mask | (1 << shop_index))

    search(0, 0, 0)
    return f"{best[0]}\n"


SAMPLE = """1
0 0 0
2
10 0 0
2 5 7
0 10 0
0 3 9
"""
SAMPLE_OUT = """100
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n0 0 0\n1\n1 2 3\n20 20 20\n") == "14\n"
assert oracle("2\n0 0 0\n1\n0 0 0\n2 3 4\n") == "0\n"
assert oracle("20\n500 500 500\n1\n0 0 0\n20 20 20\n") == "750000\n"
assert oracle("5\n0 0 0\n5\n60 34 56\n0 5 7\n90 41 92\n1 7 8\n24 61 81\n6 8 8\n41 86 70\n5 6 7\n46 97 85\n9 2 4\n") == "10542\n"
assert oracle("1\n10 0 0\n2\n0 0 0\n1 0 0\n20 0 0\n0 1 1\n") == "500\n"


def case_text(required, start, shops):
    lines = [str(required), " ".join(str(value) for value in start), str(len(shops))]
    for position, parts in shops:
        lines.append(" ".join(str(value) for value in position))
        lines.append(" ".join(str(value) for value in parts))
    return "\n".join(lines) + "\n"


suite = Suite("SPACESHIP", oracle, ROOT, level=2,
              max_input_bytes=230, max_output_bytes=8)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text(1, (0, 0, 0), [((0, 0, 0), (1, 1, 1))]),
    case_text(1, (0, 0, 0), [((1, 1, 1), (1, 1, 1))]),
    case_text(1, (1, 1, 1), [((0, 0, 0), (1, 1, 1))]),
    case_text(20, (0, 0, 0), [((0, 0, 0), (20, 20, 20))]),
    case_text(2, (0, 0, 0), [((2, 0, 0), (1, 1, 1)), ((0, 2, 0), (1, 1, 1))]),
    case_text(1, (500, 500, 500), [((500, 500, 500), (20, 20, 20))]),
    case_text(3, (0, 0, 0), [((0, 0, 0), (0, 0, 0)), ((3, 0, 0), (3, 3, 3))]),
    case_text(1, (0, 0, 0), [((500, 500, 500), (1, 1, 1))]),
])

suite.add_many("03_boundary", [
    case_text(20, (0, 0, 0), [((500, 500, 500), (20, 0, 0)), ((500, 500, 500), (0, 20, 0)),
                              ((500, 500, 500), (0, 0, 20))]),
    case_text(20, (500, 500, 500), [((0, 0, 0), (20, 0, 0)), ((0, 0, 0), (0, 20, 0)),
                                    ((0, 0, 0), (0, 0, 20))]),
    case_text(20, (0, 0, 0), [((500, 0, 0), (20, 0, 0)), ((0, 500, 0), (0, 20, 0)),
                              ((0, 0, 500), (0, 0, 20))]),
    case_text(20, (0, 0, 0), [((0, 0, 0), (20, 20, 20)), ((500, 500, 500), (0, 0, 0))]),
    case_text(19, (0, 500, 0), [((500, 0, 500), (19, 19, 19))]),
    case_text(20, (500, 0, 0), [((0, 500, 500), (20, 20, 20))]),
    case_text(1, (0, 0, 0), [((500, 500, 500), (0, 0, 0)), ((0, 0, 500), (1, 1, 1))]),
    case_text(20, (0, 0, 0), [((500, 500, 500), (20, 20, 20)), ((0, 0, 0), (20, 20, 20))]),
])

suite.add_many("04_structured", [
    case_text(5, (0, 0, 0), [((step * 50, 0, 0), (1, 1, 1)) for step in range(1, 11)]),
    case_text(5, (0, 0, 0), [((500 - step * 50, 0, 0), (1, 1, 1)) for step in range(1, 11)]),
    case_text(5, (0, 0, 0), [((250, 250, 250), (1, 1, 1)) for _ in range(10)]),
    case_text(10, (0, 0, 0), [((step * 50, 0, 0), (1, 1, 1) if step <= 10 else (0, 0, 0))
                              for step in range(1, 11)]),
    case_text(20, (0, 0, 0), [((0, 0, 0), (2, 2, 2)) for _ in range(10)]),
    case_text(20, (250, 250, 250), [((0, 0, 0), (20, 20, 20)), ((500, 0, 0), (20, 20, 20)),
                                    ((0, 500, 0), (20, 20, 20)), ((0, 0, 500), (20, 20, 20))]),
])

suite.add_many("05_adversarial", [
    case_text(10, (0, 0, 0), [((250, 250, 0), (1, 1, 1)) for _ in range(10)]),
    case_text(20, (0, 0, 0), [((500 - index * 50, 0, 0), (2, 2, 2)) for index in range(10)]),
    case_text(10, (250, 250, 250), [((500, 500, 500), (1, 1, 1)) for _ in range(10)]),
    case_text(20, (0, 0, 0), [((500, 0, 0), (2, 0, 0)), ((0, 500, 0), (0, 2, 0)),
                              ((0, 0, 500), (0, 0, 2)), ((1, 1, 1), (2, 2, 2)),
                              ((499, 499, 499), (2, 2, 2)), ((250, 0, 0), (2, 2, 2)),
                              ((0, 250, 0), (2, 2, 2)), ((0, 0, 250), (2, 2, 2)),
                              ((500, 500, 0), (2, 2, 2)), ((0, 500, 500), (6, 6, 6))]),
])


def random_block(rng, per_seed):
    required = rng.randint(1, 20)
    start = (rng.randint(0, 500), rng.randint(0, 500), rng.randint(0, 500))
    shop_count = rng.randint(1, 10)
    shops = []
    for _ in range(shop_count):
        position = (rng.randint(0, 500), rng.randint(0, 500), rng.randint(0, 500))
        if rng.random() < 0.35:
            parts = (rng.randint(0, 20), rng.randint(0, 20), rng.randint(0, 20))
        else:
            parts = tuple(rng.randint(0, 8) for _ in range(3))
        shops.append((position, parts))
    totals = [sum(shop[1][axis] for shop in shops) for axis in range(3)]
    last_position, last_parts = shops[-1]
    repaired = list(last_parts)
    for axis in range(3):
        if totals[axis] < required:
            repaired[axis] = max(repaired[axis], required)
    shops[-1] = (last_position, tuple(repaired))
    return case_text(required, start, shops)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for required in (1, 2):
        for supply_one in itertools.product((0, 1), repeat=3):
            for supply_two in itertools.product((0, 1), repeat=3):
                totals = [supply_one[axis] + supply_two[axis] for axis in range(3)]
                if any(totals[axis] < required for axis in range(3)):
                    continue
                shops = [((1, 0, 0), supply_one), ((0, 1, 0), supply_two)]
                label = f"n{required}_{''.join(map(str, supply_one))}_{''.join(map(str, supply_two))}"
                yield label, case_text(required, (0, 0, 0), shops)


suite.exhaustive_cases(exhaustive_cases)

max_shops = [((500, 500, 500), (20, 20, 20)) for _ in range(10)]
suite.add("08_max_input", "ten_max_shops", case_text(20, (500, 500, 500), max_shops))

suite.add("09_max_output", "eight_cube_corners",
          case_text(20, (250, 250, 250),
                    [((x, y, z), (2, 2, 2))
                     for x in (0, 500) for y in (0, 500) for z in (0, 500)] +
                    [((0, 0, 0), (2, 2, 2)), ((500, 500, 500), (2, 2, 2))]))

suite.add_many("10_format", [
    "1\r\n0 0 0\r\n1\r\n10 0 0\r\n2 5 7\r\n",
    "  1 \n 0 0 0 \n 1 \n 10 0 0 \n 2 5 7 \n",
    "1\t\n0\t0\t0\n1\n10\t0\t0\n2\t5\t7\n",
    "\n1\n\n0 0 0\n\n1\n\n10 0 0\n\n2 5 7\n\n",
    "1\n0 0 0\n1\n10 0 0\n2 5 7",
])

suite.add_many("11_state", [
    case_text(20, (0, 0, 0), [((0, 0, 0), (20, 20, 20)) for _ in range(10)]),
    case_text(19, (0, 0, 0), [((0, 0, 0), (2, 2, 2)) for _ in range(10)]),
    case_text(3, (0, 0, 0), [((10, 0, 0), (3, 0, 0)), ((0, 10, 0), (0, 3, 0)),
                             ((0, 0, 10), (0, 0, 3))]),
])

suite.add_many("12_numeric", [
    case_text(20, (500, 500, 500), [((0, 0, 0), (20, 20, 20))]),
    case_text(20, (0, 0, 0), [((500, 500, 500), (20, 20, 20)),
                              ((500, 500, 0), (20, 20, 20)),
                              ((500, 0, 500), (20, 20, 20)),
                              ((0, 500, 500), (20, 20, 20))]),
    case_text(20, (0, 0, 0), [((i * 55, (i * 111) % 501, (i * 222) % 501), (20, 20, 20))
                              for i in range(10)]),
    case_text(20, (0, 0, 0), [((500, 500, 500), (20, 0, 0)), ((500, 500, 500), (0, 20, 0)),
                              ((500, 500, 500), (0, 0, 20)), ((500, 500, 500), (1, 1, 1))]),
])

suite.add("13_long_run", "ten_shops_equal_distance",
          case_text(10, (0, 0, 0), [((250, 250, 250), (1, 1, 1)) for _ in range(10)]))

suite.add("14_extreme", "max_coordinates_and_parts",
          case_text(20, (0, 0, 0), [((500, 500, 500), (20, 20, 20)) for _ in range(5)] +
                    [((500, 0, 0), (20, 20, 20)) for _ in range(5)]))

suite.add("15_envelope", "no_final_newline",
          "2\n0 0 0\n2\n10 0 0\n1 1 1\n20 0 0\n1 1 1", raw=True)
suite.add("15_envelope", "tabs",
          "2\t\n0\t0\t0\n2\n10\t0\t0\n1\t1\t1\n20\t0\t0\n1\t1\t1\n", raw=True)
suite.add("15_envelope", "crlf",
          "2\r\n0 0 0\r\n2\r\n10 0 0\r\n1 1 1\r\n20 0 0\r\n1 1 1\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "002\n000 000 000\n002\n010 000 000\n001 001 001\n020 000 000\n001 001 001\n", raw=True)
suite.add("15_envelope", "blank_separators",
          "\n2\n\n0 0 0\n\n2\n\n10 0 0\n\n1 1 1\n\n20 0 0\n\n1 1 1\n\n", raw=True)

suite.add("17_memory", "max_table", case_text(20, (250, 250, 250),
                                              [((index * 50, index * 25, index * 12), (2, 2, 2))
                                               for index in range(10)]))
suite.add("20_heuristic_trap", "detour_beats_direct",
          case_text(4, (0, 0, 0), [((100, 0, 0), (2, 0, 0)), ((200, 0, 0), (2, 0, 0)),
                                   ((201, 0, 0), (0, 4, 4))]))
suite.add("20_heuristic_trap", "nearest_shop_lacks_parts",
          case_text(2, (0, 0, 0), [((1, 1, 1), (0, 0, 0)), ((2, 2, 2), (2, 2, 2))]))
suite.add("20_heuristic_trap", "no_revisit_start",
          case_text(1, (10, 0, 0), [((0, 0, 0), (1, 0, 0)), ((20, 0, 0), (0, 1, 1))]))
suite.add("20_heuristic_trap", "sample_two_detour",
          case_text(5, (0, 0, 0), [((60, 34, 56), (0, 5, 7)), ((90, 41, 92), (1, 7, 8)),
                                   ((24, 61, 81), (6, 8, 8)), ((41, 86, 70), (5, 6, 7)),
                                   ((46, 97, 85), (9, 2, 4))]))
suite.skip("16_recursion", "The shop search is a subset dynamic program; the statement defines no recursive structure to bound.")
suite.skip("18_precision", "All coordinates, parts and costs are integers; the statement has no floating-point quantity.")
suite.skip("19_collision", "The statement supplies at most ten shops; there is no hash container or adversary-chosen key family.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
