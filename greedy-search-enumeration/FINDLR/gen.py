#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in ROOT.parents:
    tools = candidate / "skills" / "spoj" / "tools"
    if (tools / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(tools))
        break
    if (candidate / "bin" / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate / "bin"))
        break
from spoj_hardcases import Suite

LARGEST_MODULUS = 2147483647
BIG_TERM = 1999999999
OTHER_BIG_TERM = 2000000001
MAX_CASES = 4000
MAX_ORDER = 50

SAMPLE = ("6\n1 16\n4 8\n1 10\n4 8\n2 64\n13 21 34 55\n"
          "2 27\n13 21 7 1\n3 1000000007\n32 16 8 4 2 1\n2 64\n13 21 34 56\n")
SAMPLE_OUTPUT = "0\n6\n25\n8\n500000004\n40\n"


def parse_cases(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    cases = []
    for _ in range(case_count):
        order = int(tokens[cursor])
        modulus = int(tokens[cursor + 1])
        cursor += 2
        terms = [int(value) for value in tokens[cursor:cursor + 2 * order]]
        cursor += 2 * order
        cases.append((order, modulus, terms))
    return cases


def break_sequence(order, modulus, terms):
    predictions = set()
    for coefficients in itertools.product(range(modulus), repeat=order):
        fits = True
        for equation in range(order, 2 * order):
            total = 0
            for index in range(order):
                total += coefficients[index] * terms[equation - 1 - index]
            if total % modulus != terms[equation] % modulus:
                fits = False
                break
        if fits:
            total = 0
            for index in range(order):
                total += coefficients[index] * terms[2 * order - 1 - index]
            predictions.add(total % modulus)
    return predictions


def oracle(text):
    answers = []
    for order, modulus, terms in parse_cases(text):
        if modulus ** order > 300000:
            raise ValueError("supply the expected output for large constructed cases")
        predictions = break_sequence(order, modulus, terms)
        if not predictions:
            raise ValueError("inconsistent case reached the oracle")
        answers.append(predictions.pop())
    return "\n".join(str(value) for value in answers) + ("\n" if answers else "")


def run_sequence(order, modulus, coefficients, initial, wanted):
    sequence = list(initial)
    active = [(index, coefficient) for index, coefficient in enumerate(coefficients) if coefficient]
    while len(sequence) < wanted:
        total = 0
        for index, coefficient in active:
            total += coefficient * sequence[-1 - index]
        sequence.append(total % modulus)
    return sequence


def build_case(order, modulus, coefficients, initial):
    sequence = run_sequence(order, modulus, coefficients, initial, 2 * order + 1)
    return order, modulus, sequence[:2 * order], sequence[2 * order]


def block_text(cases):
    rows = [str(len(cases))]
    for order, modulus, terms, _ in cases:
        rows.append(f"{order} {modulus}")
        rows.append(" ".join(str(value) for value in terms))
    return "\n".join(rows) + "\n"


def block_output(cases):
    return "".join(f"{case[3]}\n" for case in cases)


def standard_case(order, modulus, seed):
    rng = random.Random(seed)
    coefficients = [rng.randrange(modulus) for _ in range(order)] if modulus > 1 else [0] * order
    initial = [rng.randrange(modulus) for _ in range(order)] if modulus > 1 else [0] * order
    return build_case(order, modulus, coefficients, initial)


def sparse_case(order, modulus, seed, low=0):
    rng = random.Random(seed)
    coefficients = [0] * order
    coefficients[0] = 1
    if order > 1:
        coefficients[1] = 1
    span = max(modulus - low, 1)
    initial = [low + rng.randrange(span) for _ in range(order)] if modulus > 1 else [0] * order
    return build_case(order, modulus, coefficients, initial)


def constant_case(order, modulus, value):
    coefficients = [0] * order
    coefficients[0] = 1 % modulus if modulus > 1 else 0
    value %= modulus
    return order, modulus, [value] * (2 * order), value


def add_block(suite, category, label, cases, seed=""):
    suite.add(category, label, block_text(cases), seed=seed, expected=block_output(cases))


def add_list(suite, category, label, items):
    cases = [constant_case(order, modulus, value) for order, modulus, value in items]
    add_block(suite, category, label, cases)


def random_group(rng, count):
    moduli = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 18, 20, 24, 25, 27, 32,
              36, 49, 64, 81, 100, 121, 125, 128, 169, 243, 256, 625, 729, 1024,
              2048, 3125, 4096, 16384, 65536, 1073741824, 1162261467, 2147483647,
              1000000007, 999999937, 223092870, 901800900, 510510, 9699690]
    cases = []
    for _ in range(count):
        modulus = rng.choice(moduli)
        order = rng.randint(1, MAX_ORDER)
        cases.append(standard_case(order, modulus, rng.randrange(1 << 30)))
    return cases


