#!/usr/bin/env python3
import heapq
import itertools
import math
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

SAMPLE1 = "4\n1 1 1 2 3 4\n1 2 1 4 1 3\n2 1 1 2 1 4\n2 2 1 3 2 1\n"
SAMPLE2 = "5\n4 3 2 5 2 4 3\n4 5 1 4 1 5 3\n4 4 1 1 4 5 2\n2 4 1 5 2 3 1\n3 4 2 2 4 3 1\n"


def distance(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return math.sqrt(dx * dx + dy * dy)


def simulate(n, points, arrows, order):
    lit = [False] * n
    when = [0.0] * n
    left = list(arrows)
    pending = []
    lit[0] = True

    def launch(u, start):
        for v in order[u]:
            if left[u] == 0:
                break
            if lit[v]:
                continue
            heapq.heappush(pending, (start + distance(points[u], points[v]), v))
            left[u] -= 1

    launch(0, 0.0)
    while pending:
        t, v = heapq.heappop(pending)
        if lit[v]:
            continue
        lit[v] = True
        when[v] = t
        launch(v, t)
    return when


def brute(n, points, arrows, order):
    lit = [False] * n
    when = [0.0] * n
    fired = [False] * n
    flight = []
    lit[0] = True
    while True:
        for u in range(n):
            if not lit[u] or fired[u]:
                continue
            fired[u] = True
            used = 0
            for v in order[u]:
                if used == arrows[u]:
                    break
                if lit[v]:
                    continue
                flight.append((when[u] + math.hypot(
                    points[u][0] - points[v][0],
                    points[u][1] - points[v][1]), v))
                used += 1
        live = [(t, v) for t, v in flight if not lit[v]]
        if not live:
            break
        t, v = min(live)
        lit[v] = True
        when[v] = t
    return when


for trial in range(300):
    gen = random.Random(3100 + trial)
    size = gen.randint(1, 5)
    pts = [(gen.randint(1, 6), gen.randint(1, 6)) for _ in range(size)]
    shots = [gen.randint(1, 4) for _ in range(size)]
    seqs = []
    for i in range(size):
        others = [v for v in range(size) if v != i]
        gen.shuffle(others)
        seqs.append(others)
    fast = simulate(size, pts, shots, seqs)
    slow = brute(size, pts, shots, seqs)
    assert all(abs(a - b) <= 1e-9 for a, b in zip(fast, slow)), (pts, shots, seqs, fast, slow)


def oracle(text):
    tokens = text.split()
    pos = 0
    n = int(tokens[pos])
    pos += 1
    points = []
    arrows = []
    order = []
    for _ in range(n):
        points.append((int(tokens[pos]), int(tokens[pos + 1])))
        arrows.append(int(tokens[pos + 2]))
        pos += 3
        order.append([int(tokens[pos + j]) - 1 for j in range(n - 1)])
        pos += n - 1
    times = simulate(n, points, arrows, order)
    return "".join(f"{t:.6f}\n" for t in times)


assert oracle(SAMPLE1) == "0.000000\n1.000000\n3.000000\n2.000000\n"
assert oracle(SAMPLE2) == "0.000000\n2.000000\n4.414214\n2.414214\n1.414214\n"


def document(points, arrows, order):
    n = len(points)
    lines = [str(n)]
    for i in range(n):
        fields = [str(points[i][0]), str(points[i][1]), str(arrows[i])]
        fields.extend(str(v + 1) for v in order[i])
        lines.append(" ".join(fields))
    return "\n".join(lines) + "\n"


def cyclic_order(n, shift=1):
    return [[(i + shift + k) % n for k in range(n - 1)] for i in range(n)]


def chain_document(points):
    n = len(points)
    return document(points, [1] * n, cyclic_order(n))


MAX_INPUT = document([(1000, 1000)] * 100, [100] * 100, cyclic_order(100))
MAX_OUTPUT = document([(1 if i % 2 == 0 else 1000, 1 if i % 2 == 0 else 1000) for i in range(100)],
                      [1] * 100, cyclic_order(100))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GONDOR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.add_many("01_sample", [SAMPLE1, SAMPLE2])
suite.add_many("02_tiny", [
    document([(1, 1)], [1], [[]]),
    document([(1, 1), (1000, 1000)], [1, 1], [[1], [0]]),
    document([(1, 1), (1000, 1000)], [100, 100], [[1], [0]]),
    document([(1, 1), (2, 2), (3, 3)], [1, 1, 1], [[1, 2], [2, 0], [0, 1]]),
])
suite.add_many("03_boundary", [
    document([(1, 1), (1, 1)], [1, 1], [[1], [0]]),
    document([(1000, 1000), (1, 1)], [1, 1], [[1], [0]]),
    document([(1000, 1), (1, 1000)], [1, 1], [[1], [0]]),
    document([(1, 1)] * 10, [100] * 10,
             [[v for v in range(10) if v != i] for i in range(10)]),
])
suite.add_many("04_structured", [
    chain_document([(i + 1, i + 1) for i in range(20)]),
    chain_document([(20 - i, 20 - i) for i in range(20)]),
    document([(500, 500)] * 8, [100] * 8,
             [[v for v in range(8) if v != i] for i in range(8)]),
    document([(i % 2 + 1, 1) for i in range(30)], [100] * 30, cyclic_order(30)),
])
suite.add_many("05_adversarial", [
    document([(1, 1), (2, 2), (999, 1), (1000, 1)], [2, 1, 1, 1],
             [[1, 2, 3], [3, 0, 2], [3, 0, 1], [0, 1, 2]]),
    document([(500, 500)] + [(i * 10 + 1, (i * 7) % 50 + 1) for i in range(1, 15)],
             [100] * 15, cyclic_order(15)),
    document([(i + 1, 1) for i in range(10)], [2] * 10,
             [[9] + [v for v in range(10) if v not in (i, 9)] if i != 9
              else [v for v in range(10) if v != 9] for i in range(10)]),
])


def random_block(gen):
    n = gen.randint(1, 100)
    points = [(gen.randint(1, 1000), gen.randint(1, 1000)) for _ in range(n)]
    arrows = [gen.randint(1, 100) for _ in range(n)]
    order = []
    for i in range(n):
        others = [v for v in range(n) if v != i]
        gen.shuffle(others)
        order.append(others)
    return document(points, arrows, order)


suite.random_cases(lambda gen, count: random_block(gen), seeds=32, per_seed=1)


def exhaustive_blocks():
    index = 0
    for coords in (((1, 1), (2, 2), (3, 1)), ((1, 1), (1, 2), (2, 1)),
                   ((5, 5), (5, 6), (6, 5))):
        for first in itertools.permutations([1, 2]):
            for second in itertools.permutations([0, 2]):
                for third in itertools.permutations([0, 1]):
                    yield f"e{index:03d}", document(
                        list(coords), [1, 1, 1],
                        [list(first), list(second), list(third)])
                    index += 1
    for coords in (((3, 4), (5, 6)), ((10, 10), (10, 20)), ((7, 1), (2, 9))):
        for shots in (1, 2):
            yield f"n2_{index}", document(list(coords), [shots, shots], [[1], [0]])
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_field", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "slow_chain", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 1 1 1 2 3 4 \n 1 2 1 4 1 3 \n 2 1 1 2 1 4 \n 2 2 1 3 2 1 \n",
    SAMPLE1.replace("\n", "\r\n"),
    SAMPLE2.replace(" ", "  "),
])
suite.skip("11_state", "every file holds one independent scene, so no state can leak between cases")
suite.add_many("12_numeric", [
    document([(1, 1), (1000, 1000), (1, 1000)], [100, 100, 100],
             [[1, 2], [2, 0], [0, 1]]),
    document([(1000, 1000)] * 4, [100] * 4,
             [[v for v in range(4) if v != i] for i in range(4)]),
    document([(1, 1), (4, 5), (1000, 1000), (3, 4)], [3, 3, 3, 3],
             [[1, 2, 3], [3, 2, 0], [3, 0, 1], [0, 2, 1]]),
])
suite.add("13_long_run", "chain100", chain_document([(i * 10 + 1, 1) for i in range(100)]))
suite.add("14_extreme", "combined",
          document([(1 + (i % 2) * 999, 1 + (i % 2) * 999) for i in range(100)],
                   [100] * 100, cyclic_order(100)))
