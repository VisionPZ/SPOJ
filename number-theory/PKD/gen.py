#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "PKD"
SAMPLE = "1.15\n4.56316411\n4.56316\n3.67\n3.66\n-1.00\n"
MAX_INPUT_BYTES = 22006
MAX_OUTPUT_BYTES = 42000
TERMINATOR = "-1.00"
MAX_DECIMALS = 8


def parse_number(token):
    negative = token.startswith("-")
    if negative:
        token = token[1:]
    if "." in token:
        integer_text, fraction_text = token.split(".")
    else:
        integer_text, fraction_text = token, ""
    fraction_scale = 10 ** len(fraction_text)
    value = int(integer_text or "0") * fraction_scale
    if fraction_text:
        value += int(fraction_text)
    return negative, value, fraction_scale


def continued_fraction(value):
    terms = []
    while value.denominator != 1:
        whole = value.numerator // value.denominator
        terms.append(whole)
        value = 1 / (value - whole)
    terms.append(value.numerator)
    return terms


def simplest_fraction(lower, upper):
    if lower.denominator == 1:
        return lower
    terms = continued_fraction(lower)
    prevprev_num, prev_num = 0, 1
    prevprev_den, prev_den = 1, 0
    for term in terms:
        if term >= 1:
            def value(step):
                return Fraction(prevprev_num + step * prev_num,
                                prevprev_den + step * prev_den)
            increasing = value(1) < value(term)
            found_step = None
            low, high = 1, term
            while low <= high:
                middle = (low + high) // 2
                if increasing:
                    ok = value(middle) >= lower
                else:
                    ok = value(middle) < upper
                if ok:
                    found_step = middle
                    high = middle - 1
                else:
                    low = middle + 1
            if found_step is not None:
                candidate = value(found_step)
                if lower <= candidate < upper:
                    return candidate
        next_num = term * prev_num + prevprev_num
        next_den = term * prev_den + prevprev_den
        prevprev_num, prev_num = prev_num, next_num
        prevprev_den, prev_den = prev_den, next_den
    raise AssertionError("no fraction found in interval")


def interval_of(value_text):
    negative, value, scale = parse_number(value_text)
    assert not negative
    return Fraction(2 * value - 1, 2 * scale), Fraction(2 * value + 1, 2 * scale)


def answer_for_value(value_text):
    lower, upper = interval_of(value_text)
    return simplest_fraction(lower, upper).denominator


def is_strictly_interior(value_text):
    _, value, _ = parse_number(value_text)
    lower, upper = interval_of(value_text)
    best = simplest_fraction(lower, upper)
    if best == lower and value % 2 == 1:
        return False
    if upper.denominator < best.denominator:
        return False
    return True


def clean(values):
    kept = [value for value in values if is_strictly_interior(value)]
    assert kept
    return kept


