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


def oracle(text):
    values = [int(value) for value in text.split()]
    city_count = values[0]
    road_count = values[1]
    roads = []
    position = 2
    for _ in range(road_count):
        start_city, end_city, pay_city, advance_price, arrival_price = values[position:position + 5]
        position += 5
        roads.append((start_city - 1, end_city - 1, pay_city - 1, advance_price, arrival_price))
    best = {(0, 1): 0}
    frontier = [(0, 0, 1)]
    while frontier:
        cost, city, visited_mask = heapq.heappop(frontier)
        if best.get((city, visited_mask), INFINITY) != cost:
            continue
        for start_city, end_city, pay_city, advance_price, arrival_price in roads:
            if start_city != city:
                continue
            travel_cost = advance_price if visited_mask & (1 << pay_city) else arrival_price
            next_mask = visited_mask | (1 << end_city)
            next_cost = cost + travel_cost
            state = (end_city, next_mask)
            if next_cost < best.get(state, INFINITY):
                best[state] = next_cost
                heapq.heappush(frontier, (next_cost, end_city, next_mask))
    answer = min((cost for (city, visited_mask), cost in best.items() if city == city_count - 1),
                 default=INFINITY)
    return "impossible\n" if answer >= INFINITY else f"{answer}\n"


def case(city_count, roads):
    lines = [f"{city_count} {len(roads)}"]
    lines.extend(f"{start} {end} {pay} {advance} {arrival}"
                 for start, end, pay, advance, arrival in roads)
    return "\n".join(lines) + "\n"


SAMPLE = """4 5
1 2 1 10 10
2 3 1 30 50
3 4 3 80 80
2 1 2 10 10
1 3 2 10 50
"""

REPRO = """4 4
1 2 1 1 100
2 3 2 1 100
3 1 3 1 100
2 4 3 10 100
"""

DETOUR = """6 5
1 2 1 10 10
2 3 4 10 100
2 4 2 15 15
4 1 1 12 12
3 6 6 10 10
"""

assert oracle(SAMPLE) == "110\n"
assert oracle(REPRO) == "14\n"
assert oracle(DETOUR) == "67\n"
assert oracle("1 1\n1 1 1 0 100\n") == "0\n"

suite = Suite("MMINPAID", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case(1, [(1, 1, 1, 0, 100)]),
    case(1, [(1, 1, 1, 0, 0)] * 10),
    case(3, [(1, 3, 1, 0, 100)]),
    case(3, [(1, 3, 3, 0, 100)]),
    case(3, [(1, 3, 2, 5, 5)]),
    case(2, [(1, 2, 2, 5, 7), (2, 1, 1, 1, 1)]),
    case(2, [(1, 2, 1, 0, 0), (2, 1, 2, 100, 100)]),
    case(4, [(2, 4, 1, 0, 100)]),
    case(10, [(1, 10, 10, 0, 100)]),
    case(3, [(1, 2, 1, 0, 100), (2, 3, 2, 0, 100)]),
    case(3, [(1, 2, 3, 0, 100), (2, 3, 3, 0, 100)]),
])

suite.add_many("03_boundary", [
    case(10, [(1, 10, 1, 0, 100)]),
    case(10, [(1, 10, 10, 100, 100)]),
    case(2, [(1, 2, 1, 100, 100)] * 10),
    case(1, [(1, 1, 1, 100, 100)] * 10),
    case(10, [(10, 10, 10, 99, 100)] * 10),
    case(10, [(city, city + 1, city, 100, 100) for city in range(1, 10)]),
    case(2, [(1, 2, 1, 0, 100), (2, 1, 2, 0, 100)]),
    case(10, [(city, city + 1, city, 0, 0) for city in range(1, 10)]),
    case(2, [(1, 2, 1, 0, 100)] * 10),
])

suite.add_many("04_structured", [
    case(10, [(city, city + 1, city, 10, 100) for city in range(1, 10)]),
    case(10, [(city, city - 1, city, 10, 100) for city in range(10, 1, -1)]),
    case(10, [(1, city, 1, 0, 100) for city in range(2, 11)]),
    case(10, [(city, 10, 1, 0, 100) for city in range(1, 10)] + [(1, 2, 1, 0, 100)]),
    case(2, [(1, 2, 1, 1, 100)] * 6),
    case(2, [(1, 2, 2, 5, 9)] * 5 + [(2, 1, 1, 5, 9)] * 5),
    case(3, ([(1, 2, 1, 1, 2), (2, 1, 1, 1, 2)] * 4) + [(2, 3, 1, 1, 2), (1, 3, 1, 1, 2)]),
    case(10, [(1, 2, 1, 3, 40), (2, 3, 2, 2, 30), (3, 4, 3, 1, 20), (4, 5, 4, 0, 10),
              (5, 1, 5, 4, 50), (6, 7, 6, 5, 60), (7, 8, 7, 4, 70), (8, 9, 8, 3, 80),
              (9, 10, 9, 2, 90), (5, 6, 5, 1, 15)]),
])

