#!/usr/bin/env python3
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

CODE = "MILAR10"
SAMPLE = """1 1
-2
-6 2
5 2
10 20 30 40 50
10 15
20 40
5 3
0 5 -3 -8 4
-1 499
4 237
-1 -591
0 0
"""

BFS_EDGE_LIMIT = 2_000_000
BFS_NODE_LIMIT = 200_000


def formula_answers(positions, queries):
    base = positions[0]
    common = 0
    for position in positions[1:]:
        common = math.gcd(common, abs(position - base))
    answers = []
    for start, destination in queries:
        if common == 0:
            reachable = destination == start or destination == 2 * base - start
        else:
            period = 2 * common
            reachable = ((destination - start) % period == 0 or
                         (destination - (2 * base - start)) % period == 0)
        answers.append("Y" if reachable else "N")
    return answers


def bfs_answers(positions, queries):
    distinct = sorted(set(positions))
    if len(distinct) == 1:
        point = distinct[0]
        return ["Y" if (destination == start or
                        destination == 2 * point - start) else "N"
                for start, destination in queries]
    modulus = 2 * (distinct[-1] - distinct[0])
    components = {}
    for start in {query_start for query_start, _ in queries}:
        if start in components:
            continue
        seen = bytearray(modulus)
        stack = [start % modulus]
        seen[stack[0]] = 1
        while stack:
            residue = stack.pop()
            for point in distinct:
                neighbor = (2 * point - residue) % modulus
                if not seen[neighbor]:
                    seen[neighbor] = 1
                    stack.append(neighbor)
        components[start] = seen
    return ["Y" if components[start][destination % modulus] else "N"
            for start, destination in queries]


def solve_case(positions, queries):
    distinct = sorted(set(positions))
    if len(distinct) == 1:
        return bfs_answers(positions, queries)
    modulus = 2 * (distinct[-1] - distinct[0])
    start_count = len({query_start for query_start, _ in queries})
    if (modulus <= BFS_NODE_LIMIT and
            modulus * len(distinct) * max(start_count, 1) <= BFS_EDGE_LIMIT):
        return bfs_answers(positions, queries)
    return formula_answers(positions, queries)


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    while cursor + 1 < len(tokens):
        teleporter_count = int(tokens[cursor])
        query_count = int(tokens[cursor + 1])
        cursor += 2
        if teleporter_count == 0 and query_count == 0:
            break
        positions = [int(tokens[cursor + index]) for index in range(teleporter_count)]
        cursor += teleporter_count
        queries = []
        for _ in range(query_count):
            queries.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        lines.append(" ".join(solve_case(positions, queries)))
    return "\n".join(lines) + ("\n" if lines else "")


def case_text(positions, queries):
    lines = [f"{len(positions)} {len(queries)}",
             " ".join(str(position) for position in positions)]
    lines.extend(f"{start} {destination}" for start, destination in queries)
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def multi_text(cases):
    lines = []
    for positions, queries in cases:
        lines.append(f"{len(positions)} {len(queries)}")
        lines.append(" ".join(str(position) for position in positions))
        lines.extend(f"{start} {destination}" for start, destination in queries)
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        positions = rng.sample(range(-8, 9), rng.randint(1, 4))
        queries = []
        for _ in range(rng.randint(1, 3)):
            start = rng.randint(-10, 10)
            destination = rng.randint(-10, 10)
            while destination == start:
                destination = rng.randint(-10, 10)
            queries.append((start, destination))
        cases.append((positions, queries))
    return multi_text(cases)


def exhaustive_inputs():
    pair_values = [(start, destination) for start in range(-3, 4)
                   for destination in range(-3, 4) if start != destination]
    position_values = [-2, -1, 0, 1, 2]
    for label, counts in (("low", (1, 2)), ("high", (3,))):
        cases = []
        for count in counts:
            for positions in itertools.combinations(position_values, count):
                for start, destination in pair_values:
                    cases.append((list(positions), [(start, destination)]))
        yield label, multi_text(cases)


