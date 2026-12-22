#!/usr/bin/env python3
import itertools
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

CODE = "IITD5"
SAMPLE = "2\n1\n1\n2\n1 2\n"
MAX_ELEMENT = 100000
MAX_CASES = 500
MAX_ELEMENTS = 5000
BRUTE_LIMIT = 6


def brute_answer(values):
    size = len(values)
    totals = [0] * size
    permutation_count = 0
    for mapping in itertools.permutations(range(size)):
        seen = [False] * size
        for start in range(size):
            if seen[start]:
                continue
            cycle = []
            node = start
            while not seen[node]:
                seen[node] = True
                cycle.append(node)
                node = mapping[node]
            weight = sum(values[node] for node in cycle)
            for node in cycle:
                totals[node] += weight
        permutation_count += 1
    return min(Fraction(total, permutation_count) for total in totals)


def formula_answer(values):
    size = len(values)
    grand_total = sum(values)
    if size == 1:
        return Fraction(values[0])
    share = Fraction(sum(length - 1 for length in range(1, size + 1)),
                     size * (size - 1))
    best = None
    for value in values:
        numerator = value * share.denominator + (grand_total - value) * share.numerator
        if best is None or numerator < best:
            best = numerator
    return Fraction(best, share.denominator)


def answer_text(values):
    exact = brute_answer(values) if len(values) <= BRUTE_LIMIT else formula_answer(values)
    if len(values) <= BRUTE_LIMIT:
        assert exact == formula_answer(values), values
    whole = exact.numerator // exact.denominator
    remainder = exact.numerator % exact.denominator
    return f"{whole}.{'5' if remainder else '0'}"


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor]); cursor += 1
    lines = []
    for _ in range(case_count):
        size = int(tokens[cursor]); cursor += 1
        values = [int(token) for token in tokens[cursor:cursor + size]]
        cursor += size
        lines.append(answer_text(values))
    return "\n".join(lines) + "\n"


def case_text(cases):
    parts = [str(len(cases))]
    for values in cases:
        parts.append(str(len(values)))
        parts.append(" ".join(str(value) for value in values))
    return "\n".join(parts) + "\n"


def top_values(count, highest=MAX_ELEMENT):
    return [highest - index for index in range(count)]


def rotated(values, shift):
    shift %= len(values)
    return values[shift:] + values[:shift]


def window_values(start, count):
    return [(start + index) % (MAX_ELEMENT + 1) for index in range(count)]


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        size = rng.choice([1, 2, 3, 4, 5, 6, 8, 15, 60, 300])
        cases.append(rng.sample(range(0, MAX_ELEMENT + 1), size))
    return case_text(cases)


def exhaustive_inputs():
    items = []
    for length in range(1, 5):
        items.extend(list(perm) for perm in itertools.permutations([0, 1, 2, 3], length))
    for start in range(0, len(items), 16):
        yield f"c{start:03d}", case_text(items[start:start + 16])


assert oracle(SAMPLE) == "1.0\n2.0\n"
assert answer_text([1, 2, 3]) == "3.5"
assert answer_text([0]) == "0.0"
assert answer_text([MAX_ELEMENT]) == "100000.0"
for size in range(1, 8):
    for round_index in range(10):
        probe = random.Random(size * 100 + round_index).sample(range(0, 15), size)
        assert brute_answer(probe) == formula_answer(probe), probe