def brute_denominator(value_text):
    _, value, scale = parse_number(value_text)
    lower_num, lower_den = 2 * value - 1, 2 * scale
    upper_num = lower_num + 2
    denominator = 1
    while True:
        if -((-lower_num * denominator) // lower_den) < -((-upper_num * denominator) // lower_den):
            return denominator
        denominator += 1


def oracle(text):
    lines = []
    serial = 0
    for token in text.split():
        if token.startswith("-"):
            break
        serial += 1
        lines.append(f"Case {serial}: {answer_for_value(token)}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def format_value(value, decimals):
    scale = 10 ** decimals
    return f"{value // scale}.{value % scale:0{decimals}d}"


def case_text(values):
    return "\n".join(values) + "\n" + TERMINATOR + "\n"


def random_value(rng, min_decimals=1, max_decimals=MAX_DECIMALS):
    decimals = rng.randint(min_decimals, max_decimals)
    scale = 10 ** decimals
    return format_value(rng.randint(scale, 5 * scale), decimals)


def fibonacci_until(limit):
    sequence = [1, 1]
    while sequence[-1] < limit:
        sequence.append(sequence[-1] + sequence[-2])
    return sequence


FIBONACCI = fibonacci_until(10 ** 9)


def ratio_value(base, index, decimals=MAX_DECIMALS):
    scale = 10 ** decimals
    fraction = FIBONACCI[index - 1] * scale // FIBONACCI[index]
    value = base * scale + fraction
    value = min(value, 5 * scale)
    value = max(value, scale)
    return format_value(value, decimals)


def near_five_value(index, decimals=MAX_DECIMALS):
    scale = 10 ** decimals
    value = 5 * scale - scale // FIBONACCI[index]
    value = max(value, 4 * scale + 1)
    return format_value(value, decimals)


def build_pool():
    pool = []
    for index in range(5, len(FIBONACCI) - 1):
        for base in (1, 2, 3, 4):
            text = ratio_value(base, index)
            if is_strictly_interior(text):
                pool.append(text)
    for index in range(20, len(FIBONACCI)):
        text = near_five_value(index)
        if is_strictly_interior(text):
            pool.append(text)
    return pool


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == ("Case 1: 13\nCase 2: 847\nCase 3: 190\n"
                              "Case 4: 3\nCase 5: 29\n")
    rng = random.Random(12345)
    for _ in range(4000):
        text = random_value(rng, 1, 4)
        if is_strictly_interior(text):
            assert answer_for_value(text) == brute_denominator(text), text
    for value_text in ("1.0", "5.0", "1.5", "2.5", "3.5", "4.5",
                       "1.00000000", "5.00000000", "4.99999999"):
        assert answer_for_value(value_text) == brute_denominator(value_text), value_text

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_text(["1.0"]),
        case_text(["5.0"]),
        case_text(["1.5"]),
        case_text(["1.0", "5.0"]),
        TERMINATOR + "\n",
    ])

    suite.add_many("03_boundary", [
        case_text(clean(["1.00000000"])),
        case_text(clean(["5.00000000"])),
        case_text(clean(["1.00000001"])),
        case_text(clean(["4.99999999"])),
        case_text(clean(["1.00000000", "5.00000000", "1.00000001", "4.99999999"])),
        case_text(clean(["1.0", "5.0", "1.0000000", "5.0000000"])),
    ])

    suite.add_many("04_structured", [
        case_text(clean([format_value(v, 2) for v in range(100, 501, 25)])),
        case_text(clean([format_value(v, 2) for v in range(500, 99, -25)])),
        case_text(clean(["2.25"] * 40)),
        case_text(clean(["1.5", "2.5", "3.5", "4.5"] * 10)),
        case_text(clean(["1.1", "1.1", "2.2", "2.2", "3.3", "3.3", "4.4", "4.4"] * 5)),
        case_text(clean([format_value(v, 1) for v in list(range(10, 51, 2)) + list(range(11, 51, 2))])),
    ])

    adversarial = ["2.00000001", "1.00000001", "4.99999999", "3.00000001",
                   "2.99999999", "1.61803398", "2.61803398", "3.61803398",
                   "4.61803398", "1.61803399", "2.61803399"]
    for offset in (2, 4, 6, 8):
        index = len(FIBONACCI) - offset
        adversarial.append(ratio_value(3, index))
        adversarial.append(near_five_value(index))
    suite.add_many("05_adversarial", [
        case_text(clean(["2.00000001"] * 50)),
        case_text(clean(adversarial)),
        case_text(clean([near_five_value(index) for index in range(len(FIBONACCI) - 20, len(FIBONACCI))])),
    ])

    def random_block(block_rng, per_seed):
        values = []
        while len(values) < per_seed:
            text = random_value(block_rng)
            if is_strictly_interior(text):
                values.append(text)
        return case_text(values)

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        ("one_decimal", case_text(clean([format_value(v, 1) for v in range(10, 51)]))),
        ("two_decimals", case_text(clean([format_value(v, 2) for v in range(100, 501)]))),
        ("three_decimals_low", case_text(clean([format_value(v, 3) for v in range(1000, 1200)]))),
    ])

    max_input_values = []
    rng = random.Random(777)
    while len(max_input_values) < 2000:
        text = random_value(rng, MAX_DECIMALS, MAX_DECIMALS)
        if is_strictly_interior(text):
            max_input_values.append(text)
    suite.add("08_max_input", "full", case_text(max_input_values))

    pool = build_pool()
    large_pool = [text for text in pool if answer_for_value(text) >= 5 * 10 ** 7]
    assert large_pool, "no large-answer values in the pool"
    hard_cycle = [large_pool[index % len(large_pool)] for index in range(2000)]
    suite.add("09_max_output", "full", case_text(hard_cycle))

    suite.add_many("10_format", [
        " 1.15 \n4.56316\n-1.00\n",
        "\n1.15\n\n4.56316\n\n-1.00\n\n",
        "1.15\r\n4.56316\r\n-1.00\r\n",
        "\t1.15\t\n\t4.56316\n-1.00\n",
        "1.15 4.56316 3.67 -1.00\n",
        "1.15\n4.56316\n1.15\n-1.00\n",
    ])

    suite.add_many("11_state", [
        case_text(["3.67"] * 200),
        case_text(["3.67", "3.66"] * 100),
        case_text(["4.56316411", "3.67", "1.15", "3.67", "1.15"] * 20),
        case_text(["1.5", "2.5", "3.5", "4.5", "5.0"] * 20),
    ])

    suite.add_many("12_numeric", [
        case_text(clean(["1.00000000", "5.00000000", "1.00000001", "4.99999999",
                         "2.50000000", "3.50000000", "2.00000000", "4.00000000"])),
        case_text(clean(["1.005", "2.675", "3.125", "4.375", "1.015", "2.685"])),
        case_text(clean([ratio_value(4, index) for index in range(len(FIBONACCI) - 12, len(FIBONACCI) - 2)])),
        case_text(clean(["2.00000001", "2.00000000", "1.99999999", "1.99999998"])),
    ])

    long_run_values = [pool[(index * 7 + 3) % len(pool)] for index in range(2000)]
    suite.add("13_long_run", "two_thousand_hard", case_text(long_run_values))

    extreme_values = []
    for index in range(2000):
        if index % 3 == 0:
            extreme_values.append(near_five_value(12 + index % 30))
        elif index % 3 == 1:
            extreme_values.append(ratio_value(4, 12 + index % 30))
        else:
            extreme_values.append(format_value(5 * 10 ** 8 - 1 - index, 8))
    suite.add("14_extreme", "combined", case_text(clean(extreme_values)))

    suite.add("15_envelope", "no_trailing_newline",
              "1.15\n4.56316\n-1.00", raw=True)
    suite.add("15_envelope", "leading_zeros", "0001.15\n00004.56316\n-01.00\n")
    suite.add("15_envelope", "crlf_tabs", "1.15\r\n\t4.56316\r\n-1.00\r\n")
    suite.add("15_envelope", "trailing_spaces", "1.15   \n4.56316\t\n-1.00 \n")
    suite.add("15_envelope", "blank_separators", "\n\n1.15\n\n\n4.56316\n\n-1.00\n\n")
    suite.add("15_envelope", "trailing_zeros", "1.15000000\n4.56316000\n-1.00\n")

    suite.add("17_memory", "max_buffer",
              case_text([hard_cycle[index] for index in range(1999)] + ["1.15"]))

    suite.skip("16_recursion",
               "the Stern-Brocot search is an iterative loop over integer bounds; the statement has no recursion")
    suite.add("18_precision", "rounding_edges",
              case_text(clean(["1.005", "2.675", "3.125", "4.375", "1.00000001",
                               "4.99999999", "4.56316411", "4.56316412", "4.56316410"])))
    suite.add("18_precision", "long_chain",
              case_text(clean([format_value(456316411 + delta, 8) for delta in range(-40, 40, 4)])))
    suite.skip("19_collision",
               "the solution keeps no hash container, only two integer fraction bounds, so key collisions cannot occur")
    suite.skip("20_heuristic_trap",
               "the Stern-Brocot search is exact and always returns the minimum denominator; there is no greedy choice to trap")

    for case in suite.cases:
        for token in case["text"].split():
            if token.startswith("-"):
                break
            if not is_strictly_interior(token):
                raise AssertionError(f"ambiguous rounding boundary in {case['name']}: {token}")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds, "
          f"max input {report['max_input_bytes']}B, max output {report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
