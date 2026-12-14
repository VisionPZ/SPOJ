#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MODULUS = 5000011
MAX_LENGTH = 100000
SAMPLE = "1\n4 2\n"

_factorial = None
_inverse_factorial = None


def tables():
    global _factorial, _inverse_factorial
    if _factorial is None:
        _factorial = [1] * (MAX_LENGTH + 1)
        for value in range(1, MAX_LENGTH + 1):
            _factorial[value] = _factorial[value - 1] * value % MODULUS
        _inverse_factorial = [1] * (MAX_LENGTH + 1)
        _inverse_factorial[MAX_LENGTH] = pow(_factorial[MAX_LENGTH], MODULUS - 2, MODULUS)
        for value in range(MAX_LENGTH, 0, -1):
            _inverse_factorial[value - 1] = _inverse_factorial[value] * value % MODULUS
    return _factorial, _inverse_factorial


def choose(top, bottom, factorial, inverse):
    return factorial[top] * inverse[bottom] % MODULUS * inverse[top - bottom] % MODULUS


def count_sequences(length, required_girls):
    if required_girls == 0:
        return pow(2, length, MODULUS)
    factorial, inverse = tables()
    total = 1
    for boys in range(1, (length + required_girls) // (required_girls + 1) + 1):
        top = length - required_girls * (boys - 1)
        total += choose(top, boys, factorial, inverse)
    return total % MODULUS


def brute(length, required_girls):
    count = 0
    for mask in range(1 << length):
        last_boy = None
        valid = True
        for position in range(length):
            if mask >> position & 1:
                if last_boy is not None and position - last_boy - 1 < required_girls:
                    valid = False
                    break
                last_boy = position
        if valid:
            count += 1
    return count


def oracle(text):
    tokens = text.split()
    position = 1
    answers = []
    for _ in range(int(tokens[0])):
        length = int(tokens[position])
        required_girls = int(tokens[position + 1])
        position += 2
        answers.append(str(count_sequences(length, required_girls)))
    return "\n".join(answers) + "\n"


for small_length in range(1, 13):
    for small_girls in range(small_length):
        assert count_sequences(small_length, small_girls) == brute(small_length, small_girls), (
            small_length, small_girls)
assert oracle(SAMPLE) == "6\n"


def document(cases):
    text = f"{len(cases)}\n"
    for length, required_girls in cases:
        text += f"{length} {required_girls}\n"
    return text


SEVEN_DIGIT_GIRLS = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 16, 18, 19, 20, 21, 22, 23, 25]
MAX_INPUT = document([(MAX_LENGTH, MAX_LENGTH - 1)] * 20)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(MAX_LENGTH, girls) for girls in SEVEN_DIGIT_GIRLS])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 20 * 8

suite = Suite("AU7_5", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 0), (1, 0)]),
    document([(2, 1)]),
    document([(2, 0), (1, 0)]),
    document([(1, 0), (2, 0), (3, 0)]),
])
suite.add_many("03_boundary", [
    document([(1, 0)]),
    document([(2, 0), (2, 1)]),
    document([(MAX_LENGTH, 0)]),
    document([(MAX_LENGTH, MAX_LENGTH - 1)]),
    document([(MAX_LENGTH, MAX_LENGTH - 2)]),
    document([(MAX_LENGTH - 1, MAX_LENGTH - 2)]),
    document([(3, 0), (3, 1), (3, 2)]),
])
suite.add_many("04_structured", [
    document([(length + 1, length) for length in range(20)]),
    document([(index * 5000 + 1, 0) for index in range(20)]),
    document([(MAX_LENGTH - index, 50000) for index in range(20)]),
    document([(1000 + index, index) for index in range(20)]),
    document([(2000, 1999), (2000, 0), (2000, 1000), (2000, 1998)]),
])
suite.add_many("05_adversarial", [
    document([(MAX_LENGTH, index) for index in range(20)]),
    document([(MAX_LENGTH, MAX_LENGTH - 1 - index) for index in range(20)]),
])

def random_block(rng, count):
    cases = []
    for _ in range(count):
        length = rng.randint(1, 30) if rng.random() < 0.4 else rng.randint(1, MAX_LENGTH)
        cases.append((length, rng.randint(0, length - 1)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(length, girls) for length in range(1, 21) for girls in range(length)]
    for start in range(0, len(pairs), 20):
        yield f"e{start:03d}", document(pairs[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_wide_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4  2 \n",
    "1\r\n4 2\r\n",
    "2\n\n4 2\n\n100000 0\n",
    "1\n4\t2\n",
    "2\n4 2 100000 0\n",
])
suite.add_many("11_state", [
    document([(4, 2), (4, 2)]),
    document([(4, 2), (2, 4)]),
    document([(MAX_LENGTH, 1), (MAX_LENGTH, 1)]),
    document([(MAX_LENGTH, 0), (MAX_LENGTH, 1), (MAX_LENGTH, 0)]),
])
suite.add_many("12_numeric", [
    document([(MAX_LENGTH - 1, 0)]),
    document([(MAX_LENGTH, 1)]),
    document([(65536, 0)]),
    document([(MAX_LENGTH, 2)]),
    document([(50000, 0), (50001, 0)]),
])
suite.add("13_long_run", "twenty_max_lengths", document([(MAX_LENGTH, 50000 + index) for index in range(20)]))
suite.add("14_extreme", "alternating_extremes",
          document([(MAX_LENGTH, 0 if index % 2 == 0 else MAX_LENGTH - 1) for index in range(20)]))
suite.add("15_envelope", "no_final_newline", "1\n4 2", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n00004 00002\n")
suite.add("15_envelope", "huge_tokens", "1\n0000000100000 000000099999\n")
suite.add("15_envelope", "trailing_blank_lines", "1\n4 2\n\n\n")
suite.add("15_envelope", "leading_spaces", " 1\n4 2\n")
suite.skip("16_recursion", "the solution is a flat loop with no recursion anywhere")
suite.skip("17_memory", "the whole state is two arrays of N+1 32-bit ints, under 1 MB")
suite.skip("18_precision", "all arithmetic is exact integers reduced modulo 5000011")
suite.skip("19_collision", "no hash container is used, only indexed arrays")
suite.skip("20_heuristic_trap", "the column recurrence is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
