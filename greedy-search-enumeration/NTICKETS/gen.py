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

MAX_CITIES = 100000
MAX_QUERIES = 500000
MAX_TICKETS = 10 ** 9


def parse_cases(text):
    tokens = text.split()
    scan = 0
    cases = []
    while scan < len(tokens):
        city_count = int(tokens[scan])
        scan += 1
        if city_count == 0:
            break
        edges = []
        for _ in range(city_count - 1):
            city_a = int(tokens[scan])
            city_b = int(tokens[scan + 1])
            cost = int(tokens[scan + 2])
            scan += 3
            edges.append((city_a, city_b, cost))
        query_count = int(tokens[scan])
        scan += 1
        queries = []
        for _ in range(query_count):
            queries.append((int(tokens[scan]), int(tokens[scan + 1])))
            scan += 2
        cases.append((city_count, edges, queries))
    return cases


def oracle(text):
    cases = parse_cases(text)
    lines = []
    for city_count, edges, queries in cases:
        adjacency = [[] for _ in range(city_count + 1)]
        for city_a, city_b, cost in edges:
            adjacency[city_a].append((city_b, cost))
            adjacency[city_b].append((city_a, cost))
        for source, target in queries:
            stack = [(source, 0)]
            seen = [False] * (city_count + 1)
            seen[source] = True
            answer = 0
            while stack:
                city, largest = stack.pop()
                if city == target:
                    answer = largest
                    break
                for neighbor, cost in adjacency[city]:
                    if not seen[neighbor]:
                        seen[neighbor] = True
                        stack.append((neighbor, max(largest, cost)))
            lines.append(str(answer))
        lines.append("")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


SAMPLE = """6
1 2 1
1 3 5
3 4 3
3 5 8
1 6 2
3
2 6
5 2
4 6
0
"""
SAMPLE_OUT = "2\n8\n5\n\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2\n1 2 7\n3\n1 1\n2 2\n1 2\n0\n") == "0\n0\n7\n\n"
assert oracle("3\n1 2 4\n2 3 9\n2\n1 3\n3 1\n0\n") == "9\n9\n\n"
assert oracle("4\n1 2 1\n1 3 1\n1 4 1\n3\n2 3\n3 4\n2 2\n0\n") == "1\n1\n0\n\n"
assert oracle("0\n") == ""


def chain_text(city_count, weights, queries):
    lines = [str(city_count)]
    for city in range(1, city_count):
        lines.append(f"{city} {city + 1} {weights[city - 1]}")
    lines.append(str(len(queries)))
    lines.extend(f"{first} {second}" for first, second in queries)
    return "\n".join(lines) + "\n"


def star_text(city_count, weights, queries):
    lines = [str(city_count)]
    for city in range(2, city_count + 1):
        lines.append(f"1 {city} {weights[city]}")
    lines.append(str(len(queries)))
    lines.extend(f"{first} {second}" for first, second in queries)
    return "\n".join(lines) + "\n"


def chain_expected(city_count, weights, queries, increasing=False, constant=None):
    answers = []
    for first, second in queries:
        if first == second:
            answers.append("0")
            continue
        if constant is not None:
            answers.append(str(constant))
            continue
        low = min(first, second)
        high = max(first, second)
        if increasing:
            answers.append(str(weights[high - 2]))
        else:
            answers.append(str(max(weights[low - 1:high - 1])))
    return "\n".join(answers) + "\n\n"


def star_expected(weights, queries):
    answers = []
    for first, second in queries:
        if first == second:
            answers.append("0")
        elif first == 1:
            answers.append(str(weights[second]))
        elif second == 1:
            answers.append(str(weights[first]))
        else:
            answers.append(str(max(weights[first], weights[second])))
    return "\n".join(answers) + "\n\n"


def general_text(rng, city_count, query_count, shape):
    edges = []
    for city in range(2, city_count + 1):
        if shape == "chain":
            parent = city - 1
        elif shape == "star":
            parent = 1
        else:
            parent = rng.randint(1, city - 1)
        edges.append((parent, city, rng.randint(0, MAX_TICKETS)))
    queries = []
    for _ in range(query_count):
        first = rng.randint(1, city_count)
        second = rng.randint(1, city_count)
        queries.append((first, second))
    lines = [str(city_count)]
    lines.extend(f"{a} {b} {cost}" for a, b, cost in edges)
    lines.append(str(len(queries)))
    lines.extend(f"{first} {second}" for first, second in queries)
    return "\n".join(lines) + "\n"


def pad_case(text):
    return text + "0\n"


