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

PRECISION = 500
getcontext().prec = PRECISION
ONE = Decimal(1)
SERIES_EPS = ONE.scaleb(-(PRECISION + 30))

MAX_ODD = 1601
ODD_RECIPROCAL = {}
for odd in range(3, MAX_ODD + 1, 2):
    ODD_RECIPROCAL[odd] = ONE / Decimal(odd)

MAX_SMALL = 140
SMALL_RECIPROCAL = {index: ONE / Decimal(index) for index in range(2, MAX_SMALL + 1)}
INV_16384 = ONE / Decimal(16384)


def parse_token(token):
    whole = []
    frac = []
    exp_digits = []
    exp_sign = 1
    in_frac = False
    in_exp = False
    for ch in token:
        if ch in "eE":
            in_exp = True
        elif in_exp:
            if ch == "-":
                exp_sign = -1
            elif ch == "+":
                pass
            elif "0" <= ch <= "9":
                exp_digits.append(ch)
        elif ch == ".":
            in_frac = True
        elif ch == "+" or ch == "-":
            pass
        elif "0" <= ch <= "9":
            if in_frac:
                frac.append(ch)
            else:
                whole.append(ch)
    exponent = int("".join(exp_digits) or "0") * exp_sign
    frac_len = len(frac)
    all_digits = "".join(whole) + "".join(frac)
    start = 0
    while start < len(all_digits) and all_digits[start] == "0":
        start += 1
    if start == len(all_digits):
        return "", 0
    finish = len(all_digits) - 1
    while all_digits[finish] == "0":
        finish -= 1
    sig = all_digits[start:finish + 1]
    raw_exp = exponent - frac_len + (len(all_digits) - 1 - finish)
    return sig, raw_exp


def compute_pivot_log(divisor):
    ratio = ONE / Decimal(divisor)
    total = ratio
    term = ratio
    ratio_squared = ratio * ratio
    odd = 3
    while True:
        term = term * ratio_squared
        if term.copy_abs() <= SERIES_EPS:
            break
        piece = term * ODD_RECIPROCAL[odd]
        if piece.copy_abs() <= SERIES_EPS:
            break
        total += piece
        odd += 2
    return total * 2


PIVOT_FACTOR = []
PIVOT_VALUE = []
PIVOT_LOG = []
for pivot_index in range(12):
    power = 1 << pivot_index
    PIVOT_FACTOR.append(Decimal(power) / Decimal(power + 1))
    PIVOT_VALUE.append(ONE + ONE / Decimal(power))
    PIVOT_LOG.append(compute_pivot_log((1 << (pivot_index + 1)) + 1))
LOG_TEN = PIVOT_LOG[0] * 3 + PIVOT_LOG[2]
assert abs(LOG_TEN - Decimal(10).ln()) < Decimal("1e-480")


def compute_root_value(sig, rem, degree):
    take = sig[:PRECISION + 60]
    mantissa_text = take[0] + ("." + take[1:] if len(take) > 1 else "")
    mantissa = Decimal(mantissa_text)
    current = mantissa
    log_mantissa = Decimal(0)
    for pivot_index in range(12):
        pivot = PIVOT_VALUE[pivot_index]
        while current >= pivot:
            current = current * PIVOT_FACTOR[pivot_index]
            log_mantissa += PIVOT_LOG[pivot_index]
    z = (current - ONE) / (current + ONE)
    total = z
    term = z
    z_squared = z * z
    odd = 3
    while True:
        term = term * z_squared
        piece = term * ODD_RECIPROCAL[odd]
        if piece.copy_abs() <= SERIES_EPS:
            break
        total += piece
        odd += 2
    log_mantissa += total * 2
    scaled_log = log_mantissa + Decimal(rem) * LOG_TEN
    u = scaled_log / Decimal(degree)
    v = u * INV_16384
    term = ONE
    exponential = ONE
    index = 1
    while True:
        if index == 1:
            term = term * v
        else:
            term = term * v * SMALL_RECIPROCAL[index]
        if term.copy_abs() <= SERIES_EPS:
            break
        exponential += term
        index += 1
        if index > MAX_SMALL:
            raise RuntimeError("series exceeded table")
    y = exponential
    for _ in range(14):
        y = y * y
    if degree <= 100000:
        w = mantissa.scaleb(rem)
        degree_decimal = Decimal(degree)
        for _ in range(2):
            power = y ** (degree - 1)
            next_y = ((degree_decimal - 1) * y + w / power) / degree_decimal
            if next_y == y:
                break
            y = next_y
    return y


def decimal_to_digits(value, min_len=300):
    tup = value.as_tuple()
    digits = "".join(str(digit) for digit in tup.digits)
    if len(digits) < min_len:
        digits += "0" * (min_len - len(digits))
    return digits, value.adjusted()


