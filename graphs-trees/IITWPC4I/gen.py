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

MAX_CITIZENS = 100000
MAX_ROADS = 200000
MAX_COST = 10 ** 9


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    test_count = tokens[position]
    position += 1
    answers = []
    for _ in range(test_count):
        citizen_count = tokens[position]
        road_count = tokens[position + 1]
        position += 2
        flags = tokens[position:position + citizen_count]
        position += citizen_count
        adjacency = [[] for _ in range(citizen_count + 1)]
        for _ in range(road_count):
            first = tokens[position]
            second = tokens[position + 1]
            cost = tokens[position + 2]
            position += 3
            adjacency[first].append((second, cost))
            adjacency[second].append((first, cost))
        reached = [False] * (citizen_count + 1)
        heap = []
        for citizen in range(1, citizen_count + 1):
            if flags[citizen - 1] == 1:
                heap.append((0, citizen))
        heapq.heapify(heap)
        total = 0
        connected = 0
        while heap:
            cost, destination = heapq.heappop(heap)
            if reached[destination]:
                continue
            reached[destination] = True
            total += cost
            connected += 1
            for neighbour, edge_cost in adjacency[destination]:
                if not reached[neighbour]:
                    heapq.heappush(heap, (edge_cost, neighbour))
        answers.append("impossible" if connected < citizen_count else str(total))
    return "\n".join(answers) + "\n"


SAMPLE = """1
5 7
0 1 0 1 0
1 2 11
1 3 1
1 5 17
2 3 1
3 5 18
4 5 3
2 4 5
"""
SAMPLE_OUT = "5\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2 1\n0 1\n1 2 7\n") == "7\n"
assert oracle("1\n2 1\n0 0\n1 2 5\n") == "impossible\n"
assert oracle("2\n1 0\n1\n2 1\n1 0\n1 2 1000000000\n") == "0\n1000000000\n"
assert oracle("1\n3 3\n1 0 0\n1 2 1000000000\n2 3 1000000000\n1 3 1\n") == "1000000001\n"


def render(cases):
    lines = [str(len(cases))]
    for citizen_count, flags, roads in cases:
        lines.append(f"{citizen_count} {len(roads)}")
        lines.append(" ".join(str(flag) for flag in flags))
        lines.extend(f"{first} {second} {cost}" for first, second, cost in roads)
    return "\n".join(lines) + "\n"


def random_case(rng, size, road_count):
    flags = [rng.randint(0, 1) for _ in range(size)]
    if 1 not in flags and rng.random() < 0.8:
        flags[rng.randrange(size)] = 1
    roads = []
    for _ in range(road_count):
        first = rng.randint(1, size)
        second = rng.randint(1, size)
        if first != second:
            roads.append((first, second, rng.randint(1, MAX_COST)))
    return (size, flags, roads)


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.choice([1, 2, 3, 4, 5, 6, 8])
        cases.append(random_case(rng, size, rng.randint(0, size * 2)))
    return render(cases)


def exhaustive_blocks():
    cases = []
    possible = [(1, 2), (1, 3), (2, 3)]
    for flag_number in range(8):
        flags = [(flag_number >> bit) & 1 for bit in range(3)]
        for subset in range(8):
            roads = [(first, second, 1 + index) for index, (first, second) in enumerate(possible)
                     if (subset >> index) & 1]
            cases.append((3, flags, roads))
    yield "all3", render(cases)


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


def chain_case(citizen_count, cost, milkmen):
    flags = [0] * citizen_count
    for citizen in milkmen:
        flags[citizen - 1] = 1
    roads = [(index, index + 1, cost) for index in range(1, citizen_count)]
    return (citizen_count, flags, roads)


suite = Suite("IITWPC4I", oracle, ROOT, level=2,
              max_input_bytes=5200000, max_output_bytes=1300,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("single_milkman", render([(1, [1], [])])),
    ("single_citizen", render([(1, [0], [])])),
    ("two_connected", render([(2, [0, 1], [(1, 2, 1)])])),
    ("two_impossible", render([(2, [0, 0], [(1, 2, 1)])])),
    ("three_chain", render([(3, [1, 0, 0], [(1, 2, 5), (2, 3, 7)])])),
    ("three_star", render([(3, [0, 1, 0], [(1, 2, 9), (2, 3, 4)])])),
])

add_named("03_boundary", [
    ("max_cost", render([(2, [1, 0], [(1, 2, MAX_COST)])])),
    ("max_citizens_line", render([chain_case(1000, MAX_COST, [500])])),
    ("min_costs", render([chain_case(1000, 1, [500])])),
    ("two_milkmen", render([(2, [1, 1], [(1, 2, MAX_COST)])])),
])

structured_rng = random.Random(4101)
structured = [
    ("star", render([(1000, [1] + [0] * 999, [(1, node, 1) for node in range(2, 1001)])])),
    ("chain", render([chain_case(1000, 3, [1])])),
    ("reverse_chain", render([chain_case(1000, 3, [1000])])),
    ("all_equal", render([(500, [1] + [0] * 499,
                           [(node, node + 1, 7) for node in range(1, 500)] +
                           [(1, node, 7) for node in range(2, 500)])])),
    ("duplicate_edges", render([(100, [1] + [0] * 99,
                                 [(1, node, 5) for node in range(2, 101)] * 3)])),
    ("two_components", render([(10, [1] + [0] * 4 + [1] + [0] * 4,
                                [(1, node, 2) for node in range(2, 6)] +
                                [(6, node, 2) for node in range(7, 11)])])),
]
add_named("04_structured", structured)

