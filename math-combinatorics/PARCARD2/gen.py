#!/usr/bin/env python3
import sys
from pathlib import Path

sys.set_int_max_str_digits(20000)

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from sympy.functions.combinatorial.numbers import partition as sympy_partition
from spoj_hardcases import Suite


def pentagonal_dp(limit):
    table = [0] * (limit + 1)
    table[0] = 1
    for idx in range(1, limit + 1):
        total = 0
        pent = 1
        step = 1
        sign_neg = False
        while pent <= idx:
            val = table[idx - pent]
            total = total - val if sign_neg else total + val
            second = pent + step
            if second <= idx:
                val2 = table[idx - second]
                total = total - val2 if sign_neg else total + val2
            step += 1
            pent += 3 * step - 2
            sign_neg = not sign_neg
        table[idx] = total
    return table


SMALL_TABLE = pentagonal_dp(3000)


def oracle(text):
    token = text.strip().split()[0]
    n_val = int(token)
    if n_val < len(SMALL_TABLE):
        return f"{SMALL_TABLE[n_val]}\n"
    return f"{int(sympy_partition(n_val))}\n"


def self_check():
    assert oracle("0\n") == "1\n"
    assert oracle("10\n") == "42\n"
    assert oracle("100\n") == "190569292\n"
    assert oracle("2013\n") == "6805659785780163657391920602286596663406217911\n"
    assert int(oracle("99999999\n")) % 5 == 0
    assert int(oracle("99999996\n")) % 7 == 0
    assert int(oracle("99999994\n")) % 11 == 0


def build_suite():
    self_check()
    suite = Suite(
        "PARCARD2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=10,
        max_output_bytes=len(oracle("100000000\n").encode("utf-8")),
    )
    suite.sample("2013\n")

    for val in (0, 1, 2, 3, 4, 5):
        suite.add("02_tiny", f"n{val}", f"{val}\n")

    for label, val in (
        ("n399", 399),
        ("n400", 400),
        ("n401", 401),
        ("n402", 402),
        ("n99999998", 99999998),
    ):
        suite.add("03_boundary", label, f"{val}\n")

    for label, val in (
        ("p10_2", 100),
        ("p10_3", 1000),
        ("p10_4", 10000),
        ("p10_5", 100000),
        ("p10_6", 1000000),
        ("p10_7", 10000000),
        ("p2_10", 1024),
        ("p2_16", 65536),
        ("p2_20", 1048576),
        ("p2_24", 16777216),
    ):
        suite.add("04_structured", label, f"{val}\n")

    for label, val in (
        ("ram5", 99999984),
        ("ram7", 99999996),
        ("ram11", 99999994),
        ("prime_hi", 99999989),
        ("prime_lo", 99999941),
        ("mod24_1", 12000001),
        ("mod24_23", 49999999),
    ):
        suite.add("05_adversarial", label, f"{val}\n")

    used_random = set()

    def make_random(rng, per_seed):
        candidates = []
        for idx in range(per_seed):
            bucket = (idx + rng.randint(0, 7)) % 8
            if bucket == 0:
                candidates.append(rng.randint(21, 500))
            elif bucket == 1:
                candidates.append(rng.randint(501, 5000))
            elif bucket == 2:
                candidates.append(rng.randint(5001, 100000))
            elif bucket == 3:
                candidates.append(rng.randint(100001, 1000000))
            elif bucket == 4:
                candidates.append(rng.randint(1000001, 10000000))
            else:
                candidates.append(rng.randint(10000001, 99999900))
        chosen = None
        for cand in candidates:
            if cand not in used_random and f"{cand}\n" not in (
                "2013\n",
                "100000000\n",
                "99999999\n",
                "99999998\n",
            ):
                chosen = cand
                break
        if chosen is None:
            chosen = rng.randint(1000, 90000000)
        used_random.add(chosen)
        return f"{chosen}\n"

    suite.random_cases(make_random, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [(f"e{val:02d}", f"{val}\n") for val in range(6, 21)])

    suite.add("08_max_input", "max_n", "100000000\n")
    suite.add("09_max_output", "near_max_n", "99999999\n")

    suite.add("10_format", "spaces", "  2013  \n")
    suite.add("10_format", "blanks", "\n\n2013\n\n")
    suite.add("10_format", "crlf", "2013\r\n", raw=True, expected=oracle("2013\n"))
    suite.add("10_format", "zero_spaces", "   0   \n")

    suite.add("11_state", "mid_a", "5000000\n")
    suite.add("11_state", "mid_b", "5000001\n")

    for label, val in (
        ("u64_415", 415),
        ("u64_416", 416),
        ("u64_417", 417),
        ("u64_418", 418),
        ("m24_big", 99999976),
        ("m24_odd", 99999993),
    ):
        suite.add("12_numeric", label, f"{val}\n")

    suite.add("13_long_run", "hi_99999997", "99999997\n")
    suite.add("13_long_run", "hi_99999991", "99999991\n")
    suite.add("13_long_run", "hi_99999983", "99999983\n")

    suite.add("14_extreme", "hi_99999995", "99999995\n")

    suite.add("15_envelope", "no_newline", "100000000", raw=True, expected=oracle("100000000\n"))
    suite.add("15_envelope", "leading_zeros", "00000000000000002013\n")
    suite.add("15_envelope", "tabs_crlf", "\t2013\t\r\n", raw=True, expected=oracle("2013\n"))
    suite.add("15_envelope", "zero_leading", "0000000000000\n")
    suite.add("15_envelope", "trailing_spaces_eof", "99999999   ", raw=True, expected=oracle("99999999\n"))
    suite.add("15_envelope", "blank_tab_eof", "\n\t  1000000\t  ", raw=True, expected=oracle("1000000\n"))

    suite.skip(
        "16_recursion",
        "single integer input has no recursive tree or graph structure and binary splitting depth is at most 10",
    )
    suite.add("17_memory", "max_prec_99999992", "99999992\n")
    for label, val in (
        ("cut_50k", 50000),
        ("cut_1234567", 1234567),
        ("hi_99999971", 99999971),
    ):
        suite.add("18_precision", label, f"{val}\n")
    suite.skip(
        "19_collision",
        "single integer input uses flat arrays and sequential loops with no hash table or key container",
    )
    suite.skip(
        "20_heuristic_trap",
        "exact partition function p(n) has no greedy decision or approximate heuristic choice to trap",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['random_seed_count']} seeds")


if __name__ == "__main__":
    build_suite()
