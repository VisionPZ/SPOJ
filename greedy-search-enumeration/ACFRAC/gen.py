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

VALUE_BOUND = 10**20
MAX_CASES = 999


def terms_for(numerator, denominator):
    value = Fraction(numerator, denominator)
    terms = []
    while value.denominator != 1:
        quotient = value.numerator // value.denominator
        terms.append(quotient)
        value = Fraction(value.denominator,
                         value.numerator - quotient * value.denominator)
    terms.append(value.numerator - 1)
    return terms


def draw(numerator, denominator):
    terms = terms_for(numerator, denominator)
    count = len(terms)
    width = 3 * count + 1 + sum(len(str(term)) for term in terms)
    height = 2 * count + 1
    grid = [bytearray(b"." * width) for _ in range(height)]
    column = 0
    for index, term in enumerate(terms):
        row = 2 * index + 1
        for digit in str(term).encode("ascii"):
            grid[row][column] = digit
            column += 1
        grid[row][column] = 46
        grid[row][column + 1] = 43
        grid[row][column + 2] = 46
        column += 3
        for dash in range(column, width):
            grid[row][dash] = 45
        marker = (column + width - 1) // 2
        grid[row - 1][marker] = 49
    grid[height - 1][width - 1] = 49
    return "\n".join(bytes(line).decode("ascii") for line in grid)


def first_digits(text):
    start = 0
    while start < len(text) and not text[start].isdigit():
        start += 1
    stop = start
    while stop < len(text) and text[stop].isdigit():
        stop += 1
    return int(text[start:stop]) if stop > start else 0


def restore(coefficients):
    value = Fraction(coefficients[-1] + 1, 1)
    for coefficient in reversed(coefficients[:-1]):
        value = Fraction(coefficient, 1) + Fraction(1, 1) / value
    return value.numerator, value.denominator


def oracle(text):
    tokens = text.split()
    answers = []
    index = 0
    case_number = 0
    while index < len(tokens):
        kind = tokens[index]
        index += 1
        if kind == "C":
            break
        if kind == "A":
            numerator = first_digits(tokens[index])
            denominator = first_digits(tokens[index + 1])
            index += 2
            case_number += 1
            answers.append(f"Case {case_number}:")
            answers.append(draw(numerator, denominator))
        elif kind == "B":
            coefficients = []
            art_index = 0
            while index < len(tokens) and tokens[index] not in ("A", "B", "C"):
                if art_index % 2 == 1:
                    coefficients.append(first_digits(tokens[index]))
                art_index += 1
                index += 1
            case_number += 1
            answers.append(f"Case {case_number}:")
            numerator, denominator = restore(coefficients)
            answers.append(f"{numerator} {denominator}")
    return "\n".join(answers) + "\n"


SAMPLE_INPUT = (
    "A\n75 34\nB\n"
    "..........1......\n"
    "2.+.-------------\n"
    "............1....\n"
    "....4.+.---------\n"
    "..............1..\n"
    "........1.+.-----\n"
    "................1\n"
    "............5.+.-\n"
    "................1\n"
    "C\n"
)
SAMPLE_OUTPUT = (
    "Case 1:\n"
    "..........1......\n"
    "2.+.-------------\n"
    "............1....\n"
    "....4.+.---------\n"
    "..............1..\n"
    "........1.+.-----\n"
    "................1\n"
    "............5.+.-\n"
    "................1\n"
    "Case 2:\n75 34\n"
)

assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert terms_for(75, 34) == [2, 4, 1, 5]
assert oracle("A\n30 10\nC\n") == "Case 1:\n....1\n2.+.-\n....1\n"
assert first_digits("....4.+.-----") == 4
assert oracle("B\n" + draw(75, 34) + "\nC\n") == "Case 1:\n75 34\n"
assert oracle("B\n" + draw(13, 12) + "\nC\n") == "Case 1:\n13 12\n"


def a_case(numerator, denominator):
    return f"A\n{numerator} {denominator}\n"


