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

SAMPLE = "1\n5\n1 2 3 4 1\nGGL\n"
MAX_HEIGHT = 1000000000
MAX_HILLS = 100000


def comparisons_of(heights):
    symbols = []
    for index in range(1, len(heights)):
        if heights[index] > heights[index - 1]:
            symbols.append("G")
        elif heights[index] < heights[index - 1]:
            symbols.append("L")
        else:
            symbols.append("E")
    return "".join(symbols)


def formula(heights, pattern):
    return pattern in comparisons_of(heights)


def brute(heights, pattern):
    width = len(pattern) + 1
    for start in range(len(heights) - width + 1):
        window = heights[start:start + width]
        matches = True
        for offset, symbol in enumerate(pattern):
            first = window[offset]
            second = window[offset + 1]
            if symbol == "G" and second <= first:
                matches = False
            elif symbol == "L" and second >= first:
                matches = False
            elif symbol == "E" and second != first:
                matches = False
            if not matches:
                break
        if matches:
            return True
    return False


for trial in range(300):
    generator = random.Random(9100 + trial)
    hill_count = generator.randint(2, 8)
    heights = [generator.randint(1, 5) for _ in range(hill_count)]
    pattern = "".join(
        generator.choice("GLE") for _ in range(generator.randint(1, hill_count - 1)))
    assert formula(heights, pattern) == brute(heights, pattern), (heights, pattern)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        hill_count = int(tokens[position])
        position += 1
        heights = [int(tokens[position + offset]) for offset in range(hill_count)]
        position += hill_count
        pattern = tokens[position]
        position += 1
        answers.append("YES" if formula(heights, pattern) else "NO")
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "YES\n"


def document(cases):
    text = f"{len(cases)}\n"
    for heights, pattern in cases:
        text += f"{len(heights)}\n" + " ".join(map(str, heights)) + "\n" + pattern + "\n"
    return text


generator = random.Random(20261213)
MAX_INPUT_CASES = []
for _ in range(5):
    heights = [generator.randint(1, MAX_HEIGHT) for _ in range(MAX_HILLS)]
    pattern = "".join(generator.choice("GLE") for _ in range(MAX_HILLS - 1))
    MAX_INPUT_CASES.append((heights, pattern))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [([1, 2], "G") for _ in range(MAX_HILLS)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TESSER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1, 2], "G")]),
    document([([2, 1], "L")]),
    document([([7, 7], "E")]),
    document([([1, 2, 1], "GL")]),
])
suite.add_many("03_boundary", [
    document([([1, 1], "E")]),
    document([([1, MAX_HEIGHT], "G")]),
    document([([MAX_HEIGHT, 1], "L")]),
    document([([MAX_HEIGHT] * 1000, "E" * 999)]),
])
increasing = list(range(1, 1001))
decreasing = list(range(1000, 0, -1))
equal = [42] * 1000
alternating = [1 if index % 2 == 0 else MAX_HEIGHT for index in range(1000)]
duplicates = [index % 7 for index in range(1000)]
suite.add_many("04_structured", [
    document([(increasing, "G" * 999)]),
    document([(decreasing, "L" * 999)]),
    document([(equal, "E" * 999)]),
    document([(alternating, "GL" * 499 + "G")]),
    document([(duplicates, comparisons_of(duplicates)[:500])]),
])
suite.add_many("05_adversarial", [
    document([([5] * 2000, "E" * 1998 + "G")]),
    document([(list(range(1, 2001)), "G" * 1500 + "L")]),
    document([([1 if index % 2 == 0 else 2 for index in range(2000)], "GL" * 700 + "G")]),
])


def random_block(generator, count):
    cases = []
    for _ in range(count):
        hill_count = generator.randint(2, 60)
        if generator.random() < 0.5:
            heights = [generator.randint(1, 5) for _ in range(hill_count)]
        else:
            heights = [generator.randint(1, MAX_HEIGHT) for _ in range(hill_count)]
        pattern_length = generator.randint(1, hill_count - 1)
        if generator.random() < 0.5:
            full = comparisons_of(heights)
            start = generator.randint(0, len(full) - pattern_length)
            pattern = full[start:start + pattern_length]
        else:
            pattern = "".join(generator.choice("GLE") for _ in range(pattern_length))
        cases.append((heights, pattern))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pair_cases = [([first, second], symbol)
                  for first in range(1, 4) for second in range(1, 4)
                  for symbol in "GLE"]
    for index in range(0, len(pair_cases), 10):
        yield f"p{index:03d}", document(pair_cases[index:index + 10])
    triple_cases = [([first, second, third], pattern)
                    for first in range(1, 4) for second in range(1, 4)
                    for third in range(1, 4)
                    for pattern in ("GG", "GL", "GE", "LG", "LL", "LE",
                                    "EG", "EL", "EE")]
    for index in range(0, len(triple_cases), 50):
        yield f"t{index:03d}", document(triple_cases[index:index + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n GL \n",
    "1\r\n3\r\n1 2 3\r\nGL\r\n",
    "2\n2\n1 2\nG\n\n2\n2 1\nG",
])
suite.add_many("11_state", [
    document([([1, 2, 3], "GG"), ([1, 2, 3], "GL")]),
    document([([1, 2, 3], "GL"), ([1, 2, 3], "GG")]),
    document([([5, 5, 5, 1], "EEG"), ([5, 5, 5, 5], "EEE")]),
])
suite.add_many("12_numeric", [
    document([([1, MAX_HEIGHT], "G"), ([MAX_HEIGHT, 1], "L")]),
    document([([MAX_HEIGHT] * 3 + [1], "EEL")]),
    document([([1, MAX_HEIGHT, 1, MAX_HEIGHT], "GLG")]),
])
suite.add("13_long_run", "long_equal_scan",
          document([([123456789] * MAX_HILLS, "E" * (MAX_HILLS - 2) + "G")]))
extreme_heights = [1 if index % 2 == 0 else MAX_HEIGHT for index in range(MAX_HILLS)]
extreme_comparisons = comparisons_of(extreme_heights)
extreme_pattern = extreme_comparisons[:-1] + (
    "L" if extreme_comparisons[-1] != "L" else "G")
suite.add("14_extreme", "combined_maxima",
          document([(extreme_heights, extreme_pattern)]))
suite.add("15_envelope", "no_final_newline", "1\n2\n1 2\nG", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\nGL\n")
suite.add("15_envelope", "crlf", "1\r\n4\r\n1 2 2 1\r\nGLE\r\n")
suite.add("15_envelope", "leading_zeros", "1\n3\n0001 0002 0002\nGE\n")
suite.skip("16_recursion",
           "the KMP scan and its failure table are iterative loops, so no recursion depth exists")
suite.skip("17_memory",
           "the largest allocation is one N-sized buffer, already exercised by the max-input cases")
suite.skip("18_precision",
           "heights are compared as exact integers, so no rounding or precision boundary exists")
suite.skip("19_collision",
           "matching uses a failure table instead of a hash container, so no key can collide")
suite.add("20_heuristic_trap", "naive_reset_miss", document([([1, 2, 3, 4, 3], "GGL")]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
