#!/usr/bin/env python3
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

ORDER_CACHE = {}


def ordered_primitive_points(limit):
    if limit in ORDER_CACHE:
        return ORDER_CACHE[limit]
    points = []
    for y in range(1, limit + 1):
        for x in range(0, limit + 1):
            if math.gcd(x, y) == 1:
                points.append((Fraction(x, y), x, y))
    points.sort()
    ordered = [(x, y) for _, x, y in points]
    ordered.append((1, 0))
    index = {pt: idx for idx, pt in enumerate(ordered)}
    ORDER_CACHE[limit] = (ordered, index)
    return ordered, index


def next_clockwise_point(limit, cur_x, cur_y):
    ordered, index = ordered_primitive_points(limit)
    pos = index[(cur_x, cur_y)]
    return ordered[pos + 1]


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(case_count):
        limit = int(tokens[pos])
        cur_x = int(tokens[pos + 1])
        cur_y = int(tokens[pos + 2])
        pos += 3
        next_x, next_y = next_clockwise_point(limit, cur_x, cur_y)
        out_lines.append(f"{next_x} {next_y}")
    return "\n".join(out_lines) + "\n"


def format_case(triples):
    lines = [str(len(triples))]
    for limit, cur_x, cur_y in triples:
        lines.append(f"{limit} {cur_x} {cur_y}")
    return "\n".join(lines) + "\n"


def all_points_with_positive_y(limit):
    ordered, _ = ordered_primitive_points(limit)
    return ordered[:-1]


def make_random_triples(rng, count):
    triples = []
    for _ in range(count):
        mode = rng.randrange(5)
        if mode == 0:
            limit = rng.randint(1, 10)
        elif mode == 1:
            limit = rng.randint(40, 50)
        else:
            limit = rng.randint(1, 50)
        pts = all_points_with_positive_y(limit)
        if mode == 3 and limit >= 2:
            cur_x, cur_y = rng.choice([(0, 1), (1, 1), (limit - 1, limit), (limit, limit - 1), (limit, 1), (1, limit)])
        else:
            cur_x, cur_y = rng.choice(pts)
        triples.append((limit, cur_x, cur_y))
    return triples


def two_digit_full_pairs():
    pairs = []
    for y in range(10, 51):
        for x in range(10, 51):
            if math.gcd(x, y) == 1:
                nx, ny = next_clockwise_point(50, x, y)
                if 10 <= nx <= 50 and 10 <= ny <= 50:
                    pairs.append((50, x, y))
    return pairs


def fib_pairs(limit):
    fib = [1, 1]
    while fib[-1] + fib[-2] <= limit:
        fib.append(fib[-1] + fib[-2])
    triples = []
    for i in range(1, len(fib)):
        a, b = fib[i - 1], fib[i]
        triples.append((limit, a, b))
        if a != b:
            triples.append((limit, b, a))
    return triples


