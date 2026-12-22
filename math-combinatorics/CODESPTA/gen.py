#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite

INT32_MIN = -(1 << 31)
INT32_MAX = (1 << 31) - 1
WORD_SIZE = 1 << 32
WORD_ONES = 32 * (1 << 31)
MAX_T = 1000
MAX_INPUT_BYTES = 24005
MAX_OUTPUT_BYTES = 12000


def popcount_prefix_msb(limit):
    if limit <= 0:
        return 0
    total = 0
    current = limit
    while current > 0:
        highest_bit = current.bit_length() - 1
        power_of_two = 1 << highest_bit
        total += highest_bit * (power_of_two >> 1)
        tail = current - power_of_two
        total += tail + 1
        current = tail
    return total


def popcount_brute(low, high):
    return sum(bin(value & 0xFFFFFFFF).count("1") for value in range(low, high + 1))


def range_ones_oracle(low, high):
    assert INT32_MIN <= low <= high <= INT32_MAX
    u_low = low & 0xFFFFFFFF
    u_high = high & 0xFFFFFFFF
    if low >= 0 or high < 0:
        return popcount_prefix_msb(u_high) - (
            popcount_prefix_msb(u_low - 1) if u_low > 0 else 0
        )
    neg_part = WORD_ONES - popcount_prefix_msb(u_low - 1)
    pos_part = popcount_prefix_msb(u_high)
    return neg_part + pos_part


