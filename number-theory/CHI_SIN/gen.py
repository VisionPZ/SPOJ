#!/usr/bin/env python3
import random
import sys
from decimal import Decimal, getcontext, localcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

PRECISION = 380
getcontext().prec = PRECISION
PI_CACHE = None


def pi_value():
    global PI_CACHE
    if PI_CACHE is None:
        with localcontext() as ctx:
            ctx.prec = PRECISION + 40
            first = Decimal(1)
            second = Decimal(1) / Decimal(2).sqrt()
            term = Decimal(1) / 4
            factor = Decimal(1)
            for _ in range(12):
                average = (first + second) / 2
                second = (first * second).sqrt()
                term = term - factor * (first - average) ** 2
                first = average
                factor = factor * 2
            PI_CACHE = +((first + second) ** 2 / (4 * term))
    return PI_CACHE


def significant(value):
    if value == 0:
        return "0"
    positive = abs(value)
    exponent = positive.adjusted()
    scaled = int(positive.scaleb(100 - exponent))
    return str(scaled).rstrip("0")


def sine_value(value):
    circle = pi_value()
    reduced = value
    use_cosine = False
    if reduced > circle / 2:
        reduced = circle - reduced
    if reduced > circle / 4:
        reduced = circle / 2 - reduced
        use_cosine = True
    squared = reduced * reduced
    if use_cosine:
        term = Decimal(1)
        total = Decimal(1)
        for index in range(1, 400):
            term = term * squared / ((2 * index - 1) * (2 * index))
            if term == 0:
                break
            total = total + term if index % 2 == 0 else total - term
        return total
    term = reduced
    total = reduced
    for index in range(1, 400):
        term = term * squared / ((2 * index) * (2 * index + 1))
        if term == 0:
            break
        total = total + term if index % 2 == 0 else total - term
    return total


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    answers = []
    for index in range(count):
        answers.append(significant(sine_value(Decimal(tokens[index + 1]))))
    return "\n".join(answers) + "\n"


SAMPLE_INPUTS = ["0", "1.5707963267948966"]
SAMPLE_OUT = """0
99999999999999999999999999999999981507813299633318447401631655066443910339246693874482714867916134939
"""
assert oracle("2\n" + "\n".join(SAMPLE_INPUTS) + "\n") == SAMPLE_OUT
assert significant(sine_value(Decimal(1))) == "84147098480789650665250232163029899962256306079837106567275170999191040439123966894863974354305269585"
assert significant(sine_value(pi_value() / 2)) == "1"
assert significant(sine_value(Decimal(0))) == "0"

PI_TEXT = "3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679"


def case_text(values):
    return str(len(values)) + "\n" + "\n".join(values) + "\n"


def random_value(rng, digits):
    integer_part = rng.randint(0, 3)
    fraction = "".join(str(rng.randrange(10)) for _ in range(digits))
    token = str(integer_part) + "." + fraction
    if Decimal(token) >= pi_value():
        token = "3." + "141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117067"
    return token


def build_random_case(rng):
    values = []
    for _ in range(20):
        digits = rng.randint(1, 100)
        values.append(random_value(rng, digits))
    return case_text(values)


def build_max_case(seed, count):
    local = random.Random(seed)
    values = []
    for _ in range(count):
        values.append(random_value(local, 100))
    return case_text(values)


def build_near_half(seed, count):
    local = random.Random(seed)
    half = pi_value() / 2
    values = []
    for index in range(count):
        if index % 3 == 0:
            values.append(random_value(local, 100))
        elif index % 3 == 1:
            delta = Decimal(10) ** (-local.randint(90, 108))
            token = str(half + delta if index % 2 == 0 else half - delta)
            if Decimal(token) >= pi_value():
                token = str(half)
            values.append(token[:103])
        else:
            values.append("0." + "0" * local.randint(90, 99) + str(local.randint(1, 9)))
    return case_text(values)


def build_exhaustive():
    values = ["0"]
    for hundredths in range(1, 100):
        values.append(f"0.{hundredths:02d}")
    for tenths in range(0, 3):
        values.append(str(tenths))
        values.append(f"{tenths}.5")
    values.append("1.570796326794896619231321691639751442098584699687552910487472296153908203143104499314017412671058533")
    return [("small_decimals", case_text(values))]


