#!/usr/bin/env python3
import heapq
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

INFINITY = 10 ** 9
MAX_INPUT_BYTES = 176
MAX_OUTPUT_BYTES = 11


def parse_roads(text):
    values = [int(value) for value in text.split()]
    city_count = values[0]
    road_count = values[1]
    roads = []
    index = 2
    for _ in range(road_count):
        start_city, end_city, pay_city, visited_price, unvisited_price = values[index:index + 5]
        index += 5
        roads.append((start_city - 1, end_city - 1, pay_city - 1,
                      min(visited_price, unvisited_price), unvisited_price))
    return city_count, roads


def oracle(text):
    city_count, roads = parse_roads(text)
    best = {(0, 1): 0}
    frontier = [(0, 0, 1)]
    while frontier:
        cost, city, visited_mask = heapq.heappop(frontier)
        if best.get((city, visited_mask), INFINITY) != cost:
            continue
        for start_city, end_city, pay_city, visited_price, unvisited_price in roads:
            if start_city != city:
                continue
            travel_cost = visited_price if visited_mask & (1 << pay_city) else unvisited_price
            next_mask = visited_mask | (1 << end_city)
            next_cost = cost + travel_cost
            state = (end_city, next_mask)
            if next_cost < best.get(state, INFINITY):
                best[state] = next_cost
                heapq.heappush(frontier, (next_cost, end_city, next_mask))
    answer = min((cost for (city, visited_mask), cost in best.items() if city == city_count - 1),
                 default=INFINITY)
    return "impossible\n" if answer >= INFINITY else f"{answer}\n"


def reference(text):
    city_count, roads = parse_roads(text)
    mask_count = 1 << city_count
    best = [INFINITY] * (mask_count * city_count)
    best[1 * city_count] = 0
    changed = True
    while changed:
        changed = False
        for visited_mask in range(mask_count):
            for city in range(city_count):
                cost = best[visited_mask * city_count + city]
                if cost >= INFINITY:
                    continue
                for start_city, end_city, pay_city, visited_price, unvisited_price in roads:
                    if start_city != city:
                        continue
                    travel_cost = visited_price if visited_mask & (1 << pay_city) else unvisited_price
                    next_mask = visited_mask | (1 << end_city)
                    index = next_mask * city_count + end_city
                    if cost + travel_cost < best[index]:
                        best[index] = cost + travel_cost
                        changed = True
    answer = min(best[visited_mask * city_count + city_count - 1]
                 for visited_mask in range(mask_count))
    return "impossible\n" if answer >= INFINITY else f"{answer}\n"


def build_case(city_count, roads):
    lines = [f"{city_count} {len(roads)}"]
    lines.extend(f"{start} {end} {pay} {visited} {unvisited}"
                 for start, end, pay, visited, unvisited in roads)
    return "\n".join(lines) + "\n"


SAMPLE = """4 5
1 2 1 10 10
2 3 1 30 50
3 4 3 80 80
2 1 2 10 10
1 3 2 10 50
"""

DETOUR = """6 5
1 2 1 10 10
2 3 4 10 100
2 4 2 15 15
4 1 1 12 12
3 6 6 10 10
"""

CYCLE = """4 4
1 2 1 1 100
2 3 2 1 100
3 1 3 1 100
2 4 3 10 100
"""

STAMP_CHAIN = """8 9
1 2 1 100 100
2 3 2 100 100
3 4 3 100 100
4 5 4 100 100
5 6 5 100 100
6 7 6 100 100
7 8 7 100 100
1 3 2 5 90
1 5 4 5 90
"""

OPTIMISTIC_TRAP = """3 2
1 3 2 1 100
1 2 2 100 100
"""

DETOUR_TRAP = """3 3
1 2 1 10 10
2 3 2 10 100
1 3 3 100 100
"""

assert oracle(SAMPLE) == "110\n"
assert oracle(CYCLE) == "14\n"
assert oracle(STAMP_CHAIN) == reference(STAMP_CHAIN)
assert oracle(OPTIMISTIC_TRAP) == "100\n"
assert oracle(DETOUR_TRAP) == "20\n"
assert oracle("2 1\n1 2 1 100 10\n") == "10\n"
assert oracle("1 1\n1 1 1 0 100\n") == "0\n"

