#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "100.00 6.00 1\n100.00 6.00 12\n1000.00 6.00 12\n0.00 0.00 0\n"
SAMPLE_ANSWER = (
    "Case 1. $100.00 at 6.00% APR compounded 1 times yields $106.00\n"
    "Case 2. $100.00 at 6.00% APR compounded 12 times yields $106.12\n"
    "Case 3. $1000.00 at 6.00% APR compounded 12 times yields $1061.63\n"
)
TERMINATOR = "0.00 0.00 0"


def money(token):
    whole, fraction = token.split(".")
    return int(whole) * 100 + int(fraction)


def oracle(text):
    tokens = text.split()
    position = 0
    number = 0
    lines = []
    while position + 2 < len(tokens):
        amount = money(tokens[position])
        rate = money(tokens[position + 1])
        compounds = int(tokens[position + 2])
        position += 3
        if amount == 0 and rate == 0 and compounds == 0:
            break
        initial = amount
        annual = rate
        for _ in range(compounds):
            amount += amount * rate // (10000 * compounds)
        number += 1
        lines.append(
            f"Case {number}. ${initial // 100}.{initial % 100:02d} at "
            f"{annual // 100}.{annual % 100:02d}% APR compounded {compounds} "
            f"times yields ${amount // 100}.{amount % 100:02d}")
    return "\n".join(lines) + "\n"


def document(lines):
    return "\n".join(lines) + "\n" + TERMINATOR + "\n"


def truncate_total(amount, rate, compounds):
    for _ in range(compounds):
        amount += amount * rate // (10000 * compounds)
    return amount


def rounded_total(amount, rate, compounds):
    for _ in range(compounds):
        amount += (amount * rate + (10000 * compounds) // 2) // (10000 * compounds)
    return amount


def near_miss(amount, rate, compounds):
    divisor = 10000 * compounds
    for _ in range(compounds):
        product = amount * rate
        if (product % divisor) * 1000 >= divisor * 999:
            return True
        amount += product // divisor
    return False


assert oracle(SAMPLE) == SAMPLE_ANSWER


def find_lines(criterion, wanted):
    found = []
    generator = random.Random(424242)
    while len(found) < wanted:
        amount = generator.randint(1, 10000000)
        rate = generator.randint(1, 9999)
        compounds = generator.randint(1, 365)
        if not criterion(amount, rate, compounds):
            continue
        line = f"{amount // 100}.{amount % 100:02d} " \
               f"{rate // 100}.{rate % 100:02d} {compounds}"
        if line not in found:
            found.append(line)
    return found


MAX_LINES = []
for index in range(8000):
    if index % 4 == 0:
        MAX_LINES.append("100000.00 99.99 365")
    elif index % 4 == 1:
        MAX_LINES.append("100000.00 50.00 365")
    elif index % 4 == 2:
        MAX_LINES.append("99999.99 99.99 365")
    else:
        MAX_LINES.append("12345.67 12.34 365")
MAX_INPUT = document(MAX_LINES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["100000.00 99.99 365"] * 8000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MKMONEY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["0.01 0.01 1"]),
    document(["0.01 0.01 365"]),
    document(["1.00 1.00 1"]),
    document(["0.02 0.02 2"]),
])
suite.add_many("03_boundary", [
    document(["0.01 0.01 2"]),
    document(["100000.00 99.99 365"]),
    document(["0.01 99.99 365"]),
    document(["100000.00 0.01 1"]),
])
suite.add_many("04_structured", [
    document([f"{value}.00 5.00 12" for value in (1, 10, 100, 1000, 10000)]),
    document([f"{value}.00 5.00 12" for value in (10000, 1000, 100, 10, 1)]),
    document([f"500.00 {rate}.00 12" for rate in (1, 2, 3, 4, 5)]),
    document(["1000.00 6.00 12"] * 6),
    document(["0.01 99.99 365", "100000.00 0.01 1"] * 3),
])
suite.add_many("05_adversarial", [
    document(["0.01 99.99 365"] * 8),
    document(["100000.00 99.99 365"] * 3),
    document(["100000.00 0.01 365"]),
    document(["1.00 99.99 365"] * 5),
])


def random_line(generator):
    dollars = generator.randint(0, 100000)
    cents = generator.randint(0, 99)
    if dollars == 0 and cents == 0:
        cents = 1
    rate = generator.randint(1, 9999)
    compounds = generator.randint(1, 365)
    return f"{dollars}.{cents:02d} {rate // 100}.{rate % 100:02d} {compounds}"


suite.random_cases(lambda generator, count: document(
    [random_line(generator) for _ in range(count)]), seeds=32, per_seed=4)


def exhaustive_blocks():
    lines = []
    for dollars, cents in ((0, 1), (1, 0), (2, 50)):
        for rate in (1, 100):
            for compounds in (1, 2):
                lines.append(
                    f"{dollars}.{cents:02d} {rate // 100}.{rate % 100:02d} "
                    f"{compounds}")
    for index in range(0, len(lines), 6):
        yield f"g{index:03d}", document(lines[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "eight_thousand_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_maximum", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 100.00   6.00   12 \n0.00 0.00 0\n",
    "100.00 6.00 12\r\n1000.00 6.00 12\r\n0.00 0.00 0\r\n",
    "100.00\t6.00\t12\n0.00 0.00 0\n",
])
suite.add_many("11_state", [
    document(["7.77 7.77 7"] * 3),
    document(["7.77 7.77 7", "100.00 6.00 12", "7.77 7.77 7"]),
])
suite.add_many("12_numeric", [
    document(["99999.99 99.99 365"]),
    document(["100000.00 99.98 365"]),
    document(["100000.00 99.99 364"]),
])
suite.add("13_long_run", "maximum_rate", document(["12345.67 89.01 365"] * 2000))
suite.add("14_extreme", "combined_maxima",
          document(["100000.00 99.99 365", "0.01 0.01 365"]))
suite.add("15_envelope", "no_final_newline", "100.00 6.00 12\n0.00 0.00 0",
          raw=True)
suite.add("15_envelope", "leading_zeros",
          "000100.00 006.00 012\n000000.00 000.00 000\n")
suite.add("15_envelope", "trailing_spaces",
          "100.00 6.00 12   \n0.00 0.00 0   \n")
suite.add("15_envelope", "tabs_crlf",
          "100.00\t6.00\t12\r\n0.00 0.00 0\r\n", raw=True)
suite.add("18_precision", "near_miss_cents", document(find_lines(near_miss, 3)))
suite.add("20_heuristic_trap", "rounding_traps", document(find_lines(
    lambda amount, rate, compounds:
        rounded_total(amount, rate, compounds) !=
        truncate_total(amount, rate, compounds), 3)))
suite.skip("16_recursion", "one flat loop over compounding periods, no recursion")
suite.skip("17_memory", "a few 64-bit scalars hold the whole state, no allocation")
suite.skip("19_collision", "plain integer arithmetic with no hashing or keyed containers")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
