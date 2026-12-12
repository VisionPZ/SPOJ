#!/usr/bin/env python3
import itertools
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

SAMPLE = "2\n5\n1 5 4 8 3\n10\n1 4 7 4 5 8 4 1 2 6\n"


def next_permutation(digits):
    result = list(digits)
    pivot = len(result) - 2
    while pivot >= 0 and result[pivot] >= result[pivot + 1]:
        pivot -= 1
    if pivot < 0:
        return None
    swap = len(result) - 1
    while result[swap] <= result[pivot]:
        swap -= 1
    result[pivot], result[swap] = result[swap], result[pivot]
    result[pivot + 1:] = reversed(result[pivot + 1:])
    return result


def brute(digits):
    current = tuple(digits)
    candidates = sorted({item for item in itertools.permutations(digits) if item[0] != 0})
    for candidate in candidates:
        if candidate > current:
            return list(candidate)
    return None


for length in range(1, 7):
    for digits in itertools.product(range(4), repeat=length):
        if digits[0] == 0:
            continue
        assert next_permutation(digits) == brute(digits), digits


def case_text(digits):
    return f"{len(digits)}\n" + " ".join(map(str, digits)) + "\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(case_text(case) for case in cases)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        digits = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        following = next_permutation(digits)
        lines.append("-1" if following is None else "".join(map(str, following)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "15834\n1474584162\n"

generator = random.Random(20261212)
BIG = [generator.randint(0, 9) for _ in range(1000000)]
BIG[0] = generator.randint(1, 9)
MAX_CASES = [BIG] + [[generator.randint(1, 9)] + [generator.randint(0, 9) for _ in range(999)]
                    for _ in range(99)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASE = [generator.randint(0, 9) for _ in range(1000000)]
MAX_OUTPUT_CASE[0] = 9
MAX_OUTPUT = document([MAX_OUTPUT_CASE])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("JNEXT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 2]]),
    document([[2, 1]]),
    document([[1, 0]]),
])
suite.add_many("03_boundary", [
    document([[9]]),
    document([[1] + [0] * 20]),
    document([[1] + [0] * 19 + [2]]),
    document([[1, 2, 3, 4, 5]]),
    document([[5, 4, 3, 2, 1]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 10))]),
    document([list(range(9, 0, -1))]),
    document([[7] * 10]),
    document([[1, 2] * 5]),
    document([[1, 2, 2, 3, 3, 3]]),
])
suite.add_many("05_adversarial", [
    document([list(range(9, 0, -1)) * 11111]),
    document([[1] + [9] * 99999]),
    document([list(range(1, 10)) * 11111]),
])
suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(rng.randint(0, 60))]
     for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 5):
        cases += [digits for digits in itertools.product(range(3), repeat=length)
                  if digits[0] != 0]
    for index in range(0, len(cases), 25):
        yield f"g{index:03d}", document(cases[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "million_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "1\n3\n1\t2\t3\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[2, 1], [1, 2]]),
])
suite.add("12_numeric", "all_nines", document([[9] * 1000]))
suite.add("12_numeric", "front_pivot", document([[1] + [9] * 999]))
suite.add("13_long_run", "many_mid_cases", document(
    [[generator.randint(1, 9)] + [generator.randint(0, 9) for _ in range(9999)]
     for _ in range(100)]))
suite.add("14_extreme", "three_max_cases", document(
    [[generator.randint(1, 9)] + [generator.randint(0, 9) for _ in range(999999)]
     for _ in range(3)] + [[1, 2]] * 97))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "blank_lines", "1\n\n3\n\n1 2 3\n\n")
suite.add("15_envelope", "trailing_spaces", "1\n3\n1 2 3   \n")
suite.skip("16_recursion", "the scan is iterative, so no recursion depth exists")
suite.skip("17_memory", "the only allocation is one digit array sized to n, covered by 08_max_input")
suite.skip("18_precision", "all arithmetic is on small integers, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "next permutation is exact, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
