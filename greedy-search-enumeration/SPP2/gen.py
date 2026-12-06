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

MODULUS = 1000000007
MAX_ORDER = 100


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        target = int(tokens[position])
        initial_count = int(tokens[position + 1])
        special_count = int(tokens[position + 2])
        position += 3
        initial = [int(tokens[position + index]) % MODULUS
                   for index in range(initial_count)]
        position += initial_count
        order = int(tokens[position])
        position += 1
        coefficients = [int(tokens[position + index]) % MODULUS
                        for index in range(order)]
        position += order
        specials = []
        for _ in range(special_count):
            index = int(tokens[position])
            special_order = int(tokens[position + 1])
            position += 2
            special_coefficients = [int(tokens[position + offset]) % MODULUS
                                    for offset in range(special_order)]
            position += special_order
            specials.append((index, special_coefficients))
        cases.append((target, initial_count, initial, order, coefficients,
                      specials))
    return cases


def direct_case(case):
    target, initial_count, initial, order, coefficients, specials = case
    values = [0] * (max(target, initial_count) + 1)
    for index in range(1, initial_count + 1):
        values[index] = initial[index - 1]
    overrides = {index: coefficients for index, coefficients in specials}
    for index in range(initial_count + 1, target + 1):
        if index in overrides:
            coefficients_now = overrides[index]
            total = 0
            for offset, coefficient in enumerate(coefficients_now, 1):
                total += coefficient * values[index - offset]
        else:
            total = 0
            for offset, coefficient in enumerate(coefficients, 1):
                total += coefficient * values[index - offset]
        values[index] = total % MODULUS
    return values[target]


def matrix_multiply(left, right):
    size = len(left)
    right_columns = list(zip(*right))
    return [[sum(a * b for a, b in zip(row, column)) % MODULUS
             for column in right_columns] for row in left]


def matrix_power(matrix, exponent):
    size = len(matrix)
    result = [[1 if row == column else 0 for column in range(size)]
              for row in range(size)]
    base = matrix
    while exponent:
        if exponent & 1:
            result = matrix_multiply(result, base)
        exponent >>= 1
        if exponent:
            base = matrix_multiply(base, base)
    return result


def transition_matrix(order, coefficients, window):
    matrix = [[0] * window for _ in range(window)]
    for row in range(window - 1):
        matrix[row][row + 1] = 1
    for offset in range(1, order + 1):
        matrix[window - 1][window - offset] = coefficients[offset - 1]
    return matrix


def apply_matrix(matrix, state):
    return [sum(value * state[column] for column, value in enumerate(row))
            % MODULUS for row in matrix]


def apply_normal(state, coefficients):
    total = 0
    window = len(state)
    for offset, coefficient in enumerate(coefficients, 1):
        total += coefficient * state[window - offset]
    return state[1:] + [total % MODULUS]


def apply_special(state, special_coefficients):
    total = 0
    window = len(state)
    for offset, coefficient in enumerate(special_coefficients, 1):
        total += coefficient * state[window - offset]
    return state[1:] + [total % MODULUS]


def advanced_case(case):
    target, initial_count, initial, order, coefficients, specials = case
    if target <= initial_count:
        return initial[target - 1]
    max_special_order = max((len(coefficients_now)
                             for idx, coefficients_now in specials
                             if idx <= target), default=0)
    window = max(1, order, max_special_order)
    prefix_limit = min(target, max(initial_count, window))
    overrides = {idx: coeffs for idx, coeffs in specials}
    prefix = [0] + list(initial)
    for idx in range(initial_count + 1, prefix_limit + 1):
        if idx in overrides:
            total = sum(c * prefix[idx - off]
                        for off, c in enumerate(overrides[idx], 1))
        else:
            total = sum(c * prefix[idx - off]
                        for off, c in enumerate(coefficients, 1)
                        if idx - off >= 1)
        prefix.append(total % MODULUS)
    if prefix_limit == target:
        return prefix[target]
    state = prefix[prefix_limit - window + 1:prefix_limit + 1]
    current = prefix_limit
    for index, special_coefficients in sorted(specials):
        if index <= current:
            continue
        if index > target:
            break
        gap = index - 1 - current
        if gap:
            if gap <= 2 * window:
                for _ in range(gap):
                    state = apply_normal(state, coefficients)
            else:
                matrix = transition_matrix(order, coefficients, window)
                powered = matrix_power(matrix, gap)
                state = apply_matrix(powered, state)
        state = apply_special(state, special_coefficients)
        current = index
    gap = target - current
    if gap:
        if gap <= 2 * window:
            for _ in range(gap):
                state = apply_normal(state, coefficients)
        else:
            matrix = transition_matrix(order, coefficients, window)
            powered = matrix_power(matrix, gap)
            state = apply_matrix(powered, state)
    return state[-1]


