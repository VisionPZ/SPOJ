#!/usr/bin/env python3
import itertools
import math
import pathlib
import sys

MOD = 1000000007
MAX_T = 100000
MAX_DIM = 999999999
MAX_INPUT_BYTES = 1200007
MAX_OUTPUT_BYTES = 1000000

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def comb_exact(total, choose):
    if choose < 0 or choose > total:
        return 0
    return math.comb(total, choose)


def mat_mul(left, right):
    size = len(left)
    product = [[0] * size for _ in range(size)]
    for row in range(size):
        for mid in range(size):
            factor = left[row][mid]
            if factor == 0:
                continue
            for col in range(size):
                product[row][col] = (product[row][col] + factor * right[mid][col]) % MOD
    return product


def dp_matrix_k2(length):
    transition = [
        [1, 0, 0],
        [2, 2, 0],
        [1, 1, 1],
    ]
    power = [[1 if r == c else 0 for c in range(3)] for r in range(3)]
    exponent = length
    base = transition
    while exponent > 0:
        if exponent & 1:
            power = mat_mul(power, base)
        base = mat_mul(base, base)
        exponent >>= 1
    return sum(power[row][0] for row in range(3)) % MOD


def oracle_pair(length, limit):
    if length == 1:
        return (limit * limit) % MOD
    if limit == 1:
        return 1
    if length == 2:
        total = (
            comb_exact(limit + 1, 2)
            + 4 * comb_exact(limit + 1, 3)
            + 4 * (comb_exact(limit + 1, 4) + comb_exact(limit + 2, 4))
        )
        return total % MOD
    if limit == 2:
        return (pow(2, length + 2, MOD) - length - 3) % MOD
    raise ValueError(f"unsupported pair ({length}, {limit})")


def brute_force_pair(length, limit):
    solvable = 0
    for flat in itertools.product(range(limit), repeat=2 * length):
        first = flat[:length]
        second = flat[length:]
        ok = False
        for mask in range(1 << length):
            cand_a = [second[i] if (mask >> i) & 1 else first[i] for i in range(length)]
            cand_b = [first[i] if (mask >> i) & 1 else second[i] for i in range(length)]
            if all(cand_a[i] <= cand_a[i + 1] for i in range(length - 1)) and all(
                cand_b[i] <= cand_b[i + 1] for i in range(length - 1)
            ):
                ok = True
                break
        if ok:
            solvable += 1
    return solvable % MOD


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    lines = []
    idx = 1
    for _ in range(case_count):
        length = int(tokens[idx])
        limit = int(tokens[idx + 1])
        idx += 2
        lines.append(str(oracle_pair(length, limit)))
    return "\n".join(lines) + "\n"


def format_case(pairs):
    lines = [str(len(pairs))]
    lines.extend(f"{length} {limit}" for length, limit in pairs)
    return "\n".join(lines) + "\n"


def self_check():
    for length, limit in (
        (1, 1),
        (1, 2),
        (1, 3),
        (1, 4),
        (2, 1),
        (3, 1),
        (4, 1),
        (2, 2),
        (3, 2),
        (2, 3),
        (4, 2),
        (2, 4),
        (5, 2),
        (2, 5),
    ):
        assert oracle_pair(length, limit) == brute_force_pair(length, limit)
    assert oracle_pair(2, 1) == 1
    assert oracle_pair(1, 2) == 4
    assert oracle_pair(1, 3) == 9
    assert oracle_pair(2, 2) == 11
    assert oracle_pair(3, 2) == 26
    assert oracle_pair(2, 3) == 46
    for length in (1, 2, 3, 7, 31, 1000, 123456789, 999999998, 999999999):
        assert oracle_pair(length, 2) == dp_matrix_k2(length)


def find_nine_digit_n2(start, count):
    found = []
    val = start
    while len(found) < count:
        ans = oracle_pair(2, val)
        if 100000000 <= ans < 1000000000:
            found.append((2, val))
        val -= 1
    return found


