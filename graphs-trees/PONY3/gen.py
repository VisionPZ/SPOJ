#!/usr/bin/env python3
from fractions import Fraction
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def expected_wait(arr):
    low = min(arr)
    poly = [Fraction(1)]
    for ai in arr:
        nxt = [Fraction(0)] * (len(poly) + 1)
        inv_a = Fraction(1, ai)
        for deg, coeff in enumerate(poly):
            nxt[deg] += coeff
            nxt[deg + 1] -= coeff * inv_a
        poly = nxt
    total = Fraction(0)
    low_pow = Fraction(low)
    for deg, coeff in enumerate(poly):
        total += coeff * low_pow / (deg + 1)
        low_pow *= low
    return total


def format_half_up_6(frac):
    scaled = frac * 1000000
    quot, rem = divmod(scaled.numerator, scaled.denominator)
    if rem * 2 >= scaled.denominator:
        quot += 1
    return f"{quot // 1000000}.{quot % 1000000:06d}"


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    pos = 1
    lines = []
    for _ in range(t):
        n = int(tokens[pos])
        pos += 1
        arr = [int(tokens[pos + i]) for i in range(n)]
        pos += n
        assert 1 <= n <= 100
        assert all(1 <= x <= 1000 for x in arr)
        assert n * max(arr) <= 10000
        lines.append(format_half_up_6(expected_wait(arr)))
    return "\n".join(lines) + "\n"


def format_case(cases):
    parts = [str(len(cases))]
    for arr in cases:
        parts.append(str(len(arr)))
        parts.append(" ".join(str(x) for x in arr))
    return "\n".join(parts) + "\n"


