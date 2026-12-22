#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "MELAR10"
MAX_SIDE = 10 ** 9
MAX_PLANTS = 20
MAX_QUERIES = 50
BRUTE_CELLS = 250000

SAMPLE = """4 7 2
2 5
4 4
6
1 6 11 16 21 26
1000000000 1000000000 1
1 1
1
999999999999999999
0 0 0
"""

SAMPLE_ANSWER = """1 4
3 3
4 5
2 7
4 7
4 1
-
1000000000 1000000000
-
"""


def brute_test(n, m, plants, queries):
    distance = [[-1] * (m + 1) for _ in range(n + 1)]
    frontier = deque()
    for r, c in plants:
        distance[r][c] = 0
        frontier.append((r, c))
    while frontier:
        r, c = frontier.popleft()
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc
                if 1 <= nr <= n and 1 <= nc <= m and distance[nr][nc] < 0:
                    distance[nr][nc] = distance[r][c] + 1
                    frontier.append((nr, nc))
    cells = []
    for r in range(1, n + 1):
        for c in range(1, m + 1):
            if distance[r][c] > 0:
                cells.append((distance[r][c], r, c))
    cells.sort()
    answer = []
    for rank in queries:
        _, r, c = cells[rank - 1]
        answer.append((r, c))
    return answer


def union_area(n, m, ordered, radius, row_cap=None):
    limit = n if row_cap is None else min(n, row_cap)
    if limit < 1:
        return 0
    bounds = [1, limit + 1]
    for plant_r, _ in ordered:
        lo = plant_r - radius
        if lo < 1:
            lo = 1
        hi = plant_r + radius
        if hi > limit:
            hi = limit
        if lo <= hi:
            bounds.append(lo)
            bounds.append(hi + 1)
    bounds = sorted(set(bounds))
    total = 0
    for index in range(len(bounds) - 1):
        low = bounds[index]
        high = bounds[index + 1] - 1
        if low > high:
            continue
        width = 0
        current_end = 0
        for plant_r, plant_c in ordered:
            if abs(low - plant_r) <= radius:
                lo = plant_c - radius
                if lo < 1:
                    lo = 1
                hi = plant_c + radius
                if hi > m:
                    hi = m
                if lo > current_end:
                    width += hi - lo + 1
                    current_end = hi
                elif hi > current_end:
                    width += hi - current_end
                    current_end = hi
        total += (high - low + 1) * width
    return total


def exact_intervals(row, distance, n, m, ordered):
    bounds = [1, m + 1]
    for _, plant_c in ordered:
        for radius in (distance, distance - 1):
            lo = plant_c - radius
            if lo < 1:
                lo = 1
            hi = plant_c + radius
            if hi > m:
                hi = m
            if lo <= hi:
                bounds.append(lo)
                bounds.append(hi + 1)
    bounds = sorted(set(bounds))
    result = []
    for index in range(len(bounds) - 1):
        low = bounds[index]
        high = bounds[index + 1] - 1
        if low > high:
            continue
        inside = False
        outside = False
        for plant_r, plant_c in ordered:
            column_gap = abs(low - plant_c)
            row_gap = abs(row - plant_r)
            if row_gap <= distance and column_gap <= distance:
                inside = True
            if row_gap <= distance - 1 and column_gap <= distance - 1:
                outside = True
        if inside and not outside:
            if result and low <= result[-1][1] + 1:
                result[-1] = (result[-1][0], high)
            else:
                result.append((low, high))
    return result


FAST_CACHE = {}