def build():
    assert next_clockwise_point(1, 1, 1) == (1, 0)
    assert next_clockwise_point(5, 3, 2) == (5, 3)
    assert next_clockwise_point(50, 48, 49) == (49, 50)
    assert next_clockwise_point(5, 0, 1) == (1, 5)

    suite = Suite(
        "GRIDPNT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=894,
        max_output_bytes=594,
    )

    suite.sample("3\n1 1 1\n5 3 2\n50 48 49\n")

    suite.add("02_tiny", "n1_all", format_case([(1, 0, 1), (1, 1, 1)]))
    suite.add("02_tiny", "single_query", format_case([(1, 0, 1)]))
    suite.add("02_tiny", "n2_all", format_case([(2, x, y) for x, y in all_points_with_positive_y(2)]))

    suite.add(
        "03_boundary",
        "edges_n50",
        format_case([
            (1, 0, 1), (1, 1, 1),
            (50, 0, 1), (50, 1, 50), (50, 49, 50),
            (50, 1, 1), (50, 50, 49), (50, 50, 1),
            (50, 1, 49), (50, 49, 1), (50, 2, 49), (50, 49, 2),
        ]),
    )
    suite.add(
        "03_boundary",
        "x_zero_all_n",
        format_case([(n, 0, 1) for n in range(1, 51)]),
    )
    suite.add(
        "03_boundary",
        "diag_all_n",
        format_case([(n, 1, 1) for n in range(1, 51)]),
    )

    suite.add(
        "04_structured",
        "sweep_n13_head",
        format_case([(13, x, y) for x, y in all_points_with_positive_y(13)[:99]]),
    )
    suite.add(
        "04_structured",
        "reverse_sweep_n6",
        format_case([(6, x, y) for x, y in reversed(all_points_with_positive_y(6))]),
    )
    suite.add(
        "04_structured",
        "near_diag_neighbors",
        format_case([(50, k, k + 1) for k in range(1, 50)] + [(50, k + 1, k) for k in range(1, 50)]),
    )
    suite.add(
        "04_structured",
        "axes_lines",
        format_case([(50, 1, y) for y in range(1, 51)] + [(50, x, 1) for x in range(2, 51)]),
    )

    fib_50 = fib_pairs(50)
    suite.add(
        "05_adversarial",
        "fibonacci_deep",
        format_case((fib_50 * 8)[:99]),
    )
    suite.add(
        "05_adversarial",
        "large_denom_coprime",
        format_case([(50, x, 50) for x in range(1, 50) if math.gcd(x, 50) == 1]
                    + [(50, 50, y) for y in range(1, 50) if math.gcd(50, y) == 1]
                    + [(49, x, 49) for x in range(1, 49) if math.gcd(x, 49) == 1][:59]),
    )
    suite.add(
        "05_adversarial",
        "prime_limit_edges",
        format_case([(47, x, 47 - x) for x in range(1, 47)] + [(47, x, 47) for x in range(1, 47)]),
    )

    suite.random_cases(lambda rng, per_seed: format_case(make_random_triples(rng, per_seed)), seeds=32, per_seed=99)

    for limit in range(1, 13):
        pts = all_points_with_positive_y(limit)
        if limit == 1:
            suite.add("07_exhaustive", "n01_with_n02", format_case([(1, 0, 1), (1, 1, 1), (2, 0, 1), (2, 1, 2), (2, 1, 1), (2, 2, 1)]))
        elif limit == 2:
            continue
        else:
            suite.add("07_exhaustive", f"n{limit:02d}", format_case([(limit, x, y) for x, y in pts]))

    full_pairs = two_digit_full_pairs()
    assert len(full_pairs) >= 198
    suite.add("08_max_input", "max_99_two_digit", format_case(full_pairs[:99]))
    suite.add("09_max_output", "max_99_two_digit_alt", format_case(full_pairs[99:198]))

    suite.add("10_format", "blank_lines", "3\n\n1 1 1\n\n5 3 2\n\n50 48 49\n\n", raw=True, expected=oracle("3\n1 1 1\n5 3 2\n50 48 49\n"))
    suite.add("10_format", "extra_spaces", "  3  \n   1   1   1  \n  5  3  2\n50   48   49  \n", raw=True, expected=oracle("3\n1 1 1\n5 3 2\n50 48 49\n"))
    suite.add("10_format", "crlf", "3\r\n1 1 1\r\n5 3 2\r\n50 48 49\r\n", raw=True, expected=oracle("3\n1 1 1\n5 3 2\n50 48 49\n"))

    suite.add("11_state", "repeated_identical", format_case([(50, 48, 49)] * 99))
    suite.add("11_state", "alternating_limits", format_case([(50, 49, 50), (1, 1, 1), (50, 0, 1), (2, 1, 2)] * 24 + [(50, 3, 2)]))

    suite.add("12_numeric", "max_products", format_case([(50, 49, 50), (50, 50, 49), (50, 47, 50), (50, 50, 47), (50, 49, 48), (50, 48, 49), (50, 49, 47), (50, 47, 49)]))
    suite.add("12_numeric", "zero_to_one_ratios", format_case([(50, 1, y) for y in range(1, 50)] + [(50, x, 50) for x in range(1, 50) if math.gcd(x, 50) == 1] + [(50, 50, 1)]))

    fib_49 = fib_pairs(49)
    suite.add("13_long_run", "max_t_fib_50", format_case(((list(reversed(fib_50)) + fib_49) * 4)[:99]))

    extreme_triples = (
        [(50, 0, 1), (50, 1, 50), (50, 49, 50), (50, 1, 1), (50, 50, 49), (50, 50, 1)]
        + [(50, 34, 21), (50, 21, 34), (50, 29, 50), (50, 50, 29)]
        + full_pairs[200:289]
    )
    suite.add("14_extreme", "combined_maxima", format_case(extreme_triples))

    suite.add("15_envelope", "no_trailing_nl", "3\n1 1 1\n5 3 2\n50 48 49", raw=True, expected=oracle("3\n1 1 1\n5 3 2\n50 48 49\n"))
    suite.add("15_envelope", "leading_zeros", "03\n01 01 01\n05 03 02\n50 48 49\n", raw=True, expected=oracle("3\n1 1 1\n5 3 2\n50 48 49\n"))
    suite.add("15_envelope", "tabs_and_spaces", "3\t\n1\t1\t1 \n 5\t 3 \t2\t\n50\t48\t49\n", raw=True, expected=oracle("3\n1 1 1\n5 3 2\n50 48 49\n"))
    suite.add("15_envelope", "crlf_no_eof_nl", "3\r\n1 1 1\r\n5 3 2\r\n50 48 49", raw=True, expected=oracle("3\n1 1 1\n5 3 2\n50 48 49\n"))

    suite.skip("16_recursion", "Statement bounds n <= 50 and T < 100 represent isolated point queries with no graph, tree, or recursive structure.")
    suite.skip("17_memory", "Statement bounds T < 100 and n <= 50 require only constant memory per query with no large tables or arrays.")
    suite.skip("18_precision", "Statement asks for exact non-negative integer lattice coordinates with no floating-point input, tolerance, or rounding.")
    suite.skip("19_collision", "Statement queries at most 99 integer triples with no strings, keys, or hash containers anywhere in the problem.")
    suite.skip("20_heuristic_trap", "Statement defines a unique exact next clockwise primitive lattice point determined algebraically, with no optimization or greedy choice.")

    suite.write()


if __name__ == "__main__":
    build()