def main():
    rng = random.Random(2026)

    big_positions = [-10_000_000 + index * 199 for index in range(100_000)]
    big_queries = [(-10_000_000, 10_000_000), (0, 1), (1, 0),
                   (9_999_999, -9_999_999), (-9_999_999, 9_999_998),
                   (1_234_567, -7_654_321), (-1_234_567, 7_654_321),
                   (10_000_000, -9_999_999), (-9_999_999, 10_000_000),
                   (0, -10_000_000)]
    big_text = case_text(big_positions, big_queries)

    output_rng = random.Random(909)
    output_cases = []
    for _ in range(4500):
        point = output_rng.randint(-50, 50)
        start = output_rng.randint(-50, 50)
        queries = []
        for _ in range(10):
            destination = output_rng.randint(-50, 50)
            while destination == start:
                destination = output_rng.randint(-50, 50)
            queries.append((start, destination))
        output_cases.append(([point], queries))
    output_text = multi_text(output_cases)

    max_input_bytes = len(big_text.encode("utf-8"))
    max_output_bytes = len(oracle(output_text).encode("utf-8"))

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=max_input_bytes,
                  max_output_bytes=max_output_bytes)

    assert oracle(SAMPLE) == "Y\nN Y\nY N Y\n"
    cross_rng = random.Random(424242)
    for _ in range(300):
        positions = cross_rng.sample(range(-6, 7), cross_rng.randint(1, 4))
        queries = []
        for _ in range(cross_rng.randint(1, 4)):
            start = cross_rng.randint(-8, 8)
            destination = cross_rng.randint(-8, 8)
            while destination == start:
                destination = cross_rng.randint(-8, 8)
            queries.append((start, destination))
        assert (bfs_answers(positions, queries) ==
                formula_answers(positions, queries)), (positions, queries)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_at_zero", case_text([0], [(0, 2)]))
    suite.add("02_tiny", "single_reflection", case_text([5], [(6, 4)]))
    suite.add("02_tiny", "single_many_queries",
              case_text([-3], [(-4, -2), (0, -6), (7, 1), (-1, 5)]))
    suite.add("02_tiny", "two_points",
              case_text([0, 1], [(0, 2), (0, 1), (1, 3), (2, 0)]))
    suite.add("02_tiny", "negative_pair",
              case_text([-7, -2], [(-9, -5), (-9, -4), (0, 2)]))

    suite.add("03_boundary", "extreme_pair",
              case_text([-10_000_000, 10_000_000],
                        [(-10_000_000, 10_000_000), (10_000_000, -10_000_000),
                         (0, 1), (-1, 0), (9_999_999, -9_999_999)]))
    suite.add("03_boundary", "single_at_min",
              case_text([-10_000_000],
                        [(-10_000_000, 10_000_000), (-9_999_999, 9_999_999),
                         (0, 9_999_998)]))
    suite.add("03_boundary", "single_at_max",
              case_text([10_000_000],
                        [(-10_000_000, 10_000_000), (9_999_999, -9_999_999),
                         (0, 10_000_000)]))
    suite.add("03_boundary", "zero_point",
              case_text([0], [(-10_000_000, 10_000_000), (10_000_000, -10_000_000)]))
    suite.add("03_boundary", "off_by_one",
              case_text([-9_999_999, 9_999_999],
                        [(-9_999_999, 9_999_999), (-10_000_000, 10_000_000),
                         (9_999_998, -9_999_998)]))

    suite.add("04_structured", "arithmetic_progression",
              case_text(list(range(0, 100, 10)),
                        [(0, 30), (5, 15), (1, 21), (-10, 50)]))
    suite.add("04_structured", "consecutive",
              case_text(list(range(-5, 6)), [(-5, 5), (0, 1), (-4, 3)]))
    suite.add("04_structured", "reverse_sorted",
              case_text(list(range(100, 0, -7)), [(100, 2), (0, 1), (93, 9)]))
    suite.add("04_structured", "clustered",
              case_text([1_000_000, 1_000_001, 1_000_002, 1_000_010],
                        [(999_999, 1_000_003), (0, 2), (1_000_001, 1_000_009)]))
    suite.add("04_structured", "powers_of_two",
              case_text([1, 2, 4, 8, 16, 32], [(0, 1), (3, 5), (1, 31)]))
    suite.add("04_structured", "alternating_signs",
              case_text([-8, -4, 0, 4, 8], [(-8, 8), (-7, 9), (4, -4)]))

    suite.add("05_adversarial", "gcd_one_wide",
              case_text(list(range(-50, 50)), [(0, 1), (-50, 50), (49, -48)]))
    suite.add("05_adversarial", "all_even",
              case_text([2 * index for index in range(500)],
                        [(0, 2), (1, 3), (0, 998)]))
    suite.add("05_adversarial", "even_then_odd",
              case_text([2 * index for index in range(300)] + [301],
                        [(0, 602), (0, 301), (1, 302)]))
    suite.add("05_adversarial", "huge_span_gcd_one",
              case_text([-10_000_000, -9_999_997, 0, 9_999_997, 10_000_000],
                        [(0, 1), (-10_000_000, 10_000_000)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "hundred_thousand_teleporters", big_text)
    suite.add("09_max_output", "fortyfive_hundred_queries", output_text)

    suite.add("10_format", "extra_spaces",
              "  2   2 \n 0 5 \n -3 3 \n 4 6 \n 0 0 \n")
    suite.add("10_format", "tabs", "2\t2\n0\t5\n-3\t3\n4\t7\n0\t0\n")
    suite.add("10_format", "carriage_returns",
              "2 2\r\n0 5\r\n-3 3\r\n4 7\r\n0 0\r\n", raw=True)
    suite.add("10_format", "blank_lines",
              "\n\n2 2\n\n0 5\n\n-3 3\n4 7\n\n0 0\n\n", raw=True)

    block_one = ([0, 4, 9], [(0, 9), (1, 8)])
    block_two = ([-5, 5], [(-5, 5), (0, 10)])
    suite.add("11_state", "same_twenty", multi_text([block_one] * 20))
    suite.add("11_state", "alternating",
              multi_text([block_one if index % 2 == 0 else block_two
                          for index in range(20)]))
    suite.add("11_state", "mixed_blocks",
              multi_text([([2 * index for index in range(20)], [(0, 38)])] * 5 +
                         [([3], [(0, 3)])] * 5 +
                         [([2 * index for index in range(20)], [(0, 38)])] * 5))

    suite.add("12_numeric", "max_span",
              case_text([-10_000_000, 10_000_000],
                        [(-10_000_000, 10_000_000), (10_000_000, -10_000_000),
                         (-9_999_999, 9_999_999)]))
    suite.add("12_numeric", "single_max",
              case_text([10_000_000],
                        [(-10_000_000, 10_000_000), (0, 10_000_000),
                         (10_000_000, -10_000_000)]))
    suite.add("12_numeric", "gcd_zero",
              case_text([-10_000_000],
                        [(-9_999_999, 9_999_999), (0, -10_000_000),
                         (-10_000_000, 10_000_000)]))
    suite.add("12_numeric", "difference_boundary",
              case_text([-10_000_000, 0],
                        [(-10_000_000, 10_000_000), (-9_999_999, 10_000_000)]))

    long_positions = ([-9_999_998 + 2 * index for index in range(99_999)] +
                      [9_999_999])
    long_case = (long_positions, big_queries)
    suite.add("13_long_run", "max_case_three_times", multi_text([long_case] * 3))

    random_positions = rng.sample(range(-10_000_000, 10_000_001), 100_000)
    extreme_cases = [(random_positions, big_queries)]
    extreme_rng = random.Random(777)
    for index in range(100):
        start = index - 50
        queries = []
        for _ in range(10):
            destination = extreme_rng.randint(-10_000_000, 10_000_000)
            while destination == start:
                destination = extreme_rng.randint(-10_000_000, 10_000_000)
            queries.append((start, destination))
        extreme_cases.append(([start], queries))
    suite.add("14_extreme", "combined_maxima", multi_text(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "1 1\n0\n0 1\n0 0", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0002 0001\n-0002 -0001\n-0006 0002\n0001 0002\n0000000007\n"
              "0000000001 0000000002\n0000000003 0000000004\n0 0\n",
              raw=True)
    suite.add("15_envelope", "trailing_spaces",
              "1 2   \n5   \n6 4   \n0 10   \n0 0   \n", raw=True)
    suite.add("15_envelope", "tab_and_crlf",
              "1\t1\r\n-7\r\n3\t-2\r\n0 0\r\n", raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n\n1 1\n\n\n3\n\n\n1 2\n\n\n0 0\n\n", raw=True)
    suite.add("15_envelope", "huge_token",
              "1 1\n" + "0" * 4000 + "7\n" + "0" * 4000 + "1 " +
              "0" * 4000 + "2\n0 0\n", raw=True)

    suite.skip("16_recursion",
               "the solution uses flat loops over the input stream; it makes no recursive call")
    suite.add("17_memory", "hundred_thousand_teleporters",
              case_text([-10_000_000 + index * 197 for index in range(100_000)],
                        [(0, 1)]))
    suite.skip("18_precision",
               "station positions and gcd arithmetic are exact integers; the statement has no floating point")
    suite.skip("19_collision",
               "the solution keeps no hash container; it scans positions with a running gcd")
    suite.skip("20_heuristic_trap",
               "the reachability test is exact arithmetic on a gcd; there is no greedy or approximate choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
