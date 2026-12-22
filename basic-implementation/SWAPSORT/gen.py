#!/usr/bin/env python3
from itertools import permutations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def solve_pair(count, distinct):
    full_cycles, remainder = divmod(count, distinct)
    swaps = full_cycles * (distinct - 1)
    if remainder > 0:
        swaps += remainder - 1
    return swaps


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out = []
    pos = 1
    for _ in range(case_count):
        count = int(tokens[pos])
        distinct = int(tokens[pos + 1])
        pos += 2
        out.append(str(solve_pair(count, distinct)))
    return "\n".join(out) + "\n"


def format_cases(pairs):
    lines = [str(len(pairs))]
    for count, distinct in pairs:
        lines.append(f"{count} {distinct}")
    return "\n".join(lines) + "\n"


def min_swaps_bfs(values):
    start = tuple(values)
    goal = tuple(sorted(values))
    if start == goal:
        return 0
    front = {start: 0}
    back = {goal: 0}
    q_front = [start]
    q_back = [goal]
    length = len(values)
    while q_front and q_back:
        if len(q_front) <= len(q_back):
            nxt = []
            for state in q_front:
                dist = front[state]
                buf = list(state)
                for left in range(length):
                    for right in range(left + 1, length):
                        if buf[left] == buf[right]:
                            continue
                        buf[left], buf[right] = buf[right], buf[left]
                        cand = tuple(buf)
                        if cand in back:
                            return dist + 1 + back[cand]
                        if cand not in front:
                            front[cand] = dist + 1
                            nxt.append(cand)
                        buf[left], buf[right] = buf[right], buf[left]
            q_front = nxt
        else:
            nxt = []
            for state in q_back:
                dist = back[state]
                buf = list(state)
                for left in range(length):
                    for right in range(left + 1, length):
                        if buf[left] == buf[right]:
                            continue
                        buf[left], buf[right] = buf[right], buf[left]
                        cand = tuple(buf)
                        if cand in front:
                            return dist + 1 + front[cand]
                        if cand not in back:
                            back[cand] = dist + 1
                            nxt.append(cand)
                        buf[left], buf[right] = buf[right], buf[left]
            q_back = nxt
    raise AssertionError("unreachable")


def compositions_desc(total, parts, cap=None):
    if cap is None:
        cap = total - parts + 1
    if parts == 1:
        if 1 <= total <= cap:
            yield (total,)
        return
    hi = min(cap, total - parts + 1)
    lo = (total + parts - 1) // parts
    for first in range(lo, hi + 1):
        for rest in compositions_desc(total - first, parts - 1, first):
            yield (first,) + rest


def self_check():
    assert solve_pair(1, 1) == 0
    assert solve_pair(2, 1) == 0
    assert solve_pair(2, 2) == 1
    assert solve_pair(10**9, 10**9) == 10**9 - 1
    assert solve_pair(10**9, 1) == 0
    for count in range(1, 7):
        for distinct in range(1, count + 1):
            worst = 0
            for mults in compositions_desc(count, distinct):
                base = []
                for val, freq in enumerate(mults):
                    base.extend([val] * freq)
                for perm in set(permutations(base)):
                    swaps = min_swaps_bfs(perm)
                    if swaps > worst:
                        worst = swaps
            assert worst == solve_pair(count, distinct), (count, distinct, worst)


