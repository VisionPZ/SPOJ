#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 10_000_000
MAX_T = 10_000
CACHE = {}


def brute_pair(limit):
    best_product = 0
    best_diff = -1
    best_x = 0
    best_y = 0
    for x in range(1, limit):
        for y in range(x + 1, limit + 1):
            product = x * y
            root = math.isqrt(product)
            if root * root == product:
                if product > best_product or (product == best_product and y - x > best_diff):
                    best_product = product
                    best_diff = y - x
                    best_x = x
                    best_y = y
    return best_x, best_y


def solve_one(limit):
    cached = CACHE.get(limit)
    if cached is not None:
        return cached
    top_root = math.isqrt(limit)
    best_product = 0
    best_diff = -1
    best_x = 0
    best_y = 0
    for b in range(2, top_root + 1):
        square = b * b
        k = limit // square
        y = k * square
        x = k * (b - 1) * (b - 1)
        product = x * y
        if product > best_product or (product == best_product and y - x > best_diff):
            best_product = product
            best_diff = y - x
            best_x = x
            best_y = y
    answer = (best_x, best_y)
    CACHE[limit] = answer
    return answer


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out = []
    for idx in range(1, case_count + 1):
        limit = int(tokens[idx])
        x, y = solve_one(limit)
        out.append(f"{x}*{y}")
    return "\n".join(out) + "\n"


def pack(values):
    return f"{len(values)}\n" + "\n".join(str(v) for v in values) + "\n"