def fast_test(n, m, plants, queries):
    key = (n, m, tuple(plants), tuple(queries))
    if key in FAST_CACHE:
        return FAST_CACHE[key]
    ordered = sorted(plants, key=lambda point: point[1])
    plant_total = len(ordered)
    answer = []
    for rank in queries:
        low, high = 1, max(n, m)
        while low < high:
            middle = (low + high) // 2
            if union_area(n, m, ordered, middle) - plant_total >= rank:
                high = middle
            else:
                low = middle + 1
        distance = low
        previous = union_area(n, m, ordered, distance - 1)
        offset = rank - (previous - plant_total)
        low_row, high_row = 1, n
        while low_row < high_row:
            middle = (low_row + high_row) // 2
            inside = union_area(n, m, ordered, distance, middle)
            below = union_area(n, m, ordered, distance - 1, middle)
            if inside - below >= offset:
                high_row = middle
            else:
                low_row = middle + 1
        row = low_row
        inside = union_area(n, m, ordered, distance, row - 1)
        below = union_area(n, m, ordered, distance - 1, row - 1)
        position = offset - (inside - below)
        for lo, hi in exact_intervals(row, distance, n, m, ordered):
            length = hi - lo + 1
            if position <= length:
                answer.append((row, lo + position - 1))
                break
            position -= length
    FAST_CACHE[key] = answer
    return answer


def solve_test(n, m, plants, queries):
    if n * m <= BRUTE_CELLS:
        return brute_test(n, m, plants, queries)
    return fast_test(n, m, plants, queries)


def oracle(text):
    values = list(map(int, text.split()))
    cursor = 0
    lines = []
    while cursor + 2 < len(values):
        n = values[cursor]
        m = values[cursor + 1]
        plant_total = values[cursor + 2]
        cursor += 3
        if n == 0 and m == 0 and plant_total == 0:
            break
        plants = []
        for _ in range(plant_total):
            plants.append((values[cursor], values[cursor + 1]))
            cursor += 2
        query_total = values[cursor]
        cursor += 1
        queries = values[cursor:cursor + query_total]
        cursor += query_total
        for r, c in solve_test(n, m, plants, queries):
            lines.append(f"{r} {c}")
        lines.append("-")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def document(tests):
    parts = []
    for n, m, plants, queries in tests:
        for rank in queries:
            assert 1 <= rank <= n * m - len(plants), (n, m, len(plants), rank)
        parts.append(f"{n} {m} {len(plants)}")
        for r, c in plants:
            parts.append(f"{r} {c}")
        parts.append(str(len(queries)))
        parts.append(" ".join(map(str, queries)))
    parts.append("0 0 0")
    return "\n".join(parts) + "\n"


def random_test(rng, side_limit, plant_limit, query_limit):
    n = rng.randint(1, side_limit)
    m = rng.randint(1, side_limit)
    if n * m == 1:
        m = 2
    cells = n * m
    plant_total = rng.randint(1, min(plant_limit, cells - 1))
    all_cells = [(r, c) for r in range(1, n + 1) for c in range(1, m + 1)]
    plants = rng.sample(all_cells, plant_total)
    query_total = rng.randint(1, query_limit)
    queries = [rng.randint(1, cells - plant_total) for _ in range(query_total)]
    return (n, m, plants, queries)


def random_block(rng, per_seed):
    tests = []
    for _ in range(per_seed):
        side = rng.choice([2, 3, 4, 5, 8, 12, 20, 30])
        tests.append(random_test(rng, side, 6, 8))
    return document(tests)


def exhaustive_documents():
    tests = []
    for n in range(1, 4):
        for m in range(1, 4):
            cells = [(r, c) for r in range(1, n + 1) for c in range(1, m + 1)]
            total = n * m
            for mask in range(1, (1 << total) - 1):
                plants = [cells[bit] for bit in range(total) if (mask >> bit) & 1]
                queries = list(range(1, total - len(plants) + 1))
                tests.append((n, m, plants, queries))
    chunk = 60
    for start in range(0, len(tests), chunk):
        yield f"chunk{start // chunk:03d}", document(tests[start:start + chunk])


def boundary_ranks(n, m, plants, distances):
    ordered = sorted(plants, key=lambda point: point[1])
    plant_total = len(plants)
    ranks = []
    for distance in distances:
        covered = union_area(n, m, ordered, distance) - plant_total
        if 1 <= covered <= n * m - plant_total:
            ranks.append(covered)
        if 1 <= covered + 1 <= n * m - plant_total:
            ranks.append(covered + 1)
    return ranks


