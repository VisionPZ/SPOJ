#!/usr/bin/env python3
import collections
import heapq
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

MAX_ROOMS = 100
MAX_TUNNELS = 1000
MAX_HAMMERS = 50
MAX_TIME = 100000
MAX_LENGTH = 10
MAX_TRAVEL = 100
INFINITY = 1 << 60


def oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    scenario_count = tokens[position]
    position += 1
    answers = []
    for scenario_index in range(scenario_count):
        room_count = tokens[position]
        tunnel_count = tokens[position + 1]
        hammer_supply = tokens[position + 2]
        position += 3
        adjacency = [[] for _ in range(room_count)]
        for _ in range(tunnel_count):
            origin, target, opening, collapse, length, travel = tokens[position:position + 6]
            position += 6
            adjacency[origin].append((target, opening, collapse, length, travel))
            adjacency[target].append((origin, opening, collapse, length, travel))
        width = hammer_supply + 1
        best_time = [INFINITY] * (room_count * width)
        best_time[0] = 0
        pq = [(0, 0, 0)]
        min_time = -1
        while pq:
            current_time, room, used = heapq.heappop(pq)
            state = room * width + used
            if current_time != best_time[state]:
                continue
            if room == room_count - 1:
                min_time = current_time
                break
            for target, opening, collapse, length, travel in adjacency[room]:
                options = []
                if current_time < opening:
                    waiting_arrival = opening + travel
                    waiting_need = 1 if waiting_arrival > collapse else 0
                    options.append((waiting_arrival, waiting_need))
                    direct_arrival = current_time + travel
                    direct_need = 1 + (1 if direct_arrival > collapse else 0)
                    options.append((direct_arrival, direct_need))
                elif current_time <= collapse:
                    direct_arrival = current_time + travel
                    direct_need = 0 if direct_arrival <= collapse else 1
                    options.append((direct_arrival, direct_need))
                else:
                    direct_arrival = current_time + travel
                    options.append((direct_arrival, 1))
                for arrival, need in options:
                    next_used = used + need
                    if next_used > hammer_supply:
                        continue
                    next_state = target * width + next_used
                    if arrival < best_time[next_state]:
                        best_time[next_state] = arrival
                        heapq.heappush(pq, (arrival, target, next_used))
        if min_time < 0:
            answers.append(f"Scenario #{scenario_index + 1}: -1")
            continue
        settled_time = [INFINITY] * (room_count * width)
        pq2 = [(0, 0, 0, 0)]
        min_dist = -1
        while pq2:
            current_dist, current_time, room, used = heapq.heappop(pq2)
            state = room * width + used
            if current_time >= settled_time[state]:
                continue
            settled_time[state] = current_time
            if room == room_count - 1:
                min_dist = current_dist
                break
            for target, opening, collapse, length, travel in adjacency[room]:
                next_dist = current_dist + length
                options = []
                if current_time < opening:
                    waiting_arrival = opening + travel
                    waiting_need = 1 if waiting_arrival > collapse else 0
                    options.append((waiting_arrival, waiting_need))
                    direct_arrival = current_time + travel
                    direct_need = 1 + (1 if direct_arrival > collapse else 0)
                    options.append((direct_arrival, direct_need))
                elif current_time <= collapse:
                    direct_arrival = current_time + travel
                    direct_need = 0 if direct_arrival <= collapse else 1
                    options.append((direct_arrival, direct_need))
                else:
                    direct_arrival = current_time + travel
                    options.append((direct_arrival, 1))
                for arrival, need in options:
                    next_used = used + need
                    if next_used > hammer_supply or arrival > min_time:
                        continue
                    next_state = target * width + next_used
                    if arrival < settled_time[next_state]:
                        heapq.heappush(pq2, (next_dist, arrival, target, next_used))
        answers.append(f"Scenario #{scenario_index + 1}: {min_time} {min_dist}")
    return "\n".join(answers) + "\n"