suite.add_many("05_adversarial", [
    REPRO,
    DETOUR,
    case(2, [(1, 2, 2, 0, 5), (1, 2, 1, 3, 4), (1, 2, 1, 2, 100)]),
    case(6, [(1, 2, 1, 1, 100), (2, 4, 2, 1, 100), (4, 1, 4, 1, 100),
             (2, 3, 4, 1, 100), (3, 6, 3, 50, 100)]),
    case(10, [(1, 2, 1, 2, 60), (2, 1, 2, 2, 60), (1, 3, 2, 1, 90),
              (3, 4, 2, 1, 90), (4, 5, 2, 1, 90), (5, 6, 2, 1, 90),
              (6, 7, 2, 1, 90), (7, 8, 2, 1, 90), (8, 9, 2, 1, 90),
              (9, 10, 2, 1, 90)]),
    case(3, [(1, 3, 3, 0, 100), (3, 1, 3, 0, 100), (1, 2, 3, 1, 50)]),
    case(4, [(1, 2, 1, 1, 100), (2, 1, 1, 1, 100), (2, 3, 2, 1, 100),
             (3, 2, 2, 1, 100), (1, 4, 3, 10, 100), (4, 1, 3, 10, 100)]),
])


def random_case(rng, per_seed):
    city_count = rng.randint(2, 10)
    roads = []
    for city in range(1, city_count):
        advance_price = rng.randint(0, 100)
        roads.append((city, city + 1, rng.randint(1, city_count),
                      advance_price, rng.randint(advance_price, 100)))
    road_count = rng.randint(len(roads), 10)
    while len(roads) < road_count:
        advance_price = rng.randint(0, 100)
        roads.append((rng.randint(1, city_count), rng.randint(1, city_count),
                      rng.randint(1, city_count), advance_price,
                      rng.randint(advance_price, 100)))
    return case(city_count, roads)


suite.random_cases(random_case, seeds=32, per_seed=1)


def exhaustive_cases():
    for city_count in (1, 2):
        for start_city in range(1, city_count + 1):
            for end_city in range(1, city_count + 1):
                for pay_city in range(1, city_count + 1):
                    for advance_price in (0, 1):
                        for arrival_price in range(advance_price, 3):
                            yield (f"n{city_count}_{start_city}{end_city}{pay_city}_"
                                   f"{advance_price}{arrival_price}",
                                   case(city_count, [(start_city, end_city, pay_city,
                                                      advance_price, arrival_price)]))


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "max", case(10, [(10, 10, 10, 100, 100)] * 10))
suite.add_many("09_max_output", [
    case(9, [(9, 9, 9, 100, 100)] * 10),
    case(10, [(city, city + 1, 10, 0, 100) for city in range(1, 10)] + [(10, 10, 10, 100, 100)]),
])
suite.add_many("10_format", [
    "4  5\n1  2  1  10  10\n2  3  1  30  50\n3  4  3  80  80\n2  1  2  10  10\n1  3  2  10  50\n",
    "4 5\r\n1 2 1 10 10\r\n2 3 1 30 50\r\n3 4 3 80 80\r\n2 1 2 10 10\r\n1 3 2 10 50\r\n",
    "4  5 \r\n1   2  1  10  10 \r\n2  3  1  30  50 \r\n3  4  3  80  80 \r\n2  1  2  10  10 \r\n1  3  2  10  50 \r\n",
    "2  1\n1  2  1  0  100\n",
])
suite.add_many("11_state", [
    case(2, [(1, 2, 1, 1, 100)] * 10),
    case(3, [(1, 2, 1, 0, 100)] * 5 + [(2, 3, 1, 0, 100)] * 5),
    case(10, ([(1, 2, 1, 1, 50), (2, 3, 2, 1, 50), (3, 1, 3, 1, 50)] * 3) + [(3, 10, 3, 0, 100)]),
    case(2, [(1, 2, 1, 1, 1), (2, 1, 2, 1, 1)] * 5),
    case(10, ([(1, 3, 1, 2, 100), (3, 1, 3, 2, 100)] * 4) +
         [(3, 10, 3, 1, 100), (1, 10, 1, 100, 100)]),
])
suite.add_many("12_numeric", [
    case(10, [(city, city + 1, city, 99, 100) for city in range(1, 10)]),
    case(10, [(city, city + 1, city, 0, 100) for city in range(1, 10)]),
    case(10, [(1, 10, 1, 100, 100)] + [(10, 10, 10, 100, 100)] * 9),
    case(2, [(1, 2, 2, 100, 100)] * 10),
    case(10, [(10, 10, 10, 0, 0)] * 9 + [(1, 10, 1, 100, 100)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