suite = Suite("MMINPAID", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    build_case(1, [(1, 1, 1, 100, 100)]),
    build_case(1, [(1, 1, 1, 0, 100)]),
    build_case(2, [(1, 2, 1, 5, 7)]),
    build_case(2, [(1, 2, 2, 100, 100)]),
    build_case(2, [(2, 2, 1, 9, 9)]),
    build_case(3, [(1, 3, 1, 7, 9)]),
    build_case(3, [(3, 1, 1, 7, 9)]),
    build_case(2, [(1, 2, 1, 5, 7), (2, 1, 1, 6, 6)]),
    build_case(2, [(1, 2, 2, 0, 100)]),
    build_case(4, [(2, 4, 1, 3, 3)]),
    build_case(10, [(1, 10, 10, 8, 100)]),
    build_case(3, [(1, 2, 2, 4, 4), (2, 3, 3, 4, 4)]),
])

suite.add_many("03_boundary", [
    build_case(10, [(1, 10, 1, 0, 100)]),
    build_case(10, [(1, 10, 10, 100, 100)]),
    build_case(2, [(1, 2, 1, 100, 100)] * 10),
    build_case(1, [(1, 1, 1, 99, 100)] * 10),
    build_case(10, [(10, 10, 10, 99, 100)] * 10),
    build_case(10, [(city, city + 1, city, 100, 100) for city in range(1, 10)]),
    build_case(10, [(city, city + 1, city, 0, 100) for city in range(1, 10)]),
    build_case(2, [(1, 2, 1, 0, 100)]),
    build_case(3, [(1, 2, 1, 0, 100), (2, 3, 2, 0, 100)]),
    build_case(10, [(city, 10, 1, 0, 100) for city in range(1, 10)]),
])

suite.add_many("04_structured", [
    build_case(10, [(city, city + 1, city, 10, 100) for city in range(1, 10)]),
    build_case(10, [(city, city - 1, city, 10, 100) for city in range(10, 1, -1)]),
    build_case(10, [(1, city, 1, 0, 100) for city in range(2, 11)]),
    build_case(10, [(city, 10, 1, 0, 100) for city in range(1, 10)] + [(10, 1, 1, 0, 100)]),
    build_case(2, [(1, 2, 1, 1, 100)] * 6),
    build_case(2, [(1, 2, 2, 5, 9)] * 5 + [(2, 1, 1, 5, 9)] * 5),
    build_case(3, ([(1, 2, 1, 1, 2), (2, 1, 1, 1, 2)] * 4) +
              [(2, 3, 1, 1, 2), (1, 3, 1, 1, 2)]),
    build_case(10, [(1, 2, 1, 3, 40), (2, 3, 2, 2, 30), (3, 4, 3, 1, 20), (4, 5, 4, 0, 10),
                    (5, 1, 5, 4, 50), (6, 7, 6, 5, 60), (7, 8, 7, 4, 70), (8, 9, 8, 3, 80),
                    (9, 10, 9, 2, 90), (5, 6, 5, 1, 15)]),
    build_case(10, [(1, 2, 1, 0, 50), (2, 3, 1, 0, 50), (3, 4, 1, 0, 50),
                    (1, 5, 5, 20, 60), (5, 6, 5, 20, 60), (6, 7, 5, 20, 60),
                    (7, 8, 8, 20, 60), (8, 9, 8, 20, 60), (9, 10, 8, 20, 60),
                    (4, 10, 10, 30, 30)]),
])