def solve_text(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(case_count):
        low = int(tokens[pos])
        high = int(tokens[pos + 1])
        pos += 2
        out_lines.append(str(range_ones_oracle(low, high)))
    return "\n".join(out_lines) + "\n"


def format_cases(pairs):
    lines = [str(len(pairs))]
    lines.extend(f"{low} {high}" for low, high in pairs)
    return "\n".join(lines) + "\n"


def verify_oracle():
    assert range_ones_oracle(-2, 0) == 63
    assert range_ones_oracle(-3, 4) == 99
    assert range_ones_oracle(-1, 4) == 37
    assert range_ones_oracle(INT32_MIN, INT32_MAX) == WORD_ONES
    assert range_ones_oracle(INT32_MIN, -1) == 33 * (1 << 30)
    assert range_ones_oracle(0, INT32_MAX) == 31 * (1 << 30)
    assert range_ones_oracle(0, 0) == 0
    for low in range(-25, 26):
        for high in range(low, 26):
            assert range_ones_oracle(low, high) == popcount_brute(low, high)
    for base in (INT32_MIN, INT32_MAX - 20):
        for low in range(base, base + 12):
            for high in range(low, base + 12):
                assert range_ones_oracle(low, high) == popcount_brute(low, high)


def make_random_block(rng, per_seed):
    pairs = []
    for index in range(per_seed):
        mode = index % 8
        if mode == 0:
            x = rng.randint(INT32_MIN, INT32_MAX)
            y = rng.randint(INT32_MIN, INT32_MAX)
            pairs.append((min(x, y), max(x, y)))
        elif mode == 1:
            x = rng.randint(-1000, 1000)
            y = rng.randint(x, 1000)
            pairs.append((x, y))
        elif mode == 2:
            x = rng.randint(INT32_MIN, -1)
            y = rng.randint(x, -1)
            pairs.append((x, y))
        elif mode == 3:
            x = rng.randint(0, INT32_MAX)
            y = rng.randint(x, INT32_MAX)
            pairs.append((x, y))
        elif mode == 4:
            x = rng.randint(INT32_MIN, -1)
            y = rng.randint(0, INT32_MAX)
            pairs.append((x, y))
        elif mode == 5:
            x = rng.randint(INT32_MIN, INT32_MIN + 5000)
            y = rng.randint(x, min(INT32_MAX, x + 5000))
            pairs.append((x, y))
        elif mode == 6:
            x = rng.randint(INT32_MAX - 5000, INT32_MAX)
            y = rng.randint(x, INT32_MAX)
            pairs.append((x, y))
        else:
            x = rng.randint(INT32_MIN, INT32_MAX)
            pairs.append((x, x))
    return format_cases(pairs)


def make_exhaustive():
    pairs = [(low, high) for low in range(-6, 7) for high in range(low, 7)]
    yield ("all_minus6_to_6", format_cases(pairs))
    single_pairs = [(val, val) for val in range(-32, 33)]
    yield ("singletons_minus32_to_32", format_cases(single_pairs))


def build_suite():
    verify_oracle()
    suite = Suite(
        "CODESPTA",
        solve_text,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3\n-2 0\n-3 4\n-1 4\n")

    suite.add("02_tiny", "zero_only", format_cases([(0, 0)]))
    suite.add("02_tiny", "one_only", format_cases([(1, 1)]))
    suite.add("02_tiny", "minus_one_only", format_cases([(-1, -1)]))
    suite.add("02_tiny", "min_only", format_cases([(INT32_MIN, INT32_MIN)]))
    suite.add("02_tiny", "max_only", format_cases([(INT32_MAX, INT32_MAX)]))
    suite.add("02_tiny", "neg_to_zero", format_cases([(-1, 0)]))
    suite.add("02_tiny", "cross_zero_unit", format_cases([(-1, 1)]))

    edge_values = [
        INT32_MIN,
        INT32_MIN + 1,
        -(1 << 30),
        -2,
        -1,
        0,
        1,
        2,
        (1 << 30) - 1,
        INT32_MAX - 1,
        INT32_MAX,
    ]
    edge_pairs = [
        (low, high)
        for index, low in enumerate(edge_values)
        for high in edge_values[index:]
    ]
    suite.add("03_boundary", "all_edge_pairs", format_cases(edge_pairs))
    suite.add(
        "03_boundary",
        "power_neighbor_bounds",
        format_cases(
            [
                (-(1 << k) - d, (1 << k) + d)
                for k in range(1, 31)
                for d in (-1, 0, 1)
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "min_max_offset_pairs",
        format_cases(
            [(INT32_MIN, INT32_MIN + (1 << k)) for k in range(31)]
            + [(INT32_MAX - (1 << k), INT32_MAX) for k in range(31)]
        ),
    )

    power_pairs = []
    for k in range(31):
        p = 1 << k
        power_pairs.append((p - 1, p))
        power_pairs.append((p, p))
        power_pairs.append((-p, -p))
        power_pairs.append((-p - 1 if -p - 1 >= INT32_MIN else INT32_MIN, -p))
    power_pairs.append((INT32_MIN, -(1 << 30)))
    power_pairs.append(((1 << 30), INT32_MAX))
    suite.add("04_structured", "powers_of_two", format_cases(power_pairs))

    alternating_pairs = []
    for k in range(1, 200):
        alternating_pairs.append((-k, -k))
        alternating_pairs.append((k, k))
        alternating_pairs.append((-k, k))
    suite.add("04_structured", "alternating_symmetric", format_cases(alternating_pairs))
    suite.add(
        "04_structured",
        "consecutive_unit_windows",
        format_cases(
            [(val, val + 1) for val in range(-100, 100)]
            + [(INT32_MIN + off, INT32_MIN + off + 1) for off in range(32)]
            + [(INT32_MAX - off - 1, INT32_MAX - off) for off in range(32)]
        ),
    )
    suite.add(
        "04_structured",
        "all_ones_suffixes",
        format_cases(
            [((1 << k) - 1, (1 << k) - 1) for k in range(1, 32)]
            + [(-(1 << k), -1) for k in range(1, 32)]
        ),
    )

    adv_pairs = []
    for shift in range(32):
        low = INT32_MIN + shift
        high = INT32_MAX - shift
        adv_pairs.append((low, high))
    for k in range(1, 31):
        p = 1 << k
        adv_pairs.append((-p, p - 1))
        adv_pairs.append((-p, p))
        adv_pairs.append((p - 1, INT32_MAX))
        adv_pairs.append((INT32_MIN, -p))
    suite.add("05_adversarial", "msb_and_complement_edges", format_cases(adv_pairs))
    suite.add(
        "05_adversarial",
        "symmetric_zero_crossings",
        format_cases([(-(1 << k), (1 << k) - 1) for k in range(1, 31)]),
    )
    suite.add(
        "05_adversarial",
        "negative_wide_windows",
        format_cases([(INT32_MIN, -(1 << k)) for k in range(0, 31)]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive)

    max_in_pairs = [
        (INT32_MIN + (index % 1000), INT32_MIN + 1000 + (index % 1000))
        for index in range(MAX_T)
    ]
    suite.add("08_max_input", "max_width_negative_1000", format_cases(max_in_pairs))

    max_out_pairs = [(INT32_MIN, INT32_MAX) for _ in range(MAX_T)]
    suite.add("09_max_output", "full_range_1000", format_cases(max_out_pairs))

    fmt_text = (
        "\n   3  \r\n"
        "\r\n"
        "  -2    0  \r\n"
        "\n"
        "   -3\t4\r\n"
        " -1   4   \n\n"
    )
    suite.add("10_format", "blank_spaces_crlf", fmt_text, raw=True, expected="63\n99\n37\n")
    suite.add(
        "10_format",
        "tabs_and_trailing_spaces",
        "2\t  \n  -1\t\t-1   \n0\t0\t\n",
        raw=True,
        expected="32\n0\n",
    )

    mixed_blocks = [
        (-2, 0),
        (-3, 4),
        (-1, 4),
        (INT32_MIN, INT32_MAX),
        (0, 0),
        (-2, 0),
        (-1, -1),
        (INT32_MIN, INT32_MIN),
        (INT32_MAX, INT32_MAX),
        (-3, 4),
        (0, INT32_MAX),
        (INT32_MIN, -1),
    ] * 25
    suite.add("11_state", "repeated_mixed_blocks", format_cases(mixed_blocks))

    numeric_pairs = [
        (INT32_MIN, INT32_MAX),
        (INT32_MIN, -1),
        (0, INT32_MAX),
        (INT32_MIN, 0),
        (-1, INT32_MAX),
        (INT32_MIN, INT32_MIN + 1),
        (INT32_MAX - 1, INT32_MAX),
        (-(1 << 30), (1 << 30) - 1),
        (-(1 << 30) - 1, (1 << 30)),
        (INT32_MIN, (1 << 30)),
        (-(1 << 30), INT32_MAX),
        (-1, 0),
        (0, 1),
        (-2147483647, 2147483646),
        (-2147483648, 2147483646),
        (-2147483647, 2147483647),
    ]
    suite.add("12_numeric", "int32_and_sum_boundaries", format_cases(numeric_pairs))
    suite.add(
        "12_numeric",
        "bit_sum_monotonicity_windows",
        format_cases(
            [(-(1 << 30) + off, -(1 << 30) + off + 63) for off in range(0, 64, 4)]
            + [(-32 + off, 31 + off) for off in range(0, 64, 4)]
            + [((1 << 30) - off - 63, (1 << 30) - off) for off in range(0, 64, 4)]
        ),
    )

    long_run_pairs = [
        (INT32_MIN + (index * 997) % 100000, INT32_MAX - (index * 613) % 100000)
        for index in range(MAX_T)
    ]
    suite.add("13_long_run", "wide_cross_zero_1000", format_cases(long_run_pairs))

    extreme_pairs = [
        (INT32_MIN + (index % 100000), INT32_MAX - (index % 100000))
        for index in range(MAX_T)
    ]
    suite.add("14_extreme", "max_tokens_and_output_1000", format_cases(extreme_pairs))

    env_text = (
        "5\r\n"
        "\t-000002\t  000000\r\n"
        "\n\t\n"
        "  -000000   +000000  \n"
        "-000000000000000000000000000000000000000000000000000000000003 "
        + "0" * 180
        + "4\n"
        "-002147483648   +002147483647\n"
        "  -001   004"
    )
    suite.add(
        "15_envelope",
        "no_eof_nl_leading_zeros_tabs_crlf",
        env_text,
        raw=True,
        expected="63\n0\n99\n68719476736\n37\n",
    )

    suite.skip(
        "16_recursion",
        "CODESPTA uses a fixed 32-iteration bit loop with no recursion or graph depth in the statement.",
    )
    suite.skip(
        "17_memory",
        "CODESPTA queries each [A, B] pair independently in O(1) memory with no array or table sized to A, B, or T.",
    )
    suite.skip(
        "18_precision",
        "CODESPTA specifies exact integer bit counts over 32-bit two's complement integers with no floating-point values.",
    )
    suite.skip(
        "19_collision",
        "CODESPTA uses no hash tables, sets, or key lookups; every query computes its answer directly by bit arithmetic.",
    )
    suite.skip(
        "20_heuristic_trap",
        "CODESPTA has a direct exact closed-form count per bit position with no greedy, optimization, or heuristic choice.",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
