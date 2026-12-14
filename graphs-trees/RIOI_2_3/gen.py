#!/usr/bin/env python3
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

SAMPLE = """3
5
0 1 0 2 3
0 2 0 3 1
0 5 0 0 0
0 5 7 8 0
0 0 0 0 0
0 0
0 4
5
0 1 0 2 3
0 2 0 3 1
0 5 0 0 0
0 5 7 8 0
0 0 0 0 0
0 0
0 2
5
0 1 0 8 3
0 2 0 3 1
0 5 0 0 0
0 5 7 8 9
0 0 0 0 0
0 0
0 3
"""

N_MAX = 50
T_MAX = 100
POPCOUNT = [bin(mask).count("1") for mask in range(1024)]


def solve_case(n, labels, sx, sy, ex, ey):
    start = sx * n + sy
    finish = ex * n + ey
    start_bit = 1 << labels[start]
    end_bit = 1 << labels[finish]
    cell_bits = [0] * 10
    for index, value in enumerate(labels):
        cell_bits[value] |= 1 << index
    left_mask = 0
    right_mask = 0
    for row in range(n):
        for column in range(n):
            index = row * n + column
            if column > 0:
                left_mask |= 1 << index
            if column + 1 < n:
                right_mask |= 1 << index

    def allowed(mask):
        cells = 0
        for value in range(10):
            if mask >> value & 1:
                cells |= cell_bits[value]
        return cells

    def closure(seed, cells):
        region = seed
        frontier = seed
        while frontier:
            neighbours = (((frontier & right_mask) << 1)
                          | ((frontier & left_mask) >> 1)
                          | (frontier << n) | (frontier >> n))
            frontier = neighbours & cells & ~region
            region |= frontier
        return region

    regions = [None] * 1024
    for wanted in range(1, 11):
        for mask in range(1024):
            if POPCOUNT[mask] != wanted or not mask & start_bit:
                continue
            rest = mask & ~start_bit
            if rest:
                parent = mask ^ (rest & -rest)
                seed = regions[parent]
            else:
                seed = 1 << start
            region = closure(seed, allowed(mask))
            regions[mask] = region
            if mask & end_bit and region >> finish & 1:
                return wanted
    return 10


def brute_case(n, labels, sx, sy, ex, ey):
    start = sx * n + sy
    finish = ex * n + ey
    start_mask = 1 << labels[start]
    best = {(start, start_mask): 1}
    heap = [(1, start, start_mask)]
    while heap:
        cost, cell, mask = heapq.heappop(heap)
        if best.get((cell, mask)) != cost:
            continue
        if cell == finish:
            return cost
        row, column = divmod(cell, n)
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = row + dr, column + dc
            if not (0 <= nr < n and 0 <= nc < n):
                continue
            nxt = nr * n + nc
            bit = 1 << labels[nxt]
            nmask = mask | bit
            ncost = cost + (0 if bit & mask else 1)
            key = (nxt, nmask)
            if ncost < best.get(key, 99):
                best[key] = ncost
                heapq.heappush(heap, (ncost, nxt, nmask))
    return 99


