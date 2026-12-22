#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_K = 10**18
NOTE_MAX_N = 10000
SEARCH_MAX_N = 100000


def dp_count_paths(length):
    mid = length // 2
    blocked = {(0, 2), (mid, 0), (mid, 2), (mid, 4), (length - 1, 2)}
    grid = [[0] * 5 for _ in range(length)]
    grid[0][0] = 1
    for x in range(length):
        for y in range(5):
            if (x, y) in blocked:
                grid[x][y] = 0
                continue
            if x > 0:
                grid[x][y] += grid[x - 1][y]
            if y > 0:
                grid[x][y] += grid[x][y - 1]
    return grid[length - 1][4]


def count_paths(length):
    half = length // 2
    if length % 2 == 0:
        return half * (half - 1) * (half * half + 2 * half - 5) // 3
    return half * half * (half - 1) * (half + 4) // 3


def verify_formula():
    for n in range(4, 121):
        assert count_paths(n) == dp_count_paths(n), f"formula mismatch at n={n}"
        if n > 4:
            assert count_paths(n) > count_paths(n - 1), f"not increasing at n={n}"
    assert count_paths(SEARCH_MAX_N) >= MAX_K


def min_length(required):
    low = 4
    high = SEARCH_MAX_N
    while low < high:
        mid = (low + high) // 2
        if count_paths(mid) >= required:
            high = mid
        else:
            low = mid + 1
    return low


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    test_count = int(tokens[0])
    out = []
    for idx in range(1, test_count + 1):
        out.append(str(min_length(int(tokens[idx]))))
    return "\n".join(out) + ("\n" if out else "")


def format_case(values):
    return f"{len(values)}\n" + "\n".join(str(v) for v in values) + "\n"


