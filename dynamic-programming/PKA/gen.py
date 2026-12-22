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

CODE = "PKA"
SAMPLE = "2\n4\n1 10\n2 5\n3 7\n6 9\n3\n10 12\n10 15\n13 17\n"
MAX_TIME = 999999999
MAX_CASES = 4
MAX_INPUT_BYTES = 23938
MAX_OUTPUT_BYTES = 16


def solve_case(pairs):
    if not pairs:
        return 0
    coordinates = sorted({value for pair in pairs for value in pair})
    index_of = {value: index for index, value in enumerate(coordinates)}
    coordinate_count = len(coordinates)
    weight = {}
    starts = [[] for _ in range(coordinate_count)]
    for arrival, departure in pairs:
        left = index_of[arrival]
        right = index_of[departure]
        if (left, right) in weight:
            weight[(left, right)] += 1
        else:
            weight[(left, right)] = 1
            starts[left].append(right)
    region = [[0] * coordinate_count for _ in range(coordinate_count)]
    for left in range(coordinate_count - 1, -1, -1):
        row = region[left]
        row_below = region[left + 1] if left + 1 < coordinate_count else None
        for right in range(left, coordinate_count):
            best = row_below[right] if row_below is not None and right > left else 0
            for finish in starts[left]:
                if finish < right:
                    candidate = row[finish] + region[finish][right]
                    if candidate > best:
                        best = candidate
            count = weight.get((left, right))
            if count is not None:
                best += count
            row[right] = best
    return region[0][coordinate_count - 1]


def brute(pairs):
    best = 0
    plane_count = len(pairs)
    for mask in range(1 << plane_count):
        chosen = [pairs[index] for index in range(plane_count) if (mask >> index) & 1]
        if len(chosen) <= best:
            continue
        valid = True
        for first in range(len(chosen)):
            for second in range(first + 1, len(chosen)):
                s1, t1 = chosen[first]
                s2, t2 = chosen[second]
                if s1 < s2 < t1 < t2 or s2 < s1 < t2 < t1:
                    valid = False
                    break
            if not valid:
                break
        if valid:
            best = len(chosen)
    return best


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        plane_count = int(tokens[cursor])
        cursor += 1
        pairs = []
        for _ in range(plane_count):
            pairs.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        answers.append(str(solve_case(pairs)))
    return "\n".join(answers) + "\n"


def case_text(cases):
    parts = [f"{len(cases)}\n"]
    for pairs in cases:
        parts.append(f"{len(pairs)}\n")
        for arrival, departure in pairs:
            parts.append(f"{arrival} {departure}\n")
    return "".join(parts)


def random_block(rng, item_count):
    case_count = rng.randint(1, MAX_CASES)
    sizes = [1] * case_count
    for _ in range(item_count - case_count):
        sizes[rng.randrange(case_count)] += 1
    cases = []
    for plane_count in sizes:
        pairs = []
        for _ in range(plane_count):
            if rng.random() < 0.5:
                arrival = rng.randint(1, MAX_TIME - 1)
                departure = rng.randint(arrival + 1, MAX_TIME)
            else:
                arrival = rng.randint(1, 20)
                departure = rng.randint(arrival + 1, 30)
            pairs.append((arrival, departure))
        cases.append(pairs)
    return case_text(cases)