SAMPLE = """4
6 6 2
0 1 1 18 3 3
0 2 1 12 4 4
0 4 1 3 5 5
2 3 1 8 2 2
3 4 1 5 3 3
4 5 5 20 1 1
6 6 1
0 1 1 18 3 3
0 2 1 12 4 4
0 4 1 3 5 5
2 3 1 8 2 2
3 4 1 5 3 3
4 5 5 20 1 1
6 6 0
0 1 1 18 3 3
0 2 1 12 4 4
0 4 1 3 5 5
2 3 1 8 2 2
3 4 8 25 3 3
4 5 5 20 1 1
3 3 0
0 1 0 5 4 4
1 2 0 5 2 2
0 2 0 5 6 6
"""
SAMPLE_OUT = """Scenario #1: 6 6
Scenario #2: 7 6
Scenario #3: 12 10
Scenario #4: -1
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2 1 0\n0 1 5 10 1 1\n") == "Scenario #1: 6 1\n"
assert oracle("1\n2 1 1\n0 1 5 10 1 1\n") == "Scenario #1: 1 1\n"
assert oracle("1\n2 1 1\n0 1 1 2 4 3\n") == "Scenario #1: 4 4\n"
assert oracle("1\n2 1 50\n0 1 100000 100000 10 100\n") == "Scenario #1: 100 10\n"
assert oracle("1\n3 3 0\n0 1 0 10 10 1\n0 1 0 10 1 2\n1 2 5 10 1 1\n") == "Scenario #1: 6 2\n"


def scenario_text(room_count, hammer_supply, edges):
    lines = [f"{room_count} {len(edges)} {hammer_supply}"]
    lines.extend(" ".join(str(value) for value in edge) for edge in edges)
    return "\n".join(lines)


def case_text(scenarios):
    return f"{len(scenarios)}\n" + "".join(scenario_text(*scenario) + "\n" for scenario in scenarios)


def chain_edges(room_count, opening, collapse, length, travel):
    return [(room, room + 1, opening, collapse, length, travel) for room in range(room_count - 1)]


suite = Suite("RPLM", oracle, ROOT, level=2,
              max_input_bytes=270000, max_output_bytes=260)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([(2, 0, [(0, 1, 1, 1, 2, 2)])]),
    case_text([(2, 0, [(1, 0, 1, 1, 1, 1)])]),
    case_text([(2, 1, [(0, 1, 1, 1, 1, 2)])]),
    case_text([(2, 2, [(0, 1, 1, 1, 1, 1)])]),
    case_text([(2, 0, [(0, 1, 1, 100, 10, 100)])]),
    case_text([(3, 0, [(0, 1, 1, 2, 1, 1), (1, 2, 1, 2, 1, 1)])]),
    case_text([(2, 0, [(0, 1, 100000, 100000, 10, 100)])]),
    case_text([(2, 0, [(0, 1, 1, 1, 1, 1)]), (2, 0, [(0, 1, 1, 1, 1, 2)])]),
    case_text([(2, 50, [(0, 1, 1, 1, 1, 1)])]),
    case_text([(3, 0, [(0, 1, 1, 2, 1, 1), (1, 2, 1, 2, 1, 1), (0, 2, 1, 5, 2, 2)])]),
])

suite.add_many("03_boundary", [
    case_text([(2, 0, [(0, 1, 1, 1, 10, 1)])]),
    case_text([(2, 0, [(0, 1, 1, 1, 10, 100)])]),
    case_text([(2, 0, [(0, 1, 1, 2, 10, 100)])]),
    case_text([(2, 0, [(0, 1, 100000, 100000, 10, 1)])]),
    case_text([(2, 1, [(0, 1, 100000, 100000, 10, 100)])]),
    case_text([(2, 50, [(0, 1, 1, 1, 10, 100)])]),
    case_text([(100, 50, chain_edges(100, 1, 100000, 10, 100))]),
    case_text([(100, 0, chain_edges(100, 100000, 100000, 10, 1))]),
    case_text([(100, 25, chain_edges(100, 1, 1, 10, 100))]),
    case_text([(2, 0, [(0, 1, 2, 2, 1, 1), (0, 1, 1, 1, 2, 2)])]),
    case_text([(2, 0, [(0, 1, 1, 1, 1, 2), (0, 1, 2, 2, 2, 1)])]),
])

star_edges = [(0, room, room + 1, room + 100, 1, 1) for room in range(1, 100)]
reverse_chain = [(room + 1, room, 1, 100000, 5, 3) for room in range(99)]
equal_edges = [(room, room + 1, 7, 77, 3, 7) for room in range(99)]
suite.add_many("04_structured", [
    case_text([(100, 10, chain_edges(100, 1, 100000, 1, 1))]),
    case_text([(100, 10, reverse_chain)]),
    case_text([(100, 10, star_edges)]),
    case_text([(100, 10, equal_edges)]),
    case_text([(100, 0, [(room, (room * 37 + 11) % 100, 1 + room, 5000 + room, 1 + room % 10, 1 + room % 100) for room in range(100)])]),
    case_text([(100, 3, [(room, room + 1, 100000 - room, 100000, 10, 100) for room in range(99)])]),
    case_text([(100, 3, [(room, room + 1, 1, 1 + room, 1, 1) for room in range(99)])]),
    case_text([(100, 50, [(room, (room * 7 + 3) % 100, 1 + (room % 50), 50 + (room % 50), 1 + (room % 10), 1 + (room % 100)) for room in range(100)])]),
])

parallel_edges = []
for step in range(1000):
    opening = 1 + (step * 97) % 100000
    parallel_edges.append((0, 1, opening, opening + 50000, 1 + step % 10, 1 + step % 100))
suite.add_many("05_adversarial", [
    case_text([(2, 50, parallel_edges)]),
    case_text([(2, 10, parallel_edges)]),
    case_text([(2, 0, parallel_edges)]),
    case_text([(100, 50, [(room, room + 1, 100000 - room * 100, 100000 - room * 100, 1, 100) for room in range(99)] + [(0, 99, 1, 100000, 10, 1)])]),
    case_text([(100, 50, [(room, room + 1, 1, 100000, 10, 100) for room in range(99)] + [(room, 99, 1, 100000, 10, 100) for room in range(99)])]),
    case_text([(100, 50, [(room, (room + 1) % 100, 1, 100000, 1, 1) for room in range(100)] + [(0, 50, 1, 100000, 1, 1)])]),
])


def random_block(rng, per_seed):
    scenarios = []
    remaining = per_seed
    while remaining > 0:
        room_count = rng.randint(3, 8)
        tunnel_count = rng.randint(1, min(remaining, 120))
        remaining -= tunnel_count
        hammer_supply = rng.randint(0, 4)
        edges = []
        for _ in range(tunnel_count):
            origin = rng.randrange(room_count)
            target = rng.randrange(room_count)
            if target == origin:
                target = (origin + 1) % room_count
            opening = rng.randint(1, 30)
            collapse = opening + rng.randint(0, 40)
            length = rng.randint(1, 10)
            travel = rng.randint(1, 30)
            edges.append((origin, target, opening, collapse, length, travel))
        scenarios.append((room_count, hammer_supply, edges))
    return case_text(scenarios)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for hammer_supply, opening, span, length, travel in itertools.product(
            (0, 1), (3, 4), (0, 1), (1, 10), (1, 3)):
        collapse = opening + span
        label = f"m{hammer_supply}_o{opening}_c{collapse}_l{length}_t{travel}"
        yield label, case_text([(2, hammer_supply,
                                 [(0, 1, opening, collapse, length, travel)])])


suite.exhaustive_cases(exhaustive_cases)

max_edges = []
for road_index in range(MAX_TUNNELS):
    origin = 10 + road_index % 89
    target = 10 + (road_index * 7 + 3) % 89
    max_edges.append((origin, target, MAX_TIME, MAX_TIME, MAX_LENGTH, MAX_TRAVEL))
suite.add(
    "08_max_input",
    "ten_max_scenarios",
    case_text([(MAX_ROOMS, MAX_HAMMERS, max_edges) for _ in range(10)]),
)

reachable_edges = [(room, room + 1, 99902 + room, 99903 + room, 10, 1)
                   for room in range(MAX_ROOMS - 1)]
suite.add(
    "09_max_output",
    "max_digits",
    case_text([(MAX_ROOMS, 0, reachable_edges) for _ in range(10)]),
)

suite.add_many("10_format", [
    "1\r\n3 2 1\r\n0 1 1 10 1 1\r\n1 2 5 6 1 1\r\n",
    "1\n  3   2   1\n0 1 1 10 1 1\n1 2 5 6 1 1\n",
    "1\n3\t2\t1\n0\t1\t1\t10\t1\t1\n1\t2\t5\t6\t1\t1\n",
    "1\n\n3 2 1\n\n0 1 1 10 1 1\n\n1 2 5 6 1 1\n\n",
    "2\n3 2 1\n0 1 1 10 1 1\n1 2 5 6 1 1\n3 2 0\n0 1 1 10 1 1\n1 2 5 6 1 1\n",
])

suite.add_many("11_state", [
    case_text([(4, 0, [(0, 1, 1, 1, 1, 1), (1, 2, 1, 1, 1, 1), (2, 3, 1, 1, 1, 1)]) for _ in range(4)]),
    case_text([(5, 2, [(0, 1, 1, 5, 1, 1), (1, 2, 5, 9, 1, 1), (2, 3, 9, 13, 1, 1), (3, 4, 13, 17, 1, 1)]) for _ in range(3)]),
    case_text([(6, 50, [(0, 1, 1, 1, 10, 100), (1, 5, 1, 1, 10, 100), (0, 3, 50000, 50000, 1, 1), (3, 5, 1, 100000, 1, 1)]) for _ in range(6)]),
    case_text([(2, 0, [(0, 1, 1, 1, 1, 1)]), (2, 1, [(0, 1, 1, 1, 1, 100)]), (2, 0, [(0, 1, 100000, 100000, 10, 100)])]),
])

suite.add_many("12_numeric", [
    case_text([(2, 50, [(0, 1, 99999, 100000, 10, 100)])]),
    case_text([(100, 50, [(room, room + 1, 99999, 100000, 10, 100) for room in range(99)])]),
    case_text([(100, 0, [(room, room + 1, 1, 100000, 10, 1) for room in range(99)])]),
    case_text([(100, 50, [(room, room + 1, 100000, 100000, 10, 1) for room in range(99)])]),
    case_text([(2, 1, [(0, 1, 99999, 100000, 10, 100)])]),
])

long_edges = []
for road_index in range(MAX_TUNNELS):
    origin = road_index % (MAX_ROOMS - 1)
    target = origin + 1
    opening = 1 + (road_index * 65537) % MAX_TIME
    collapse = opening
    long_edges.append((origin, target, opening, collapse,
                       1 + road_index % MAX_LENGTH, 1 + road_index % MAX_TRAVEL))
suite.add(
    "13_long_run",
    "thousand_tunnels_ten_times",
    case_text([(MAX_ROOMS, MAX_HAMMERS, long_edges) for _ in range(10)]),
)

extreme_edges = [(room, (room + 1) % MAX_ROOMS, 100000, 100000, 10, 100)
                 for room in range(MAX_ROOMS - 1)]
extreme_edges.extend([(room, (room + 2) % MAX_ROOMS, 1, 1, 1, 1)
                      for room in range(MAX_ROOMS - 2)])
extreme_edges.extend([(0, MAX_ROOMS - 2, 99999, 100000, 10, 100),
                      (1, MAX_ROOMS - 1, 100000, 100000, 10, 100)])
suite.add(
    "14_extreme",
    "long_detour_unreachable_target",
    case_text([(MAX_ROOMS, MAX_HAMMERS, extreme_edges)] * 2),
)

for label, text, raw in [
    ("no_final_newline", "1\n2 1 0\n0 1 1 2 1 1", True),
    ("tabs", "1\t\n2\t1\t0\n0\t1\t1\t2\t1\t1\t\n", True),
    ("crlf", "1\r\n2 1 0\r\n0 1 1 2 1 1\r\n", True),
    ("leading_zeros", "001\n002 001 000\n000 001 001 002 001 001\n", True),
    ("blank_separators", "\n\n1\n\n2 1 0\n\n0 1 1 2 1 1\n\n", True),
]:
    suite.add("15_envelope", label, text, raw=raw)

suite.add("17_memory", "max_state_table",
          case_text([(MAX_ROOMS, MAX_HAMMERS, long_edges)] * 4))
suite.add(
    "20_heuristic_trap",
    "wait_is_cheaper_than_hammer",
    case_text([(3, 0, [(0, 1, 1, 1, 1, 1), (1, 2, 1, 1, 1, 1), (0, 2, 10, 1000, 1, 1)])]),
)
suite.add(
    "20_heuristic_trap",
    "hammer_is_cheaper_than_wait",
    case_text([(2, 1, [(0, 1, 90000, 100000, 1, 1)]), (2, 1, [(0, 1, 1, 2, 1, 1)])]),
)
suite.add(
    "20_heuristic_trap",
    "later_shorter_path_wins_after_wait",
    case_text([(3, 0, [(0, 1, 0, 10, 10, 1), (0, 1, 0, 10, 1, 2), (1, 2, 5, 10, 1, 1)])]),
)
suite.skip("16_recursion", "Tunnel relaxation is an explicit queue loop; the statement defines no recursive structure or call depth to bound.")
suite.skip("18_precision", "Every tunnel time, distance and arrival value is an integer; the statement has no floating-point quantity.")
suite.skip("19_collision", "The statement supplies plain room and time integers with no hash-chosen keys or buckets to collide.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
