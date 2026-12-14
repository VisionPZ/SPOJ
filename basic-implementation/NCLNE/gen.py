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

SAMPLE = "3\n3\n0 0 4\n2\n0 5\n3\n0 1 2\n"
MAX_VALUE = 1 << 30
CAP = 1 << 31


def read_int(text, position):
    length = len(text)
    while position < length and text[position] <= " ":
        position += 1
    value = 0
    while position < length and text[position] > " ":
        value = value * 10 + (ord(text[position]) - 48)
        position += 1
    return value, position


def verdict(values):
    population = 1
    count = len(values)
    for index, leaving in enumerate(values):
        if leaving > population:
            return "No"
        if index + 1 == count:
            return "Yes" if leaving == population else "No"
        population = 2 * (population - leaving)
        if population >= CAP:
            return "No"
    return "Yes"


def exact(values):
    population = 1
    count = len(values)
    for index, leaving in enumerate(values):
        if leaving > population:
            return "No"
        if index + 1 == count:
            return "Yes" if leaving == population else "No"
        population = 2 * (population - leaving)
    return "Yes"


for trial in range(400):
    checker = random.Random(9100 + trial)
    sample_values = [checker.randint(0, 40) for _ in range(checker.randint(1, 8))]
    assert verdict(sample_values) == exact(sample_values), sample_values


def oracle(text):
    position = 0
    case_count, position = read_int(text, position)
    lines = []
    for _ in range(case_count):
        count, position = read_int(text, position)
        population = 1
        answer = True
        for index in range(count):
            leaving, position = read_int(text, position)
            if not answer:
                continue
            if leaving > population:
                answer = False
            elif index + 1 == count:
                answer = leaving == population
            else:
                population = 2 * (population - leaving)
                if population >= CAP:
                    answer = False
        lines.append("Yes" if answer else "No")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Yes\nNo\nYes\n"


def document(cases):
    parts = [f"{len(cases)}\n"]
    for values in cases:
        parts.append(f"{len(values)}\n")
        parts.append(" ".join(map(str, values)))
        parts.append("\n")
    return "".join(parts)


def zero_block(case_count, count):
    block = f"{count}\n" + " ".join(["0"] * count) + "\n"
    return f"{case_count}\n" + block * case_count


def max_value_block(case_count, count):
    block = f"{count}\n" + " ".join([str(MAX_VALUE)] * count) + "\n"
    return f"{case_count}\n" + block * case_count


MAX_INPUT = zero_block(20, 500000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1] for _ in range(20)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

LONG_RUN = [0] * 30 + [(1 << 29)] * (1000000 - 31) + [1 << 30]
EXTREME = max_value_block(2, 500000)

suite = Suite("NCLNE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")),
              max_total_bytes=128 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[0]]),
    document([[2]]),
    document([[1, 0]]),
    document([[1, 1]]),
    document([[0, 2]]),
])
suite.add_many("03_boundary", [
    document([[MAX_VALUE]]),
    document([[0] * 30 + [MAX_VALUE]]),
    document([[0] * 31 + [MAX_VALUE]]),
    document([[0, MAX_VALUE]]),
    document([[MAX_VALUE, 0]]),
    document([[0, 0, 4]]),
    document([[0, 0, 3]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 21))]),
    document([list(range(20, 0, -1))]),
    document([[1] * 10]),
    document([[0] * 10]),
    document([[0, 2, 0, 0, 0, 0]]),
    document([[0, 0, 4, 4, 0, 0]]),
    document([[2, 2, 2, 2]]),
    document([[0, 0, 0, 8]]),
])
suite.add_many("05_adversarial", [
    document([[0] * 30 + [MAX_VALUE] + [0] * 10]),
    document([[0] * 30 + [MAX_VALUE - 1] + [2] + [0] * 8]),
    document([[0] * 30 + [MAX_VALUE] + [1]]),
    document([[0] * 40 + [5]]),
    document([[0] * 20 + [1 << 20] + [0] * 20]),
])


def mixed_case(generator):
    count = generator.randint(1, 40)
    values = []
    population = 1
    for index in range(count):
        last = index + 1 == count
        if not last and population > (1 << 18):
            leaving = population // 2
        elif not last and generator.random() < 0.7:
            leaving = generator.randint(0, min(population, MAX_VALUE))
        elif not last:
            leaving = generator.choice([0, 1, 2, population, population + 1,
                                        generator.randint(0, MAX_VALUE)])
        else:
            leaving = generator.choice([population, max(0, population - 1),
                                        population + 1, generator.randint(0, MAX_VALUE)])
        leaving = min(max(leaving, 0), MAX_VALUE)
        values.append(leaving)
        if last:
            break
        population = max(0, 2 * (population - leaving))
    return values


suite.random_cases(lambda rng, count: document(
    [mixed_case(rng) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in (1, 2, 3):
        for values in itertools.product(range(4), repeat=count):
            cases.append(list(values))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 3 \n 0  0  4 \n 2 \n 0 5 \n 3 \n 0 1 2 \n",
])
suite.add("10_format", "crlf", "3\r\n3\r\n0 0 4\r\n2\r\n0 5\r\n3\r\n0 1 2\r\n", raw=True)
suite.add("10_format", "tabs", "3\n3\n0\t0\t4\n2\n0\t5\n3\n0\t1\t2\n", raw=True)
suite.add("10_format", "no_final_newline", "3\n3\n0 0 4\n2\n0 5\n3\n0 1 2", raw=True)
suite.add("10_format", "blank_lines", "\n\n3\n\n3\n0 0 4\n\n2\n0 5\n\n3\n0 1 2\n\n", raw=True)
suite.add_many("11_state", [
    document([[0, 0, 4], [0, 0, 4]]),
    document([[0, 5], [0, 0, 4]]),
    document([[0, 0, 4], [0, 5]]),
    document([[1], [1], [0]]),
    document([[2], [1]]),
])
suite.add_many("12_numeric", [
    document([[MAX_VALUE] * 5]),
    document([[0] * 29 + [1 << 29]]),
    document([[0] * 30 + [MAX_VALUE - 1] + [1]]),
    document([[MAX_VALUE, MAX_VALUE, 0]]),
])
suite.add("13_long_run", "valid_million", document([LONG_RUN]))
suite.add("14_extreme", "two_max_value_cases", EXTREME)
suite.add("15_envelope", "leading_zero", "1\n1\n01\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n2\r\n0 2\r\n", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n0\t0\t4\n", raw=True)
suite.add("15_envelope", "no_final_newline", "1\n1\n1", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n1\n1   \n", raw=True)
suite.add("15_envelope", "eof_after_value", "1\n2\n0 2", raw=True)
suite.add_many("18_precision", [
    document([[0] * 30 + [MAX_VALUE - 1] + [2] + [0] * 3]),
    document([[0] * 30 + [MAX_VALUE] + [0]]),
    document([[0] * 30 + [MAX_VALUE - 1] + [2]]),
    document([[0] * 10 + [1 << 9] * 500 + [1 << 9]]),
])
suite.skip("16_recursion", "the validation is one forward pass with no recursion or call chain")
suite.skip("17_memory", "only the population counter is stored, so memory is constant")
suite.skip("19_collision", "no hashing, set or map is used anywhere in the validation")
suite.skip("20_heuristic_trap", "the arithmetic is exact with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
