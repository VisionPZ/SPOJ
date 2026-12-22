#!/usr/bin/env python3
from decimal import Decimal, ROUND_HALF_EVEN, getcontext
from fractions import Fraction
import random
import re
import sys
from pathlib import Path

getcontext().prec = 260

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

TOKEN_RE = re.compile(r"\d+\.\d+|\d+")
MAX_VALUE = 10 ** 9
MAX_N = 100
MAX_OR_VALUE = (1 << 30) - 1


def parse_input(text):
    tokens = TOKEN_RE.findall(text)
    if len(tokens) < 2:
        raise ValueError("input must contain p and n")
    prob_token = tokens[0]
    if "." in prob_token:
        whole_part, frac_part = prob_token.split(".", 1)
        frac_part = (frac_part + "00")[:2]
        drop_hundredths = int(whole_part) * 100 + int(frac_part)
    else:
        drop_hundredths = int(prob_token) * 100
    assert 0 <= drop_hundredths <= 100, f"p out of range: {prob_token}"
    item_count = int(tokens[1])
    assert 1 <= item_count <= MAX_N, f"n out of range: {item_count}"
    values = [int(tok) for tok in tokens[2:]]
    assert len(values) == item_count, f"expected {item_count} values, got {len(values)}"
    for val in values:
        assert 0 <= val <= MAX_VALUE, f"value out of range: {val}"
    return drop_hundredths, values


def expected_fraction(drop_hundredths, values):
    drop_prob = Fraction(drop_hundredths, 100)
    keep_prob = Fraction(100 - drop_hundredths, 100)
    total = Fraction(0)
    for bit_index in range(30):
        prob_one = Fraction((values[0] >> bit_index) & 1)
        for current in values[1:]:
            if (current >> bit_index) & 1:
                prob_one = prob_one + (1 - prob_one) * keep_prob
            else:
                prob_one = prob_one * keep_prob
        total += prob_one * (1 << bit_index)
    return total


def format_exact_two_decimals(fraction_value):
    exact_decimal = Decimal(fraction_value.numerator) / Decimal(fraction_value.denominator)
    rounded = exact_decimal.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return f"{rounded:.2f}"


def independent_oracle(text):
    drop_hundredths, values = parse_input(text)
    if drop_hundredths == 0:
        acc = 0
        for val in values:
            acc |= val
        return f"{acc}.00"
    if drop_hundredths == 100:
        acc = values[0]
        for val in values[1:]:
            acc &= val
        return f"{acc}.00"
    frac_answer = expected_fraction(drop_hundredths, values)
    return format_exact_two_decimals(frac_answer)


def format_case(drop_hundredths, values):
    whole = drop_hundredths // 100
    frac = drop_hundredths % 100
    line_one = f"{whole}.{frac:02d} {len(values)}"
    line_two = " ".join(str(val) for val in values)
    return f"{line_one}\n{line_two}\n"


def make_trace():
    drop_hundredths = 25
    values = [1, 2, 3, 4]
    keep_prob = Fraction(75, 100)
    lines = []
    total = Fraction(0)
    for bit_index in range(3):
        prob_one = Fraction((values[0] >> bit_index) & 1)
        history = [f"{float(prob_one):.6f}".rstrip("0").rstrip(".") or "0"]
        for current in values[1:]:
            bit = (current >> bit_index) & 1
            if bit == 1:
                prob_one = prob_one + (1 - prob_one) * keep_prob
            else:
                prob_one = prob_one * keep_prob
            history.append(f"{float(prob_one):.6f}".rstrip("0").rstrip(".") or "0")
        contrib = prob_one * (1 << bit_index)
        total += contrib
        lines.append(
            f"bit {bit_index} (weight {1 << bit_index}): "
            f"{' -> '.join(history)}  contrib={float(contrib):.6f}"
        )
    lines.append(f"sum = {float(total):.6f}  rounded = {format_exact_two_decimals(total)}")
    return "\n".join(lines)


def verify_oracle_sanity():
    assert independent_oracle("0.25 4\n1 2 3 4\n") == "5.11"
    assert independent_oracle("0.00 2\n536870911 536870912\n") == "1073741823.00"
    assert independent_oracle("1.00 2\n536870911 536870912\n") == "0.00"
    assert independent_oracle("0.50 4\n1 0 0 0\n") == "0.12"
    assert independent_oracle("0.50 4\n3 0 0 0\n") == "0.38"
    assert independent_oracle("0.10 4\n5 0 0 0\n") == "3.64"
    assert independent_oracle("0.50 3\n1 0 0\n") == "0.25"
    assert independent_oracle("0.50 3\n0 0 1\n") == "0.50"


