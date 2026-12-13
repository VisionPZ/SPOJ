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

SAMPLE = "2\nasdf\nasdf\n3\nanandi\njagya\n3\n"
NEG = -1


def best_sum(first, second, length):
    n, m = len(first), len(second)
    if length > n or length > m:
        return 0
    prev = [[NEG] * (length + 1) for _ in range(m + 1)]
    for column in range(m + 1):
        prev[column][0] = 0
    for row in range(1, n + 1):
        cur = [[NEG] * (length + 1) for _ in range(m + 1)]
        for column in range(m + 1):
            cur[column][0] = 0
        value = ord(first[row - 1])
        limit = min(row, length)
        for column in range(1, m + 1):
            above = prev[column]
            left = cur[column - 1]
            diagonal = prev[column - 1]
            cell = cur[column]
            top = min(limit, column)
            match = first[row - 1] == second[column - 1]
            for picked in range(1, top + 1):
                best = above[picked]
                if left[picked] > best:
                    best = left[picked]
                if match and diagonal[picked - 1] > NEG:
                    candidate = diagonal[picked - 1] + value
                    if candidate > best:
                        best = candidate
                cell[picked] = best
        prev = cur
    return prev[m][length] if prev[m][length] > 0 else 0


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        first = tokens[position]
        second = tokens[position + 1]
        length = int(tokens[position + 2])
        position += 3
        lines.append(str(best_sum(first, second, length)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "317\n0\n"


def document(cases):
    text = f"{len(cases)}\n"
    for first, second, length in cases:
        text += f"{first}\n{second}\n{length}\n"
    return text


def repeat_to(pattern, length):
    return (pattern * ((length + len(pattern) - 1) // len(pattern)))[:length]


generator = random.Random(20261213)
MAX_INPUT_CASES = []
for index in range(50):
    alphabet = ("ab", "abc", "abcdefghijklmnopqrstuvwxyz")[index % 3]
    first = "".join(generator.choice(alphabet) for _ in range(100))
    second = "".join(generator.choice(alphabet) for _ in range(100))
    MAX_INPUT_CASES.append((first, second, 100 - index % 4))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [("z" * 100, "z" * 100, 100) for _ in range(50)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BVAAN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("a", "a", 1)]),
    document([("a", "b", 1)]),
    document([("ab", "ba", 1)]),
    document([("ab", "ba", 2)]),
    document([("a", "ab", 2)]),
])
suite.add_many("03_boundary", [
    document([("a" * 100, "a" * 100, 1)]),
    document([("a" * 100, "a" * 100, 100)]),
    document([("z" * 100, "z" * 100, 100)]),
    document([("a" * 99, "a" * 100, 100)]),
    document([("a", "a", 100)]),
    document([("ab", "ab", 3)]),
    document([("z", "z", 1)]),
])
suite.add_many("04_structured", [
    document([(repeat_to("abcdefghijklmnopqrstuvwxyz", 100),
               repeat_to("abcdefghijklmnopqrstuvwxyz", 100)[::-1], 26)]),
    document([(repeat_to("abc", 100), repeat_to("abc", 100), 50)]),
    document([(repeat_to("ab", 100), repeat_to("ba", 100), 50)]),
    document([(repeat_to("aabbcc", 100), repeat_to("ccbbaa", 100), 10)]),
])
suite.add_many("05_adversarial", [
    document([("a" * 100, "a" * 99 + "b", 99)]),
    document([("z" * 99 + "a", "a" + "z" * 99, 100)]),
    document([(repeat_to("az", 100), repeat_to("za", 100), 99)]),
    document([(repeat_to("ab", 100), repeat_to("ba", 100), 99)]),
])

suite.random_cases(lambda rng, count: document([
    (
        "".join(rng.choice("abcdefghijklmnopqrstuvwxyz"[:rng.choice((2, 3, 4, 26))])
                for _ in range(rng.randint(1, 100))),
        "".join(rng.choice("abcdefghijklmnopqrstuvwxyz"[:rng.choice((2, 3, 4, 26))])
                for _ in range(rng.randint(1, 100))),
        rng.randint(1, 100),
    )
    for _ in range(count)
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    short = ["a", "b", "aa", "ab", "ba", "bb"]
    cases = [(first, second, length) for first in short for second in short
             for length in (1, 2)]
    for index in range(0, len(cases), 12):
        yield f"e{index:03d}", document(cases[index:index + 12])
    long = ["aaa", "aab", "aba", "abb", "baa", "bab", "bba", "bbb"]
    cases = [(first, second, length) for first in long for second in long
             for length in (1, 2, 3)]
    for index in range(0, len(cases), 16):
        yield f"f{index:03d}", document(cases[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_equal", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n a \n a \n 1 \n",
    "1\r\nab\r\nba\r\n2\r\n",
    "1\n\n\na\n\na\n\n1\n\n",
    "1\nab \n ab\n2\n",
    "1\nab\nba\t1\n",
])
suite.add_many("11_state", [
    document([("abc", "abc", 2)] * 5),
    document([("ab", "ab", 1), ("ba", "ba", 1)] * 3),
    document([("z" * 100, "z" * 100, 100), ("a", "a", 1)]),
])
suite.add("12_numeric", "extreme_values", document([
    ("z" * 100, "z" * 100, 100),
    ("a" * 100, "a" * 100, 100),
    ("z" * 100, "z" * 100, 1),
    ("a" * 100, "z" * 100, 100),
    ("z" * 50, "z" * 50, 50),
]))
suite.add("13_long_run", "repeated_maximum", document([("a" * 100, "a" * 100, 100)] * 40))
suite.add("14_extreme", "combined_maxima", document([
    ("z" * 100, "z" * 100, 100) if index % 2 else ("a" * 100, "a" * 100, 100)
    for index in range(50)
]))
suite.add("15_envelope", "no_final_newline", "1\nab\nba\n1", raw=True)
suite.add("15_envelope", "crlf", "1\r\nab\r\nba\r\n1\r\n", raw=True)
suite.add("15_envelope", "tabs", "1\nab\tba\t1\n")
suite.add("15_envelope", "trailing_spaces", "1 \n ab \n ba \n 1 \n")
suite.skip("16_recursion", "the DP is three nested loops with no recursive call")
suite.skip("17_memory", "the state is two 105 by 105 int tables, under 100 KB")
suite.skip("18_precision", "happiness is at most 12200, exact in a 32-bit int")
suite.skip("19_collision", "characters are compared directly, no hashing is used")
suite.add("20_heuristic_trap", "greedy_takes_big_char", document([
    ("zab", "abz", 2),
    ("zabc", "abcz", 3),
    ("zab", "abz", 1),
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