def main():
    max_input_text = case_text(
        [rotated(top_values(MAX_ELEMENTS), index) for index in range(MAX_CASES)])
    max_output_text = case_text(
        [rotated(top_values(3000), index) for index in range(MAX_CASES)])
    max_output_expected = oracle(max_output_text)

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=len(max_input_text),
                  max_output_bytes=len(max_output_expected),
                  max_total_bytes=128 * 1024 * 1024)

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_text([[0]]),
        case_text([[MAX_ELEMENT]]),
        case_text([[0, MAX_ELEMENT]]),
        case_text([[5], [7]]),
        case_text([[0], [0, 1], [0, 1, 2]]),
    ])

    suite.add_many("03_boundary", [
        case_text([[0], [MAX_ELEMENT]]),
        case_text([top_values(MAX_ELEMENTS)]),
        case_text([list(range(MAX_ELEMENTS))]),
        case_text([[MAX_ELEMENT - 1, MAX_ELEMENT]]),
        case_text([[0, 1]]),
        case_text([[1, MAX_ELEMENT]]),
    ])

    ascending = list(range(100))
    alternating = [value for low, high in zip(range(50), range(MAX_ELEMENT, MAX_ELEMENT - 50, -1))
                   for value in (low, high)]
    suite.add_many("04_structured", [
        case_text([ascending]),
        case_text([ascending[::-1]]),
        case_text([alternating]),
        case_text([[90000 + index for index in range(100)]]),
        case_text([[index * 1000 for index in range(101)]]),
        case_text([[2 * index for index in range(MAX_ELEMENTS)]]),
        case_text([[2 * index + 1 for index in range(MAX_ELEMENTS)]]),
    ])

    suite.add_many("05_adversarial", [
        case_text([top_values(MAX_ELEMENTS)[::-1]]),
        case_text([rotated(top_values(MAX_ELEMENTS), index)[::-1] for index in range(200)]),
        case_text([[MAX_ELEMENT, 0] + [index for index in range(MAX_ELEMENTS - 2)]]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "full", max_input_text)
    suite.add("09_max_output", "full", max_output_text, expected=max_output_expected)

    suite.add_many("10_format", [
        "1\n\n2\n\n1 2\n\n",
        " 2 \n 3 \n 1 2 3 \n 2 \n 4 5 \n",
        "1\r\n2\r\n1 2\r\n",
        "3\n2\n1 2\n2\n1 2\n2\n1 2\n",
        "2\n  2\n  4 9\n  2\n 17 3\n",
        "2 1 5 1 6\n",
    ])

    suite.add_many("11_state", [
        case_text([[0, 5], [10, 20], [30, 40]]),
        case_text([[30, 40], [10, 20], [0, 5]]),
        case_text([[8, 2]] * 50),
        case_text([[1, 2], [2, 1], [1, 2], [2, 1]]),
    ])

    suite.add_many("12_numeric", [
        case_text([[MAX_ELEMENT], [0]]),
        case_text([[MAX_ELEMENT] + list(range(MAX_ELEMENTS - 1))]),
        case_text([[2, 3]]),
        case_text([[3, 4]]),
        case_text([[1, MAX_ELEMENT - 1]]),
        case_text([[MAX_ELEMENT - 2, MAX_ELEMENT - 1, MAX_ELEMENT]]),
        case_text([[0, 2, 4, 6, 8]]),
    ])

    suite.add("13_long_run", "max_repeated",
              case_text([window_values(index * 7, MAX_ELEMENTS) for index in range(MAX_CASES)]))

    extreme_values = [MAX_ELEMENT, 0] + [50000 + offset for offset in range(MAX_ELEMENTS - 2)]
    suite.add("14_extreme", "combined",
              case_text([rotated(extreme_values, index) for index in range(MAX_CASES)]))

    suite.add("15_envelope", "no_trailing_newline", "1\n1\n7", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n0001\n0000007\n")
    suite.add("15_envelope", "tabs", "1\t1\t7\n")
    suite.add("15_envelope", "crlf", "1\r\n1\r\n7\r\n")
    suite.add("15_envelope", "trailing_spaces", "1\n1\n   7   \n")
    suite.add("15_envelope", "blank_only", "\n\n1\n\n1\n\n7\n\n")
    suite.add("15_envelope", "huge_token", "1\n1\n" + "0" * 100 + "7\n", raw=True)

    suite.add("17_memory", "max_buffer",
              case_text([rotated(list(range(MAX_ELEMENTS)), index)
                         for index in range(MAX_CASES)]))

    suite.add_many("18_precision", [
        case_text([[1, 0]]),
        case_text([[1, 2]]),
        case_text([[MAX_ELEMENT, 1]]),
        case_text([list(range(4999))]),
        case_text([[MAX_ELEMENT, MAX_ELEMENT - 2]]),
        case_text([[0, 2, 3]]),
        case_text([[index + 1 for index in range(MAX_ELEMENTS)]]),
    ])

    suite.add_many("20_heuristic_trap", [
        case_text([[5, 100, 200]]),
        case_text([[MAX_ELEMENT, 0, 50000]]),
        case_text([[1, 2, MAX_ELEMENT]]),
        case_text([[0, MAX_ELEMENT, MAX_ELEMENT - 1]]),
    ])

    suite.skip("16_recursion",
               "The solution is a flat linear scan with no recursion; the statement has no recursive structure to nest.")
    suite.skip("19_collision",
               "The computation keeps only a running sum and a minimum; the statement involves no hash container or keyed lookup.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds, "
          f"{report['total_input_bytes']} input bytes, {report['total_output_bytes']} output bytes")


if __name__ == "__main__":
    main()
