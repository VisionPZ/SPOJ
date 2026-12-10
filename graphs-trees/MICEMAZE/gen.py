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

SAMPLE = ("4\n2\n1\n8\n1 2 1\n1 3 1\n2 1 1\n2 4 1\n3 1 1\n3 4 1\n4 2 1\n4 3 1\n")
INFINITE = 10 ** 9


def parse(text):
    tokens = text.split()
    cell_count, exit_cell, time_limit, connection_count = (int(tokens[index])
                                                          for index in range(4))
    edges = []
    position = 4
    for _ in range(connection_count):
        edges.append((int(tokens[position]), int(tokens[position + 1]),
                      int(tokens[position + 2])))
        position += 3
    return cell_count, exit_cell, time_limit, edges


def oracle(text):
    cell_count, exit_cell, time_limit, edges = parse(text)
    table = [[INFINITE] * (cell_count + 1) for _ in range(cell_count + 1)]
    for cell in range(1, cell_count + 1):
        table[cell][cell] = 0
    for start, end, cost in edges:
        table[start][end] = min(table[start][end], cost)
    for middle in range(1, cell_count + 1):
        row = table[middle]
        for start in range(1, cell_count + 1):
            through = table[start][middle]
            if through == INFINITE:
                continue
            target = table[start]
            for end in range(1, cell_count + 1):
                candidate = through + row[end]
                if candidate < target[end]:
                    target[end] = candidate
    return str(sum(1 for cell in range(1, cell_count + 1)
                   if table[cell][exit_cell] <= time_limit)) + "\n"


assert oracle(SAMPLE) == "3\n"


def document(cell_count, exit_cell, time_limit, edges):
    text = f"{cell_count}\n{exit_cell}\n{time_limit}\n{len(edges)}\n"
    return text + "".join(f"{start} {end} {cost}\n" for start, end, cost in edges)


def random_case(generator, limit):
    cell_count = generator.randint(1, limit)
    edges = []
    for _ in range(generator.randint(0, limit * 3)):
        edges.append((generator.randint(1, cell_count), generator.randint(1, cell_count),
                      generator.randint(1, 20)))
    return cell_count, generator.randint(1, cell_count), generator.randint(0, 50), edges


for trial in range(100):
    generator = random.Random(7100 + trial)
    cell_count = generator.randint(1, 6)
    edges = [(generator.randint(1, cell_count), generator.randint(1, cell_count),
              generator.randint(1, 5)) for _ in range(generator.randint(0, 8))]
    exit_cell = generator.randint(1, cell_count)
    time_limit = generator.randint(0, 10)
    text = document(cell_count, exit_cell, time_limit, edges)
    expected = oracle(text)
    distances = [INFINITE] * (cell_count + 1)
    distances[exit_cell] = 0
    for _ in range(cell_count):
        for start, end, cost in edges:
            if distances[end] + cost < distances[start]:
                distances[start] = distances[end] + cost
    naive = sum(1 for cell in range(1, cell_count + 1) if distances[cell] <= time_limit)
    assert int(expected) == naive, (cell_count, exit_cell, time_limit, edges)


generator = random.Random(20261210)
MAX_DATASET = (100, 50, 1000000,
               [(generator.randint(1, 100), generator.randint(1, 100), generator.randint(1, 1000))
                for _ in range(5000)])
MAX_INPUT = document(*MAX_DATASET)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(100, 1, 10 ** 9,
                      [(cell, 1, 1) for cell in range(100, 1, -1)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MICEMAZE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, 1, 0, []),
    document(1, 1, 0, [(1, 1, 1)]),
    document(2, 1, 1, [(2, 1, 1)]),
    document(2, 1, 1, [(1, 2, 1)]),
])
suite.add_many("03_boundary", [
    document(100, 1, 0, [(cell, 1, 1) for cell in range(2, 101)]),
    document(100, 1, 10 ** 9, [(cell, 1, 1) for cell in range(2, 101)]),
    document(100, 100, 1, [(1, 100, 1)]),
])
suite.add_many("04_structured", [
    document(10, 10, 100, [(cell, cell + 1, 1) for cell in range(1, 10)]),
    document(10, 1, 100, [(cell + 1, cell, 1) for cell in range(1, 10)]),
    document(10, 5, 14, [(cell, 5, abs(cell - 5)) for cell in range(1, 11)]),
])
suite.add_many("05_adversarial", [
    document(4, 1, 100, [(1, 2, 1)]),
    document(4, 1, 100, [(2, 1, 1), (3, 1, 2), (4, 1, 3)]),
    document(5, 3, 5, [(1, 2, 2), (2, 3, 2), (4, 5, 1), (5, 3, 1)]),
])

suite.random_cases(lambda rng, count: document(*random_case(rng, 15)), seeds=32, per_seed=20)


def exhaustive_blocks():
    base_edges = [(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)]
    for chosen in itertools.product((0, 1), repeat=6):
        edges = [(start, end, 1) for (start, end), take in zip(base_edges, chosen) if take]
        yield (f"g{''.join(map(str, chosen))}", document(3, 2, 2, edges))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_thousand_edges", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_reach", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 1 \n 1 \n 2 1 1 \n",
    "2\r\n1\r\n1\r\n1\r\n2 1 1\r\n",
    "2\n2\n3\n1\n1 2 5",
])
suite.add("12_numeric", "large_costs",
          document(3, 1, 10 ** 9, [(3, 1, 10 ** 6), (2, 3, 10 ** 6)]))
suite.add("13_long_run", "many_connections",
          document(100, 1, 10 ** 9,
                   [(generator.randint(1, 100), generator.randint(1, 100),
                     generator.randint(1, 10)) for _ in range(10000)]))
suite.add("14_extreme", "combined_maxima",
          document(100, 1, 10 ** 9,
                   [(cell, 1, 10) for cell in range(2, 101)] * 100))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "2\n1\n1\n1\n2\t1\t1\n")
suite.skip("11_state", "a single maze per run with freshly allocated arrays")
suite.skip("16_recursion", "Dijkstra uses an explicit heap")
suite.skip("17_memory", "a hundred by a hundred adjacency matrix at most")
suite.skip("18_precision", "all costs and distances are exact integers")
suite.skip("19_collision", "the priority queue stores exact distances, never a hash")
suite.skip("20_heuristic_trap", "Dijkstra is exact for nonnegative costs")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