def build_big_cases():
    big_rng = random.Random(20261222)
    big_tests = []
    for index in range(60):
        n = big_rng.randint(10 ** 8, MAX_SIDE)
        m = big_rng.randint(10 ** 8, MAX_SIDE)
        plants = set()
        while len(plants) < MAX_PLANTS:
            plants.add((big_rng.randint(1, n), big_rng.randint(1, m)))
        plants = list(plants)
        query_total = MAX_QUERIES if index % 2 == 0 else 1
        queries = [big_rng.randint(1, n * m - MAX_PLANTS) for _ in range(query_total)]
        big_tests.append((n, m, plants, queries))
    max_input = document(big_tests)
    max_input_answer = oracle(max_input)

    output_tests = []
    for index in range(55):
        n = MAX_SIDE - index
        m = MAX_SIDE - 2 * index
        plants = list(dict.fromkeys([(1 + index, 1 + index), (n, m), (n // 2, m // 2)]))
        span = n * m - len(plants)
        queries = [1 + span * step // MAX_QUERIES for step in range(MAX_QUERIES)]
        output_tests.append((n, m, plants, queries))
    max_output = document(output_tests)
    max_output_answer = oracle(max_output)
    return big_tests, max_input, max_input_answer, max_output, max_output_answer


def main():
    big_tests, max_input, max_input_answer, max_output, max_output_answer = build_big_cases()

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=len(max_input.encode()),
                  max_output_bytes=len(max_output_answer.encode()))

    assert oracle(SAMPLE) == SAMPLE_ANSWER
    assert oracle("1 2 1\n1 1\n1\n1\n0 0 0\n") == "1 2\n-\n"
    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        "1 2 1\n1 1\n1\n1\n0 0 0\n",
        "2 1 1\n1 1\n1\n1\n0 0 0\n",
        "1 3 1\n1 2\n2\n1 2\n0 0 0\n",
        "2 2 3\n1 1\n1 2\n2 1\n1\n1\n0 0 0\n",
        "3 1 2\n1 1\n3 1\n2\n1 1\n0 0 0\n",
    ])

    suite.add_many("03_boundary", [
        document([(1, MAX_SIDE, [(1, 1)], [1, MAX_SIDE - 1])]),
        document([(MAX_SIDE, 1, [(MAX_SIDE, 1)], [1, MAX_SIDE - 1])]),
        document([(MAX_SIDE, MAX_SIDE, [(1, 1)], [1, MAX_SIDE * MAX_SIDE - 1])]),
        document([(MAX_SIDE, MAX_SIDE, [(MAX_SIDE, MAX_SIDE)],
                   [1, MAX_SIDE * MAX_SIDE // 2, MAX_SIDE * MAX_SIDE - 1])]),
        document([(MAX_SIDE, MAX_SIDE, [(500000000, 500000000)],
                   [1, 2, MAX_SIDE * MAX_SIDE - 1])]),
        document([(MAX_SIDE, MAX_SIDE,
                   [(MAX_SIDE, MAX_SIDE - offset) for offset in range(MAX_PLANTS)],
                   [1, MAX_PLANTS, MAX_SIDE * MAX_SIDE - MAX_PLANTS])]),
    ])

    row_plants = [(500000000, 1000000 * index + 7) for index in range(MAX_PLANTS)]
    column_plants = [(1000000 * index + 7, 500000000) for index in range(MAX_PLANTS)]
    diagonal_plants = [(index * 50000000 + 3, index * 50000000 + 3)
                       for index in range(MAX_PLANTS)]
    block_plants = [(400000000 + r, 600000000 + c)
                    for r in range(4) for c in range(5)]
    suite.add_many("04_structured", [
        document([(MAX_SIDE, MAX_SIDE, row_plants, [1, 1000, 10 ** 12, MAX_SIDE * MAX_SIDE - MAX_PLANTS])]),
        document([(MAX_SIDE, MAX_SIDE, column_plants, [1, 1000, 10 ** 12, MAX_SIDE * MAX_SIDE - MAX_PLANTS])]),
        document([(MAX_SIDE, MAX_SIDE, diagonal_plants, [1, 999, 10 ** 9, MAX_SIDE * MAX_SIDE - MAX_PLANTS])]),
        document([(MAX_SIDE, MAX_SIDE, block_plants, [1, 25, 100, 10 ** 15])]),
        document([(MAX_SIDE, MAX_SIDE,
                   [(MAX_SIDE // 2, MAX_SIDE // 2 - index) for index in range(10)] +
                   [(MAX_SIDE // 2 - index, MAX_SIDE // 2) for index in range(10)],
                   [1, 2, 3, 10 ** 6])]),
        document([(MAX_SIDE, MAX_SIDE, sorted(row_plants, key=lambda p: p[1]), [50, 500, 5000])]),
    ])

    cluster = [(123456789 + r, 987654321 + c) for r in range(5) for c in range(4)]
    corner_plants = ([(1, 1 + index) for index in range(5)] +
                     [(MAX_SIDE, MAX_SIDE - index) for index in range(5)] +
                     [(1, MAX_SIDE - index) for index in range(5)] +
                     [(MAX_SIDE, 1 + index) for index in range(5)])
    spread_plants = [(100000000 * (index // 5) + 11, 100000000 * (index % 5) + 13)
                     for index in range(MAX_PLANTS)]
    suite.add_many("05_adversarial", [
        document([(MAX_SIDE, MAX_SIDE, cluster,
                   boundary_ranks(MAX_SIDE, MAX_SIDE, cluster, [1, 2, 10, 1000]) +
                   [MAX_SIDE * MAX_SIDE - MAX_PLANTS])]),
        document([(MAX_SIDE, MAX_SIDE, corner_plants,
                   boundary_ranks(MAX_SIDE, MAX_SIDE, corner_plants, [1, 500000000]) +
                   [MAX_SIDE * MAX_SIDE - MAX_PLANTS])]),
        document([(MAX_SIDE, MAX_SIDE, spread_plants,
                   boundary_ranks(MAX_SIDE, MAX_SIDE, spread_plants, [1, 50, 100000000]) +
                   [MAX_SIDE * MAX_SIDE // 2])]),
        document([(1, MAX_SIDE, [(1, MAX_SIDE // 2)],
                   boundary_ranks(1, MAX_SIDE, [(1, MAX_SIDE // 2)], [1, 100, 500000000]) +
                   [MAX_SIDE - 1])]),
        document([(MAX_SIDE, 1, [(MAX_SIDE // 2, 1)],
                   boundary_ranks(MAX_SIDE, 1, [(MAX_SIDE // 2, 1)], [1, 3, 499999999]) +
                   [MAX_SIDE - 1])]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_documents)

    suite.add("08_max_input", "sixty_tests", max_input)
    suite.add("09_max_output", "many_tests", max_output)

    suite.add_many("10_format", [
        "\n\n4 7 2\n\n2 5\n4 4\n\n6\n1 6 11 16 21 26\n\n0 0 0\n",
        "4 7 2 \n2 5 \n4 4 \n6 \n1 6 11 16 21 26 \n0 0 0 \n",
        "4 7 2\r\n2 5\r\n4 4\r\n6\r\n1 6 11 16 21 26\r\n0 0 0\r\n",
        "4\t7\t2\n2\t5\n4\t4\n6\n1 6 11 16 21 26\n0 0 0\n",
        "4 7 2\n2 5\n4 4\n6\n1 6\n11 16\n21\n26\n0 0 0\n",
        "1 5 1\n1 3\n4\n1 2 3 4\n0 0 0\n1 5 1\n1 3\n4\n4 3 2 1\n0 0 0\n",
    ])

    state_plants = [(3, 7), (11, 2), (12, 13)]
    state_test = (25, 31, state_plants, [1, 2, 100, 400, 772])
    other_test = (MAX_SIDE, MAX_SIDE, [(1, 1), (MAX_SIDE, MAX_SIDE)],
                  [1, MAX_SIDE * MAX_SIDE - 2])
    suite.add_many("11_state", [
        document([state_test] * 40),
        document([state_test, other_test] * 20),
        document([state_test, state_test, other_test, other_test] * 10),
        document([other_test, state_test] * 15),
    ])

    suite.add_many("12_numeric", [
        document([(MAX_SIDE, MAX_SIDE, [(1, 1)], [MAX_SIDE * MAX_SIDE - 1])]),
        document([(MAX_SIDE, MAX_SIDE, [(MAX_SIDE, MAX_SIDE)], [MAX_SIDE * MAX_SIDE - 1])]),
        document([(999999999, 1000000000, [(1, 1)], [999999998999999999])]),
        document([(MAX_SIDE, MAX_SIDE, [(MAX_SIDE // 2, MAX_SIDE // 2)],
                   [MAX_SIDE * MAX_SIDE // 2 - 1, MAX_SIDE * MAX_SIDE // 2])]),
        document([(MAX_SIDE, MAX_SIDE, spread_plants,
                   [MAX_SIDE * MAX_SIDE - MAX_PLANTS - 1, MAX_SIDE * MAX_SIDE - MAX_PLANTS])]),
        document([(1, MAX_SIDE, [(1, MAX_SIDE)], [MAX_SIDE - 1])]),
    ])

    long_tests = [big_tests[index % 8] for index in range(60)]
    suite.add("13_long_run", "sixty_max_tests", document(long_tests))

    extreme_tests = []
    for index in range(20):
        n = MAX_SIDE
        m = MAX_SIDE
        plants = list(dict.fromkeys([(1 + index, 1 + index * 3), (n - index, m - index * 5),
                                    (n // 2 + index, m // 2 - index)]))
        span = n * m - len(plants)
        queries = [1, span, n * m // 3, n * m // 2]
        extreme_tests.append((n, m, plants, queries))
    suite.add("14_extreme", "combined_maxima", document(extreme_tests))

    suite.add("15_envelope", "no_trailing_newline",
              "1 2 1\n1 1\n1\n1\n0 0 0", raw=True)
    suite.add("15_envelope", "tabs_and_spaces",
              "\t1\t2\t1\n 1  1 \n1\n 1 \n\t0 0 0\n", raw=True)
    suite.add("15_envelope", "carriage_returns",
              "1 2 1\r\n1 1\r\n1\r\n1\r\n0 0 0\r\n", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0000000001 0000000002 0000000001\n0000000001 0000000001\n0000000001\n0000000001\n0 0 0\n", raw=True)
    suite.add("15_envelope", "blank_separators",
              "\n\n1 2 1\n\n1 1\n\n1\n\n1\n\n0 0 0\n\n", raw=True)
    suite.add("15_envelope", "huge_single_token",
              f"1 1000000000 1\n1 1\n1\n{MAX_SIDE - 1}\n0 0 0\n", raw=True)
    suite.add("15_envelope", "terminator_only", "0 0 0", raw=True)

    suite.add("17_memory", "max_plants_per_test",
              document([(MAX_SIDE, MAX_SIDE, spread_plants, [1])] * 40))

    suite.skip("16_recursion",
               "The statement describes a flat grid; the solution uses iterative sweeps over at most 20 plants and never recurses.")
    suite.skip("18_precision",
               "The statement gives integer cell coordinates and Chebyshev distances; no floating-point value appears.")
    suite.skip("19_collision",
               "Plants are stored at fixed positions in small arrays indexed by their input order; the statement involves no hash container.")
    suite.skip("20_heuristic_trap",
               "The statement fixes a total order by distance, row and column, and the algorithm computes it exactly, so there is no heuristic choice to trap.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
    print(f"max input {report['max_input_bytes']} / target {report['max_input_target']}")
    print(f"max output {report['max_output_bytes']} / target {report['max_output_target']}")
    assert max_input_answer
    assert max_output_answer


if __name__ == "__main__":
    main()