def find_negative_wrap_pairs():
    found = []
    for length in range(1, 2000):
        power = pow(2, length + 2, MOD)
        if power < length + 3:
            found.append((length, 2))
            if len(found) >= 32:
                break
    return found


def random_pair(rng):
    small = rng.choice((1, 2))
    large = int(round(10 ** rng.uniform(0.0, math.log10(MAX_DIM))))
    large = max(1, min(MAX_DIM, large))
    if rng.random() < 0.5:
        return (small, large)
    return (large, small)


def build_suite():
    self_check()
    suite = Suite(
        "SWAP_ESY",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(format_case([(2, 1), (1, 2), (1, 3), (2, 2), (3, 2), (2, 3)]))

    suite.add("02_tiny", "single_1_1", format_case([(1, 1)]))
    suite.add("02_tiny", "single_1_2", format_case([(1, 2)]))
    suite.add("02_tiny", "single_2_1", format_case([(2, 1)]))
    suite.add("02_tiny", "single_2_2", format_case([(2, 2)]))
    suite.add("02_tiny", "all_small", format_case([(1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1), (2, 3), (3, 2)]))

    suite.add(
        "03_boundary",
        "min_and_max",
        format_case(
            [
                (1, 1),
                (1, 2),
                (2, 1),
                (2, 2),
                (1, MAX_DIM - 1),
                (1, MAX_DIM),
                (MAX_DIM - 1, 1),
                (MAX_DIM, 1),
                (2, MAX_DIM - 1),
                (2, MAX_DIM),
                (MAX_DIM - 1, 2),
                (MAX_DIM, 2),
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "table_edges",
        format_case(
            [
                (32765, 2),
                (32766, 2),
                (32767, 2),
                (32768, 2),
                (65533, 2),
                (65534, 2),
                (65535, 2),
                (65536, 2),
                (2, 32767),
                (2, 32768),
                (2, 65535),
                (2, 65536),
                (2, 1000000),
                (1000000, 2),
            ]
        ),
    )

    powers = [1 << bit for bit in range(30) if (1 << bit) <= MAX_DIM]
    suite.add("04_structured", "powers_n2", format_case([(2, val) for val in powers]))
    suite.add("04_structured", "powers_k2", format_case([(val, 2) for val in powers]))
    suite.add("04_structured", "ascending_k", format_case([(2, val) for val in range(1, 129)]))
    suite.add("04_structured", "descending_n", format_case([(val, 2) for val in range(128, 0, -1)]))
    suite.add(
        "04_structured",
        "alternating_families",
        format_case(
            [
                (1, 100 + i) if i % 4 == 0 else (100 + i, 1) if i % 4 == 1 else (2, 100 + i) if i % 4 == 2 else (100 + i, 2)
                for i in range(200)
            ]
        ),
    )

    suite.add(
        "05_adversarial",
        "large_distinct_k2",
        format_case([(MAX_DIM - i * 97, 2) for i in range(5000)]),
    )
    suite.add(
        "05_adversarial",
        "large_distinct_n2",
        format_case([(2, MAX_DIM - i * 97) for i in range(5000)]),
    )
    suite.add(
        "05_adversarial",
        "mod3_residues_n2",
        format_case([(2, val) for val in range(MAX_DIM - 300, MAX_DIM + 1)]),
    )

    def make_random_block(rng, count):
        return format_case([random_pair(rng) for _ in range(count)])

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        pairs_all = []
        for small in (1, 2):
            for large in range(1, 31):
                pairs_all.append((small, large))
                if small != large:
                    pairs_all.append((large, small))
        yield ("min_le_2_max_le_30", format_case(pairs_all))
        yield ("n1_k_1_50", format_case([(1, val) for val in range(1, 51)]))
        yield ("k1_n_1_50", format_case([(val, 1) for val in range(1, 51)]))
        yield ("n2_k_1_50", format_case([(2, val) for val in range(1, 51)]))
        yield ("k2_n_1_50", format_case([(val, 2) for val in range(1, 51)]))

    suite.exhaustive_cases(make_exhaustive)

    max_input_pairs = [(2, MAX_DIM - (i % 100000)) if i % 2 == 0 else (MAX_DIM - (i % 100000), 2) for i in range(MAX_T)]
    suite.add("08_max_input", "full_100k_wide", format_case(max_input_pairs))

    nine_digit_pairs = find_nine_digit_n2(MAX_DIM, MAX_T)
    suite.add("09_max_output", "full_100k_9digits", format_case(nine_digit_pairs))

    spaced = "6\n\n  2   1  \n\n1  2\n   1 3\n\n\n2\t2\n 3\t\t2 \n2 3  \n\n"
    suite.add("10_format", "blank_lines_and_spaces", spaced)
    repeated_leading = "\n\n5\n\n2 10\n10 2\n1 10\n10 1\n2 2\n"
    suite.add("10_format", "leading_blanks", repeated_leading)

    suite.add(
        "11_state",
        "repeated_mixed_blocks",
        format_case([(1, 999999), (999999, 1), (2, 999999), (999999, 2)] * 50),
    )
    suite.add("11_state", "all_ones", format_case([(1, 1)] * 500))

    numeric_pairs = [
        (1, MAX_DIM),
        (2, MAX_DIM),
        (MAX_DIM, 2),
        (2, 500000003),
        (2, 500000004),
        (2, 333333335),
        (2, 333333336),
        (2, 666666671),
        (2, 666666672),
        (2, 999999996),
        (2, 999999997),
        (2, 999999998),
        (2, 999999999),
        (999999994, 2),
        (999999995, 2),
        (999999996, 2),
        (999999997, 2),
        (999999998, 2),
        (999999999, 2),
        (2, 31622),
        (2, 31623),
        (2, 44721),
        (2, 44722),
    ]
    numeric_pairs.extend(find_negative_wrap_pairs())
    numeric_pairs.extend([(2, val) for val in range(1, 200)])
    numeric_pairs.extend([(val, 2) for val in range(1, 200)])
    suite.add("12_numeric", "mod_edges_and_wraps", format_case(numeric_pairs))

    long_k2_pairs = [(MAX_DIM - i * 13, 2) for i in range(MAX_T)]
    long_n2_pairs = [(2, MAX_DIM - i * 13) for i in range(MAX_T)]
    suite.add("13_long_run", "100k_k2_max", format_case(long_k2_pairs))
    suite.add("13_long_run", "100k_n2_max", format_case(long_n2_pairs))

    extreme_pairs = [(MAX_DIM, 2) if i % 2 == 0 else (2, MAX_DIM) for i in range(MAX_T)]
    suite.add("14_extreme", "100k_combined_max", format_case(extreme_pairs))

    env_crlf = "6\r\n2 1\r\n1 2\r\n1 3\r\n2 2\r\n3 2\r\n2 3\r\n"
    suite.add("15_envelope", "crlf", env_crlf, expected=oracle(env_crlf), raw=True)
    env_no_nl = "4\n002 000000003\n\t000000003\t002 \n001 000000999\n000000999 001"
    suite.add("15_envelope", "no_eof_nl_leading_zeros", env_no_nl, expected=oracle(env_no_nl), raw=True)
    env_tabs = "   3\r\n\t\t2\t999999999  \r\n  999999999\t2\r\n\r\n  1  1   \r\n"
    suite.add("15_envelope", "tabs_spaces_crlf", env_tabs, expected=oracle(env_tabs), raw=True)

    suite.skip(
        "16_recursion",
        "closed-form arithmetic over (n, k) pairs has no recursive structure, graph, or tree in the statement",
    )
    suite.skip(
        "17_memory",
        "statement has only T<=10^5 pairs of integers with no array or graph input requiring large allocation",
    )
    suite.skip(
        "18_precision",
        "statement requires exact integer counts modulo 10^9+7 with no floating-point inputs or rounding",
    )
    suite.skip(
        "19_collision",
        "statement gives independent (n, k) integer pairs needing no hash table, map, or set container",
    )
    suite.skip(
        "20_heuristic_trap",
        "statement asks for exact counts modulo 10^9+7 with no optimization or greedy decision choice",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
