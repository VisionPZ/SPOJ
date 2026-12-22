#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 1000
MAX_N = 500
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_N}\n")
MAX_OUTPUT_BYTES = sum(len(f"Case #{idx}: ") + MAX_N + 1 + MAX_N + 1 for idx in range(1, MAX_T + 1))

_ANSWER_CACHE = {}


def extended_gcd(left, right):
    old_r, cur_r = left, right
    old_s, cur_s = 1, 0
    while cur_r != 0:
        quot = old_r // cur_r
        old_r, cur_r = cur_r, old_r - quot * cur_r
        old_s, cur_s = cur_s, old_s - quot * cur_s
    return old_r, old_s


def mod_inverse(value, modulus):
    gcd_val, inv = extended_gcd(value % modulus, modulus)
    assert gcd_val == 1
    return inv % modulus


def answers_for_length(digit_len):
    cached = _ANSWER_CACHE.get(digit_len)
    if cached is not None:
        return cached
    assert 1 <= digit_len <= MAX_N
    mod_two = 1 << digit_len
    mod_five = 5 ** digit_len
    mod_ten = mod_two * mod_five
    inv_two = mod_inverse(mod_two, mod_five)
    inv_five = mod_inverse(mod_five, mod_two)
    root_six = (mod_two * inv_two) % mod_ten
    root_five = (mod_five * inv_five) % mod_ten
    assert root_six % mod_two == 0 and root_six % mod_five == 1
    assert root_five % mod_two == 1 and root_five % mod_five == 0
    if digit_len <= 40:
        assert (root_six * root_six) % mod_ten == root_six
        assert (root_five * root_five) % mod_ten == root_five
    low_bound = 0 if digit_len == 1 else 10 ** (digit_len - 1)
    valid = sorted(val for val in (0, 1, root_five, root_six) if low_bound <= val < mod_ten)
    text = " ".join(str(val) for val in valid) if valid else "Impossible"
    _ANSWER_CACHE[digit_len] = text
    return text


