#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite

MAX_T = 9999
MAX_N = 1000000
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_N} {MAX_N - 1} {MAX_N}\n")
MAX_OUTPUT_BYTES = MAX_T * len(f"{MAX_N} {MAX_N - 1}\n")


def cf_next_clockwise(limit, start_x, start_y):
    assert 1 <= limit <= MAX_N
    assert 0 <= start_x <= limit and 1 <= start_y <= limit
    assert math.gcd(start_x, start_y) == 1
    if start_x == 0:
        return 1, limit
    terms = []
    num, den = start_y, start_x
    while den != 0:
        q, r = divmod(num, den)
        terms.append(q)
        num, den = den, r
    if len(terms) % 2 == 1:
        terms[-1] -= 1
        terms.append(1)
    p_prev, p_curr = 0, 1
    q_prev, q_curr = 1, 0
    for term in terms:
        p_prev, p_curr = p_curr, term * p_curr + p_prev
        q_prev, q_curr = q_curr, term * q_curr + q_prev
    assert p_curr == start_y and q_curr == start_x
    assert q_prev * start_y - start_x * p_prev == 1
    step = min((limit - q_prev) // start_x, (limit - p_prev) // start_y)
    next_x = q_prev + step * start_x
    next_y = p_prev + step * start_y
    assert 0 <= next_x <= limit and 0 <= next_y <= limit
    assert next_x * start_y - start_x * next_y == 1
    assert next_x + start_x > limit or next_y + start_y > limit
    return next_x, next_y


def brute_next_clockwise(limit, start_x, start_y):
    best_x, best_y = None, None
    for x in range(1, limit + 1):
        for y in range(0, limit + 1):
            if math.gcd(x, y) != 1:
                continue
            if x * start_y - start_x * y <= 0:
                continue
            if best_x is None or y * best_x > best_y * x:
                best_x, best_y = x, y
    return best_x, best_y


def self_check_oracle():
    assert cf_next_clockwise(1, 1, 1) == (1, 0)
    assert cf_next_clockwise(5, 3, 2) == (5, 3)
    assert cf_next_clockwise(100, 97, 98) == (98, 99)
    assert cf_next_clockwise(1000000, 0, 1) == (1, 1000000)
    for limit in range(1, 10):
        for x in range(0, limit + 1):
            for y in range(1, limit + 1):
                if math.gcd(x, y) == 1:
                    assert cf_next_clockwise(limit, x, y) == brute_next_clockwise(limit, x, y)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    out = []
    pos = 1
    for _ in range(count):
        limit = int(tokens[pos])
        start_x = int(tokens[pos + 1])
        start_y = int(tokens[pos + 2])
        pos += 3
        nx, ny = cf_next_clockwise(limit, start_x, start_y)
        out.append(f"{nx} {ny}")
    return "\n".join(out) + "\n"


def fmt(rows):
    return f"{len(rows)}\n" + "\n".join(f"{n} {x} {y}" for n, x, y in rows) + "\n"


def prev_counterclockwise(limit, target_x, target_y):
    u, v = cf_next_clockwise(limit, target_y, target_x)
    return v, u


def build_max_input_rows():
    rows = []
    seen = set()
    x = MAX_N
    while len(rows) < MAX_T:
        if x % 2 == 0:
            y = MAX_N - 1
        else:
            y = MAX_N
        while y >= 900000 and len(rows) < MAX_T:
            if math.gcd(x, y) == 1 and (x, y) not in seen:
                seen.add((x, y))
                rows.append((MAX_N, x, y))
            y -= 1
        x -= 1
    return rows


def build_max_output_rows():
    rows = []
    seen = set()
    target_y = MAX_N - 1
    while len(rows) < MAX_T:
        if math.gcd(MAX_N, target_y) == 1:
            sx, sy = prev_counterclockwise(MAX_N, MAX_N, target_y)
            if sy > 0 and (sx, sy) not in seen:
                nx, ny = cf_next_clockwise(MAX_N, sx, sy)
                if nx == MAX_N and ny >= 100000:
                    seen.add((sx, sy))
                    rows.append((MAX_N, sx, sy))
        target_y -= 1
    return rows


def build_extreme_rows():
    rows = []
    seen = set()
    candidates = []
    a, b = 1, 1
    while b <= MAX_N:
        candidates.append((a, b))
        a, b = b, a + b
    for fa, fb in candidates:
        if fb >= 100000:
            if (fa, fb) not in seen:
                seen.add((fa, fb))
                rows.append((MAX_N, fa, fb))
            if (fb, fa) not in seen:
                seen.add((fb, fa))
                rows.append((MAX_N, fb, fa))
    target_y = MAX_N - 1
    while len(rows) < MAX_T:
        if math.gcd(MAX_N, target_y) == 1:
            sx, sy = prev_counterclockwise(MAX_N, MAX_N, target_y)
            if sy >= 100000 and sx >= 100000 and (sx, sy) not in seen:
                seen.add((sx, sy))
                rows.append((MAX_N, sx, sy))
        target_y -= 1
    return rows


def build_long_run_rows():
    fibs = [1, 2]
    while fibs[-1] + fibs[-2] <= MAX_N:
        fibs.append(fibs[-1] + fibs[-2])
    base_pairs = []
    for idx in range(len(fibs) - 1):
        base_pairs.append((fibs[idx], fibs[idx + 1]))
        base_pairs.append((fibs[idx + 1], fibs[idx]))
    base_pairs.append((fibs[-1], fibs[-2]))
    base_pairs.append((fibs[-2], fibs[-1]))
    base_pairs.append((317811, 514229))
    base_pairs.append((514229, 832040))
    base_pairs.append((832040, 514229))
    rows = []
    for idx in range(MAX_T):
        sx, sy = base_pairs[idx % len(base_pairs)]
        rows.append((MAX_N, sx, sy))
    return rows


def make_random_block(rng, per_seed):
    rows = []
    for idx in range(per_seed):
        mode = idx % 4
        if mode == 0:
            limit = rng.randint(1, 25)
        elif mode == 1:
            limit = rng.randint(26, 2000)
        elif mode == 2:
            limit = rng.randint(2001, MAX_N)
        else:
            limit = MAX_N
        while True:
            if rng.randint(0, 19) == 0:
                sx, sy = 0, 1
            else:
                sx = rng.randint(1, limit)
                sy = rng.randint(1, limit)
            if math.gcd(sx, sy) == 1:
                rows.append((limit, sx, sy))
                break
    return fmt(rows)


def make_exhaustive():
    cases = []
    for limit in range(1, 9):
        rows = []
        for x in range(0, limit + 1):
            for y in range(1, limit + 1):
                if math.gcd(x, y) == 1:
                    rows.append((limit, x, y))
        cases.append((f"n{limit}", fmt(rows)))
    return cases


def build_farey_chain(limit):
    rows = []
    sx, sy = 0, 1
    while sy > 0:
        rows.append((limit, sx, sy))
        sx, sy = cf_next_clockwise(limit, sx, sy)
    return rows


def main():
    self_check_oracle()
    suite = Suite(
        "GRIDPNTS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample("3\n1 1 1\n5 3 2\n100 97 98\n")

    suite.add("02_tiny", "single_n1_diag", fmt([(1, 1, 1)]))
    suite.add("02_tiny", "single_n1_axis", fmt([(1, 0, 1)]))
    suite.add("02_tiny", "single_n2_half", fmt([(2, 1, 2)]))

    suite.add(
        "03_boundary",
        "axes_and_corners",
        fmt([
            (1, 0, 1), (1, 1, 1),
            (2, 0, 1), (2, 1, 2), (2, 2, 1),
            (MAX_N, 0, 1), (MAX_N, 1, 1),
            (MAX_N, 1, MAX_N), (MAX_N, MAX_N, 1),
            (MAX_N, MAX_N - 1, MAX_N), (MAX_N, MAX_N, MAX_N - 1),
            (MAX_N, 1, MAX_N - 1), (MAX_N, MAX_N - 1, 1),
        ]),
    )
    suite.add(
        "03_boundary",
        "step_ties",
        fmt([
            (10, 1, 5), (10, 1, 3), (10, 1, 2),
            (10, 2, 5), (10, 3, 7), (10, 7, 3),
            (MAX_N, 1, 2), (MAX_N, 2, 1),
            (MAX_N, 1, MAX_N // 2), (MAX_N, MAX_N // 2, 1),
            (MAX_N, 2, MAX_N - 1), (MAX_N, MAX_N - 1, 2),
        ]),
    )

    suite.add("04_structured", "farey_chain_n15", fmt(build_farey_chain(15)))
    suite.add("04_structured", "farey_chain_n15_rev", fmt(list(reversed(build_farey_chain(15)))))
    fibs = [1, 2]
    while fibs[-1] + fibs[-2] <= MAX_N:
        fibs.append(fibs[-1] + fibs[-2])
    fib_rows = []
    for idx in range(len(fibs) - 1):
        fib_rows.append((MAX_N, fibs[idx], fibs[idx + 1]))
        fib_rows.append((MAX_N, fibs[idx + 1], fibs[idx]))
    suite.add("04_structured", "fibonacci_pairs", fmt(fib_rows))

    adv_rows = []
    for k in range(len(fibs) - 1):
        fa, fb = fibs[k], fibs[k + 1]
        adv_rows.append((fb, fa, fb))
        adv_rows.append((fb, fb, fa))
        adv_rows.append((MAX_N, fa, fb))
        adv_rows.append((MAX_N, fb, fa))
    for k in range(2, 200):
        adv_rows.append((MAX_N, 1, k))
        adv_rows.append((MAX_N, k, 1))
    suite.add("05_adversarial", "gcd_depth_and_x1", fmt(adv_rows))
    prime_pairs = []
    primes = [999983, 999979, 999961, 999959, 999953, 999931, 999917, 999907, 999883, 999863]
    for idx in range(len(primes)):
        for jdx in range(len(primes)):
            if idx != jdx:
                prime_pairs.append((MAX_N, primes[idx], primes[jdx]))
    suite.add("05_adversarial", "large_primes", fmt(prime_pairs))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_n_9999", fmt(build_max_input_rows()))
    suite.add("09_max_output", "max_out_9999", fmt(build_max_output_rows()))

    suite.add("10_format", "blank_lines", "3\n\n1 1 1\n\n5 3 2\n\n100 97 98\n\n")
    suite.add("10_format", "crlf_and_spaces", "3\r\n  1   1   1  \r\n  5   3   2  \r\n  100   97   98  \r\n")

    mixed = [
        (1, 1, 1), (MAX_N, 0, 1), (1, 0, 1), (MAX_N, 1, 1),
        (MAX_N, 514229, 832040), (MAX_N, 514229, 832040),
        (5, 3, 2), (5, 3, 2), (100, 97, 98), (MAX_N, 1, MAX_N),
    ]
    suite.add("11_state", "repeated_mixed", fmt(mixed * 50))
    suite.add("11_state", "same_case_burst", fmt([(MAX_N, 832040, 514229)] * 500))

    suite.add(
        "12_numeric",
        "int64_products",
        fmt([
            (MAX_N, 999999, 1000000),
            (MAX_N, 1000000, 999999),
            (MAX_N, 999983, 999979),
            (MAX_N, 999979, 999983),
            (MAX_N, 999999, 999998),
            (MAX_N, 999998, 999999),
            (MAX_N, 500001, 500000),
            (MAX_N, 500000, 500001),
            (MAX_N, 1, 1),
            (MAX_N, 0, 1),
            (MAX_N, 1, MAX_N),
            (MAX_N, MAX_N, 1),
        ]),
    )

    suite.add("13_long_run", "worst_gcd_9999", fmt(build_long_run_rows()))
    suite.add("14_extreme", "combined_max_9999", fmt(build_extreme_rows()))

    suite.add("15_envelope", "no_trailing_newline", "3\n1 1 1\n5 3 2\n100 97 98", raw=True, expected="1 0\n5 3\n98 99\n")
    suite.add("15_envelope", "leading_zeros", "3\n0000001 00001 00001\n0000005 00003 00002\n0000100 00097 00098\n")
    suite.add("15_envelope", "tabs_and_trailing_spaces", "3\t \n1\t1\t1  \n5\t3\t2\t\n100\t97\t98   \n")
    suite.add("15_envelope", "crlf_no_eof_nl", "2\r\n1000000 0 1\r\n1000000 1 1", raw=True, expected="1 1000000\n1000000 999999\n")

    suite.skip("16_recursion", "Problem uses iterative extended GCD over scalar integers with no recursive calls or deep graph/tree traversal required.")
    suite.skip("17_memory", "Each test case is independent and solved in O(1) memory; the statement requires no large table, sieve, or graph storage.")
    suite.skip("18_precision", "All inputs, cross products, and outputs are exact integers up to 10^12 with no floating-point arithmetic or rounding needed.")
    suite.skip("19_collision", "The algorithm uses only scalar integer arithmetic and never inserts keys into a hash map, hash set, or associative container.")
    suite.skip("20_heuristic_trap", "The answer is uniquely determined by the exact Farey-neighbor determinant x2*y1 - x1*y2 = 1 with no greedy or approximate choice.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
