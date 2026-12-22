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

CODE = "JZPCIR"
MODULUS = 1000000009
SAMPLE = "5\n5\n6\n7\n8\n9\n"
SAMPLE_ANSWERS = "12\n16\n23\n29\n41\n"
BASE_VALUES = [12, 16, 23, 29, 41, 56]
REDUCTION = [1, MODULUS - 1, 0, MODULUS - 1, 0, 2]
MAX_SECTORS = 10 ** 18
MAX_CASES = 1000
MAX_INPUT_BYTES = 20005
MAX_OUTPUT_BYTES = 11000


def brute_force(sector_count):
    total = 0
    visited = bytearray(sector_count)
    visited[0] = 1

    def walk(position, depth):
        nonlocal total
        if depth == sector_count:
            gap = position % sector_count
            if gap in (1, 2) or (sector_count - gap) in (1, 2):
                total += 1
            return
        for step in (-2, -1, 1, 2):
            target = (position + step) % sector_count
            if not visited[target]:
                visited[target] = 1
                walk(target, depth + 1)
                visited[target] = 0

    for step in (-2, -1, 1, 2):
        target = step % sector_count
        if target in (sector_count - 1, sector_count - 2):
            continue
        visited[target] = 1
        walk(target, 2)
        visited[target] = 0
    return total


def polynomial_multiply(left, right):
    product = [0] * (len(left) + len(right) - 1)
    for left_degree, left_value in enumerate(left):
        if left_value:
            for right_degree, right_value in enumerate(right):
                product[left_degree + right_degree] = (
                    product[left_degree + right_degree] + left_value * right_value
                ) % MODULUS
    for degree in range(len(product) - 1, len(REDUCTION) - 1, -1):
        coefficient = product[degree]
        if coefficient:
            offset = degree - len(REDUCTION)
            for target in range(len(REDUCTION)):
                product[offset + target] = (
                    product[offset + target] + coefficient * REDUCTION[target]
                ) % MODULUS
    return product[:len(REDUCTION)]


def kitamasa(sector_count):
    exponent = sector_count - 5
    result_poly = [1, 0, 0, 0, 0, 0]
    power_poly = [0, 1, 0, 0, 0, 0]
    while exponent > 0:
        if exponent & 1:
            result_poly = polynomial_multiply(result_poly, power_poly)
        power_poly = polynomial_multiply(power_poly, power_poly)
        exponent >>= 1
    return sum(coef * value for coef, value in zip(result_poly, BASE_VALUES)) % MODULUS


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    answers = []
    for index in range(count):
        answers.append(str(kitamasa(int(tokens[1 + index]))))
    return "\n".join(answers) + "\n"


def case_text(queries):
    return f"{len(queries)}\n" + "\n".join(str(query) for query in queries) + "\n"


def random_block(rng, per_seed):
    queries = []
    for _ in range(per_seed):
        style = rng.random()
        if style < 0.35:
            queries.append(rng.randint(5, 60))
        elif style < 0.7:
            queries.append(rng.randint(5, 10 ** 6))
        else:
            queries.append(rng.randint(5, MAX_SECTORS))
    return case_text(queries)


def exhaustive_inputs():
    for sectors in range(5, 45):
        yield f"n{sectors:02d}", case_text([sectors])


def max_digit_queries(count):
    rng = random.Random(521001)
    return [rng.randint(10 ** 17, MAX_SECTORS) for _ in range(count)]