def build():
    suite = Suite("CHI_SIN", oracle, ROOT, level=2,
                  max_input_bytes=155000, max_output_bytes=155000)
    suite.sample("2\n" + "\n".join(SAMPLE_INPUTS) + "\n")

    suite.add("02_tiny", "zero_and_tiny", case_text([
        "0", "0." + "0" * 99 + "1", "0." + "0" * 50 + "5", "1e-100"]))
    suite.add("02_tiny", "small_values", case_text(["0.1", "0.01", "0.001", "0.0001"]))
    suite.add("02_tiny", "single_value", case_text(["2"]))
    suite.add("02_tiny", "two_values", case_text(["0.25", "0.75"]))

    suite.add("03_boundary", "near_pi", case_text([
        "3." + "141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117067",
        "3.14", "3.14159", "2.99999999999999999999999999999999999999999999999999"]))
    suite.add("03_boundary", "max_digits", case_text([PI_TEXT, "1." + "9" * 100, "2." + "7" * 100]))

    suite.add("04_structured", "exact_quarter", case_text([
        "0.78539816339744830961566084581987572104929234984377645524373614807695410157155224965700870633552926699",
        "0.78539816339744830961566084581987572104929234984377645524373614807695410157155224965700870633552926700"]))
    suite.add("04_structured", "powers_of_ten", case_text([
        "1e-1", "1e-2", "1e-10", "1e-50", "1e-100", "2e-100"]))
    suite.add("04_structured", "symmetric", case_text(["0.5", "1.5", "2.5", "2.9", "3.0"]))

    suite.add("05_adversarial", "near_half_turn", build_near_half(11, 20))
    suite.add("05_adversarial", "tiny_arguments", case_text([
        "0." + "0" * 99 + "7", "0." + "0" * 98 + "35", "1e-99", "1e-100"]))

    suite.random_cases(lambda rng, count: build_random_case(rng), seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "fifteen_hundred_values", build_max_case(1, 1500))
    suite.add("09_max_output", "fifteen_hundred_sines", build_max_case(2, 1500))

    suite.add("10_format", "crlf_tabs", "3\r\n\r\n0\r\n1\r\n0.5\r\n")
    suite.add("10_format", "exponent_case", "3\n1E-2\n1e-2\n2.5E-1\n")
    suite.add("10_format", "blank_separators", "\n\n2\n\n0\n\n1\n\n")

    suite.add("11_state", "repeated_cases", case_text(["0.5", "0.5", "1", "0.5", "1"]))
    suite.add("11_state", "alternating_cases", case_text(["0.1", "1.1", "0.1", "2.1", "0.1"]))

    suite.add("12_numeric", "exact_endpoints", case_text([
        "0", "1.570796326794896619231321691639751442098584699687552910487472296153908203143104499314017412671058533",
        PI_TEXT]))
    suite.add("12_numeric", "ten_to_minus_hundred", case_text([
        "1e-100", "2e-100", "9e-100", "1e-99"]))
    suite.add("12_numeric", "third_quadrant", case_text(["2.0", "2.25", "2.75"]))

    suite.add("13_long_run", "fifteen_hundred_medium", build_max_case(3, 1500))
    suite.add("14_extreme", "combined_maxima", build_near_half(4, 1500))

    suite.add("15_envelope", "no_trailing_newline", "2\n0\n0.5", raw=True)
    suite.add("15_envelope", "tabs_crlf", "\t1\r\n\r\n0\t.5\r\n")
    suite.add("15_envelope", "leading_zeros", "1\n000.5000\n")

    suite.skip("16_recursion", "the input is a flat list of decimal values with no recursive structure")
    suite.add("17_memory", "fifteen_hundred_precision", build_max_case(5, 1500))
    suite.add("18_precision", "near_one_and_tiny", case_text([
        "1.5707963267948966", "1.5707963267948967", "1.5707963267948965",
        "0." + "0" * 99 + "1", "0." + "0" * 98 + "1"]))
    suite.skip("19_collision", "the statement has no hash container or keyed lookup that can collide")
    suite.skip("20_heuristic_trap", "the sine is computed by a convergent series with a fixed precision target, so no greedy choice exists")

    report = suite.write()
    print(f"CHI_SIN suite cases={report['case_count']} classes={len(report['classes'])}")


if __name__ == "__main__":
    build()