def general_text_with_queries(rng, city_count, queries, shape):
    lines = [str(city_count)]
    for city in range(2, city_count + 1):
        if shape == "chain":
            parent = city - 1
        elif shape == "star":
            parent = 1
        else:
            parent = rng.randint(1, city - 1)
        lines.append(f"{parent} {city} {rng.randint(0, MAX_TICKETS)}")
    lines.append(str(len(queries)))
    lines.extend(f"{first} {second}" for first, second in queries)
    return "\n".join(lines) + "\n"


def random_block(rng, count):
    city_count = rng.randint(2, 80)
    queries = [(rng.randint(1, city_count), rng.randint(1, city_count))
               for _ in range(count)]
    return pad_case(general_text_with_queries(rng, city_count, queries, "random"))


def exhaustive_cases():
    for city_count in range(2, 5):
        total = 2 ** (city_count - 1)
        for mask in range(total):
            weights = [1 + ((mask >> bit) & 1) for bit in range(city_count - 1)]
            queries = [(first, second)
                       for first in range(1, city_count + 1)
                       for second in range(1, city_count + 1)]
            yield (f"n{city_count}_{mask:02d}",
                   pad_case(chain_text(city_count, weights, queries)))


small_rng = random.Random(20261204)
increasing_weights = [1 + (city * 7919) % MAX_TICKETS for city in range(1, MAX_CITIES)]

suite = Suite("NTICKETS", oracle, ROOT, level=2,
              max_input_bytes=7000000, max_output_bytes=5500000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    pad_case("2\n1 2 0\n1\n1 2\n"),
    pad_case("2\n1 2 1000000000\n1\n2 1\n"),
    pad_case("2\n1 2 7\n3\n1 1\n2 2\n1 2\n"),
    pad_case("3\n1 2 4\n2 3 9\n2\n1 3\n3 1\n"),
    pad_case("4\n1 2 1\n1 3 1\n1 4 1\n3\n2 3\n3 4\n2 2\n"),
])
tiny_query = [(1 + (index * 37) % 2, 1 + (index * 53) % 2) for index in range(MAX_QUERIES)]
suite.add("03_boundary", "maxq_minn",
          pad_case(chain_text(2, [MAX_TICKETS], tiny_query)),
          expected=chain_expected(2, [MAX_TICKETS], tiny_query))
suite.add("03_boundary", "zeroweight", pad_case("2\n1 2 0\n2\n1 1\n1 2\n"),
          expected="0\n0\n\n")
suite.add("03_boundary", "deepchain",
          pad_case(chain_text(MAX_CITIES, [1] * (MAX_CITIES - 1), [(1, MAX_CITIES)])),
          expected=f"{1}\n\n")
suite.add("03_boundary", "deepstar",
          pad_case(star_text(MAX_CITIES, [0] + [1] * MAX_CITIES, [(2, MAX_CITIES)])),
          expected="1\n\n")
suite.add_many("04_structured", [
    pad_case(chain_text(40, list(range(1, 40)), [(1, 40), (40, 1), (5, 5), (1, 2)])),
    pad_case(chain_text(40, list(range(39, 0, -1)), [(1, 40), (2, 39), (7, 20)])),
    pad_case(chain_text(40, [7] * 39, [(1, 40), (3, 30), (40, 1)])),
    pad_case(star_text(40, [0] + [index * 3 for index in range(40)], [(2, 3), (3, 2), (1, 30), (20, 20)])),
    pad_case(general_text(random.Random(11), 60, 120, "binary")),
])
deep_queries = [(1 + (index * 7919) % MAX_CITIES,
                 1 + (index * 104729) % MAX_CITIES) for index in range(3000)]
suite.add("05_adversarial", "deep",
          pad_case(chain_text(MAX_CITIES, [1] * (MAX_CITIES - 1), deep_queries)),
          expected="\n".join("0" if first == second else "1"
                              for first, second in deep_queries) + "\n\n")
suite.add("05_adversarial", "longchain",
          pad_case(general_text(random.Random(12), 1000, 2000, "chain")))
suite.add("05_adversarial", "randomtree",
          pad_case(general_text(random.Random(13), 1000, 2000, "random")))
suite.add("05_adversarial", "manystar",
          pad_case(general_text(random.Random(14), 600, 3000, "star")))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
max_queries = [(1 + (index * 37) % MAX_CITIES, 1 + (index * 104729) % MAX_CITIES)
               for index in range(450000)]
suite.add("08_max_input", "full",
          pad_case(chain_text(MAX_CITIES, increasing_weights, max_queries)),
          expected=chain_expected(MAX_CITIES, increasing_weights, max_queries, increasing=True))
output_queries = [(1 + (index * 15485863) % MAX_CITIES, 1 + (index * 32452843) % MAX_CITIES)
                  for index in range(MAX_QUERIES)]
