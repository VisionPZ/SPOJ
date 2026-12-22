#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 10**16
MAX_Q = 50
MAX_T = 100000
MAX_PROD = 10**12
MAX_INPUT_BYTES = 13300000
MAX_OUTPUT_BYTES = 1700000


def matrix_oracle_single(limit_n, quotients):
    if not quotients or quotients[-1] <= 1:
        return 0
    top_prev, top_curr = 0, 1
    for q in quotients:
        top_prev, top_curr = top_curr, top_curr * q + top_prev
    return limit_n // top_curr


def brute_force_single(limit_n, quotients):
    target = list(quotients)
    count = 0
    for smaller in range(1, limit_n):
        for larger in range(smaller + 1, limit_n + 1):
            a_val, b_val = smaller, larger
            seq = []
            while a_val > 0:
                seq.append(b_val // a_val)
                a_val, b_val = b_val % a_val, a_val
            if seq == target:
                count += 1
    return count


def continuant(seq):
    prev_v, curr_v = 0, 1
    for v in seq:
        prev_v, curr_v = curr_v, curr_v * v + prev_v
    return curr_v


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    idx = 1
    out = []
    for _ in range(case_count):
        limit_n = int(tokens[idx])
        q_count = int(tokens[idx + 1])
        idx += 2
        quotients = [int(tokens[idx + k]) for k in range(q_count)]
        idx += q_count
        out.append(str(matrix_oracle_single(limit_n, quotients)))
    return "\n".join(out) + ("\n" if out else "")


def format_cases(cases):
    lines = [str(len(cases))]
    for limit_n, quotients in cases:
        lines.append(f"{limit_n} {len(quotients)}")
        lines.append(" ".join(str(v) for v in quotients))
    return "\n".join(lines) + "\n"


def format_repeated(limit_n, quotients, repeat_count):
    q_line = " ".join(str(v) for v in quotients)
    block = f"{limit_n} {len(quotients)}\n{q_line}\n"
    return f"{repeat_count}\n" + block * repeat_count


def random_quotient_seq(rng, max_len=MAX_Q, force_valid=False):
    length = rng.randint(1, max_len)
    seq = []
    prod = 1
    for pos in range(length):
        rem_cap = MAX_PROD // prod
        if pos == length - 1 and force_valid:
            if rem_cap < 2:
                seq.append(1)
            else:
                upper = min(1000, rem_cap)
                if rng.random() < 0.35:
                    seq.append(rng.randint(2, min(10, upper)))
                else:
                    seq.append(rng.randint(2, upper))
        else:
            upper = min(1000, rem_cap)
            pick = rng.random()
            if upper == 1 or pick < 0.45:
                val = 1
            elif pick < 0.75:
                val = rng.randint(2, min(5, upper))
            elif pick < 0.90:
                val = rng.randint(2, min(30, upper))
            else:
                val = rng.randint(2, upper)
            seq.append(val)
            prod *= val
    return seq


def make_random_block(rng, per_seed):
    cases = []
    for i in range(per_seed):
        mode = i % 5
        if mode == 0:
            limit_n = rng.randint(1, 50)
            seq = random_quotient_seq(rng, max_len=6, force_valid=(i % 2 == 0))
        elif mode == 1:
            limit_n = rng.randint(1, 10**6)
            seq = random_quotient_seq(rng, max_len=15, force_valid=(i % 3 != 0))
        elif mode == 2:
            limit_n = rng.randint(10**12, MAX_N)
            seq = random_quotient_seq(rng, max_len=MAX_Q, force_valid=True)
        elif mode == 3:
            limit_n = rng.randint(1, MAX_N)
            seq = random_quotient_seq(rng, max_len=MAX_Q, force_valid=False)
        else:
            limit_n = MAX_N
            seq = [1] * rng.randint(0, 11) + [2] * rng.randint(1, 39)
            rng.shuffle(seq)
            prod = 1
            trimmed = []
            for v in seq:
                if prod * v <= MAX_PROD:
                    trimmed.append(v)
                    prod *= v
                else:
                    trimmed.append(1)
            seq = trimmed
        cases.append((limit_n, seq))
    return format_cases(cases)


def self_check():
    assert matrix_oracle_single(10, [1, 3, 2]) == 1
    assert matrix_oracle_single(2, [3]) == 0
    assert matrix_oracle_single(100, [1]) == 0
    assert matrix_oracle_single(100, [1, 3, 2, 1]) == 0
    overflow_killer = [1000, 1, 1, 3] + [1] * 44 + [1000, 1000]
    assert len(overflow_killer) == 50
    assert continuant(overflow_killer[1:]) <= MAX_N
    assert continuant(overflow_killer[1:]) * 1000 > (1 << 63) - 1
    for limit_n in (1, 2, 5, 10, 18):
        for length in range(1, 4):
            for tup in itertools.product((1, 2, 3), repeat=length):
                assert matrix_oracle_single(limit_n, tup) == brute_force_single(limit_n, tup), (
                    limit_n, tup
                )


def main():
    self_check()
    suite = Suite(
        "MANJFIRE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n10 3\n1 3 2\n2 1\n3\n")

    suite.add("02_tiny", "n1_q1_cases", format_cases([(1, [1]), (1, [2]), (1, [1000])]))
    suite.add("02_tiny", "n2_q1_cases", format_cases([(2, [1]), (2, [2]), (2, [3])]))
    suite.add("02_tiny", "small_q2_cases", format_cases([
        (3, [1, 2]),
        (3, [1, 1]),
        (3, [2, 1]),
        (4, [1, 3]),
        (5, [2, 2]),
    ]))

    sample_seq = [1, 3, 2]
    sample_b = continuant(sample_seq)
    big_seq = [1000, 1000, 1000, 1000]
    big_b = continuant(big_seq)
    max_len_seq = [1] * 49 + [2]
    max_len_b = continuant(max_len_seq)
    suite.add("03_boundary", "around_sample_b", format_cases([
        (sample_b - 1, sample_seq),
        (sample_b, sample_seq),
        (sample_b + 1, sample_seq),
        (2 * sample_b - 1, sample_seq),
        (2 * sample_b, sample_seq),
    ]))
    suite.add("03_boundary", "around_big_b", format_cases([
        (big_b - 1, big_seq),
        (big_b, big_seq),
        (big_b + 1, big_seq),
    ]))
    suite.add("03_boundary", "max_n_single_quotient", format_cases([
        (MAX_N, [2]),
        (MAX_N, [1]),
        (MAX_N, [1000]),
    ]))
    suite.add("03_boundary", "around_max_len_b", format_cases([
        (MAX_N, max_len_seq),
        (max_len_b - 1, max_len_seq),
        (max_len_b, max_len_seq),
        (max_len_b + 1, max_len_seq),
    ]))

    suite.add("04_structured", "all_ones", format_cases([(MAX_N, [1] * 50)]))
    suite.add("04_structured", "ones_and_final_two", format_cases([(MAX_N, [1] * 49 + [2])]))
    suite.add("04_structured", "alternating_1_2", format_cases([
        (MAX_N, [1, 2] * 25),
        (MAX_N, [2, 1] * 25),
    ]))
    suite.add("04_structured", "monotonic_runs", format_cases([
        (MAX_N, list(range(1, 13))),
        (MAX_N, list(range(12, 1, -1))),
    ]))
    suite.add("04_structured", "powers_of_ten", format_cases([
        (MAX_N, [1000, 1000, 1000, 1000]),
        (MAX_N, [1000, 1, 1, 1, 1000]),
        (MAX_N, [10] * 12),
        (MAX_N, [100] * 6),
    ]))

    suite.add("05_adversarial", "int64_overflow_killer", format_cases([
        (MAX_N, [1000, 1, 1, 3] + [1] * 44 + [1000, 1000]),
        (MAX_N, [1000] + [1] * 46 + [3, 858, 1000]),
        (MAX_N, [1000] + [1] * 46 + [2, 1000, 1000]),
        (MAX_N, [1000] + [1] * 47 + [1000, 1000]),
    ]))
    suite.add("05_adversarial", "max_product_and_twos", format_cases([
        (MAX_N, [1000] + [1] * 20 + [2] * 29),
        (MAX_N, [1000] + [2] * 29 + [1] * 20),
        (MAX_N, [1000] + [1] * 24 + [3] * 18 + [2]),
        (MAX_N, [1] * 11 + [2] * 39),
        (MAX_N, [2] * 39 + [1] * 11),
    ]))
    suite.add("05_adversarial", "trailing_one_traps", format_cases([
        (MAX_N, [1, 3, 2, 1]),
        (MAX_N, [1000, 1000, 1000, 1000] + [1] * 46),
        (MAX_N, [1] * 48 + [1000, 1]),
        (MAX_N, [2, 1] * 25),
    ]))
    suite.add("05_adversarial", "near_limit_prod", format_cases([
        (MAX_N, [1000, 1000, 1000, 500] + [1] * 45 + [2]),
        (MAX_N, [999] + [1] * 20 + [2] * 29),
        (MAX_N, [500] + [1] * 19 + [2] * 30),
        (MAX_N, [1] * 45 + [1000, 1000, 1000, 500, 2]),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    for length in range(1, 5):
        exhaustive_cases = [(25, list(tup)) for tup in itertools.product((1, 2, 3), repeat=length)]
        suite.add("07_exhaustive", f"len_{length}_vals1_to_3", format_cases(exhaustive_cases))

    suite.add(
        "08_max_input",
        "max_100k_q50_len133",
        format_repeated(MAX_N, [1000, 1000, 1000, 1000] + [1] * 46, MAX_T),
    )

    suite.add(
        "09_max_output",
        "max_100k_half_1e16",
        format_repeated(MAX_N, [2], MAX_T),
    )

    suite.add(
        "10_format",
        "blanks_spaces_crlf",
        "4\r\n\r\n  10   3 \r\n 1\t3  2  \r\n\r\n2 1\r\n3\r\n\r\n100 1\r\n1\r\n\r\n100 2\r\n1 2\r\n",
        raw=True,
        expected="1\n0\n0\n33\n",
    )
    suite.add(
        "10_format",
        "single_line_per_case",
        "3\n10 3 1 3 2\n2 1 3\n10 1 2\n",
        raw=True,
        expected="1\n0\n5\n",
    )

    suite.add("11_state", "zero_then_nonzero", format_cases([
        (MAX_N, [1]),
        (MAX_N, [2]),
        (MAX_N, [1] * 49 + [1]),
        (MAX_N, [1] * 49 + [2]),
        (10, [1, 3, 2]),
    ] * 10))
    suite.add("11_state", "overflow_then_valid", format_cases([
        (MAX_N, [1000] + [1] * 46 + [2, 1000, 1000]),
        (MAX_N, [1000, 1000, 1000, 1000]),
        (1, [2]),
        (MAX_N, [2]),
        (MAX_N, [1] * 11 + [2] * 39),
        (10, [1, 3, 2]),
    ] * 10))

    suite.add("12_numeric", "continuant_near_1e16", format_cases([
        (MAX_N, [1] * 48 + [1000, 1000]),
        (MAX_N - 1, [1] * 48 + [1000, 1000]),
        (MAX_N, [1000] + [1] * 46 + [2, 1000, 1000]),
        (MAX_N, [1] * 46 + [2, 1000, 1000]),
    ]))
    suite.add("12_numeric", "continuant_over_1e16", format_cases([
        (MAX_N, [1000, 1000, 1000, 500] + [1] * 45 + [2]),
        (MAX_N, [2] + [1] * 45 + [1000, 1000, 1000, 500]),
        (MAX_N, [2] * 39 + [1] * 11),
        (MAX_N, [3] * 25 + [1] * 25),
        (MAX_N, [1] * 25 + [3] * 25),
    ]))
    suite.add("12_numeric", "exact_prod_1e12", format_cases([
        (MAX_N, [1000, 1000, 1000, 999]),
        (MAX_N, [1000, 1000, 1000, 1000]),
        (MAX_N, [1000] + [1] * 18 + [2] * 29),
        (MAX_N, [1] * 18 + [2] * 29 + [1000]),
    ]))

    suite.add(
        "13_long_run",
        "max_100k_all_50_steps_live",
        format_repeated(MAX_N, [1] * 49 + [2], MAX_T),
    )

    extreme_patterns = (
        (MAX_N, [1000, 1000, 1000, 500] + [1] * 45 + [2]),
        (MAX_N, [1000, 1000, 1000, 1000] + [1] * 46),
        (MAX_N, [1] * 48 + [1000, 1000]),
        (MAX_N, [1] * 49 + [2]),
        (MAX_N, [1000] + [1] * 46 + [2, 1000, 1000]),
    )
    extreme_cases = [extreme_patterns[idx % len(extreme_patterns)] for idx in range(MAX_T)]
    suite.add("14_extreme", "max_n_q_prod_t_combined", format_cases(extreme_cases))

    suite.add(
        "15_envelope",
        "no_eof_nl_leading_zeros_tabs_crlf",
        "3\r\n   \t\r\n000010\t0003\r\n001 003 002\r\n\r\n000000000000000002 01\r\n0003\r\n\r\n000020 0002\r\n0001 0002   ",
        raw=True,
        expected="1\n0\n6\n",
    )
    suite.add(
        "15_envelope",
        "trailing_spaces_no_nl",
        "2\n10 3\n1 3 2   \n10000000000000000 1\n2   ",
        raw=True,
        expected="1\n5000000000000000\n",
    )

    suite.skip(
        "16_recursion",
        "The solution is purely iterative over at most 50 quotients and uses no recursion.",
    )
    suite.skip(
        "17_memory",
        "Each test case uses a single 50-element quotient buffer and constant extra memory.",
    )
    suite.skip(
        "18_precision",
        "All inputs, continuants, and output counts are exact integers without floating point.",
    )
    suite.skip(
        "19_collision",
        "The solution uses fixed array indexing with no hash table or associative container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The answer is the exact closed-form integer quotient N // b with no greedy step.",
    )

    suite.write()


if __name__ == "__main__":
    main()