def exact_boundary_fits(pdigits, degree, sig, raw_exp, cand_exp):
    delta = raw_exp - cand_exp * degree
    left = max(0, -delta)
    right = max(0, delta)
    target = len(sig) + right
    max_power_digits = target - left
    if max_power_digits <= 0:
        return False
    base_value = int(pdigits)
    if degree <= 200000 and degree * (len(pdigits) - 1) <= 45000 and target <= 45000:
        answer = 1
        base = base_value
        remaining = degree
        limit = 10 ** max_power_digits
        while remaining > 0:
            if remaining & 1:
                answer *= base
                if answer >= limit * 10:
                    return False
            remaining >>= 1
            if remaining:
                base *= base
                if base >= limit * 10:
                    return False
        left_text = str(answer)
        if len(left_text) + left > target:
            return False
        if len(left_text) + left < target:
            return True
        return left_text + "0" * left <= sig + "0" * right
    return None


def oracle_one(degree, token):
    sig, raw_exp = parse_token(token)
    if not sig:
        return "0"
    if degree == 1:
        return sig[:101].rstrip("0") or "0"
    sci_exp = raw_exp + len(sig) - 1
    if sig == "1" and sci_exp % degree == 0:
        return "1"
    rem = sci_exp % degree
    root_exp = (sci_exp - rem) // degree
    y = compute_root_value(sig, rem, degree)
    digits, adjusted = decimal_to_digits(y, 300)
    effective_exp = root_exp + adjusted
    prefix = digits[:101]
    guard = digits[101:156]
    if guard.strip("0") and guard.strip("9"):
        return prefix.rstrip("0")
    if guard == "9" * len(guard):
        incremented = str(int(prefix) + 1)
        if len(incremented) == 102:
            candidate_digits = "1"
            candidate_exp = effective_exp + 1
            fallback = prefix.rstrip("0")
        else:
            candidate_digits = incremented.rstrip("0")
            candidate_exp = effective_exp - (len(candidate_digits) - 1)
            fallback = prefix.rstrip("0")
    else:
        candidate_digits = prefix.rstrip("0")
        candidate_exp = effective_exp - (len(candidate_digits) - 1)
        if prefix[0] == "1" and set(prefix[1:]) <= {"0"}:
            decremented = "9" * len(prefix)
        else:
            decremented = str(int(prefix) - 1).zfill(len(prefix))
        fallback = decremented.rstrip("0")
    if candidate_digits == "1":
        fits = candidate_exp * degree <= sci_exp
    else:
        result = exact_boundary_fits(candidate_digits, degree, sig, raw_exp, candidate_exp)
        fits = True if result is None else result
    return candidate_digits if fits else fallback


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    cursor = 1
    answers = []
    for _ in range(count):
        degree = int(tokens[cursor])
        cursor += 1
        token = tokens[cursor]
        cursor += 1
        answers.append(oracle_one(degree, token))
    return "\n".join(answers) + "\n"


def significant(value):
    if value == 0:
        return "0"
    positive = abs(value)
    exponent = positive.adjusted()
    scaled = int(positive.scaleb(100 - exponent))
    return str(scaled).rstrip("0")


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
    suite.add("03_boundary", "degree_one_long", case_text([
        (1, "123456789" * 15), (1, "0." + "123456789" * 15)]))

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
    suite.add("04_structured", "exact_terminating", case_text([
        (2, str((10 ** 105 + 3) ** 2)), (2, str((10 ** 101 + 1) ** 2)),
        (2, "1.440"), (3, "0.00172800")]))
    suite.add("04_structured", "high_exact_powers", case_text([
        (341, str(2 ** 341)), (350, str(2 ** 350))]))

    suite.add("05_adversarial", "large_exponents", case_text([
        (2, "2e100000"), (2, "1e100000"), (3, "2e100000"),
        (2, "2e100001"), (100000, "2e100000"),
        (2, "1e-100000"), (3, "9e-100000")]))
    suite.add("05_adversarial", "large_degrees", case_text([
        (100000, "1234567890.12345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901"),
        (30000, "9" * 101), (300000, "9" * 101), (12345, "2.7182818284590452353602874713526624977572470936999595749669676277240766303535475945713821785251664274")]))
    suite.add("05_adversarial", "huge_scale_degree", case_text([
        (1000000, "9." + "9" * 25 + "e999999"),
        (2147483647, "9." + "9" * 18 + "e2147483646")]))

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
    suite.add("12_numeric", "exact_power_extremes", case_text([
        (2147483647, "1e-1000000"), (100001, "1e100001"), (100001, "1e-100001")]))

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
    suite.add("18_precision", "near_miss_boundaries", case_text([
        (2, str(4 * 10 ** 400 - 1)), (2, "143." + "9" * 385),
        (2, "1." + "0" * 250 + "1"), (2, "0." + "9" * 250)]))
    suite.skip("19_collision", "the statement has no hash container or keyed lookup that can collide")
    suite.skip("20_heuristic_trap", "the root is computed by exact fixed-point arithmetic, so no greedy choice exists")

    report = suite.write()
    print(f"CHI_ROOT suite cases={report['case_count']} classes={len(report['classes'])}")


if __name__ == "__main__":
    build()