def main():
    verify_formula()
    note_max_k = count_paths(NOTE_MAX_N)
    max_input_bytes = len(format_case([MAX_K] * 10).encode("utf-8"))
    max_output_bytes = len(oracle(format_case([MAX_K] * 10)).encode("utf-8"))
    suite = Suite(
        "DCEPC202",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("2\n2\n9\n")

    suite.add("02_tiny", "min_k2", format_case([2]))
    suite.add("02_tiny", "k3", format_case([3]))
    suite.add("02_tiny", "k8", format_case([8]))
    suite.add("02_tiny", "k9", format_case([9]))

    suite.add(
        "03_boundary",
        "small_steps",
        format_case([2, 3, 7, 8, 9, 19, 20, 21, 42, 43]),
    )
    suite.add(
        "03_boundary",
        "around_100",
        format_case([
            count_paths(99), count_paths(99) + 1,
            count_paths(100) - 1, count_paths(100), count_paths(100) + 1,
            count_paths(101) - 1, count_paths(101), count_paths(101) + 1,
            count_paths(102), count_paths(103),
        ]),
    )
    suite.add(
        "03_boundary",
        "around_1000",
        format_case([
            count_paths(999), count_paths(999) + 1,
            count_paths(1000) - 1, count_paths(1000), count_paths(1000) + 1,
            count_paths(1001) - 1, count_paths(1001), count_paths(1001) + 1,
            count_paths(1002), count_paths(1003),
        ]),
    )
    suite.add(
        "03_boundary",
        "around_note_max",
        format_case([
            count_paths(9998), count_paths(9998) + 1,
            count_paths(9999) - 1, count_paths(9999), count_paths(9999) + 1,
            note_max_k - 1, note_max_k, note_max_k + 1,
            count_paths(10001), count_paths(10001) + 1,
        ]),
    )
    n_max = min_length(MAX_K)
    suite.add(
        "03_boundary",
        "around_max_k",
        format_case([
            count_paths(n_max - 2), count_paths(n_max - 2) + 1,
            count_paths(n_max - 1) - 1, count_paths(n_max - 1), count_paths(n_max - 1) + 1,
            MAX_K - 2, MAX_K - 1, MAX_K,
            count_paths(n_max), count_paths(n_max - 3),
        ]),
    )
    suite.add(
        "03_boundary",
        "bsearch_midpoints",
        format_case([
            count_paths(50002), count_paths(50002) + 1,
            count_paths(25003), count_paths(25003) + 1,
            count_paths(12503), count_paths(12503) + 1,
            count_paths(6253), count_paths(6253) + 1,
            count_paths(3128), count_paths(3128) + 1,
        ]),
    )

    asc_vals = [count_paths(n) for n in [4, 7, 20, 80, 300, 1200, 4000, 9999, 10000, 83236]]
    suite.add("04_structured", "ascending", format_case(asc_vals))
    suite.add("04_structured", "descending", format_case(list(reversed(asc_vals))))
    suite.add("04_structured", "all_min", format_case([2] * 10))
    suite.add("04_structured", "all_note_max", format_case([note_max_k] * 10))
    suite.add(
        "04_structured",
        "alternating",
        format_case([2, note_max_k, 3, MAX_K, 9, count_paths(5000), 20, count_paths(50000), 42, MAX_K - 1]),
    )

    suite.add(
        "05_adversarial",
        "mod3_even",
        format_case([
            count_paths(12), count_paths(12) + 1,
            count_paths(14), count_paths(14) + 1,
            count_paths(16), count_paths(16) + 1,
            count_paths(6000), count_paths(6002),
            count_paths(6004), count_paths(6004) + 1,
        ]),
    )
    suite.add(
        "05_adversarial",
        "mod3_odd",
        format_case([
            count_paths(13), count_paths(13) + 1,
            count_paths(15), count_paths(15) + 1,
            count_paths(17), count_paths(17) + 1,
            count_paths(6001), count_paths(6003),
            count_paths(6005), count_paths(6005) + 1,
        ]),
    )
    suite.add(
        "05_adversarial",
        "exact_vs_plus1_large",
        format_case([
            count_paths(70000) - 1, count_paths(70000), count_paths(70000) + 1,
            count_paths(70001) - 1, count_paths(70001), count_paths(70001) + 1,
            count_paths(70002) - 1, count_paths(70002), count_paths(70002) + 1,
            count_paths(70003),
        ]),
    )
    suite.add(
        "05_adversarial",
        "note_limit_edges",
        format_case([
            note_max_k - 5, note_max_k - 4, note_max_k - 3, note_max_k - 2, note_max_k - 1,
            note_max_k, note_max_k + 1, note_max_k + 2, note_max_k + 3, note_max_k + 4,
        ]),
    )

    def make_random(rng, _per_seed):
        mode = rng.randrange(4)
        vals = []
        for _ in range(10):
            if mode == 0:
                vals.append(rng.randint(2, note_max_k))
            elif mode == 1:
                vals.append(rng.randint(2, MAX_K))
            elif mode == 2:
                n = rng.randint(4, NOTE_MAX_N)
                vals.append(max(2, count_paths(n) + rng.choice([-1, 0, 1])))
            else:
                n = rng.randint(4, n_max - 1)
                vals.append(max(2, count_paths(n) + rng.choice([-1, 0, 1])))
        return format_case(vals)

    suite.random_cases(make_random, seeds=32, per_seed=10)

    def make_exhaustive():
        yield ("k_02_to_11", format_case(list(range(2, 12))))
        yield ("k_12_to_21", format_case(list(range(12, 22))))
        yield ("n_04_to_08", format_case([count_paths(n) + d for n in [4, 5, 6, 7] for d in (0, 1)] + [count_paths(8), count_paths(8) + 1]))
        yield ("n_09_to_13", format_case([count_paths(n) + d for n in [9, 10, 11, 12] for d in (0, 1)] + [count_paths(13), count_paths(13) + 1]))
        yield ("n_14_to_18", format_case([count_paths(n) + d for n in [14, 15, 16, 17] for d in (0, 1)] + [count_paths(18), count_paths(18) + 1]))

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_1e18", format_case([MAX_K] * 10))
    suite.add("08_max_input", "distinct_1e18", format_case([MAX_K - i for i in range(10)]))

    suite.add("09_max_output", "ten_5digit", format_case([count_paths(83200 + i) for i in range(10)]))
    suite.add("09_max_output", "ten_note_5digit", format_case([count_paths(10000) - i for i in range(10)]))

    suite.add("10_format", "blank_lines", "3\n\n2\n\n\n9\n\n100\n\n")
    suite.add("10_format", "spaces_single_line", "5   2    9   20    42   76   \n")
    suite.add("10_format", "leading_trailing_spaces", "  4  \n  2  \n  9  \n  1000  \n  " + str(MAX_K) + "  \n")

    suite.add("11_state", "repeat_tiny_huge", format_case([2, MAX_K, 2, MAX_K, 9, note_max_k, 9, note_max_k, 2, MAX_K]))
    suite.add("11_state", "all_same_mid", format_case([count_paths(5001)] * 10))
    suite.add("11_state", "sawtooth", format_case([4, 1000000, 5, 2000000, 6, 3000000, 7, 4000000, 8, 5000000]))

    suite.add(
        "12_numeric",
        "powers_of_2",
        format_case([2, 1 << 10, 1 << 20, (1 << 31) - 1, 1 << 31, 1 << 32, 1 << 40, 1 << 47, 1 << 55, MAX_K]),
    )
    suite.add(
        "12_numeric",
        "powers_of_10",
        format_case([10**2, 10**4, 10**6, 10**8, 10**10, 10**12, 10**14, 10**15, 10**16, 10**18]),
    )
    suite.add(
        "12_numeric",
        "exact_1e18_neighborhood",
        format_case([
            count_paths(n_max - 1), count_paths(n_max - 1) + 1,
            MAX_K - 10, MAX_K - 3, MAX_K - 1, MAX_K,
            count_paths(83234), count_paths(83233),
            count_paths(83232), count_paths(83231),
        ]),
    )
    suite.add(
        "12_numeric",
        "overflow_guard_near_note",
        format_case([
            count_paths(9990), count_paths(9991), count_paths(9992), count_paths(9993), count_paths(9994),
            count_paths(9995), count_paths(9996), count_paths(9997), count_paths(9998), count_paths(9999),
        ]),
    )

    suite.add("13_long_run", "max_t_note_band", format_case([count_paths(9991 + i) for i in range(10)]))
    suite.add("13_long_run", "max_t_huge_band", format_case([count_paths(83226 + i) for i in range(10)]))

    suite.add(
        "14_extreme",
        "combined_maxima_a",
        format_case([
            2, 9, count_paths(9999) + 1, note_max_k, note_max_k + 1,
            count_paths(50000), count_paths(83235), count_paths(83235) + 1, MAX_K - 1, MAX_K,
        ]),
    )
    suite.add(
        "14_extreme",
        "combined_maxima_b",
        format_case([
            MAX_K, note_max_k, count_paths(10000) - 1, count_paths(9999), count_paths(75000) + 1,
            count_paths(75000), count_paths(60000) + 1, count_paths(60000), count_paths(4), count_paths(5),
        ]),
    )

    suite.add("15_envelope", "no_eof_newline", "3\n2\n9\n1000", raw=False)
    suite.add("15_envelope", "crlf", "4\r\n2\r\n9\r\n20\r\n" + str(note_max_k) + "\r\n", raw=True, expected=oracle("4\n2\n9\n20\n" + str(note_max_k) + "\n"))
    suite.add("15_envelope", "leading_zeros_tabs", "004\t\n00000002\t\n00000009\t\n00" + str(note_max_k) + " \n00" + str(MAX_K) + "\t \n", raw=True, expected=oracle("4\n2\n9\n" + str(note_max_k) + "\n" + str(MAX_K) + "\n"))
    suite.add("15_envelope", "raw_no_final_nl", "2\n2\n" + str(MAX_K), raw=True, expected="4\n" + str(n_max) + "\n")

    suite.skip(
        "16_recursion",
        "The problem counts shortest paths in a fixed 5-row corridor using an iterative closed-form binary search with no recursion or deep chain.",
    )
    suite.skip(
        "17_memory",
        "Input holds at most ten 64-bit integers and the solution uses constant memory with no array or table scaling with K.",
    )
    suite.add(
        "18_precision",
        "double_mantissa_boundaries_a",
        format_case([
            count_paths(83230) - 1, count_paths(83230), count_paths(83230) + 1,
            count_paths(83231) - 1, count_paths(83231), count_paths(83231) + 1,
            count_paths(83232) - 1, count_paths(83232), count_paths(83232) + 1,
            count_paths(83233),
        ]),
    )
    suite.add(
        "18_precision",
        "double_mantissa_boundaries_b",
        format_case([
            count_paths(65536) - 1, count_paths(65536), count_paths(65536) + 1,
            count_paths(65537) - 1, count_paths(65537), count_paths(65537) + 1,
            count_paths(77777) - 1, count_paths(77777), count_paths(77777) + 1,
            count_paths(77778),
        ]),
    )
    suite.add(
        "18_precision",
        "double_mantissa_boundaries_c",
        format_case([
            count_paths(80000) - 1, count_paths(80000), count_paths(80000) + 1,
            count_paths(80001) - 1, count_paths(80001), count_paths(80001) + 1,
            count_paths(81000) - 1, count_paths(81000), count_paths(81000) + 1,
            count_paths(81001),
        ]),
    )
    suite.skip(
        "19_collision",
        "Each test case is a single independent numeric threshold K with no string keys, sets, or hash tables in the problem.",
    )
    suite.add(
        "20_heuristic_trap",
        "blocked_vs_unblocked_small",
        format_case([3, 4, 5, 6, 7, 15, 35, 70, 126, 199]),
    )
    suite.add(
        "20_heuristic_trap",
        "asymptotic_vs_exact",
        format_case([
            (1000**4) // 48, (2000**4) // 48, (3000**4) // 48,
            (4000**4) // 48, (5000**4) // 48, (6000**4) // 48,
            (7000**4) // 48, (8000**4) // 48, (9000**4) // 48,
            (10000**4) // 48,
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "even_odd_parity_trap",
        format_case([
            count_paths(999) + 1, count_paths(1000),
            count_paths(1999) + 1, count_paths(2000),
            count_paths(2999) + 1, count_paths(3000),
            count_paths(4999) + 1, count_paths(5000),
            count_paths(9999) + 1, count_paths(10000),
        ]),
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