def oracle(text):
    lines = []
    for case_index, case in enumerate(parse(text), 1):
        answer = advanced_case(case)
        if answer is None:
            answer = direct_case(case)
        lines.append(f"Case {case_index}: {answer}")
    return "\n".join(lines) + "\n" if lines else ""


def render(cases):
    pieces = []
    for target, initial_count, initial, order, coefficients, specials in cases:
        pieces.append(f"{target} {initial_count} {len(specials)}\n")
        pieces.append(" ".join(str(value) for value in initial) + "\n")
        pieces.append(str(order) + " " +
                      " ".join(str(value) for value in coefficients) + "\n")
        for index, special_coefficients in specials:
            pieces.append(str(index) + " " + str(len(special_coefficients)) +
                          " " + " ".join(str(value) for value in special_coefficients) +
                          "\n")
    return "".join(pieces)


SAMPLE = """7 5 0
1 1 2 3 5
2 1 1
10 5 1
1 1 2 3 5
2 1 1
10 2 1 2
"""
SAMPLE_OUT = """Case 1: 13
Case 2: 76
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("10 2 0\n1 1\n2 1 1\n") == "Case 1: 55\n"
assert oracle("10 2 1\n1 1\n2 1 1\n5 1 3\n") == "Case 1: 87\n"
assert oracle("6 3 0\n1 2 4\n3 1 1 1\n") == "Case 1: 24\n"
assert oracle("8 5 1\n1 1 2 3 5\n2 1 1\n6 5 1 1 1 1 1\n") == "Case 1: 29\n"
assert oracle("15 5 2\n1 1 2 3 5\n2 1 1\n10 2 1 2\n11 5 1 1 1 1 1\n") == "Case 1: 988\n"
assert oracle("10 3 1\n1 2 3\n0\n7 3 1 1 1\n") == "Case 1: 0\n"
assert oracle("10 3 1\n1 2 3\n2 1 1\n6 0\n") == "Case 1: 24\n"

check_rng = random.Random(20261204)
for _ in range(200):
    initial_count = check_rng.randint(2, 6)
    order = check_rng.randint(1, initial_count)
    initial = [check_rng.randrange(0, 5) for _ in range(initial_count)]
    coefficients = [check_rng.randrange(0, 4) for _ in range(order)]
    if not any(coefficients):
        coefficients[0] = 1
    target = check_rng.randint(initial_count + 1, 300)
    specials = []
    for index in check_rng.sample(range(initial_count + 1, target + 1),
                                  check_rng.randint(0, 3)):
        special_order = check_rng.randint(1, initial_count)
        special_coefficients = [check_rng.randrange(0, 4)
                                for _ in range(special_order)]
        if not any(special_coefficients):
            special_coefficients[0] = 1
        specials.append((index, special_coefficients))
    case = (target, initial_count, initial, order, coefficients, specials)
    assert advanced_case(case) == direct_case(case), case

suite = Suite("SPP2", oracle, ROOT, level=2,
              max_input_bytes=900000, max_output_bytes=150000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([(2, 1, [2], 1, [1], [])]),
    render([(3, 1, [3], 1, [1], [])]),
    render([(2, 1, [0], 1, [0], [])]),
    render([(3, 2, [1, 2], 1, [1], [])]),
    render([(4, 2, [1, 2], 1, [1], [(3, [2])])]),
    render([(5, 2, [2, 3], 2, [1, 1], [])]),
    render([(5, 3, [1, 2, 3], 1, [1], [])]),
    render([(6, 3, [1, 2, 3], 2, [1, 1], [(5, [1])])]),
])

suite.add_many("03_boundary", [
    render([(1000000000, 1, [1], 1, [1], [])]),
    render([(1000000000, 2, [1, 2], 2, [1, 1], [])]),
    render([(101, 100, list(range(1, 101)), 100, [1] * 100, [])]),
    render([(1000000000, 1, [0], 1, [0], [])]),
    render([(1000000000, 2, [1, 1], 1, [1], [(1000000000, [1])])]),
    render([(1000000000, 2, [1, 1], 1, [1], [(500000000, [1])])]),
    render([(1000000000, 2, [1, 1], 1, [1], [(999999999, [1])])]),
])

suite.add_many("04_structured", [
    render([(1000000000, 2, [2, 1], 2, [1, 1], [])]),
    render([(1000000000, 3, [1, 1, 2], 2, [1, 1], [])]),
    render([(1000000000, 4, [1, 1, 1, 1], 4, [1, 1, 1, 1], [])]),
    render([(1000000000, 5, [1, 2, 3, 4, 5], 5, [1, 1, 1, 1, 1], [])]),
    render([(1000000000, 5, [5, 4, 3, 2, 1], 5, [1, 2, 3, 4, 5], [])]),
    render([(1000000000, 3, [1, 2, 4], 3, [0, 0, 1], [])]),
    render([(1000000000, 3, [1, 2, 4], 3, [1, 0, 0], [])]),
    render([(1000000000, 3, [1, 2, 4], 3, [0, 1, 0], [])]),
])

suite.add_many("05_adversarial", [
    render([(1000000000, 5, [1, 1, 2, 3, 5], 2, [1, 1],
             [(index, [1, 1]) for index in range(100, 201, 10)])]),
    render([(1000000000, 5, [1, 1, 2, 3, 5], 2, [1, 1],
             [(index, [1, 1, 1, 1, 1]) for index in range(100, 201, 10)])]),
    render([(1000000000, 10, list(range(1, 11)), 5, [1, 1, 1, 1, 1],
             [(index, [1] * 10) for index in range(1000, 10001, 1000)])]),
    render([(1000000000, 5, [1, 1, 2, 3, 5], 2, [1, 1],
             [(999999999, [1, 1])])]),
    render([(1000000000, 5, [1, 1, 2, 3, 5], 2, [1, 1],
             [(6, [1]), (7, [1]), (8, [1]), (9, [1])])]),
    render([(1000000000, 5, [1, 1, 2, 3, 5], 2, [1, 1],
             [(6, [1, 2, 3, 4, 5]), (7, [1, 1, 1, 1, 1, 1])])]),
    render([(1000000000, 5, [1, 1, 2, 3, 5], 2, [1, 1],
             [(10, [1, 2]), (11, [1, 1, 1, 1, 1]), (12, [2, 1, 1, 1, 1, 1])])]),
    render([(1000000000, 3, [1, 2, 3], 0, [], [(5, [1, 1, 1])])]),
    render([(1000000000, 3, [1, 2, 3], 2, [1, 1], [(6, [])])]),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        initial_count = rng.randint(2, 8)
        order = rng.randint(1, min(initial_count, 5))
        initial = [rng.randrange(0, 10) for _ in range(initial_count)]
        coefficients = [rng.randrange(0, 4) for _ in range(order)]
        if not any(coefficients):
            coefficients[0] = 1
        target = rng.randint(initial_count + 1, 5000)
        specials = []
        for index in rng.sample(range(initial_count + 1, target + 1),
                                rng.randint(0, 4)):
            special_order = rng.randint(0, min(10, index - 1))
            special_coefficients = [rng.randrange(0, 4)
                                    for _ in range(special_order)]
            specials.append((index, special_coefficients))
        cases.append((target, initial_count, initial, order, coefficients,
                      specials))
    return render(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_cases():
    import itertools
    for initial_count in (1, 2, 3):
        for order in range(1, initial_count + 1):
            for coefficients in itertools.product((0, 1), repeat=order):
                if not any(coefficients):
                    continue
                for target in (initial_count + 1, initial_count + 2):
                    for special in (False, True):
                        specials = []
                        if special:
                            specials = [(initial_count + 1,
                                         list(coefficients))]
                        initial = [1] * initial_count
                        yield (f"m{initial_count}_t{order}_n{target}_" +
                               ''.join(map(str, coefficients)) +
                               ('_s' if special else ''),
                               render([(target, initial_count, initial, order,
                                        list(coefficients), specials)]))


suite.exhaustive_cases(exhaustive_cases)

max_cases = []
for case_index in range(1000):
    target = 1000000000
    initial = [1, 1]
    coefficients = [1, 1]
    specials = [(3 + offset, [1, 1]) for offset in range(100)]
    max_cases.append((target, 2, initial, 2, coefficients, specials))
suite.add("08_max_input", "thousand_cases_many_specials", render(max_cases))

output_cases = []
for case_index in range(11000):
    output_cases.append((2, 1, [1], 1, [1], []))
suite.add("09_max_output", "eleven_thousand_answers", render(output_cases))

suite.add_many("10_format", [
    "7 5 0\r\n1 1 2 3 5\r\n2 1 1\r\n10 5 1\r\n1 1 2 3 5\r\n2 1 1\r\n10 2 1 2\r\n",
    " 7  5  0 \n 1 1 2 3 5 \n 2 1 1 \n 10 5 1 \n 1 1 2 3 5 \n 2 1 1 \n 10 2 1 2 \n",
    "7\t5\t0\n1\t1\t2\t3\t5\n2\t1\t1\n10\t5\t1\n1\t1\t2\t3\t5\n2\t1\t1\n10\t2\t1\t2\n",
    "\n7 5 0\n\n1 1 2 3 5\n\n2 1 1\n\n10 5 1\n\n1 1 2 3 5\n\n2 1 1\n\n10 2 1 2\n\n",
])

suite.add_many("11_state", [
    render([(7, 5, [1, 1, 2, 3, 5], 2, [1, 1], [])] * 5),
    render([(10, 5, [1, 1, 2, 3, 5], 2, [1, 1], [(10, [1, 2])])] * 5),
    render([(100, 3, [1, 2, 4], 3, [1, 1, 1], [])] * 5),
    render([(50, 2, [1, 1], 1, [1], [(10, [2]), (20, [3])])] * 5),
])

suite.add_many("12_numeric", [
    render([(1000000000, 2, [1000000006, 1000000006], 2,
             [1000000006, 1000000006], [])]),
    render([(1000000000, 2, [1, 1], 1, [1000000006], [])]),
    render([(1000000000, 2, [1, 1], 1, [1000000007], [])]),
    render([(1000000000, 2, [1, 1], 1, [0], [])]),
    render([(1000000000, 2, [1, 1], 1, [1], [(999999999, [1000000006])])]),
])

long_cases = []
for case_index in range(100):
    target = 1000000000
    initial = [1, 1, 2]
    coefficients = [1, 1, 1]
    specials = [(4 + offset, [1, 1, 1]) for offset in range(100)]
    long_cases.append((target, 3, initial, 3, coefficients, specials))
suite.add("13_long_run", "hundred_cases_many_specials", render(long_cases))

extreme_case = (200, 100, list(range(1, 101)), 100, [1] * 100,
                [(100 + offset, [1] * 100) for offset in range(1, 101)])
suite.add("14_extreme", "max_order_and_specials", render([extreme_case]))

suite.add("15_envelope", "no_final_newline",
          "7 5 0\n1 1 2 3 5\n2 1 1\n10 5 1\n1 1 2 3 5\n2 1 1\n10 2 1 2",
          raw=True)
suite.add("15_envelope", "tabs",
          "7\t5\t0\n1\t1\t2\t3\t5\n2\t1\t1\n", raw=True)
suite.add("15_envelope", "crlf",
          "7 5 0\r\n1 1 2 3 5\r\n2 1 1\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0007 0005 0000\n0001 0001 0002 0003 0005\n0002 0001 0001\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n7 5 0\n\n1 1 2 3 5\n\n2 1 1\n\n", raw=True)

suite.add("17_memory", "max_order_large_target",
          render([(1000000000, 100, list(range(1, 101)), 100, [1] * 100,
                   [])]))

suite.skip("16_recursion", "Polynomial exponentiation and state shifting are iterative loops; the statement defines no recursive depth.")
suite.skip("18_precision", "Every value and coefficient is an integer residue modulo a fixed prime; the statement has no floating-point quantity.")
suite.skip("19_collision", "Coefficients live in fixed-size arrays indexed by polynomial degree; the statement has no hash container.")
suite.skip("20_heuristic_trap", "The recurrence and its override positions fix every term exactly; the statement offers no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