def nine_digit_queries(count):
    rng = random.Random(777001)
    values = []
    while len(values) < count:
        candidate = rng.randint(10 ** 17, MAX_SECTORS)
        if len(str(kitamasa(candidate))) == 9:
            values.append(candidate)
    return values


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == SAMPLE_ANSWERS
    for sectors in range(5, 23):
        assert kitamasa(sectors) == brute_force(sectors), sectors
    assert kitamasa(31) == 140060
    assert kitamasa(1000) == 10160884505795785852474566751658464640561867468186061475692313880033317369851574300183138560953444985840241871578822795973482141651776467739205201305292998786502605346 % MODULUS

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_min", case_text([5, 5]))
    suite.add("02_tiny", "min_and_next", case_text([5, 6]))
    suite.add("02_tiny", "direct_boundary", case_text([10, 10]))
    suite.add("02_tiny", "ten_and_eleven", case_text([10, 11]))

    suite.add("03_boundary", "min_max", case_text([5, MAX_SECTORS]))
    suite.add("03_boundary", "max_minus_one", case_text([MAX_SECTORS - 1]))
    suite.add("03_boundary", "powers_of_two", case_text([2 ** 59 - 1, 2 ** 59, 2 ** 59 + 1, MAX_SECTORS - 1]))
    suite.add("03_boundary", "eleven_twelve", case_text([11, 12]))

    suite.add("04_structured", "ascending", case_text(list(range(100, 160))))
    suite.add("04_structured", "descending", case_text(list(range(159, 99, -1))))
    suite.add("04_structured", "all_equal", case_text([123456789] * 50))
    suite.add("04_structured", "alternating", case_text([5, MAX_SECTORS] * 25))
    suite.add("04_structured", "clustered", case_text([10 ** 9 + offset for offset in range(50)]))

    suite.add("05_adversarial", "max_alternating", case_text([MAX_SECTORS, MAX_SECTORS - 1] * 500))
    suite.add("05_adversarial", "dense_bits", case_text([(1 << 59) + (1 << 58) + (1 << 57) - 10] * 200))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "thousand_nineteen_digit", case_text(max_digit_queries(MAX_CASES)))
    suite.add("09_max_output", "thousand_nine_digit_answers", case_text(nine_digit_queries(MAX_CASES)))

    suite.add("10_format", "spaces", " 5 \n 5 \n 6 \n 7 \n 8 \n 9 \n")
    suite.add("10_format", "crlf", "5\r\n5\r\n6\r\n7\r\n8\r\n9\r\n")
    suite.add("10_format", "blank_lines", "\n5\n\n5\n\n6\n7\n\n8\n9\n\n")
    suite.add("10_format", "tabs", "5\n5\t6\t7\t8\t9\n")
    suite.add("10_format", "repeated", case_text([7] * 10))

    suite.add("11_state", "same_twice", case_text([42, 42]))
    suite.add("11_state", "mixed_blocks", case_text([42, 43, 42, 43, 42, 43]))
    suite.add("11_state", "max_repeated", case_text([MAX_SECTORS] * 100))

    suite.add("12_numeric", "max_and_neighbors", case_text([MAX_SECTORS - 2, MAX_SECTORS - 1, MAX_SECTORS]))
    suite.add("12_numeric", "sixty_bit_window", case_text([(1 << 59) - 10, (1 << 59) + 10, MAX_SECTORS]))
    suite.add("12_numeric", "modulus_edges", case_text([1000000000, 1000000009, 1000000018]))

    suite.add("13_long_run", "thousand_max", case_text([MAX_SECTORS] * MAX_CASES))

    suite.add("14_extreme", "combined_maxima", case_text([MAX_SECTORS - 1] * MAX_CASES))

    suite.add("15_envelope", "no_trailing_newline", "1\n5", raw=True)
    suite.add("15_envelope", "leading_zeros", "3\n0005\n0000000000000000010\n0000000000000000000000000000000042\n")
    suite.add("15_envelope", "trailing_spaces", "2\n5   \n10   \n")
    suite.add("15_envelope", "tabs_crlf", "2\r\n5\t\r\n10\r\n")
    suite.add("15_envelope", "blank_only_separators", "\n\n2\n\n\n5\n\n10\n\n")

    suite.skip("16_recursion",
               "the solution is an iterative matrix power; the statement defines no recursive input shape")
    suite.skip("17_memory",
               "memory is a fixed 6x6 matrix; the statement's n is an exponent, not an allocation size")
    suite.skip("18_precision",
               "all arithmetic is exact 64-bit integer modular; the statement has no floating point")
    suite.skip("19_collision",
               "the solution indexes fixed arrays and uses no hash container keyed by input")
    suite.skip("20_heuristic_trap",
               "the count comes from an exact linear recurrence; the statement has no greedy choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