def b_case(numerator, denominator):
    return "B\n" + draw(numerator, denominator) + "\n"


def document(chunks):
    return "".join(chunks) + "C\n"


def fibonacci_pair(term_count):
    previous, current = 1, 1
    for _ in range(term_count):
        previous, current = current, previous + current
    return current, previous


def coprime_large(rng):
    while True:
        numerator = rng.randint(10**19, VALUE_BOUND - 1)
        denominator = rng.randint(1, numerator - 1)
        if Fraction(numerator, denominator).denominator != 1:
            return numerator, denominator


MAX_OUTPUT_CHUNKS = []
rng_max = random.Random(90210)
for _ in range(MAX_CASES):
    numerator, denominator = coprime_large(rng_max)
    MAX_OUTPUT_CHUNKS.append(a_case(numerator, denominator))
MAX_OUTPUT_TEXT = document(MAX_OUTPUT_CHUNKS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_TEXT)

MAX_INPUT_CHUNKS = []
for index in range(120):
    numerator, denominator = fibonacci_pair(88 + (index % 5))
    MAX_INPUT_CHUNKS.append(b_case(numerator, denominator))
MAX_INPUT_TEXT = document(MAX_INPUT_CHUNKS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT_TEXT)

suite = Suite("ACFRAC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_INPUT)

suite.add_many("02_tiny", [
    document([a_case(1, 2)]),
    document([a_case(2, 1)]),
    document([a_case(1, 3)]),
    document([a_case(3, 1)]),
    document([b_case(1, 2)]),
    document([b_case(2, 1)]),
    document([a_case(2, 4)]),
    document([a_case(6, 3)]),
])

suite.add_many("03_boundary", [
    document([a_case(VALUE_BOUND - 1, 1)]),
    document([a_case(VALUE_BOUND - 1, VALUE_BOUND - 2)]),
    document([a_case(1, VALUE_BOUND - 1)]),
    document([a_case(10**19, 10**19 - 1)]),
    document([b_case(VALUE_BOUND - 1, VALUE_BOUND - 2)]),
    document([b_case(1, VALUE_BOUND - 1)]),
    document([a_case(2**64, 2**64 - 1)]),
    document([a_case(2**64 - 1, 2**63)]),
])

structured = [a_case(7, 3), a_case(3, 7), b_case(7, 3), b_case(3, 7),
              a_case(100, 99), a_case(99, 100)]
suite.add_many("04_structured", [
    document(structured),
    document(structured * 30),
    document([a_case(5, 3)] * 120),
    document([b_case(5, 3)] * 120),
    document([a_case(index + 2, index + 1) for index in range(150)]),
    document([a_case(index + 1, index + 2) for index in range(150)]),
])

adversarial = []
for term_count in (40, 60, 80, 90):
    numerator, denominator = fibonacci_pair(term_count)
    adversarial.append(a_case(numerator, denominator))
    adversarial.append(b_case(numerator, denominator))
suite.add("05_adversarial", "fibonacci", document(adversarial))
suite.add("05_adversarial", "wide_terms",
          document([a_case(10**19 + 7, 1), a_case(10**18 + 1, 10**17 + 3),
                    b_case(10**19 + 7, 1)]))


def random_block(generator, count):
    chunks = []
    for _ in range(count):
        roll = generator.random()
        if roll < 0.6:
            numerator = generator.randint(1, 10**4)
            denominator = generator.randint(1, 10**4)
        elif roll < 0.9:
            numerator = generator.randint(1, 10**9)
            denominator = generator.randint(1, 10**9)
        else:
            numerator = generator.randint(1, VALUE_BOUND - 1)
            denominator = generator.randint(1, VALUE_BOUND - 1)
        if numerator == denominator:
            denominator += 1
        if generator.random() < 0.5:
            chunks.append(a_case(numerator, denominator))
        else:
            chunks.append(b_case(numerator, denominator))
    return document(chunks)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    pairs = [(p, q) for p in range(1, 7) for q in range(1, 7) if p != q]
    for start in range(0, len(pairs), 10):
        group = pairs[start:start + 10]
        yield f"a{start:02d}", document([a_case(p, q) for p, q in group])
    for start in range(0, len(pairs), 10):
        group = pairs[start:start + 10]
        yield f"b{start:02d}", document([b_case(p, q) for p, q in group])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "bulk_pictures", MAX_INPUT_TEXT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_pictures", MAX_OUTPUT_TEXT,
          expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    SAMPLE_INPUT.replace("\n", "\r\n"),
    document([a_case(13, 12), b_case(13, 12)]).replace("\n", "\r\n"),
    "A\n  75   34  \nC\n",
    "\n\nA\n\n75 34\n\nB\n" + draw(75, 34) + "\n\nC\n",
    document([a_case(7, 3), a_case(7, 3), b_case(7, 3), b_case(7, 3)]),
])