suite.add_many("05_adversarial", [
    CYCLE,
    DETOUR,
    STAMP_CHAIN,
    build_case(2, [(1, 2, 2, 0, 5), (1, 2, 1, 3, 4), (1, 2, 1, 2, 100)]),
    build_case(6, [(1, 2, 1, 1, 100), (2, 4, 2, 1, 100), (4, 1, 4, 1, 100),
                   (2, 3, 4, 1, 100), (3, 6, 3, 50, 100)]),
    build_case(10, [(1, 2, 1, 2, 60), (2, 1, 2, 2, 60), (1, 3, 2, 1, 90),
                    (3, 4, 2, 1, 90), (4, 5, 2, 1, 90), (5, 6, 2, 1, 90),
                    (6, 7, 2, 1, 90), (7, 8, 2, 1, 90), (8, 9, 2, 1, 90),
                    (9, 10, 2, 1, 90)]),
    build_case(3, [(1, 3, 3, 0, 100), (3, 1, 3, 0, 100), (1, 2, 3, 1, 50)]),
    build_case(4, [(1, 2, 1, 1, 100), (2, 1, 1, 1, 100), (2, 3, 2, 1, 100),
                   (3, 2, 2, 1, 100), (1, 4, 3, 10, 100), (4, 1, 3, 10, 100)]),
])


def random_case(rng, per_seed):
    city_count = rng.randint(2, 10)
    roads = []
    for city in range(1, city_count):
        visited_price = rng.randint(0, 100)
        roads.append((city, city + 1, rng.randint(1, city_count),
                      visited_price, rng.randint(visited_price, 100)))
    road_count = rng.randint(len(roads), 10)
    while len(roads) < road_count:
        visited_price = rng.randint(0, 100)
        roads.append((rng.randint(1, city_count), rng.randint(1, city_count),
                      rng.randint(1, city_count), visited_price,
                      rng.randint(visited_price, 100)))
    return build_case(city_count, roads)


suite.random_cases(random_case, seeds=32, per_seed=1)


def exhaustive_cases():
    for city_count in (1, 2):
        for start_city in range(1, city_count + 1):
            for end_city in range(1, city_count + 1):
                for pay_city in range(1, city_count + 1):
                    for visited_price in (0, 1, 2):
                        for unvisited_price in range(visited_price, 4):
                            yield (f"n{city_count}x{start_city}{end_city}{pay_city}"
                                   f"v{visited_price}r{unvisited_price}",
                                   build_case(city_count, [(start_city, end_city, pay_city,
                                                            visited_price, unvisited_price)]))


exhaustive_labels = []
for label, text in exhaustive_cases():
    assert oracle(text) == reference(text), text
    exhaustive_labels.append((label, text))

for seed in range(40):
    rng = random.Random(424200 + seed * 131)
    city_count = rng.randint(1, 3)
    road_count = rng.randint(1, 3)
    roads = []
    for _ in range(road_count):
        visited_price = rng.randint(0, 3)
        roads.append((rng.randint(1, city_count), rng.randint(1, city_count),
                      rng.randint(1, city_count), visited_price,
                      rng.randint(visited_price, 3)))
    probe = build_case(city_count, roads)
    assert oracle(probe) == reference(probe), probe

suite.exhaustive_cases(lambda: exhaustive_labels)

suite.add("08_max_input", "widest", build_case(10, [(1, 10, 10, 100, 100)] +
                                               [(10, 10, 10, 100, 100)] * 9))