def main():
    self_check()
    suite = Suite(
        "SWAPSORT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=2200007,
        max_output_bytes=1000000,
    )

    suite.sample("3\n1 1\n2 1\n2 2\n")

    suite.add("02_tiny", "single_one", format_cases([(1, 1)]))
    suite.add("02_tiny", "single_two_one", format_cases([(2, 1)]))
    suite.add("02_tiny", "small_all", format_cases(
        [(n, k) for n in range(1, 6) for k in range(1, n + 1)]
    ))

    max_n = 10**9
    suite.add("03_boundary", "extremes", format_cases([
        (1, 1), (2, 1), (2, 2), (3, 1), (3, 2), (3, 3),
        (max_n, 1), (max_n, 2), (max_n, 3), (max_n, 4), (max_n, 5),
        (max_n, max_n - 2), (max_n, max_n - 1), (max_n, max_n),
        (max_n - 1, 1), (max_n - 1, 2), (max_n - 1, 3),
        (max_n - 1, max_n - 2), (max_n - 1, max_n - 1),
    ]))
    suite.add("03_boundary", "div_edges", format_cases(
        [(m * k + d, k)
         for k in (2, 3, 5, 7, 11, 1000, 31622, 10**6, 5 * 10**8)
         for m in (1, 2, 3, max_n // k - 1, max_n // k)
         if m >= 1
         for d in (-1, 0, 1)
         if k <= m * k + d <= max_n]
    ))
    suite.add("03_boundary", "single_max", format_cases([(max_n, max_n)]))
    suite.add("03_boundary", "single_max_k1", format_cases([(max_n, 1)]))

    suite.add("04_structured", "k_two_sweep", format_cases(
        [(n, 2) for n in range(2, 200)] + [(max_n - d, 2) for d in range(100)]
    ))
    suite.add("04_structured", "k_three_sweep", format_cases(
        [(n, 3) for n in range(3, 200)] + [(max_n - d, 3) for d in range(100)]
    ))
    suite.add("04_structured", "half_and_powers", format_cases(
        [(n, n // 2) for n in range(2, 200)]
        + [(n, (n + 1) // 2) for n in range(2, 200)]
        + [(n, n // 2 + 1) for n in range(2, 200)]
        + [(1 << p, 1 << q) for p in range(30) for q in range(p + 1)]
        + [(10**p, 10**q) for p in range(10) for q in range(p + 1)]
    ))
    suite.add("04_structured", "fixed_n_sweep", format_cases(
        [(max_n, k) for k in range(1, 300)]
        + [(max_n, max_n - k) for k in range(300)]
    ))

    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 97, 997, 9973, 31607, 999983, 999999937]
    suite.add("05_adversarial", "mod_one_and_minus_one", format_cases(
        [(k * q + 1, k) for k in primes for q in (1, 2, 3, 10, 100, (max_n - 1) // k) if k * q + 1 <= max_n]
        + [(k * q - 1, k) for k in primes for q in (2, 3, 4, 11, 101, max_n // k) if k <= k * q - 1 <= max_n]
    ))
    suite.add("05_adversarial", "primes_pairs", format_cases(
        [(n, k) for n in primes for k in primes if k <= n]
    ))
    suite.add("05_adversarial", "sqrt_zone", format_cases(
        [(s * s + d, s + e)
         for s in (10, 31, 100, 1000, 31622)
         for d in (-2, -1, 0, 1, 2)
         for e in (-2, -1, 0, 1, 2)
         if 1 <= s + e <= s * s + d <= max_n]
    ))
    suite.add("05_adversarial", "near_half", format_cases(
        [(n, n // 2 + d) for n in (10, 11, 100, 101, 10**6, 10**6 + 1, max_n - 1, max_n)
         for d in (-3, -2, -1, 0, 1, 2, 3) if 1 <= n // 2 + d <= n]
    ))

    def make_random(rng, per_seed):
        pairs = []
        for idx in range(per_seed):
            mode = idx % 5
            if mode == 0:
                count = rng.randint(1, 50)
                distinct = rng.randint(1, count)
            elif mode == 1:
                count = rng.randint(1, 10**5)
                distinct = rng.randint(1, count)
            elif mode == 2:
                count = rng.randint(1, max_n)
                distinct = rng.randint(1, count)
            elif mode == 3:
                count = rng.randint(max_n // 2, max_n)
                distinct = rng.randint(1, min(count, 200))
            else:
                count = rng.randint(10**6, max_n)
                distinct = rng.randint(max(1, count - 200), count)
            pairs.append((count, distinct))
        return format_cases(pairs)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    suite.add("07_exhaustive", "all_n_le_12", format_cases(
        [(n, k) for n in range(1, 13) for k in range(1, n + 1)]
    ))
    for target_n in (6, 8, 10, 11):
        suite.add("07_exhaustive", f"n_{target_n}_all", format_cases(
            [(target_n, k) for k in range(1, target_n + 1)]
        ))

    suite.add("08_max_input", "max_100k", format_cases(
        [(max_n, max_n)] * 100000
    ))

    suite.add("09_max_output", "max_out_100k", format_cases(
        [(max_n - (idx % 100000), max_n - (idx % 100000)) for idx in range(100000)]
    ))

    suite.add("10_format", "blank_lines", "\n\n3\n\n1 1\n\n2 1\n\n2 2\n\n", raw=True)
    suite.add("10_format", "multi_spaces", "  3  \n  1   1  \n  2    1\n2   2   \n", raw=True)
    suite.add("10_format", "single_line", "5 1 1 2 1 2 2 10 3 1000000000 1000000000\n", raw=True)
    crlf_body = "4\r\n1 1\r\n2 1\r\n2 2\r\n100 7\r\n"
    suite.add("10_format", "crlf", crlf_body, expected=oracle(crlf_body), raw=True)

    suite.add("11_state", "repeated_extremes", format_cases(
        [(1, 1), (max_n, max_n), (max_n, 1), (max_n, 2), (2, 2)] * 200
    ))
    suite.add("11_state", "alternating_blocks", format_cases(
        [(1000000, 1), (1000000, 1000000), (1000000, 3), (999999, 3)] * 250
    ))

    suite.add("12_numeric", "powers_and_limits", format_cases([
        (1, 1), (2**16 - 1, 2**8), (2**16, 2**8),
        (2**29, 1), (2**29, 2), (2**29, 3), (2**29, 2**29),
        (2**30 - 1, 1), (2**30 - 1, 2), (2**30 - 1, 2**15), (2**30 - 1, 2**30 - 1),
        (max_n, max_n), (max_n - 1, max_n - 1),
        (max_n, 999999937), (999999937, 999999929),
    ]))
    suite.add("12_numeric", "squares", format_cases(
        [(s * s, s) for s in (1, 2, 3, 4, 10, 100, 1000, 10000, 31622)]
        + [(s * s - 1, s) for s in (2, 3, 10, 100, 1000, 31622)]
        + [(s * s + 1, s) for s in (2, 3, 10, 100, 1000, 31622)]
    ))
    suite.add("12_numeric", "sum_near_int32", format_cases(
        [(max_n - d, max_n - e) for d in range(5) for e in range(d, 5)]
    ))

    long_pairs = []
    val = 900000000
    for idx in range(100000):
        count = val + (idx * 997) % 100000001
        distinct = 1 + (idx * 99991) % count
        long_pairs.append((count, distinct))
    suite.add("13_long_run", "varied_100k", format_cases(long_pairs))

    suite.add("14_extreme", "combined_max_100k", format_cases(
        [(max_n, max_n if idx % 2 == 0 else max_n - 1) for idx in range(100000)]
    ))

    no_nl = "3\n1 1\n2 1\n2 2"
    suite.add("15_envelope", "no_trailing_nl", no_nl, expected=oracle(no_nl), raw=True)
    leading_zero = "004\n0000000001 0000000001\n0000000005 0000000003\n001000000000 000000000002\n001000000000 001000000000\n"
    suite.add("15_envelope", "leading_zeros", leading_zero, expected=oracle(leading_zero), raw=True)
    tabs_crlf = "\t \r\n 03\t \r\n  \t \r\n\t002\t 001 \r\n\t \n\t005\t003\t\r\n10\t10"
    suite.add("15_envelope", "tabs_crlf_no_nl", tabs_crlf, expected=oracle(tabs_crlf), raw=True)
    blank_sep = "   \t  \n2\n   \t  \n1000000000\t1\n\t  \n999999999   500000000\n   \n"
    suite.add("15_envelope", "blank_separators", blank_sep, expected=oracle(blank_sep), raw=True)

    suite.skip(
        "16_recursion",
        "Statement gives independent scalar pairs (n, k) with no graph, tree, or recursive input structure.",
    )
    suite.skip(
        "17_memory",
        "Statement supplies scalar pairs (n, k) with no array or DP table to allocate; peak input is 2.2 MB under a 1536 MB limit.",
    )
    suite.skip(
        "18_precision",
        "Statement asks for exact integer swap counts from integer pairs (n, k) up to 10^9 with no floating-point math or rounding.",
    )
    suite.skip(
        "19_collision",
        "Statement asks for an independent arithmetic formula per pair (n, k) with no strings, keys, or hash container.",
    )

    suite.add("20_heuristic_trap", "naive_formula_traps", format_cases([
        (4, 2), (4, 3), (5, 3), (6, 2), (6, 3), (6, 4), (6, 5),
        (7, 3), (8, 3), (9, 3), (10, 3), (10, 4), (10, 6), (10, 7),
        (100, 3), (100, 7), (100, 10), (100, 50), (100, 51), (100, 99),
    ]))
    suite.add("20_heuristic_trap", "large_formula_traps", format_cases([
        (max_n, 2), (max_n, 3), (max_n, 6), (max_n, 9),
        (max_n - 1, 2), (max_n - 1, 3), (max_n - 1, 9),
        (max_n, max_n // 2), (max_n, max_n // 2 + 1), (max_n, max_n - 1),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