adversarial_rng = random.Random(4201)
adversarial = [
    ("dense_small", render([(200, [1] + [0] * 199,
                             [(first, second, 1 + (first * 31 + second) % MAX_COST)
                              for first in range(1, 201) for second in range(first + 1, 201)])])),
    ("many_isolated", render([(1000, [1] + [0] * 999,
                               [(node, node + 1, 1) for node in range(1, 999, 2)])])),
    ("one_hub", render([(1000, [0] * 1000, [(1, node, MAX_COST) for node in range(2, 1001)])])),
    ("long_line", render([chain_case(5000, 1000, [1])])),
]
add_named("05_adversarial", adversarial)

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

max_rng = random.Random(4301)
max_flags = [0] * MAX_CITIZENS
max_flags[0] = 1
max_roads = []
for node in range(2, MAX_CITIZENS + 1):
    max_roads.append((node - 1, node, max_rng.randint(1, MAX_COST)))
while len(max_roads) < MAX_ROADS:
    first = max_rng.randint(1, MAX_CITIZENS)
    second = max_rng.randint(1, MAX_CITIZENS)
    if first != second:
        max_roads.append((first, second, max_rng.randint(1, MAX_COST)))
suite.add("08_max_input", "single_big", render([(MAX_CITIZENS, max_flags, max_roads)]))

output_cases = []
for case_number in range(100):
    output_cases.append(chain_case(1000, MAX_COST, [1]))
suite.add("09_max_output", "hundred_costs", render(output_cases))

format_cases = [
    ("crlf", SAMPLE.replace("\n", "\r\n")),
    ("tabs", SAMPLE.replace(" ", "\t")),
    ("spare_spaces", "\n".join("  " + line.replace(" ", "   ") + "  " for line in SAMPLE.split("\n"))),
    ("no_final_newline", SAMPLE.rstrip("\n")),
    ("blank_runs", "\n\n" + SAMPLE.replace("\n", "\n\n") + "\n\n"),
]
for label, text in format_cases:
    suite.add("10_format", label, text, raw=True)

repeat_roads = [(1, node, 3) for node in range(2, 51)]
suite.add("11_state", "repeated_case", render([(50, [1] + [0] * 49, repeat_roads)] * 20))
suite.add("11_state", "alternating", render(
    [(50, [1] + [0] * 49, repeat_roads),
     (50, [0] * 50, repeat_roads)] * 10))
suite.add("11_state", "growing", render([
    (size, [1] + [0] * (size - 1), [(node, node + 1, 1) for node in range(1, size)])
    for size in range(1, 31)]))

numeric_rng = random.Random(4401)
add_named("12_numeric", [
    ("max_total", render([chain_case(1000, MAX_COST, [1])])),
    ("max_total_reverse", render([chain_case(1000, MAX_COST, [1000])])),
    ("min_total", render([(999, [1] + [0] * 998, [(1, node, 1) for node in range(2, 1000)])])),
])

suite.add("13_long_run", "max_work", render([
    (50000, [1] + [0] * 49999,
     [(node - 1, node, MAX_COST) for node in range(2, 50001)] +
     [(numeric_rng.randint(1, 50000), numeric_rng.randint(1, 50000), numeric_rng.randint(1, MAX_COST))
      for _ in range(50000)])]))
suite.add("14_extreme", "max_combined", render([
    (MAX_CITIZENS, max_flags,
     [(node - 1, node, MAX_COST) for node in range(2, MAX_CITIZENS + 1)] +
     [(numeric_rng.randint(1, MAX_CITIZENS), numeric_rng.randint(1, MAX_CITIZENS), MAX_COST)
      for _ in range(MAX_ROADS - MAX_CITIZENS + 1)])]))

suite.add("15_envelope", "no_newline", render([(2, [1, 0], [(1, 2, 5)])]).rstrip("\n"), raw=True)
suite.add("15_envelope", "cr_only", "1\r2 1\r0 1\r1 2 5\r", raw=True)
suite.add("15_envelope", "leading_zeros", "001\n002 0001\n0001 0000\n0001 0002 0005\n", raw=True)

suite.add("16_recursion", "deep_union", render([chain_case(100000, 1, [100000])]))
suite.add("17_memory", "max_edges", render([
    (MAX_CITIZENS, max_flags,
     [(numeric_rng.randint(1, MAX_CITIZENS), numeric_rng.randint(1, MAX_CITIZENS),
       numeric_rng.randint(1, MAX_COST)) for _ in range(MAX_ROADS)])]))
suite.skip("18_precision", "Every road cost and total cost is an integer within 64 bits; the statement has no floating-point value to round.")
suite.skip("19_collision", "The solution sorts a dense edge list and runs a union-find; the statement never involves a hash table or string keys.")
suite.add("20_heuristic_trap", "near_milkman", render([
    (4, [1, 1, 0, 0], [(1, 3, 1), (2, 3, 1), (3, 4, 2), (1, 4, 100), (2, 4, 100)])]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
