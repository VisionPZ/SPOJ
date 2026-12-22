#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools").is_dir():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_case(text):
    tokens = text.split()
    n = int(tokens[0])
    assert len(tokens) == 1 + 2 * n, f"expected {1 + 2 * n} tokens, got {len(tokens)}"
    p = [0] * n
    d = [0] * n
    for i in range(n):
        p[i] = int(tokens[1 + 2 * i])
        d[i] = int(tokens[2 + 2 * i])
    return n, p, d


def simulate_naive(n, p, d):
    out = []
    for start in range(n):
        fuel = 0
        ok_cw = True
        for step in range(n):
            idx = (start + step) % n
            fuel += p[idx] - d[idx]
            if fuel < 0:
                ok_cw = False
                break
        if ok_cw:
            out.append("TAK")
            continue
        fuel = 0
        ok_ccw = True
        for step in range(n):
            idx = (start - step) % n
            prev = (idx - 1) % n
            fuel += p[idx] - d[prev]
            if fuel < 0:
                ok_ccw = False
                break
        out.append("TAK" if ok_ccw else "NIE")
    return "\n".join(out) + "\n"


def deque_window_valid(diffs):
    n = len(diffs)
    total = sum(diffs)
    if total < 0:
        return [False] * n
    pref = [0] * (2 * n + 1)
    acc = 0
    for i in range(n):
        acc += diffs[i]
        pref[i + 1] = acc
    for i in range(n):
        acc += diffs[i]
        pref[n + i + 1] = acc
    dq = deque()
    for j in range(1, n + 1):
        val = pref[j]
        while dq and pref[dq[-1]] >= val:
            dq.pop()
        dq.append(j)
    valid = [False] * n
    for i in range(n):
        while dq[0] <= i:
            dq.popleft()
        valid[i] = pref[dq[0]] >= pref[i]
        nxt = i + n + 1
        if nxt <= 2 * n:
            val = pref[nxt]
            while dq and pref[dq[-1]] >= val:
                dq.pop()
            dq.append(nxt)
    return valid


def oracle_deque(text):
    n, p, d = parse_case(text)
    total = sum(p) - sum(d)
    if total < 0:
        return "NIE\n" * n
    cw = [p[i] - d[i] for i in range(n)]
    ok_cw = deque_window_valid(cw)
    ccw_rev = [p[n - 1 - k] - d[(n - 2 - k) % n] for k in range(n)]
    ok_ccw_rev = deque_window_valid(ccw_rev)
    res = ["TAK" if (ok_cw[i] or ok_ccw_rev[n - 1 - i]) else "NIE" for i in range(n)]
    return "\n".join(res) + "\n"


def oracle(text):
    n, p, d = parse_case(text)
    if 3 <= n <= 120:
        ans = oracle_deque(text)
        naive = simulate_naive(n, p, d)
        assert ans == naive, f"oracle mismatch for n={n}"
        return ans
    return oracle_deque(text)


def fmt_case(p, d):
    lines = [str(len(p))]
    lines.extend(f"{pi} {di}" for pi, di in zip(p, d))
    return "\n".join(lines) + "\n"


def build_max_input():
    n = 1_000_000
    high_cnt = 111_111
    lines = [str(n)]
    append = lines.append
    for _ in range(high_cnt):
        append("10000 10000")
    for _ in range(n - high_cnt):
        append("1000 1000")
    lines[1] = "10001 10000"
    lines[2] = "10000 10001"
    return "\n".join(lines) + "\n"


def build_max_output():
    n = 1_000_000
    return f"{n}\n" + "1 1\n" * n


def build_long_run():
    n = 1_000_000
    mid = n // 2
    lines = [str(n)]
    append = lines.append
    for i in range(n):
        if i == mid:
            append("1000000 1")
        else:
            append("1 2" if i == mid - 1 else "1 1")
    lines[mid] = "0 1"
    return "\n".join(lines) + "\n"


def build_extreme():
    n = 1_000_000
    p = [0] * n
    d = [1] * n
    d[0] = 1_000_000_001
    p[0] = 1_000_000_000
    p[n - 1] = 1_000_000_000
    return fmt_case(p, d)