def find_ties_and_winners():
    winners = {}
    ties = []
    for limit in range(4, 2001):
        x, y = solve_one(limit)
        g = math.gcd(x, y)
        b = math.isqrt(y // g)
        k = y // (b * b)
        if k not in winners:
            winners[k] = limit
        target = x * y
        hits = 0
        for bk in range(2, math.isqrt(limit) + 1):
            sq = bk * bk
            kk = limit // sq
            xk = kk * (bk - 1) * (bk - 1)
            yk = kk * sq
            if xk * yk == target:
                hits += 1
        if hits >= 2:
            ties.append(limit)
    return winners, ties


def find_large_k_winners():
    large = []
    for k in (1, 2, 3, 5, 6, 7):
        top_b = math.isqrt(MAX_N // k)
        for b in range(top_b, max(2, top_b - 40), -1):
            limit = k * b * b
            x, y = solve_one(limit)
            g = math.gcd(x, y)
            rb = math.isqrt(y // g)
            rk = y // (rb * rb)
            if rk == k:
                large.append(limit)
                break
    return large


def verify_oracle():
    samples = [
        (4, (1, 4)),
        (10, (4, 9)),
        (15, (3, 12)),
        (20, (8, 18)),
        (321, (245, 320)),
        (1020, (864, 1014)),
    ]
    for limit, expected in samples:
        assert solve_one(limit) == expected, (limit, solve_one(limit), expected)
        assert brute_pair(limit) == expected, (limit, brute_pair(limit), expected)
    for limit in range(4, 121):
        assert solve_one(limit) == brute_pair(limit), limit


def build_suite():
    verify_oracle()
    winners, ties = find_ties_and_winners()
    large_winners = find_large_k_winners()

    suite = Suite(
        "WOW_SQR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=90_006,
        max_output_bytes=160_000,
    )

    suite.sample("6\n4\n10\n15\n20\n321\n1020\n")

    for tiny in (4, 5, 6, 7, 8, 9):
        suite.add("02_tiny", f"n{tiny}", pack([tiny]))

    square_root_max = math.isqrt(MAX_N)
    boundary_values = [
        4, 5, 7, 8, 9, 10, 12, 15, 16, 17, 24, 25, 26,
        99, 100, 101, 120, 121,
        (square_root_max - 1) ** 2,
        square_root_max ** 2 - 1,
        square_root_max ** 2,
        square_root_max ** 2 + 1,
        MAX_N - 1,
        MAX_N,
    ]
    suite.add("03_boundary", "edges", pack(boundary_values))
    suite.add("03_boundary", "max_single", pack([MAX_N]))
    suite.add("03_boundary", "min_single_pair", pack([4, MAX_N]))

    suite.add("04_structured", "ascending", pack(list(range(4, 204))))
    suite.add("04_structured", "descending", pack(list(range(203, 3, -1))))
    suite.add("04_structured", "all_equal", pack([1020] * 200))
    suite.add("04_structured", "alternating", pack([4 if i % 2 == 0 else MAX_N for i in range(200)]))
    multiples = []
    for k in range(1, 11):
        for b in range(2, 12):
            val = k * b * b
            if 4 <= val <= MAX_N:
                multiples.append(val)
    suite.add("04_structured", "square_multiples", pack(multiples))

    adversarial_values = sorted(set(list(winners.values()) + ties[:60] + large_winners))
    suite.add("05_adversarial", "winners_and_ties", pack(adversarial_values))
    non_sf_traps = []
    for k in (4, 8, 9, 10, 12, 16, 18, 25):
        b = math.isqrt(MAX_N // k)
        for delta in (-2, -1, 0, 1, 2):
            val = k * b * b + delta
            if 4 <= val <= MAX_N:
                non_sf_traps.append(val)
    suite.add("05_adversarial", "non_squarefree_traps", pack(non_sf_traps))

    def make_random(rng, count):
        values = []
        for idx in range(count):
            bucket = idx % 4
            if bucket == 0:
                values.append(rng.randint(4, 200))
            elif bucket == 1:
                values.append(rng.randint(201, 20_000))
            elif bucket == 2:
                k = rng.choice((1, 2, 3, 5, 6, 7, 8, 9, 10))
                b = rng.randint(2, math.isqrt(MAX_N // k))
                values.append(min(MAX_N, max(4, k * b * b + rng.randint(-3, 3))))
            else:
                values.append(rng.randint(4, MAX_N))
        return pack(values)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        ("r4_200", pack(list(range(4, 201)))),
        ("r201_400", pack(list(range(201, 401)))),
        ("r401_600", pack(list(range(401, 601)))),
    ])

    suite.add("08_max_input", "all_max", pack([MAX_N] * MAX_T))

    suite.add("09_max_output", "max_digits", pack(list(range(MAX_N - MAX_T + 1, MAX_N + 1))))

    suite.add("10_format", "blank_lines", "5\n\n4\n\n  10  \n15\n\n\n20\n   1020   \n")
    suite.add("10_format", "single_line", "6 4 10 15 20 321 1020\n")

    suite.add("11_state", "repeated_blocks", pack([4, 15, 24, 63, 321, 1020, MAX_N] * 40))
    suite.add("11_state", "mixed_extremes", pack([MAX_N, 4, 9998244, 15, 9999999, 63, 5] * 30))

    numeric_values = []
    for k in range(1, 11):
        b = math.isqrt(MAX_N // k)
        for db in (-2, -1, 0):
            bb = b + db
            if bb >= 2:
                val = k * bb * bb
                for d in (-1, 0, 1):
                    if 4 <= val + d <= MAX_N:
                        numeric_values.append(val + d)
    numeric_values.extend([MAX_N - 1, MAX_N])
    suite.add("12_numeric", "max_squares_and_neighbors", pack(numeric_values))

    suite.add("13_long_run", "desc_from_max", pack(list(range(MAX_N, MAX_N - MAX_T, -1))))

    cycle = large_winners if large_winners else [MAX_N, 9998244, 9999392, 9996980, 9996175, 9991875]
    if MAX_N not in cycle:
        cycle.append(MAX_N)
    if 9999999 not in cycle:
        cycle.append(9999999)
    extreme_values = [cycle[i % len(cycle)] for i in range(MAX_T)]
    suite.add("14_extreme", "all_k_at_max", pack(extreme_values))

    env_no_nl = "4\n4\n15\n321\n1020"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected=oracle(env_no_nl), raw=True)

    env_crlf = "4\r\n4\r\n15\r\n321\r\n1020\r\n"
    suite.add("15_envelope", "crlf", env_crlf, expected=oracle(env_crlf), raw=True)

    env_zeros = "0005\n00004\n0015\n000321\n001020\n010000000\n"
    suite.add("15_envelope", "leading_zeros", env_zeros, expected=oracle(env_zeros), raw=True)

    env_tabs = "\t4\t\n  4 \t \n\t\n15   \n\t321\r\n\t1020  "
    suite.add("15_envelope", "tabs_and_spaces", env_tabs, expected=oracle(env_tabs), raw=True)

    suite.skip(
        "16_recursion",
        "Each test case is an independent integer n in [4, 10^7] with no tree, graph, or recursive structure; the solver runs a fixed 7-iteration loop.",
    )
    suite.skip(
        "17_memory",
        "Each test case is one integer n <= 10^7 with T <= 10000 and no large table or array required; total buffer memory stays far below 1536 MB.",
    )

    precision_values = []
    for r in range(2, square_root_max + 1, 7):
        sq = r * r
        for d in (-1, 0, 1):
            if 4 <= sq + d <= MAX_N:
                precision_values.append(sq + d)
    for r in (square_root_max - 2, square_root_max - 1, square_root_max):
        sq = r * r
        for d in (-2, -1, 0, 1, 2):
            if 4 <= sq + d <= MAX_N:
                precision_values.append(sq + d)
    for k in range(2, 8):
        top_b = math.isqrt(MAX_N // k)
        for b in range(max(2, top_b - 50), top_b + 1):
            val = k * b * b
            for d in (-1, 0):
                if 4 <= val + d <= MAX_N:
                    precision_values.append(val + d)
    suite.add("18_precision", "exact_sqrt_boundaries", pack(precision_values))

    suite.skip(
        "19_collision",
        "The problem has no string keys, sets, or hash containers; every query integer n is solved directly with integer division and sqrt.",
    )

    trap_values = sorted(set([15, 20, 24, 32, 45, 50, 63, 72, 108, 321, 1020] + list(winners.values()) + ties[:30] + large_winners))
    suite.add("20_heuristic_trap", "greedy_k1_and_tie_traps", pack(trap_values))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