suite.add("15_envelope", "no_final_newline", SAMPLE1.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", SAMPLE2.replace(" ", "\t"))
suite.add("15_envelope", "crlf", SAMPLE2.replace("\n", "\r\n"))
suite.skip("16_recursion", "the event loop is iterative over at most 100 sparks, with no recursion")
suite.skip("17_memory", "N is at most 100 and each spark stores one instruction list, so no large allocation exists")
suite.add_many("18_precision", [
    chain_document([(i + 1, i + 1) for i in range(100)]),
    document([(1, 1), (2, 2), (3, 3), (4, 4)], [1, 1, 1, 1],
             [[1, 2, 3], [2, 3, 0], [3, 0, 1], [0, 1, 2]]),
    chain_document([(1, 1), (4, 5), (7, 9), (10, 13)]),
])
suite.skip("19_collision", "no hashing or ordered key structure is used anywhere in the simulation")
suite.add_many("20_heuristic_trap", [
    document([(1, 1), (3, 3), (997, 1), (1000, 1)], [2, 1, 1, 1],
             [[1, 2, 3], [3, 0, 2], [3, 0, 1], [0, 1, 2]]),
    document([(1, 1), (2, 1), (3, 1), (1, 1000)], [1, 1, 1, 1],
             [[3, 1, 2], [2, 3, 0], [1, 0, 3], [0, 1, 2]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