def build_suite():
    verify_oracle_sanity()
    suite = Suite(
        "PROBOR",
        independent_oracle,
        Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=1109,
        max_output_bytes=14,
    )

    suite.sample("0.25 4\n1 2 3 4\n")

    suite.add("02_tiny", "zero_n1", format_case(0, [0]))
    suite.add("02_tiny", "one_n1", format_case(50, [1]))
    suite.add("02_tiny", "max_n1_p1", format_case(100, [MAX_VALUE]))
    suite.add("02_tiny", "two_zeros", format_case(25, [0, 0]))
    suite.add("02_tiny", "two_ones", format_case(75, [1, 1]))
    suite.add("02_tiny", "one_zero_quarter", format_case(25, [1, 0]))
    suite.add("02_tiny", "zero_one_quarter", format_case(25, [0, 1]))

    suite.add("03_boundary", "p0_all_max", format_case(0, [MAX_VALUE] * 5))
    suite.add("03_boundary", "p1_all_max", format_case(100, [MAX_VALUE] * 5))
    suite.add("03_boundary", "p0_or_to_full30", format_case(0, [0, 536870911, 536870912]))
    suite.add("03_boundary", "p1_and_to_zero", format_case(100, [536870911, 536870912]))
    suite.add("03_boundary", "p001_two", format_case(1, [MAX_VALUE, 0]))
    suite.add("03_boundary", "p099_two", format_case(99, [0, MAX_VALUE]))
    suite.add("03_boundary", "n100_all_zero", format_case(50, [0] * MAX_N))
    suite.add("03_boundary", "high_bit_only", format_case(33, [1 << 29, 0, 1 << 29]))

    suite.add("04_structured", "equal_repeat", format_case(37, [123456789] * 25))
    suite.add("04_structured", "ascending_powers", format_case(40, [1 << i for i in range(30)]))
    suite.add("04_structured", "descending_powers", format_case(40, [1 << i for i in range(29, -1, -1)]))
    suite.add("04_structured", "alternating_0_1", format_case(50, [i & 1 for i in range(30)]))
    suite.add("04_structured", "alternating_masks", format_case(25, [0x15555555 if i % 2 == 0 else 0x2AAAAAAA for i in range(40)]))
    suite.add("04_structured", "prefix_zeros_then_max", format_case(60, [0] * 15 + [MAX_VALUE]))

    suite.add("05_adversarial", "alt_zero_max_p50", format_case(50, [MAX_VALUE if i % 2 == 0 else 0 for i in range(MAX_N)]))
    suite.add("05_adversarial", "alt_zero_max_p99", format_case(99, [MAX_VALUE if i % 2 == 0 else 0 for i in range(MAX_N)]))
    suite.add("05_adversarial", "alt_zero_max_p01", format_case(1, [MAX_VALUE if i % 2 == 0 else 0 for i in range(MAX_N)]))
    suite.add("05_adversarial", "single_lead_max_zeros", format_case(99, [MAX_VALUE] + [0] * (MAX_N - 1)))

    def make_random_case(rng, _per_seed):
        mode = rng.randrange(4)
        if mode == 0:
            drop_hundredths = rng.randint(0, 100)
            count = rng.randint(1, MAX_N)
            values = [rng.randint(0, MAX_VALUE) for _ in range(count)]
        elif mode == 1:
            drop_hundredths = rng.choice([1, 2, 5, 10, 25, 33, 50, 55, 67, 75, 90, 95, 98, 99])
            count = rng.randint(50, MAX_N)
            values = [rng.randint(0, MAX_VALUE) for _ in range(count)]
        elif mode == 2:
            drop_hundredths = rng.randint(1, 99)
            count = rng.randint(2, 20)
            values = [rng.randint(0, 255) for _ in range(count)]
        else:
            drop_hundredths = rng.randint(1, 99)
            count = rng.randint(10, MAX_N)
            values = [rng.choice([0, 1, 536870911, 536870912, MAX_VALUE, rng.randint(0, MAX_VALUE)]) for _ in range(count)]
        return format_case(drop_hundredths, values)

    suite.random_cases(make_random_case, seeds=36, per_seed=1)

    for first in range(4):
        for second in range(4):
            suite.add("07_exhaustive", f"pair_{first}_{second}", format_case(50, [first, second]))

    suite.add("08_max_input", "all_max_n100_p99", format_case(99, [MAX_VALUE] * MAX_N))
    suite.add("08_max_input", "all_max_n100_p01", format_case(1, [MAX_VALUE] * MAX_N))

    suite.add("09_max_output", "or_full_30_bits", format_case(0, [536870911, 536870912]))
    suite.add("09_max_output", "or_full_30_bits_n100", format_case(0, [536870911] * 50 + [536870912] * 50))

    suite.add("10_format", "extra_spaces", "  0.25    4   \n   1   2   3   4   \n")
    suite.add("10_format", "blank_lines", "\n0.25\n\n4\n\n1\n2\n3\n4\n\n")
    suite.add("10_format", "multiline_values", "0.50 5\n10 20\n30\n40 50\n")

    suite.add("11_state", "reset_all_bits", format_case(100, [536870911, 536870912, 536870911]))
    suite.add("11_state", "bit29_then_bit0", format_case(50, [1 << 29, 0, 1, 0, 1 << 29]))
    suite.add("11_state", "mixed_blocks", format_case(35, [0, 1023, 0, 1047552, 0, 535822336, 0, 536870912]))

    suite.add("12_numeric", "tiny_prob_decay", format_case(99, [1] + [0] * (MAX_N - 1)))
    suite.add("12_numeric", "near_one_decay", format_case(1, [1] + [0] * (MAX_N - 1)))
    suite.add("12_numeric", "full_30bit_p0", format_case(0, [MAX_VALUE, MAX_OR_VALUE - MAX_VALUE]))
    suite.add("12_numeric", "single_bit_high_max", format_case(50, [536870912, 536870912]))
    suite.add("12_numeric", "n100_max_p50", format_case(50, [MAX_VALUE] * MAX_N))

    suite.add("13_long_run", "n100_p17_cycle", format_case(17, [(i * 10000019) % (MAX_VALUE + 1) for i in range(MAX_N)]))
    suite.add("13_long_run", "n100_p73_cycle", format_case(73, [(i * 9999991 + 7) % (MAX_VALUE + 1) for i in range(MAX_N)]))
    suite.add("13_long_run", "n100_p83_rev", format_case(83, [MAX_VALUE - i * 10000000 for i in range(MAX_N)]))

    suite.add("14_extreme", "n100_p99_alt_split", format_case(99, [536870911 if i % 2 == 0 else 536870912 for i in range(MAX_N)]))
    suite.add("14_extreme", "n100_p01_alt_split", format_case(1, [536870911 if i % 2 == 0 else 536870912 for i in range(MAX_N)]))
    suite.add("14_extreme", "n100_p50_alt_split", format_case(50, [536870911 if i % 2 == 0 else 536870912 for i in range(MAX_N)]))

    envelope_cases = [
        ("no_trailing_nl", "0.25 4\n1 2 3 4"),
        ("crlf", "0.25 4\r\n1 2 3 4\r\n"),
        ("tabs_trailing_spaces", "0.25\t4   \n1\t2\t3\t4\t \n"),
        ("leading_zeros", "00.25 004\n0000000001 0002 003 0000000004\n"),
        ("crlf_no_final_nl", "0.50\t3\r\n001\t000\t000"),
    ]
    for label, text in envelope_cases:
        suite.add("15_envelope", label, text, expected=independent_oracle(text) + "\n", raw=True)

    suite.skip(
        "16_recursion",
        "Statement defines a fixed left-to-right fold over at most 100 integers; bit probabilities update iteratively with zero recursion.",
    )
    suite.skip(
        "17_memory",
        "Statement caps n at 100 and ai at 10^9 (30 bits), so total memory is bounded by 30 fixed-size big integers under 10 KB.",
    )

    suite.add("18_precision", "tie_0125_even", format_case(50, [1, 0, 0, 0]))
    suite.add("18_precision", "tie_0375_even", format_case(50, [3, 0, 0, 0]))
    suite.add("18_precision", "tie_0625_even", format_case(50, [5, 0, 0, 0]))
    suite.add("18_precision", "tie_3645_exact", format_case(10, [5, 0, 0, 0]))
    suite.add("18_precision", "tie_large_float_trap", format_case(55, [485402026, 211702685, 651200037]))
    suite.add("18_precision", "carry_round_999", format_case(1, [999, 0, 999]))
    suite.add("18_precision", "carry_round_to_10", format_case(1, [10, 0, 10]))
    suite.add("18_precision", "carry_round_full30", format_case(1, [536870911, 536870912, 536870911]))
    suite.add("18_precision", "long_chain_p99", format_case(99, [MAX_VALUE] * 50 + [0] * 50))
    suite.add("18_precision", "long_chain_p01", format_case(1, [0] * 50 + [MAX_VALUE] * 50))

    suite.skip(
        "19_collision",
        "Statement gives a plain list of at most 100 integers processed sequentially by bit position; the algorithm uses no hash table or keys.",
    )

    suite.add("20_heuristic_trap", "non_comm_fwd", format_case(50, [1, 0, 0]))
    suite.add("20_heuristic_trap", "non_comm_rev", format_case(50, [0, 0, 1]))
    suite.add("20_heuristic_trap", "p_vs_one_minus_p", format_case(30, [1, 0]))
    suite.add("20_heuristic_trap", "exceed_1e9_mask", format_case(0, [536870912, 536870911]))
    suite.add("20_heuristic_trap", "or_order_diff", format_case(20, [7, 0, 0, 7]))

    return suite


def main():
    if "--trace" in sys.argv:
        print(make_trace())
        return
    suite = build_suite()
    report = suite.write()
    print(
        f"PROBOR level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