suite.add_many("09_max_output", [
    build_case(10, [(1, 1, 1, 0, 100)] * 10),
    build_case(9, [(9, 9, 9, 100, 100)] * 10),
    build_case(10, [(city, city + 1, 10, 100, 100) for city in range(1, 10)]),
])
suite.add_many("10_format", [
    "4  5\n1  2  1  10  10\n2  3  1  30  50\n3  4  3  80  80\n2  1  2  10  10\n1  3  2  10  50\n",
    "4\t5\n1\t2\t1\t10\t10\n2\t3\t1\t30\t50\n3\t4\t3\t80\t80\n2\t1\t2\t10\t10\n1\t3\t2\t10\t50\n",
    "\n\n4 5\n\n1 2 1 10 10\n2 3 1 30 50\n\n3 4 3 80 80\n2 1 2 10 10\n1 3 2 10 50\n\n",
    "   4 5   \n  1 2 1 10 10   \n2 3 1 30 50   \n3 4 3 80 80\n2 1 2 10 10\n1 3 2 10 50   \n",
])
suite.add_many("11_state", [
    build_case(2, [(1, 2, 1, 1, 100)] * 10),
    build_case(3, [(1, 2, 1, 0, 100)] * 5 + [(2, 3, 1, 0, 100)] * 5),
    build_case(10, ([(1, 2, 1, 1, 50), (2, 3, 2, 1, 50), (3, 1, 3, 1, 50)] * 3) +
              [(3, 10, 3, 0, 100)]),
    build_case(2, [(1, 2, 1, 1, 1), (2, 1, 2, 1, 1)] * 5),
    build_case(10, ([(1, 3, 1, 2, 100), (3, 1, 3, 2, 100)] * 4) +
              [(3, 10, 3, 1, 100), (1, 10, 1, 100, 100)]),
])
suite.add_many("12_numeric", [
    build_case(10, [(city, city + 1, city, 99, 100) for city in range(1, 10)]),
    build_case(10, [(city, city + 1, 10, 0, 100) for city in range(1, 10)]),
    build_case(10, [(1, 10, 1, 100, 100)] + [(10, 10, 10, 100, 100)] * 9),
    build_case(2, [(1, 2, 2, 100, 100)] * 10),
    build_case(10, [(10, 10, 10, 0, 0)] * 9 + [(1, 10, 1, 100, 100)]),
    build_case(10, [(city, city + 1, 1, 100, 100) for city in range(1, 10)]),
])
suite.add_many("13_long_run", [
    build_case(10, [(1, 2, 1, 10, 80), (2, 3, 2, 20, 90), (3, 2, 3, 5, 40),
                    (2, 1, 2, 5, 30), (1, 4, 1, 50, 60), (4, 5, 4, 10, 70),
                    (5, 6, 5, 10, 80), (6, 7, 6, 10, 90), (7, 8, 7, 10, 100),
                    (8, 10, 8, 10, 100)]),
    build_case(10, [(1, 2, 10, 1, 99), (2, 3, 10, 1, 99), (3, 4, 10, 1, 99),
                    (4, 5, 10, 1, 99), (5, 6, 10, 1, 99), (6, 7, 10, 1, 99),
                    (7, 8, 10, 1, 99), (8, 9, 10, 1, 99), (9, 10, 10, 1, 99),
                    (10, 1, 10, 1, 99)]),
])
suite.add_many("14_extreme", [
    build_case(10, [(city, city + 1, 10, 100, 100) for city in range(1, 10)] +
              [(1, 10, 10, 100, 100)]),
    build_case(10, [(1, 10, 10, 100, 100)] * 9 + [(10, 1, 1, 100, 100)]),
])
suite.add("15_envelope", "eof", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("15_envelope", [
    "04 05\n01 02 01 010 010\n02 03 01 030 050\n03 04 03 080 080\n"
    "02 01 02 010 010\n01 03 02 010 050\n",
    "4 5\r\n1 2 1 10 10\r\n2 3 1 30 50\r\n3 4 3 80 80\r\n2 1 2 10 10\r\n1 3 2 10 50\r\n",
    "4 5\n1 2 1 10 10\n\n\n2 3 1 30 50\n3 4 3 80 80\n2 1 2 10 10\n1 3 2 10 50\n   \n\n",
])

suite.skip("16_recursion", "statement caps cities at 10, so no deep recursion or call chain exists")
suite.skip("17_memory", "statement caps the input at 10 roads, so the state table stays at 10240 cells")
suite.skip("18_precision", "every price is an integer from 0 to 100 and the answer is an integer sum")
suite.skip("19_collision", "the solution uses no hash table, so key clustering cannot affect its work")

suite.add_many("20_heuristic_trap", [
    build_case(2, [(1, 2, 1, 100, 10)]),
    build_case(3, [(1, 2, 1, 80, 5), (2, 3, 2, 90, 6), (3, 4, 4, 100, 7)]),
    OPTIMISTIC_TRAP,
    DETOUR_TRAP,
    build_case(5, [(1, 2, 1, 90, 4), (2, 3, 2, 90, 4), (3, 4, 3, 90, 4),
                   (4, 5, 5, 90, 4), (1, 5, 1, 70, 70)]),
    build_case(4, [(1, 2, 2, 30, 60), (2, 3, 1, 30, 60), (3, 4, 4, 30, 60),
                   (1, 4, 1, 100, 100)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