def build_memory():
    n = 1_000_000
    lines = [str(n)]
    append = lines.append
    for i in range(n):
        if i % 2 == 0:
            append("2 1")
        else:
            append("0 1")
    return "\n".join(lines) + "\n"


def main():
    max_in_target = 10_222_230
    max_out_target = 4_000_000
    suite = Suite(
        "JRNTMRS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in_target,
        max_output_bytes=max_out_target,
    )

    suite.sample("5\n3 1\n1 2\n5 2\n0 1\n5 4\n")

    suite.add("02_tiny", "all_equal_zero", fmt_case([3, 3, 3], [3, 3, 3]))
    suite.add("02_tiny", "all_fail", fmt_case([0, 0, 0], [3, 3, 3]))
    suite.add("02_tiny", "single_winner", fmt_case([3, 0, 0], [1, 1, 1]))
    suite.add("02_tiny", "cw_only_winner", fmt_case([2, 1, 0], [1, 1, 1]))
    suite.add("02_tiny", "ccw_only_winner", fmt_case([2, 0, 1], [1, 1, 1]))

    suite.add("03_boundary", "total_minus_one", fmt_case([2, 2, 1], [2, 2, 2]))
    suite.add("03_boundary", "total_plus_one", fmt_case([3, 2, 2], [2, 2, 2]))
    suite.add("03_boundary", "max_single_fuel_ok", fmt_case([2_000_000_000, 0, 0], [1, 1, 1_999_999_998]))
    suite.add("03_boundary", "max_single_fuel_tie", fmt_case([2_000_000_000, 0, 0], [1, 1, 1_999_999_997]))
    suite.add("03_boundary", "max_single_dist_fail", fmt_case([1_999_999_999, 0, 0], [1, 1, 1_999_999_998]))
    suite.add("03_boundary", "n4_zero_deficit", fmt_case([0, 2, 0, 2], [1, 1, 1, 1]))

    suite.add("04_structured", "all_equal_surplus", fmt_case([5] * 20, [3] * 20))
    suite.add("04_structured", "increasing_fuel", fmt_case(list(range(20)), [10] * 20))
    suite.add("04_structured", "decreasing_fuel", fmt_case(list(range(19, -1, -1)), [10] * 20))
    suite.add("04_structured", "alternating_zero_two", fmt_case([0 if i % 2 == 0 else 2 for i in range(40)], [1] * 40))
    suite.add("04_structured", "all_equal_deficit", fmt_case([1] * 25, [2] * 25))
    suite.add("04_structured", "periodic_blocks", fmt_case([0, 0, 3, 0, 0, 3, 0, 0, 3, 0, 0, 3], [1] * 12))

    suite.add("05_adversarial", "cw_wrap_fail", fmt_case([0, 4, 6], [7, 1, 1]))
    suite.add("05_adversarial", "cw_wrap_exact", fmt_case([0, 4, 6], [7, 1, 2]))
    suite.add("05_adversarial", "ccw_wrap_fail", fmt_case([6, 4, 0], [1, 1, 7]))
    suite.add("05_adversarial", "asymmetric_dist", fmt_case([10, 1, 1, 1, 1], [10, 1, 1, 1, 1]))
    suite.add("05_adversarial", "multi_global_min_zero", fmt_case([3, 0, 1, 2, 0, 3, 0, 1], [1, 2, 1, 1, 2, 1, 1, 1]))
    suite.add("05_adversarial", "one_short_last_edge", fmt_case([5, 5, 5, 5, 5], [1, 1, 1, 1, 22]))
    suite.add("05_adversarial", "cw_and_ccw_disjoint", fmt_case([4, 0, 1, 0, 4, 0, 1], [1, 3, 1, 2, 1, 1, 1]))

    def make_random(rng, _per_seed):
        n = rng.randint(4, 80)
        mode = rng.randint(0, 3)
        if mode == 0:
            p = [rng.randint(0, 20) for _ in range(n)]
            d = [rng.randint(1, 20) for _ in range(n)]
        elif mode == 1:
            d = [rng.randint(1, 50) for _ in range(n)]
            s = sum(d)
            p = [0] * n
            for _ in range(n):
                idx = rng.randrange(n)
                p[idx] += rng.randint(0, max(1, s // n))
            diff = s - sum(p)
            if diff > 0:
                p[rng.randrange(n)] += diff
            elif diff < 0:
                target = rng.randrange(n)
                p[target] = max(0, p[target] + diff)
        elif mode == 2:
            d = [rng.randint(1, 1000) for _ in range(n)]
            p = [rng.randint(0, 1000) for _ in range(n)]
        else:
            p = [0 if rng.random() < 0.5 else rng.randint(1, 100) for _ in range(n)]
            d = [rng.randint(1, 50) for _ in range(n)]
        return fmt_case(p, d)

    suite.random_cases(make_random, seeds=32, per_seed=1)

    def make_exhaustive():
        for mask_p in range(8):
            p = [1 if (mask_p >> i) & 1 else 0 for i in range(3)]
            for mask_d in range(8):
                d = [2 if (mask_d >> i) & 1 else 1 for i in range(3)]
                yield (f"p{mask_p}_d{mask_d}", fmt_case(p, d))

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_digits_1m", build_max_input())
    suite.add("09_max_output", "all_tak_1m", build_max_output())

    suite.add("10_format", "blank_and_spaces", "\n  5\n\n  3   1  \n1\t2\n\n5   2\n0 1\n5\t\t4\n\n")
    suite.add("10_format", "single_line_tokens", "5 3 1 1 2 5 2 0 1 5 4\n")

    suite.add("11_state", "flip_ends_tak", fmt_case([10, 0, 0, 0, 10], [5, 5, 5, 5, 1]))
    suite.add("11_state", "flip_ends_nie", fmt_case([0, 10, 0, 10, 0], [5, 5, 5, 5, 1]))
    suite.add("11_state", "all_nie_after_tak", fmt_case([1, 1, 1, 1, 1], [2, 1, 1, 1, 1]))

    suite.add("12_numeric", "exact_2e9_swing", fmt_case([0, 0, 2_000_000_000, 0], [1_000_000_000, 999_999_998, 1, 1]))
    suite.add("12_numeric", "zero_fuel_max_dist", fmt_case([0, 0, 0, 0], [500_000_000, 500_000_000, 500_000_000, 500_000_000]))
    suite.add("12_numeric", "max_fuel_min_dist", fmt_case([500_000_000, 500_000_000, 500_000_000, 500_000_000], [1, 1, 1, 1]))
    suite.add("12_numeric", "two_billion_tie", fmt_case([1_000_000_000, 0, 1_000_000_000], [1_000_000_000, 999_999_999, 1]))

    suite.add("13_long_run", "one_million_trap", build_long_run())
    suite.add("14_extreme", "one_million_2e9_swing", build_extreme())

    env_crlf = "5\r\n0003\t0001 \r\n01 02\r\n5 2\r\n00 1\r\n5 4  \r\n"
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_crlf, raw=True)
    env_no_eof = "4\n2 1\n0 2\n3 1\n1 2"
    suite.add("15_envelope", "no_trailing_newline", env_no_eof, raw=True)

    suite.skip(
        "16_recursion",
        "JRNTMRS is a circular tour over N <= 1000000 stations solved iteratively with prefix and suffix minimums, so the statement has no recursive or tree structure.",
    )
    suite.add("17_memory", "one_million_alternating", build_memory())
    suite.skip(
        "18_precision",
        "JRNTMRS uses exact integer fuel and distance sums bounded by 2000000000, with no floating point, division, or rounding anywhere in the statement.",
    )
    suite.skip(
        "19_collision",
        "JRNTMRS indexes stations directly from 1 to N with no arbitrary keys, strings, or hash tables required by the problem statement.",
    )
    suite.add(
        "20_heuristic_trap",
        "max_fuel_fails_next_hop",
        fmt_case([100, 0, 5, 5, 5], [101, 1, 1, 1, 1]),
    )
    suite.add(
        "20_heuristic_trap",
        "max_gain_fails_wrap",
        fmt_case([20, 0, 0, 3, 2], [5, 18, 1, 1, 1]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases "
        f"(in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B)"
    )


if __name__ == "__main__":
    main()
