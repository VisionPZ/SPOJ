#!/usr/bin/env python3
import random
import sys
from decimal import Decimal, getcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

PRECISION = 380
getcontext().prec = PRECISION


def significant(value):
    if value == 0:
        return "0"
    positive = abs(value)
    exponent = positive.adjusted()
    scaled = int(positive.scaleb(100 - exponent))
    return str(scaled).rstrip("0")


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    cursor = 1
    answers = []
    for _ in range(count):
        degree = int(tokens[cursor])
        cursor += 1
        argument = Decimal(tokens[cursor])
        cursor += 1
        root = argument ** (Decimal(1) / Decimal(degree)) if argument > 0 else Decimal(0)
        nearest = int(root.to_integral_value())
        if nearest > 0 and Decimal(nearest) ** degree == argument:
            root = Decimal(nearest)
        answers.append(significant(root))
    return "\n".join(answers) + "\n"


SAMPLE_INPUTS = [
    "3 2",
    "4 16",
    "2 5",
    "2 3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679",
]
SAMPLE_OUT = """12599210498948731647672106072782283505702514647015079800819751121552996765139594837293965624362550941
2
22360679774997896964091736687312762354406183596115257242708972454105209256378048994144144083787822749
17724538509055160272981674833411451827975494561223871282138077898529112845910321813749506567385446653
"""
assert oracle("4\n" + "\n".join(SAMPLE_INPUTS) + "\n") == SAMPLE_OUT
assert oracle("2\n4 16\n3 27\n") == "2\n3\n"
assert significant(Decimal(2) ** (Decimal(1) / Decimal(2))).startswith("14142135623730950488016887242")


def case_text(pairs):
    return str(len(pairs)) + "\n" + "\n".join(f"{degree} {value}" for degree, value in pairs) + "\n"


def decimal_text(integer_part, fraction_digits):
    return str(integer_part) + "." + fraction_digits


def random_value(rng, digit_count):
    integer_digits = rng.randint(1, min(9, digit_count))
    integer_part = rng.randint(1, 10 ** integer_digits - 1)
    remaining = digit_count - len(str(integer_part))
    fraction = "".join(str(rng.randrange(10)) for _ in range(max(0, remaining)))
    return str(integer_part) + ("." + fraction if fraction else "")


def build_random_case(rng):
    pairs = []
    for _ in range(20):
        degree = rng.choice([2, 3, 4, 5, 7, 10, 100, 1000, rng.randint(1, 100000)])
        digits = rng.randint(1, 101)
        if rng.random() < 0.25:
            pairs.append((degree, f"{rng.randint(1, 10 ** 9)}e{rng.choice([-100, -10, -1, 1, 10, 100, 1000])}"))
        else:
            pairs.append((degree, random_value(rng, digits)))
    return case_text(pairs)


def build_max_case(rng, start_seed):
    local = random.Random(start_seed)
    pairs = []
    for _ in range(2000):
        degree = local.choice([2, 3, 5, 7, 10, 100, 257, 1000, local.randint(2, 100000)])
        pairs.append((degree, random_value(local, 101)))
    return case_text(pairs)


def build_exhaustive():
    pairs = []
    for value in range(0, 31):
        for degree in range(1, 6):
            pairs.append((degree, str(value)))
    return [("small_integers", case_text(pairs))]