def verify_oracle():
    assert answers_for_length(1) == "0 1 5 6"
    assert answers_for_length(2) == "25 76"
    assert answers_for_length(3) == "376 625"
    assert answers_for_length(4) == "9376"
    assert answers_for_length(5) == "90625"
    for digit_len in (1, 2, 3):
        mod_ten = 10 ** digit_len
        low_bound = 0 if digit_len == 1 else 10 ** (digit_len - 1)
        brute = [str(val) for val in range(low_bound, mod_ten) if (val * val) % mod_ten == val]
        assert answers_for_length(digit_len) == " ".join(brute)
    mod_500 = 10 ** MAX_N
    parts = answers_for_length(MAX_N).split()
    assert len(parts) == 2
    for part in parts:
        val = int(part)
        assert len(part) == MAX_N
        assert (val * val) % mod_500 == val
        assert pow(val, 3, mod_500) == val


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    assert 0 <= case_count <= MAX_T
    assert len(tokens) == case_count + 1
    lines = []
    for case_idx in range(1, case_count + 1):
        digit_len = int(tokens[case_idx])
        assert 1 <= digit_len <= MAX_N
        lines.append(f"Case #{case_idx}: {answers_for_length(digit_len)}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def format_case(values):
    return f"{len(values)}\n" + "\n".join(str(val) for val in values) + "\n"


def build_suite():
    verify_oracle()
    suite = Suite(
        "AVARY",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n2\n1\n")

    suite.add("02_tiny", "n1", format_case([1]))
    suite.add("02_tiny", "n2", format_case([2]))
    suite.add("02_tiny", "n4_only_six", format_case([4]))
    suite.add("02_tiny", "n5_only_five", format_case([5]))
    suite.add("02_tiny", "pair_ones", format_case([1, 1]))

    single_six = [n for n in range(2, MAX_N + 1) if len(answers_for_length(n).split()) == 1 and answers_for_length(n).endswith("6")]
    single_five = [n for n in range(2, MAX_N + 1) if len(answers_for_length(n).split()) == 1 and answers_for_length(n).endswith("5")]
    both_five_first = [n for n in range(2, MAX_N + 1) if len(answers_for_length(n).split()) == 2 and answers_for_length(n).split()[0].endswith("5")]
    both_six_first = [n for n in range(2, MAX_N + 1) if len(answers_for_length(n).split()) == 2 and answers_for_length(n).split()[0].endswith("6")]

    suite.add("03_boundary", "n500", format_case([MAX_N]))
    suite.add("03_boundary", "ends", format_case([1, 2, 499, 500]))
    suite.add("03_boundary", "last_single_six", format_case([single_six[-1]]))
    suite.add("03_boundary", "last_single_five", format_case([single_five[-1]]))
    suite.add("03_boundary", "n3_n4_n5_n6", format_case([3, 4, 5, 6]))

    suite.add("04_structured", "asc_1_to_500", format_case(list(range(1, MAX_N + 1))))
    suite.add("04_structured", "desc_500_to_1", format_case(list(range(MAX_N, 0, -1))))
    suite.add("04_structured", "alt_1_500", format_case([1 if idx % 2 == 0 else MAX_N for idx in range(MAX_T)]))
    suite.add("04_structured", "all_single_six", format_case(single_six))
    suite.add("04_structured", "all_single_five", format_case(single_five))

    adv_mix = []
    for idx in range(MAX_T):
        if idx % 4 == 0:
            adv_mix.append(single_six[idx % len(single_six)])
        elif idx % 4 == 1:
            adv_mix.append(single_five[idx % len(single_five)])
        elif idx % 4 == 2:
            adv_mix.append(both_five_first[idx % len(both_five_first)])
        else:
            adv_mix.append(both_six_first[idx % len(both_six_first)])
    suite.add("05_adversarial", "four_branch_cycle", format_case(adv_mix))
    suite.add("05_adversarial", "alt_500_499", format_case([500 if idx % 2 == 0 else 499 for idx in range(MAX_T)]))
    suite.add("05_adversarial", "lead_4_5_ties", format_case([
        n for n in range(2, MAX_N + 1)
        if len(answers_for_length(n).split()) == 2 and answers_for_length(n).split()[0][0] == "4"
    ]))

    def make_random(rng, count):
        mode = rng.randrange(4)
        if mode == 0:
            values = [rng.randint(1, MAX_N) for _ in range(count)]
        elif mode == 1:
            values = [rng.randint(1, 30) for _ in range(count)]
        elif mode == 2:
            values = [rng.randint(450, MAX_N) for _ in range(count)]
        else:
            pool = single_six + single_five + [1, 2, 499, 500]
            values = [rng.choice(pool) for _ in range(count)]
        return format_case(values)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    suite.add("07_exhaustive", "all_pairs_1_to_4", format_case([n for a in range(1, 5) for b in range(1, 5) for n in (a, b)]))
    suite.add("07_exhaustive", "all_n_twice", format_case(list(range(1, MAX_N + 1)) + list(range(1, MAX_N + 1))))

    suite.add("08_max_input", "thousand_500", format_case([MAX_N] * MAX_T))

    almost_max = [MAX_N] * (MAX_T - 1) + [MAX_N - 1]
    suite.add("09_max_output", "999x500_plus_499", format_case(almost_max))

    suite.add("10_format", "blank_lines", "3\n\n1\n\n\n4\n\n500\n", raw=True)
    suite.add("10_format", "spaces_single_line", "  5   1   2   4   5   500  \n", raw=True)
    suite.add("10_format", "crlf_padded", "4\r\n  1 \r\n 3\r\n\r\n 491\r\n 500 \r\n", raw=True)

    suite.add("11_state", "repeat_blocks", format_case(([1, 2, 3, 4, 5, 491, 499, 500] * 125)))
    suite.add("11_state", "short_after_max", format_case([500, 1, 500, 4, 500, 5, 500, 2]))

    suite.add("12_numeric", "boundary_window", format_case(list(range(1, 26)) + list(range(476, 501))))
    suite.add("12_numeric", "zero_nine_transitions", format_case(sorted(set(single_six + single_five + [n - 1 for n in single_six + single_five if n > 1] + [n + 1 for n in single_six + single_five if n < MAX_N]))))

    suite.add("13_long_run", "thousand_499", format_case([499] * MAX_T))

    suite.add("14_extreme", "alt_500_498", format_case([500 if idx % 2 == 0 else 498 for idx in range(MAX_T)]))

    suite.add("15_envelope", "no_trailing_nl", "4\n1\n2\n499\n500", raw=True)
    suite.add("15_envelope", "leading_zeros", "0005\n0001\n0004\n0005\n0491\n0500\n", raw=True)
    suite.add("15_envelope", "tabs_crlf_blanks", "\t 003 \t\r\n\r\n\t01\t  \r\n\t000500 \t \r\n   \t\r\n0499", raw=True)

    suite.skip(
        "16_recursion",
        "Problem only evaluates fixed-depth digit lifting up to N <= 500 with no graph, tree, or recursive input structure.",
    )
    suite.skip(
        "17_memory",
        "Input has at most T <= 1000 integers up to N <= 500, so peak state is two 500-byte strings and one 256 KiB output buffer.",
    )
    suite.skip(
        "18_precision",
        "All quantities are exact decimal integers modulo 10^N with no floating-point values, fractions, or rounding rules.",
    )
    suite.skip(
        "19_collision",
        "Algorithm indexes a flat 500-byte table directly by digit count N with no hash table, dictionary, or key clustering.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Each N in 1..500 yields an exact closed algebraic set of at most four automorphic residues with no greedy or approximate choice.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