def make_random_block(rng, per_seed):
    cases = []
    t = rng.randint(20, 100)
    for idx in range(t):
        mode = idx % 5
        if mode == 0:
            n = rng.randint(1, 10)
        elif mode == 1:
            n = rng.randint(11, 40)
        elif mode == 2:
            n = rng.randint(41, 100)
        elif mode == 3:
            n = 100
        else:
            n = rng.randint(1, 100)
        limit = min(1000, 10000 // n)
        if rng.random() < 0.25:
            hi = limit
            arr = [rng.randint(max(1, hi - 10), hi) for _ in range(n)]
            arr[rng.randrange(n)] = hi
        elif rng.random() < 0.2:
            val = rng.randint(1, limit)
            arr = [val] * n
        else:
            arr = [rng.randint(1, limit) for _ in range(n)]
        cases.append(arr)
    return format_case(cases)


def main():
    suite = Suite(
        "PONY3",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=40404,
        max_output_bytes=1100,
    )

    suite.sample(
        "4\n"
        "1\n5\n"
        "3\n49 50 51\n"
        "3\n50 50 50\n"
        "3\n2 7 19\n"
    )

    suite.add("02_tiny", "n1_a1", format_case([[1]]))
    suite.add("02_tiny", "n1_a2", format_case([[2]]))
    suite.add("02_tiny", "n2_a1_1", format_case([[1, 1]]))
    suite.add("02_tiny", "n1_a1000", format_case([[1000]]))

    suite.add("03_boundary", "n100_all100", format_case([[100] * 100]))
    suite.add("03_boundary", "n100_all1", format_case([[1] * 100]))
    suite.add("03_boundary", "n10_all1000", format_case([[1000] * 10]))
    suite.add("03_boundary", "n11_all909", format_case([[909] * 11]))
    suite.add("03_boundary", "n99_all101", format_case([[101] * 99]))
    suite.add("03_boundary", "n1_999", format_case([[999]]))
    suite.add("03_boundary", "n2_1_1000", format_case([[1, 1000], [1000, 1]]))

    suite.add("04_structured", "asc_1_100", format_case([list(range(1, 101))]))
    suite.add("04_structured", "desc_100_1", format_case([list(range(100, 0, -1))]))
    suite.add("04_structured", "equal_50", format_case([[50] * 100]))
    suite.add("04_structured", "dup_50_100", format_case([[50] * 50 + [100] * 50, [100] * 50 + [50] * 50]))
    suite.add("04_structured", "alt_1_100", format_case([[1, 100] * 50]))
    suite.add("04_structured", "alt_99_100", format_case([[99, 100] * 50, [100, 99] * 50]))

    suite.add("05_adversarial", "cancellation_and_bigint", format_case([
        [100] * 100,
        [99] * 50 + [100] * 50,
        [1] + [100] * 99,
        [100] * 99 + [1],
        [98, 99, 100] * 33 + [100],
        list(range(51, 101)) + list(range(100, 50, -1)),
        [2] + [100] * 99,
        [50] + [100] * 99,
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=50)

    def make_exhaustive():
        yield "n1_all_1_to_20", format_case([[a] for a in range(1, 21)])
        yield "n2_all_1_to_10", format_case(
            [[a, b] for a in range(1, 11) for b in range(a, 11)]
        )
        yield "n3_all_1_to_5", format_case(
            [[a, b, c] for a in range(1, 6) for b in range(a, 6) for c in range(b, 6)]
        )

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "t100_n100_all100", format_case([[100] * 100 for _ in range(100)]))

    suite.add(
        "09_max_output",
        "t100_three_digit_outputs",
        format_case([[1000 - (i % 100)] for i in range(50)] + [[1000, 1000 - (i % 50)] for i in range(50)]),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  4  \n\n  1 \n\n  5  \n\n"
        "  3\n   49   50\n51   \n\n"
        "3\n50   50   50\n\n"
        "3\n  2\n7\n19\n\n",
    )

    state_cases = []
    for i in range(50):
        state_cases.append(list(range(1, 101)) if i % 2 == 0 else [1] + [100] * 99)
        state_cases.append([1 + (i % 10)])
    suite.add("11_state", "alternating_large_tiny", format_case(state_cases))

    primes_near_100 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
    suite.add("12_numeric", "min_max_and_primes", format_case([
        [1] * 100,
        [1000],
        [999],
        [2],
        primes_near_100 * 4,
        [97] * 100,
        [997] * 10,
        [991, 997, 1000] * 3 + [983],
        [100, 99, 97, 95, 93, 91, 89, 87, 85, 83] * 10,
    ]))

    long_run_cases = []
    for i in range(100):
        shift = i % 50
        arr = [((j + shift) % 100) + 1 for j in range(100)]
        long_run_cases.append(arr)
    suite.add("13_long_run", "t100_n100_distinct_rotated", format_case(long_run_cases))

    extreme_cases = []
    for i in range(100):
        if i % 4 == 0:
            extreme_cases.append([1] + [100] * 99)
        elif i % 4 == 1:
            extreme_cases.append([99] * 50 + [100] * 50)
        elif i % 4 == 2:
            extreme_cases.append([51 + (j % 50) for j in range(100)])
        else:
            extreme_cases.append([100] * 100)
    suite.add("14_extreme", "t100_n100_max_combined", format_case(extreme_cases))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        "004\r\n001\t\r\n  0005  \r\n003\r\n049\t050\t051 \r\n03\r\n50  50\t50\r\n0003\r\n02\t07   019",
        raw=True,
        expected="2.500000\n12.495000\n12.500000\n0.874687\n",
    )

    suite.skip(
        "16_recursion",
        "PONY3 computes a flat polynomial integral over N <= 100 boats iteratively with no recursive structure or tree depth.",
    )

    memory_cases = []
    for i in range(100):
        memory_cases.append([99 if (j + i) % 3 == 0 else 100 for j in range(100)])
    suite.add("17_memory", "max_bigint_limbs", format_case(memory_cases))

    suite.add("18_precision", "half_up_ties", format_case([
        [3, 64],
        [3, 320],
        [6, 256],
        [9, 64],
        [9, 320],
        [9, 576],
        [15, 64],
        [15, 320],
        [18, 256],
        [21, 64],
        [3, 192],
        [3, 960],
        [26, 963],
        [14, 978],
        [41, 988],
        [7, 989],
        [52, 987],
        [1, 3],
        [1, 7],
        [1, 1000],
    ]))

    suite.skip(
        "19_collision",
        "PONY3 stores boats in a dense array of size N <= 100 and never hashes keys or builds lookup tables.",
    )

    suite.skip(
        "20_heuristic_trap",
        "PONY3 requires the exact expected minimum of uniform distributions with no greedy, approximate, or search heuristic.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases "
        f"in={report['total_input_bytes']}B "
        f"out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