def build():
    suite = Suite("CHI_ROOT", oracle, ROOT, level=2,
                  max_input_bytes=230000, max_output_bytes=205000)
    suite.sample("4\n" + "\n".join(SAMPLE_INPUTS) + "\n")

    suite.add("02_tiny", "one_one", case_text([(1, "1"), (2, "1"), (3, "1"), (7, "1")]))
    suite.add("02_tiny", "zero_values", case_text([(1, "0"), (2, "0"), (100, "0"), (2000000000, "0")]))

    suite.add("03_boundary", "max_degree", case_text([
        (2147483647, "1"), (2147483647, "1.00000000000000000000000000000000000001"),
        (2, "1e-100"), (2, "1e100"), (1, "9" * 101)]))
    suite.add("03_boundary", "max_value", case_text([
        (2, "9" * 101), (3, "9" * 101), (100, "9" * 101), (2147483647, "9" * 101)]))

    suite.add("04_structured", "exact_powers", case_text([
        (2, str(2 ** 100)), (3, str(3 ** 50)), (10, str(10 ** 50)),
        (100, str(10 ** 50)), (2, str(12345 ** 2)), (5, str(99 ** 5))]))
    suite.add("04_structured", "powers_of_ten", case_text([
        (2, "1e100"), (2, "1e101"), (3, "1e100"), (3, "1e101"),
        (7, "1e100"), (1000, "1e100000")]))
    suite.add("04_structured", "duplicate_pairs", case_text([
        (2, "2"), (2, "2"), (3, "3"), (3, "3"), (10, "10"), (10, "10")]))
    suite.add("04_structured", "near_one", case_text([
        (2, "1.00000000000000000000000000000000000000000000000001"),
        (100000, "1.00000000000000000000000000000000000000000000001"),
        (2147483647, "1.5")]))

    suite.add("05_adversarial", "large_exponents", case_text([
        (2, "2e100000"), (2, "1e100000"), (3, "2e100000"),
        (2, "2e100001"), (100000, "2e100000"),
        (2, "1e-100000"), (3, "9e-100000")]))
    suite.add("05_adversarial", "large_degrees", case_text([
        (100000, "1234567890.12345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901"),
        (30000, "9" * 101), (300000, "9" * 101), (12345, "2.7182818284590452353602874713526624977572470936999595749669676277240766303535475945713821785251664274")]))

    suite.random_cases(lambda rng, count: build_random_case(rng), seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "two_thousand_values", build_max_case(random.Random(1), 1))
    suite.add("09_max_output", "two_thousand_roots", build_max_case(random.Random(2), 2))

    suite.add("10_format", "crlf_tabs", "3\r\n\r\n2\t2\r\n4\t16\r\n3 27\r\n")
    suite.add("10_format", "upper_exponent", "2\n002 1.5E3\n2\t1.5e-3\n")
    suite.add("10_format", "blank_separators", "\n\n2\n\n2 5\n\n2 7\n\n")

    suite.add("11_state", "repeated_cases", case_text([(2, "5"), (2, "5"), (3, "7"), (2, "5")]))
    suite.add("11_state", "mixed_cases", case_text([(2, "2"), (4, "16"), (2, "2"), (3, "27")]))

    suite.add("12_numeric", "exact_large_powers", case_text([
        (2, str(2 ** 200)), (3, str(2 ** 150)), (4, str(2 ** 100)),
        (1, str(10 ** 100)), (1, "0." + "0" * 99 + "1")]))
    suite.add("12_numeric", "tiny_and_huge", case_text([
        (2, "1e-100"), (2, "1e100"), (3, "1e-99"), (3, "1e99"), (1000, "1e-1000")]))

    suite.add("13_long_run", "two_thousand_medium", build_max_case(random.Random(3), 3))
    suite.add("14_extreme", "combined_maxima", case_text(
        [(2, "2e100000")] * 100 + [(2147483647, "9" * 101)] * 100 +
        [(degree, random_value(random.Random(index), 101)) for index, degree in
         ((index, [2, 3, 5, 7, 10, 100][index % 6]) for index in range(1800))]))

    suite.add("15_envelope", "no_trailing_newline", "2\n2 5\n3 7", raw=True)
    suite.add("15_envelope", "tabs_crlf", "\t1\r\n\r\n2\t5\r\n")
    suite.add("15_envelope", "leading_zeros", "1\n0002 0005\n")

    suite.skip("16_recursion", "the input is a flat list of degree and value pairs with no recursive structure")
    suite.add("17_memory", "two_thousand_large", build_max_case(random.Random(4), 4))
    suite.add("18_precision", "half_way", case_text([
        (2, "2.25"), (2, "6.25"), (4, "16.0001"), (4, "15.9999")]))
    suite.add("18_precision", "truncation_edges", case_text([
        (2, "2"), (2, "3"), (2, str(2 ** 200)),
        (3, str(2 ** 150)), (10, "1.0000000000000000000000000000000000000000000000000001"),
        (2, "1.9999999999999999999999999999999999999999999999999999")]))
    suite.skip("19_collision", "the statement has no hash container or keyed lookup that can collide")
    suite.skip("20_heuristic_trap", "the root is computed by exact fixed-point arithmetic, so no greedy choice exists")

    report = suite.write()
    print(f"CHI_ROOT suite cases={report['case_count']} classes={len(report['classes'])}")


if __name__ == "__main__":
    build()