def exhaustive_groups():
    settings = [(1, modulus) for modulus in (2, 3, 4, 5, 6, 8, 9, 10, 12, 16, 25, 27)]
    settings += [(2, modulus) for modulus in (2, 3, 4, 5)]
    settings += [(3, modulus) for modulus in (2, 3)]
    batch = []
    number = 0
    for order, modulus in settings:
        for terms in itertools.product(range(modulus), repeat=2 * order):
            predictions = break_sequence(order, modulus, list(terms))
            if len(predictions) != 1:
                continue
            batch.append((order, modulus, list(terms), predictions.pop()))
            if len(batch) == 200:
                yield f"b{number:03d}", block_text(batch)
                batch = []
                number += 1
    if batch:
        yield f"b{number:03d}", block_text(batch)


def spawn_suite():
    max_input_text = "4000\n" + ("50 2147483647\n" + " ".join([str(BIG_TERM)] * 100) + "\n") * MAX_CASES
    max_input_output = f"{BIG_TERM}\n" * MAX_CASES
    max_output_text = "4000\n" + ("1 2147483647\n" + f"{BIG_TERM} {BIG_TERM}" + "\n") * MAX_CASES
    max_output_output = f"{BIG_TERM}\n" * MAX_CASES
    suite = Suite("FINDLR", oracle, ROOT, level=2,
                  max_input_bytes=len(max_input_text.encode()),
                  max_output_bytes=len(max_output_output.encode()))

    suite.add("01_sample", "sample", SAMPLE, expected=SAMPLE_OUTPUT)

    tiny = [constant_case(1, 1, 0), constant_case(1, 2, 0), constant_case(1, 2, 1),
            constant_case(1, 3, 2), constant_case(2, 2, 1), constant_case(2, 3, 1),
            constant_case(50, 1, 0), constant_case(50, 2, 0), constant_case(1, 2147483647, 12345),
            build_case(1, 10, [3], [7]), build_case(2, 6, [1, 1], [0, 1])]
    add_block(suite, "02_tiny", "tiny", tiny)

    boundary = [constant_case(1, 2, 1), constant_case(1, 2, 0), constant_case(1, 3, 2),
                constant_case(1, 2147483647, 2147483646),
                constant_case(50, 2, 1), constant_case(50, 2147483647, 2147483646),
                constant_case(49, 2147483647, 1073741823),
                build_case(2, 4, [1, 2], [3, 1]), constant_case(2, 1073741824, 1073741823),
                constant_case(1, 65536, 65535), constant_case(1, 46337, 46336)]
    add_block(suite, "03_boundary", "boundary", boundary)

    structured = [constant_case(1, 2147483647, 5),
                  build_case(2, 2147483647, [1, 1], [0, 1]),
                  build_case(2, 2147483647, [2, 2147483646], [0, 1]),
                  build_case(3, 2147483647, [1, 1, 1], [1, 2, 4]),
                  build_case(2, 64, [0, 0], [3, 7]),
                  constant_case(50, 2147483647, 123456789),
                  build_case(2, 2147483647, [0, 2147483646], [1, 0]),
                  build_case(1, 2147483647, [1073741824], [3]),
                  build_case(4, 100, [0, 1, 0, 0], [1, 2, 3, 4]),
                  build_case(3, 12, [1, 2, 3], [5, 7, 11])]
    add_block(suite, "04_structured", "structured", structured)

    add_block(suite, "05_adversarial", "six_prime_powers",
              [standard_case(MAX_ORDER, 901800900, 8000 + index) for index in range(100)])
    add_block(suite, "05_adversarial", "nine_primes",
              [standard_case(MAX_ORDER, 223092870, 9000 + index) for index in range(250)])
    add_block(suite, "05_adversarial", "odd_prime",
              [standard_case(MAX_ORDER, 2147483647, 9500 + index) for index in range(200)])
    add_block(suite, "05_adversarial", "power_of_two",
              [sparse_case(MAX_ORDER, 1073741824, 9900 + index, low=1 << 29) for index in range(100)])

    for seed in range(32):
        group_rng = random.Random(20260000 + seed * 7919)
        add_block(suite, "06_random", f"s{seed:02d}", random_group(group_rng, 6), seed=seed)
    suite.exhaustive_cases(exhaustive_groups)

    suite.add("08_max_input", "full", max_input_text, expected=max_input_output)
    suite.add("09_max_output", "full", max_output_text, expected=max_output_output)

    suite.add("10_format", "extra_spaces", SAMPLE.replace(" ", "   "), expected=SAMPLE_OUTPUT)
    suite.add("10_format", "tabs", SAMPLE.replace(" ", "\t"), expected=SAMPLE_OUTPUT)
    suite.add("10_format", "crlf", SAMPLE.replace("\n", "\r\n"), expected=SAMPLE_OUTPUT)
    suite.add("10_format", "blank_lines", SAMPLE.replace("\n", "\n\n"), expected=SAMPLE_OUTPUT)
    suite.add("10_format", "trailing_spaces", SAMPLE.replace("\n", " \n"), expected=SAMPLE_OUTPUT)
    suite.add("10_format", "mixed", "6\n\n  1   16 \n 4 8\t\n1 10\n4 8\n2 64\n13 21 34 55\n"
              "2 27\n13 21 7 1\n3 1000000007\n32 16 8 4 2 1\n2 64\n13 21 34 56\n",
              expected=SAMPLE_OUTPUT)
    suite.add("10_format", "leading_blank", "\n\n" + SAMPLE, expected=SAMPLE_OUTPUT)

    repeat_cases = [build_case(1, 16, [2], [4]), build_case(2, 64, [14, 44], [13, 21]),
                    build_case(2, 27, [14, 4], [13, 21])] * 40
    add_block(suite, "11_state", "repeat", repeat_cases)
    mixture = ([constant_case(1, 2147483647, 987654321),
                build_case(2, 2147483647, [1, 1], [0, 1])] * 50)
    add_block(suite, "11_state", "alternate", mixture)
    add_block(suite, "11_state", "same_modulus",
              [standard_case(50, 901800900, 12000 + index) for index in range(10)])
    add_block(suite, "11_state", "increasing",
              [standard_case(min(50, 1 + index), 720720, 13000 + index) for index in range(50)])

    numeric = [constant_case(50, 2147483647, 2147483646),
               constant_case(50, 1073741824, 1073741823),
               constant_case(50, 1162261467, 1162261466),
               constant_case(1, 2147483647, 2147483645),
               build_case(2, 2147483647, [2147483646, 2147483646], [2147483646, 2147483645]),
               constant_case(50, 2, 1), constant_case(25, 2147117569, 2147117568),
               build_case(3, 999999937, [999999936, 999999935, 1], [999999934, 999999933, 999999932]),
               constant_case(50, 999999937, 999999936),
               build_case(4, 46337, [46336, 46335, 46334, 46333], [46332, 46331, 46330, 46329])]
    add_block(suite, "12_numeric", "extremes", numeric)
    add_block(suite, "12_numeric", "nine_factors",
              [standard_case(MAX_ORDER, 223092870, 15000 + index) for index in range(20)])

    add_block(suite, "13_long_run", "many_sparse",
              [sparse_case(MAX_ORDER, 2147483647, 16000 + index, low=1000000000)
               for index in range(MAX_CASES)])

    add_block(suite, "14_extreme", "combined_maxima",
              [constant_case(MAX_ORDER, 2147483647, OTHER_BIG_TERM)] * MAX_CASES)

    suite.add("15_envelope", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True,
              expected=SAMPLE_OUTPUT)
    suite.add("15_envelope", "crlf_only", SAMPLE.replace("\n", "\r\n").rstrip("\r\n"), raw=True,
              expected=SAMPLE_OUTPUT)
    suite.add("15_envelope", "tab_separated", SAMPLE.replace(" ", "\t").rstrip("\n"), raw=True,
              expected=SAMPLE_OUTPUT)
    suite.add("15_envelope", "leading_zeros",
              "1\n0000001 0000016\n0000000004 0000000008\n", raw=True, expected="0\n")
    suite.add("15_envelope", "single_line", "1 1 16 4 8\n", raw=True, expected="0\n")

    memory_cases = [sparse_case(MAX_ORDER, 2147483647, 17000 + index, low=1000000000)
                    for index in range(MAX_CASES)]
    add_block(suite, "17_memory", "largest_allocation", memory_cases)

    trap = [build_case(1, 4, [1], [2]), build_case(1, 8, [2], [4]),
            build_case(2, 9, [3, 3], [3, 6]), build_case(1, 16, [4], [8]),
            build_case(2, 4, [2, 2], [2, 2]), build_case(3, 8, [2, 2, 2], [4, 4, 4])]
    add_block(suite, "20_heuristic_trap", "non_invertible_pivots", trap)
    add_block(suite, "20_heuristic_trap", "constant_composite",
              [constant_case(order, modulus, modulus - 1)
               for order, modulus in [(2, 4), (3, 8), (5, 16), (7, 32), (11, 64), (13, 128)]])
    add_block(suite, "20_heuristic_trap", "zero_prefix",
              [build_case(2, 36, [0, 0], [0, 0]), build_case(3, 72, [0, 0, 0], [6, 12, 18]),
               build_case(2, 100, [0, 0], [50, 10])])

    suite.skip("16_recursion",
               "The statement gives 2K terms and evaluates a fixed order-K recurrence iteratively, "
               "so there is no recursive call depth to exercise.")
    suite.skip("18_precision",
               "Every stated value is a non-negative integer below M and the output is an exact "
               "residue, so the statement has no floating-point rounding boundary.")
    suite.skip("19_collision",
               "The statement uses only integer arrays indexed by position and no hash container, "
               "so adaptive hash collisions cannot be constructed.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


def main():
    constants = [(1, 16, 4), (1, 10, 4), (2, 64, 13), (2, 27, 13), (3, 1000000007, 32)]
    for order, modulus, value in constants:
        case = constant_case(order, modulus, value)
        assert case[0] == order and case[1] == modulus
    for order, modulus, terms in parse_cases(SAMPLE):
        if modulus ** order <= 300000:
            predictions = break_sequence(order, modulus, terms)
            assert len(predictions) == 1
    assert oracle("1\n1 16\n4 8\n") == "0\n"
    assert oracle("1\n1 4\n2 2\n") == "2\n"
    assert oracle("2\n1 4\n2 2\n1 2\n0 0\n") == "2\n0\n"
    assert oracle("1\n2 4\n2 2 2 2\n") == "2\n"
    assert constant_case(50, 1, 0)[3] == 0
    assert sparse_case(50, 2147483647, 1)[2][0] < 2147483647
    spawn_suite()


main()