def oracle(text):
    tokens = text.split()
    position = 1
    answers = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        position += 1
        labels = [int(tokens[position + offset]) for offset in range(n * n)]
        position += n * n
        sx, sy = int(tokens[position]), int(tokens[position + 1])
        position += 2
        ex, ey = int(tokens[position]), int(tokens[position + 1])
        position += 2
        answers.append(str(solve_case(n, labels, sx, sy, ex, ey)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "3\n1\n2\n"

for trial in range(300):
    generator = random.Random(9700 + trial)
    size = generator.randint(1, 4)
    labels = [generator.randint(0, 2) for _ in range(size * size)]
    sx, sy = generator.randrange(size), generator.randrange(size)
    ex, ey = generator.randrange(size), generator.randrange(size)
    assert (solve_case(size, labels, sx, sy, ex, ey)
            == brute_case(size, labels, sx, sy, ex, ey)), (size, labels, sx, sy, ex, ey)


def document(cases):
    parts = [f"{len(cases)}\n"]
    for n, grid, sx, sy, ex, ey in cases:
        parts.append(f"{n}\n")
        for row in range(n):
            parts.append(" ".join(str(value) for value in grid[row * n:(row + 1) * n]) + "\n")
        parts.append(f"{sx} {sy}\n{ex} {ey}\n")
    return "".join(parts)


def random_grid(generator, n, alphabet=10):
    return [generator.randrange(alphabet) for _ in range(n * n)]


def ring_grid(n):
    return [min(row, column, n - 1 - row, n - 1 - column) % 10
            for row in range(n) for column in range(n)]


generator = random.Random(20261214)
MAX_CASES = [(N_MAX, random_grid(generator, N_MAX), 0, 0, N_MAX - 1, N_MAX - 1)
             for _ in range(T_MAX)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

RING_CASES = [(N_MAX, ring_grid(N_MAX), N_MAX // 2, N_MAX // 2, 0, 0)
              for _ in range(T_MAX)]
MAX_OUTPUT = document(RING_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "10\n" * T_MAX

suite = Suite("RIOI_2_3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [7], 0, 0, 0, 0)]),
    document([(2, [0, 1, 1, 1], 0, 0, 1, 1)]),
    document([(2, [0, 0, 0, 0], 0, 0, 1, 1)]),
    document([(3, [0, 1, 2, 3, 4, 5, 6, 7, 8], 0, 0, 2, 2)]),
])
suite.add_many("03_boundary", [
    document([(N_MAX, [3] * (N_MAX * N_MAX), 0, 0, N_MAX - 1, N_MAX - 1)]),
    document([(N_MAX, [0] * (N_MAX * N_MAX), 0, 0, 0, 0)]),
    document([(1, [9], 0, 0, 0, 0)]),
    document([(N_MAX, [(index // N_MAX + index % N_MAX) % 2 * 9
                       for index in range(N_MAX * N_MAX)], 0, 0, N_MAX - 1, N_MAX - 1)]),
])
suite.add_many("04_structured", [
    document([(6, [(row + column) % 2 for row in range(6) for column in range(6)], 0, 0, 5, 5)]),
    document([(6, [column % 3 for row in range(6) for column in range(6)], 0, 0, 5, 5)]),
    document([(6, [row % 3 for row in range(6) for column in range(6)], 0, 5, 5, 0)]),
    document([(N_MAX, ring_grid(N_MAX), 0, 0, N_MAX - 1, N_MAX - 1)]),
])
suite.add_many("05_adversarial", [
    document([(N_MAX, ring_grid(N_MAX), N_MAX // 2, N_MAX // 2, 0, 0)]),
    document([(3, [0, 1, 0, 0, 1, 0, 0, 1, 0], 0, 0, 0, 2)]),
    document([(4, [0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0], 0, 0, 3, 3)]),
])

def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 3)):
        size = rng.randint(1, 8)
        grid = random_grid(rng, size, rng.choice([2, 3, 4, 10]))
        cases.append((size, grid,
                      rng.randrange(size), rng.randrange(size),
                      rng.randrange(size), rng.randrange(size)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(2, list(cells), 0, 0, 1, 1)
             for cells in itertools.product((0, 1), repeat=4)]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_per_case", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n 4  5  6 \n 7  8  9 \n 0  0 \n 2  2 \n",
    "1\r\n3\r\n1 2 3\r\n4 5 6\r\n7 8 9\r\n0 0\r\n2 2\r\n",
    "1\n3\t1\t2\t3\n4\t5\t6\n7\t8\t9\n0\t0\n2\t2\n",
])
suite.add_many("11_state", [
    document([(3, [0, 1, 2, 3, 4, 5, 6, 7, 8], 0, 0, 2, 2),
              (3, [0, 1, 2, 3, 4, 5, 6, 7, 8], 0, 0, 2, 2)]),
    document([(3, [0, 1, 2, 3, 4, 5, 6, 7, 8], 0, 0, 2, 2),
              (3, [8, 7, 6, 5, 4, 3, 2, 1, 0], 2, 2, 0, 0)]),
])
suite.add("12_numeric", "extreme_labels",
          document([(3, [9, 0, 9, 0, 9, 0, 9, 0, 9], 0, 0, 2, 2),
                    (N_MAX, [9] * (N_MAX * N_MAX), 0, 0, N_MAX - 1, N_MAX - 1)]))
suite.add("13_long_run", "hundred_uniform_grids",
          document([(N_MAX, [0] * (N_MAX * N_MAX), 0, 0, N_MAX - 1, N_MAX - 1)
                    for _ in range(T_MAX)]))
suite.add("14_extreme", "half_random_half_ring",
          document(MAX_CASES[:50] + RING_CASES[:50]))
suite.add("15_envelope", "no_final_newline", "1\n2\n0 1\n1 1\n0 0\n1 1", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t0\t1\n1\t1\n0\t0\n1\t1\n")
suite.add("17_memory", "largest_single_grid",
          document([(N_MAX, random_grid(random.Random(77), N_MAX), 0, 0, N_MAX - 1, N_MAX - 1)]))
suite.add("20_heuristic_trap", "longer_path_apologises_less",
          document([(3, [0, 1, 0, 0, 1, 0, 0, 0, 0], 0, 0, 0, 2)]))
suite.skip("16_recursion", "the search uses an explicit queue, so recursion depth is constant")
suite.skip("18_precision", "the answer counts distinct labels from 0 to 9 with no rounding")
suite.skip("19_collision", "no hashing is used; cells are indexed directly by position")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
