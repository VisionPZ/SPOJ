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

SAMPLE = "3\nabc abc abc\naa aa aa\nabbcd bccde abcde\n"
MAX_LEN = 60


def solve_case(first, second, target):
    rows, columns = len(first), len(second)
    current = [[0] * (columns + 1) for _ in range(rows + 1)]
    current[0][0] = 1
    for wanted in target:
        following = [[0] * (columns + 1) for _ in range(rows + 1)]
        running = [0] * (columns + 1)
        for row in range(rows + 1):
            line = current[row]
            for column in range(columns + 1):
                running[column] += line[column]
            if row < rows and first[row] == wanted:
                out = following[row + 1]
                for column in range(columns + 1):
                    out[column] += running[column]
        running = [0] * (rows + 1)
        for column in range(columns + 1):
            for row in range(rows + 1):
                running[row] += current[row][column]
            if column < columns and second[column] == wanted:
                for row in range(rows + 1):
                    following[row][column + 1] += running[row]
        current = following
    return sum(map(sum, current))


def brute(first, second, target):
    total = 0
    first_masks = range(1 << len(first))
    for first_mask in first_masks:
        first_sub = [first[index] for index in range(len(first)) if first_mask >> index & 1]
        for second_mask in range(1 << len(second)):
            second_sub = [second[index] for index in range(len(second)) if second_mask >> index & 1]
            if len(first_sub) + len(second_sub) != len(target):
                continue
            memo = {}

            def walk(first_used, second_used, position):
                if position == len(target):
                    return 1
                key = (first_used, second_used, position)
                if key in memo:
                    return memo[key]
                ways = 0
                if first_used < len(first_sub) and first_sub[first_used] == target[position]:
                    ways += walk(first_used + 1, second_used, position + 1)
                if second_used < len(second_sub) and second_sub[second_used] == target[position]:
                    ways += walk(first_used, second_used + 1, position + 1)
                memo[key] = ways
                return ways

            total += walk(0, 0, 0)
    return total