def exhaustive_files():
    interval_types = [(arrival, departure)
                      for arrival in range(1, 5)
                      for departure in range(arrival + 1, 5)]
    pool = []
    for size in range(1, 4):
        for combination in itertools.combinations_with_replacement(interval_types, size):
            pool.append(list(combination))
    for pairs in pool:
        assert solve_case(pairs) == brute(pairs), pairs
    files = []
    for start in range(0, len(pool), MAX_CASES):
        chunk = pool[start:start + MAX_CASES]
        while len(chunk) < 2:
            chunk.append(pool[0])
        files.append((f"c{start:03d}", case_text(chunk)))
    return files


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "3\n2\n"
    assert solve_case([(1, 2), (1, 3), (3, 4)]) == 3
    assert solve_case([(1, 10), (2, 5), (3, 7), (6, 9)]) == 3
    assert solve_case([(1, 10), (2, 10), (3, 10), (3, 10)]) == 4
    assert solve_case([(1, 10), (2, 5), (6, 9)]) == 3
    check_rng = random.Random(12345)
    for _ in range(400):
        plane_count = check_rng.randint(0, 9)
        pairs = []
        for _ in range(plane_count):
            arrival = check_rng.randint(1, 8)
            departure = check_rng.randint(arrival + 1, 10)
            pairs.append((arrival, departure))
        assert solve_case(pairs) == brute(pairs), pairs

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_text([[(1, 2), (3, 4)], [(1, 2), (2, 3)]]),
        case_text([[(1, 999999999), (1, 999999999)], [(1, 2), (1, 2)]]),
        case_text([[(1, 3), (2, 3)], [(1, 2), (1, 3)]]),
        case_text([[(5, 6), (5, 6)], [(5, 6), (5, 7)]]),
    ])

    suite.add_many("03_boundary", [
        case_text([[(1, 999999999), (999999998, 999999999)],
                   [(1, 2), (1, 999999999)]]),
        case_text([[(1, 2), (2, 3), (3, 4)],
                   [(999999997, 999999998), (999999998, 999999999)]]),
        case_text([[(1, 999999999), (2, 999999999)],
                   [(2, 3), (3, 4)]]),
    ])

    disjoint_pairs = [(2 * index + 1, 2 * index + 2) for index in range(12)]
    nested_pairs = [(index + 1, 100 - index) for index in range(12)]
    suite.add_many("04_structured", [
        case_text([disjoint_pairs, disjoint_pairs[::-1]]),
        case_text([[(7, 9)] * 8, [(7, 9)] * 4 + [(7, 10)] * 4]),
        case_text([nested_pairs, nested_pairs[::-1]]),
        case_text([[(index % 5 + 1, 6 + index % 5) for index in range(12)],
                   [(1, 2)] * 12]),
    ])

    crossing_pairs = [(index + 1, 500000000 + index) for index in range(299)]
    chain_pairs = [(index + 1, 1000000 - index) for index in range(299)]
    suite.add("05_adversarial", "all_crossing",
              case_text([crossing_pairs] * MAX_CASES))
    suite.add("05_adversarial", "deep_chain",
              case_text([chain_pairs] * MAX_CASES))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_files)

    max_rng = random.Random(8080)

    def big_random_case():
        pairs = []
        for _ in range(299):
            arrival = max_rng.randint(100000000, 999999998)
            departure = max_rng.randint(arrival + 1, MAX_TIME)
            pairs.append((arrival, departure))
        return pairs

    suite.add("08_max_input", "four_full_random",
              case_text([big_random_case() for _ in range(MAX_CASES)]))

    disjoint_big = [(900000000 + 2 * index, 900000001 + 2 * index)
                    for index in range(299)]
    suite.add("09_max_output", "four_full_disjoint",
              case_text([disjoint_big] * MAX_CASES))

    suite.add("10_format", "extra_spaces",
              " 2 \n 2 \n 1 2 \n 3 4 \n 2 \n 5 6 \n 7 8 \n", raw=True)
    suite.add("10_format", "blank_lines",
              "\n2\n\n2\n1 2\n3 4\n\n2\n5 6\n7 8\n\n", raw=True)
    suite.add("10_format", "repeated_cases",
              "4\n2\n1 2\n3 4\n2\n1 2\n3 4\n2\n1 2\n3 4\n2\n1 2\n3 4\n", raw=True)
    suite.add("10_format", "tabs",
              "2\n2\n1\t2\n3\t4\n2\n5\t6\n7\t8\n", raw=True)

    repeated_block = [(1, 10), (2, 5), (3, 7), (6, 9)]
    suite.add("11_state", "same_case_four_times",
              case_text([repeated_block] * MAX_CASES))
    suite.add("11_state", "alternating_blocks",
              case_text([[(1, 100), (2, 50), (3, 75)],
                         [(1, 100), (2, 50), (3, 75)],
                         [(9, 10)], [(9, 10)]]))
    suite.add("11_state", "mixed_sizes",
              case_text([[(1, 2)], [(1, 2), (2, 3)],
                         [(1, 2), (2, 3), (3, 4)], [(1, 4), (2, 3)]]))

    suite.add_many("12_numeric", [
        case_text([[(1, MAX_TIME), (MAX_TIME - 1, MAX_TIME)],
                   [(2, 3), (2, MAX_TIME)]]),
        case_text([[(1, MAX_TIME), (1, MAX_TIME)],
                   [(1, MAX_TIME - 1), (1, MAX_TIME - 1)]]),
        case_text([[(500000000, 500000001), (499999999, 500000002)],
                   [(1, MAX_TIME), (2, MAX_TIME - 1)]]),
    ])

    long_chain = [(100000000 + 2 * index, MAX_TIME - 2 * index)
                  for index in range(299)]
    suite.add("13_long_run", "max_nested_four_cases",
              case_text([long_chain, long_chain[::-1], long_chain,
                         [(1 + index, MAX_TIME - index) for index in range(299)]]))

    extreme_pairs = [(900000000, MAX_TIME) for _ in range(299)]
    suite.add("14_extreme", "combined_maxima",
              case_text([extreme_pairs] * MAX_CASES))

    suite.add("15_envelope", "no_trailing_newline",
              "2\n2\n1 2\n3 4\n2\n5 6\n7 8", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "2\n2\n0000001 0000002\n0000003 0000004\n"
              "2\n0000005 0000006\n0000007 0000008\n", raw=True)
    suite.add("15_envelope", "tabs_and_spaces",
              "2\n2\n\t21\t22 \n 23  24 \n2\n\t25\t26 \n 27  28 \n", raw=True)
    suite.add("15_envelope", "crlf",
              "2\r\n2\r\n11 12\r\n13 14\r\n2\r\n15 16\r\n17 18\r\n", raw=True)
    suite.add("15_envelope", "blank_separators",
              "\n\n2\n\n2\n\n31 32\n\n33 34\n\n2\n\n35 36\n\n37 38\n\n",
              raw=True)

    memory_rng = random.Random(1717)
    distinct_pairs = set()
    while len(distinct_pairs) < 299:
        arrival = memory_rng.randint(1, MAX_TIME - 1)
        departure = memory_rng.randint(arrival + 1, MAX_TIME)
        distinct_pairs.add((arrival, departure))
    suite.add("17_memory", "max_groups",
              case_text([sorted(distinct_pairs)] * MAX_CASES))

    suite.add("20_heuristic_trap", "earliest_departure_greedy_fails",
              case_text([[(1, 10), (2, 5), (6, 9)], [(1, 10), (2, 5), (6, 9)]]))

    suite.skip("16_recursion",
               "the solution runs flat loops over sorted groups; the statement has no recursive structure")
    suite.skip("18_precision",
               "all values are integers below one billion; the statement has no floating-point numbers")
    suite.skip("19_collision",
               "the solution keeps intervals in plain seqs sorted by position; it uses no hash container")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