suite.add("09_max_output", "full",
          pad_case(chain_text(MAX_CITIES, [MAX_TICKETS] * (MAX_CITIES - 1), output_queries)),
          expected=chain_expected(MAX_CITIES, [MAX_TICKETS] * (MAX_CITIES - 1),
                                  output_queries, constant=MAX_TICKETS))
suite.add_many("10_format", [
    pad_case("\n2\n1 2 5\n1\n1 2\n"),
    pad_case("2\n1 2 5\n\n1\n\n1 2\n"),
    pad_case("2\r\n1 2 5\r\n1\r\n2 1\r\n"),
    pad_case("2 \n1 2 5 \n1 \n1 2 \n"),
    pad_case("2\n1\t2\t5\n1\n1\t2\n"),
    pad_case("2\n1 2 5\n2\n1 2\n2 1\n"),
])
state_block = "3\n1 2 4\n2 3 6\n2\n1 3\n2 2\n"
suite.add_many("11_state", [
    pad_case(state_block * 5),
    pad_case(state_block + "3\n1 2 1000000000\n2 3 0\n2\n1 3\n3 1\n" + state_block),
    pad_case("".join(state_block for _ in range(8))),
])
suite.add_many("12_numeric", [
    pad_case("2\n1 2 1000000000\n2\n1 2\n1 1\n"),
    pad_case("3\n1 2 0\n2 3 0\n3\n1 3\n1 2\n2 3\n"),
    pad_case("3\n1 2 1000000000\n2 3 1000000000\n4\n1 3\n3 1\n2 2\n1 1\n"),
])
long_queries = [(1 + (index * 37) % MAX_CITIES,
                 1 + (index * 104729) % MAX_CITIES) for index in range(125000)]
long_star_weights = [0] + [index % MAX_TICKETS for index in range(MAX_CITIES)]
suite.add("13_long_run", "full",
          chain_text(MAX_CITIES, increasing_weights, long_queries)
          + star_text(MAX_CITIES, long_star_weights, long_queries)
          + chain_text(MAX_CITIES, [MAX_TICKETS] * (MAX_CITIES - 1),
                       [(1, MAX_CITIES)] * 125000)
          + star_text(MAX_CITIES, [0] + [7] * MAX_CITIES,
                      [(2, MAX_CITIES)] * 125000)
          + "0\n",
          expected=(chain_expected(MAX_CITIES, increasing_weights, long_queries, increasing=True)
                    + star_expected(long_star_weights, long_queries)
                    + chain_expected(MAX_CITIES, [MAX_TICKETS] * (MAX_CITIES - 1),
                                     [(1, MAX_CITIES)] * 125000, constant=MAX_TICKETS)
                    + star_expected([0] + [7] * MAX_CITIES, [(2, MAX_CITIES)] * 125000)))
extreme_queries = [(1 + (index * 104729) % MAX_CITIES,
                    MAX_CITIES - (index * 37) % MAX_CITIES) for index in range(MAX_QUERIES)]
suite.add("14_extreme", "full",
          chain_text(MAX_CITIES, [MAX_TICKETS] * (MAX_CITIES - 1), extreme_queries)
          + "3\n1 2 1000000000\n2 3 1000000000\n2\n1 3\n3 1\n0\n",
          expected=chain_expected(MAX_CITIES, [MAX_TICKETS] * (MAX_CITIES - 1),
                                  extreme_queries, constant=MAX_TICKETS)
                   + "1000000000\n1000000000\n\n")
memory_queries = [(1 + (index * 37) % MAX_CITIES, 1 + (index * 104729) % MAX_CITIES)
                  for index in range(100000)]
suite.add("17_memory", "full",
          pad_case(chain_text(MAX_CITIES, increasing_weights, memory_queries)),
          expected=chain_expected(MAX_CITIES, increasing_weights, memory_queries, increasing=True))
suite.add_many("15_envelope", [
    "2\r\n1 2 5\r\n1\r\n1 2",
    "\r\n\r\n2\t\n1\t2\t5\n1\n2\t1\n0",
    "2\n1 2 5\n1\n1 2\n\n\n0\n",
    "002\n0001 0002 0005\n0001\n0001 0002\n0",
])
suite.skip("16_recursion",
            "the tree is stored in flat arrays and walked with an explicit stack, so input depth cannot recurse")
suite.skip("18_precision",
            "all costs are integers and the statement uses no floating-point arithmetic or rounding")
suite.skip("19_collision",
            "the statement has no hash container or string keys, only integer tree labels")
suite.skip("20_heuristic_trap",
            "the path maximum is exact and the statement offers no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