for trial in range(120):
    checker = random.Random(5150 + trial)
    first = "".join(checker.choice("ab") for _ in range(checker.randint(1, 4)))
    second = "".join(checker.choice("ab") for _ in range(checker.randint(1, 4)))
    target = "".join(checker.choice("ab") for _ in range(checker.randint(1, 4)))
    assert solve_case(first, second, target) == brute(first, second, target), (
        first, second, target)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        first, second, target = tokens[position], tokens[position + 1], tokens[position + 2]
        position += 3
        lines.append(str(solve_case(first, second, target)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "8\n10\n18\n"


def document(cases):
    text = f"{len(cases)}\n"
    for first, second, target in cases:
        text += f"{first} {second} {target}\n"
    return text


def repeat(case, count):
    return document([case] * count)


generator = random.Random(20261214)
max_cases = []
for index in range(100):
    if index % 2 == 0:
        max_cases.append(("a" * MAX_LEN, "a" * MAX_LEN, "a" * MAX_LEN))
    else:
        first = "".join(generator.choice("abc") for _ in range(MAX_LEN))
        second = "".join(generator.choice("abc") for _ in range(MAX_LEN))
        max_cases.append((first, second, first[:30] + second[:30]))
MAX_INPUT = document(max_cases)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = repeat(("a" * MAX_LEN, "a" * MAX_LEN, "a" * MAX_LEN), 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SSHUFFLE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("a", "a", "a")]),
    document([("a", "b", "b")]),
    document([("a", "b", "a")]),
    document([("ab", "cd", "abcd")]),
    document([("z", "z", "zz")]),
])
suite.add_many("03_boundary", [
    document([("a" * MAX_LEN, "a" * MAX_LEN, "a" * (MAX_LEN - 1))]),
    document([("a" * MAX_LEN, "a" * MAX_LEN, "b" * MAX_LEN)]),
    document([("a" * MAX_LEN, "b" * MAX_LEN, "ab" * 30)]),
    document([("a", "a", "a" * MAX_LEN)]),
])
suite.add_many("04_structured", [
    document([("a" * 30 + "b" * 30, "b" * 30 + "a" * 30, "ab" * 30)]),
    document([("ab" * 30, "ba" * 30, "a" * MAX_LEN)]),
    document([("a" * MAX_LEN, "a" * MAX_LEN, "ab" * 30)]),
    document([("abc" * 20, "abc" * 20, "abc" * 20)]),
    document([("a" * 40 + "b" * 20, "b" * 40 + "a" * 20, "ba" * 30)]),
])
suite.add_many("05_adversarial", [
    document([("a" * MAX_LEN, "a" * MAX_LEN, "a" * 30 + "b" * 30)]),
    document([("a" * MAX_LEN, "a" * MAX_LEN, "b" * 30 + "a" * 30)]),
    document([("ab" * 30, "ab" * 30, "b" * 30 + "a" * 30)]),
])
suite.random_cases(lambda rng, count: document([
    ("".join(rng.choice("ab" if rng.random() < 0.4 else "abc") for _ in range(rng.randint(1, MAX_LEN))),
     "".join(rng.choice("ab" if rng.random() < 0.4 else "abc") for _ in range(rng.randint(1, MAX_LEN))),
     "".join(rng.choice("ab" if rng.random() < 0.4 else "abc") for _ in range(rng.randint(1, MAX_LEN))))
    for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pool = ["a", "b", "aa", "ab", "ba", "bb"]
    everything = [(first, second, target)
                  for first in pool for second in pool for target in pool]
    for index in range(0, len(everything), 10):
        yield f"g{index:03d}", document(everything[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "half_worst_half_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_maximum_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n abc   abc\tabc \n",
    "2\n\nabc abc abc\n\naa aa aa\n",
    "1\r\nabc abc abc\r\n",
    "1\n  abc\t\tabc \t abc  \n",
])
suite.add_many("11_state", [
    document([("a" * 46, "a" * 46, "a" * 46), ("a", "a", "a")]),
    document([("a", "a", "a"), ("a" * 46, "a" * 46, "a" * 46)]),
    document([("ab" * 30, "ba" * 30, "a" * 30 + "b" * 15), ("b", "b", "b")]),
])
suite.add_many("12_numeric", [
    document([("a" * 25, "a" * 25, "a" * 25)]),
    document([("a" * 46, "a" * 46, "a" * 46)]),
    document([("b" * MAX_LEN, "b" * MAX_LEN, "b" * MAX_LEN)]),
])
suite.add_many("13_long_run", [
    repeat(("ab" * 30, "ab" * 30, "ab" * 30), 100),
    repeat(("a" * MAX_LEN, "b" * MAX_LEN, "a" * 30 + "b" * 30), 100),
])
suite.add("14_extreme", "combined_maxima", document([
    ("a" * MAX_LEN, "a" * MAX_LEN, "a" * MAX_LEN),
    ("b" * MAX_LEN, "b" * MAX_LEN, "b" * MAX_LEN),
    ("ab" * 30, "ab" * 30, "ab" * 30),
]))
suite.add("15_envelope", "no_final_newline", "1\nabc abc abc", raw=True)
suite.add_many("15_envelope", [
    "1\nabc\tabc\tabc\n",
    "1\r\nabc\t abc abc\r\n",
    "1\nabc abc abc   \n",
    " 1\n abc  abc  abc \n",
])
suite.skip("16_recursion", "the dynamic program is an iterative loop over the target length, with no recursion")
memory_rng = random.Random(424242)
suite.add("17_memory", "full_table", document([
    ("".join(memory_rng.choice("ab") for _ in range(MAX_LEN)),
     "".join(memory_rng.choice("ab") for _ in range(MAX_LEN)),
     "".join(memory_rng.choice("ab") for _ in range(MAX_LEN)))]))
suite.skip("18_precision", "every count is an exact big integer, with no floating point arithmetic")
suite.skip("19_collision", "no hashing or keyed container is used anywhere in the dynamic program")
suite.add_many("20_heuristic_trap", [
    document([("ab", "b", "abb")]),
    document([("aab", "ab", "aabb")]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