suite.add_many("11_state", [
    document([a_case(75, 34), b_case(75, 34)] * 60),
    document([a_case(1, 2), a_case(2, 1), b_case(1, 2), b_case(2, 1)] * 50),
    document([a_case(10**19 + 7, 10**18 + 3)] * 80),
    document([b_case(7, 3), a_case(7, 3), b_case(3, 7), a_case(3, 7)] * 40),
])

suite.add_many("12_numeric", [
    document([a_case(2**63 - 1, 2**62), a_case(2**63, 2**63 - 1),
              a_case(2**64 - 1, 2**64 - 2)]),
    document([b_case(2**63 - 1, 2**62), b_case(2**64 - 1, 2**64 - 2)]),
    document([a_case(99999999999999999999, 99999999999999999997)]),
    document([a_case(10**19 + 7, 10**19 + 3), a_case(10**19 + 3, 10**19 + 7)]),
    document([a_case(65536, 65535), a_case(4294967296, 4294967295)]),
])

long_run_numerator, long_run_denominator = fibonacci_pair(30)
suite.add("13_long_run", "repeat_max",
          document([a_case(long_run_numerator, long_run_denominator)] * MAX_CASES))
suite.add("13_long_run", "repeat_reverse",
          document([b_case(long_run_numerator, long_run_denominator)] * MAX_CASES))

extreme_chunks = []
for index in range(MAX_CASES):
    numerator, denominator = fibonacci_pair(20 + (index % 3))
    if index % 2 == 0:
        extreme_chunks.append(a_case(numerator, denominator))
    else:
        extreme_chunks.append(b_case(numerator, denominator))
suite.add("14_extreme", "combined", document(extreme_chunks))

suite.add("15_envelope", "no_final_newline", SAMPLE_INPUT.rstrip("\n"), raw=True)
suite.add("15_envelope", "no_c_newline", "A\n75 34\nB\n" + draw(75, 34), raw=True)
suite.add("15_envelope", "leading_zeros", "A\n0075 0034\nC\n")
suite.add("15_envelope", "tabs_crlf",
          "A\r\n\t75\t34\r\nB\r\n" + draw(75, 34).replace("\n", "\r\n") + "\r\nC\r\n",
          raw=True)
suite.add("15_envelope", "trailing_spaces",
          "A\n75 34   \nB\n" + "\n".join(line + "  " for line in draw(75, 34).splitlines()) + "\nC\n")

suite.skip("16_recursion",
           "the fraction conversion is an iterative Euclidean walk and reverse fold with no recursive structure")
suite.add("17_memory", "single_largest_picture",
          document([b_case(*fibonacci_pair(93))]))
suite.skip("18_precision",
           "every input and output value is an exact integer and the statement uses no floating point")
suite.skip("19_collision",
           "the parser and big number routines use sequences and direct indexing with no hash container")
suite.add_many("20_heuristic_trap", [
    document([a_case(10**19 + 7, 10**18 + 3), a_case(99999999999999999999, 99999999999999999998)]),
    document([a_case(3, 7), a_case(2, 4), a_case(1000000007, 999999937)]),
    document([b_case(10**19 + 7, 10**18 + 3), b_case(3, 7)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes, "
      f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B")
