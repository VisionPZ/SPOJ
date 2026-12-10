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


def epsilon_closure(states, pattern):
    closed = set(states)
    stack = list(states)
    while stack:
        state = stack.pop()
        if state < len(pattern) and pattern[state] in "?*":
            following = state + 1
            if following not in closed:
                closed.add(following)
                stack.append(following)
    return closed


def independent_match(pattern, subject):
    reachable = epsilon_closure({0}, pattern)
    for character in subject:
        moved = set()
        for state in reachable:
            if state >= len(pattern):
                continue
            token = pattern[state]
            if token == '*':
                moved.add(state)
            elif token == '?':
                moved.add(state + 1)
            elif 'a' <= token <= 'z' and token == character:
                moved.add(state + 1)
        reachable = epsilon_closure(moved, pattern)
        if not reachable:
            return "No"
    return "Yes" if len(pattern) in reachable else "No"


def bitset_match(pattern, subject):
    subject_length = len(subject)
    full_mask = (1 << (subject_length + 1)) - 1
    letter_masks = {}
    for position, character in enumerate(subject):
        if 'a' <= character <= 'z':
            letter_masks[character] = letter_masks.get(character, 0) | (
                1 << (position + 1))
    current = 1
    for token in pattern:
        if token == '*':
            if current == 0:
                return "No"
            lowest = (current & -current).bit_length() - 1
            current = full_mask ^ ((1 << lowest) - 1)
        elif token == '?':
            current = (current | (current << 1)) & full_mask
        elif 'a' <= token <= 'z':
            current = ((current << 1) & letter_masks.get(token, 0)) & full_mask
        else:
            return "No"
        if current == 0:
            return "No"
    return "Yes" if (current >> subject_length) & 1 else "No"


def match_case(pattern, subject):
    if len(pattern) * (len(subject) + 1) <= 200000:
        return independent_match(pattern, subject)
    return bitset_match(pattern, subject)


def oracle(input_text):
    raw_lines = input_text.split("\n")
    if input_text.endswith("\n"):
        raw_lines.pop()
    lines = [line[:-1] if line.endswith("\r") else line for line in raw_lines]
    case_count = int(lines[0].strip())
    answers = []
    line_index = 1
    for _ in range(case_count):
        pattern = lines[line_index]
        subject = lines[line_index + 1]
        line_index += 2
        answers.append(match_case(pattern, subject))
    return "\n".join(answers) + "\n"


def block(cases):
    if not 1 <= len(cases) <= 50:
        raise ValueError(f"block has {len(cases)} cases, outside 1..50")
    parts = [str(len(cases))]
    for pattern, subject in cases:
        parts.append(pattern)
        parts.append(subject)
    return "\n".join(parts) + "\n"


SAMPLE = """5
a?b
acb
a?b
abbb
a*b
abbbb
a*b
asbdfuisdhfsbdfsdfb
abb

bb
"""

assert oracle(SAMPLE) == "Yes\nNo\nYes\nYes\nNo\n"
assert independent_match("a?b", "ab") == "Yes"
assert independent_match("a?b", "abbb") == "No"
assert independent_match("", "") == "Yes"
assert bitset_match("a?b", "ab") == "Yes"
assert bitset_match("a?b", "abbb") == "No"

small_patterns = [""]
for length in range(1, 4):
    for value in range(4 ** length):
        digits = []
        current = value
        for _ in range(length):
            digits.append("ab?*"[current % 4])
            current //= 4
        small_patterns.append("".join(reversed(digits)))
small_subjects = [""]
for length in range(1, 4):
    for value in range(2 ** length):
        digits = []
        current = value
        for _ in range(length):
            digits.append("ab"[current % 2])
            current //= 2
        small_subjects.append("".join(reversed(digits)))
for small_pattern in small_patterns:
    for small_subject in small_subjects:
        assert independent_match(small_pattern, small_subject) == bitset_match(
            small_pattern, small_subject)

checker = random.Random(97531)
for _ in range(3000):
    pattern_length = checker.randint(0, 8)
    subject_length = checker.randint(0, 10)
    random_pattern = "".join(
        checker.choice("abc?*") for _ in range(pattern_length))
    random_subject = "".join(
        checker.choice("abc") for _ in range(subject_length))
    assert independent_match(random_pattern, random_subject) == bitset_match(
        random_pattern, random_subject)


suite = Suite("AUTOMATA", oracle, ROOT, level=2,
              max_input_bytes=1000103, max_output_bytes=200)
suite.sample(SAMPLE)

suite.add("02_tiny", "empty_and_single", block([
    ("", ""), ("", "a"), ("a", ""), ("?", ""), ("*", ""),
    ("?", "a"), ("*", "a"), ("a", "a"), ("a", "b"),
    ("?", "ab"), ("??", ""), ("??", "a"), ("??", "ab"), ("??", "abc"),
    ("a*", ""), ("*a", ""), ("ab", "a"), ("ab", "ab"), ("ab", "abc"),
    ("?*?", "a"), ("*?*", "ab"), ("a?b", "ab"),
]))

suite.add("03_boundary", "minimums", block([
    ("", "a"), ("a", ""), ("?", ""), ("*", ""), ("?", "a"),
    ("*", "a"), ("a", "a"), ("a?", ""), ("?a", ""), ("a?", "a"),
    ("?a", "a"), ("a?b", "b"),
]))

suite.add("03_boundary", "maximum_length", block([
    ("a" * 10000, "a" * 10000),
    ("a" * 10000, "a" * 9999 + "b"),
    ("a" * 10000, "a" * 9999),
    ("a" * 9999 + "?", "a" * 9999),
    ("a" * 9999 + "?", "a" * 10000),
    ("?" + "a" * 9999, "a" * 10000),
    ("?" + "a" * 9999, "a" * 9998 + "b"),
    ("a" * 5000 + "?" + "b" * 4999, "a" * 5000 + "b" * 5000),
    ("a" * 5000 + "?" + "b" * 4999, "a" * 5000 + "c" + "b" * 4999),
    ("a" * 5000 + "*" + "b" * 4999, "a" * 5000 + "c" * 4999 + "b" * 4999),
    ("*" + "a" * 9999, "b" * 5000 + "a" * 9999),
    ("*" * 5000 + "a" * 5000, "a" * 5000),
]))

suite.add("04_structured", "equal_and_reverse", block([
    ("a" * 500, "a" * 500),
    ("a" * 500, "a" * 499 + "b"),
    ("a" * 500 + "*", "a" * 500),
    ("*" + "a" * 500, "a" * 500),
    ("ab" * 250, "ba" * 250),
    ("*" + "ab" * 250, "ba" * 250),
    ("ba" * 250 + "*", "ba" * 250),
    ("a" * 100 + "?" * 100 + "a" * 100, "a" * 300),
    ("a" * 100 + "?" * 100 + "a" * 100, "a" * 301),
    ("a" * 100 + "?" * 100 + "a" * 100, "a" * 100 + "b" * 100 + "a" * 100),
]))

suite.add("04_structured", "alternating_and_clustered", block([
    ("?a" * 250, "a" * 500),
    ("a?" * 250, "a" * 500),
    ("abc" * 100, "abc" * 100),
    ("abc" * 100, "abd" + "abc" * 99),
    ("a*b*c*", "abc"),
    ("a*b*c*", "aaabbbccc"),
    ("a*b*c*", "acb"),
    ("*a*b*c*", "zzzaaabbbccc"),
    ("a" * 50 + "*" + "b" * 50 + "*" + "c" * 50,
     "a" * 50 + "b" * 50 + "c" * 50),
    ("?*?*?*", "abcdef"),
]))

suite.add("05_adversarial", "optional_character", block([
    ("a?b", "ab"), ("a?b", "acb"), ("a?b", "abb"), ("a?b", "abbb"),
    ("?abc", "abc"), ("abc?", "abc"), ("a?b?c", "abc"), ("a?b?c", "abbc"),
    ("a?*b*", "ab"), ("a?*b*", "adb"), ("a*b", "adb"), ("a?b", "adb"),
    ("*?*", "a"), ("?*?", "a"), ("a*b?", "ab"), ("?*?*?", "a"),
    ("?????", "a"), ("?????", "abcde"), ("?????", "abcdef"),
    ("?????", "abcd"),
]))

suite.add("05_adversarial", "optional_runs", block([
    ("?" * 1000, "a" * 1000),
    ("a" + "?" * 1000 + "b", "ab"),
    ("a" + "?" * 1000 + "b", "a" + "c" * 1000 + "b"),
    ("a" + "?" * 1000 + "b", "a" + "c" * 1001 + "b"),
    ("a" + "?" * 1000 + "b", "a" + "c" * 999 + "b"),
    ("a" + "?" * 1000 + "b", "a" + "c" * 1000 + "d" + "b"),
    ("*" * 100, "a" * 1000),
    ("a" + "*" * 100 + "b", "a" + "c" * 500 + "b"),
    ("?" * 999 + "a", "a" * 1000),
    ("a" + "?" * 999, "a" * 1000),
]))

suite.add("05_adversarial", "word_shift_chain", block([
    ("a" + "?" * 63, "a" * 64),
    ("a" + "?" * 64, "a" * 65),
    ("a" + "?" * 65, "a" * 66),
    ("a" + "*" * 63 + "b", "a" + "c" * 64 + "b"),
    ("a" + "*" * 64 + "b", "a" + "c" * 65 + "b"),
    ("a" + "*" * 65 + "b", "a" + "c" * 66 + "b"),
    ("?" * 64 + "a", "a" * 64 + "b"),
    ("?" * 128 + "a", "a" * 128 + "b"),
    ("*a" * 500, "a" * 1000),
    ("a*" * 500, "a" * 1000),
]))


def random_block(rng, count):
    cases = []
    for _ in range(count):
        pattern_length = rng.randint(1, 24)
        parts = []
        for _ in range(pattern_length):
            roll = rng.random()
            if roll < 0.25:
                parts.append('?')
            elif roll < 0.40:
                parts.append('*')
            else:
                parts.append(rng.choice("abc"))
        subject_length = rng.randint(0, 30)
        subject = "".join(rng.choice("abc") for _ in range(subject_length))
        cases.append(("".join(parts), subject))
    return block(cases)


for seed in range(32):
    generator = random.Random(20261207 + seed * 7919)
    for part in range(4):
        suite.add("06_random", f"s{seed:02d}p{part}",
                  random_block(generator, 50), seed=seed)


def exhaustive_blocks():
    patterns = []
    for length in range(1, 4):
        for value in range(4 ** length):
            digits = []
            current = value
            for _ in range(length):
                digits.append("ab?*"[current % 4])
                current //= 4
            patterns.append("".join(reversed(digits)))
    subjects = [""]
    for length in range(1, 4):
        for value in range(2 ** length):
            digits = []
            current = value
            for _ in range(length):
                digits.append("ab"[current % 2])
                current //= 2
            subjects.append("".join(reversed(digits)))
    block_cases = []
    index = 0
    for pattern in patterns:
        for subject in subjects:
            block_cases.append((pattern, subject))
            if len(block_cases) == 50:
                yield f"g{index:03d}", block(block_cases)
                index += 1
                block_cases = []
    if block_cases:
        yield f"g{index:03d}", block(block_cases)


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "legal_maximum", block(
    [("a" * 10000, "a" * 10000) for _ in range(50)]))

suite.add("09_max_output", "fifty_yes", block(
    [("*", "a") for _ in range(50)]))

suite.add("10_format", "crlf", "2\r\na?b\r\nab\r\n?\r\n\r\n")
suite.add("10_format", "empty_subject_lines",
          "3\na\n\n*\n\na?b\nab\n")
suite.add("10_format", "leading_zero_count", "01\n*\nz\n")
suite.add("10_format", "trailing_blank", "2\n*\na\n*\nb\n\n")

suite.add("11_state", "repeated_mixed", block([
    ("a?b", ["ab", "abb", "abbb", ""][index % 4]) if index % 2 == 0 else
    ("?a?", ["a", "b", "ab", "ba"][index % 4])
    for index in range(50)
]))
suite.add("11_state", "leaked_masks", block([
    ("*a*", ["a", "b", "xxaxx", "xxx"][index % 4]) for index in range(50)
]))
suite.add("11_state", "alternating_lengths", block([
    ("a" * (1 + 2 * (index % 25)) + "?", "a" * (2 + 2 * (index % 25)))
    for index in range(50)
]))

suite.add("12_numeric", "word_boundaries", block(
    [("?" * length, "a" * length) for length in
     (63, 64, 65, 127, 128, 129, 191, 192, 193, 255, 256, 257)] +
    [("a" * length + "?", "a" * (length + 1)) for length in
     (62, 63, 64, 126, 127, 128, 254, 255, 256)] +
    [("?" + "a" * length, "a" * (length + 1)) for length in
     (62, 63, 64, 126, 127, 128)]
))
suite.add("12_numeric", "maximum_edges", block([
    ("a" * 9999 + "?", "a" * 9999),
    ("a" * 9999 + "?", "a" * 10000),
    ("?" + "a" * 9999, "a" * 10000),
    ("a" * 10000, "a" * 9999),
    ("a" * 9999 + "b", "a" * 10000),
    ("?" * 500 + "a" * 9500, "a" * 10000),
]))

suite.add("13_long_run", "maximum_optional_run", block(
    [("a" * 9999 + "?", "a" * 10000) for _ in range(50)]))

suite.add("14_extreme", "combined_maxima", block(
    [("?" * 10000, "a" * 10000) for _ in range(50)]))

suite.add("15_envelope", "no_trailing_newline", "2\na?b\nab\n*\nzzz",
          raw=True)
suite.add("15_envelope", "consecutive_empty_lines", block([
    ("", ""), ("", ""), ("", "a"), ("a", ""),
]))
suite.add("15_envelope", "empty_pattern_and_subject", block([
    ("", "abc"), ("abc", ""), ("", ""), ("?", ""), ("*", ""),
]))
suite.add("15_envelope", "huge_single_token", block([
    ("a" * 10000, "a" * 9999),
]))

suite.skip("16_recursion",
           "The statement defines only a flat pattern and a flat subject "
           "string, so no recursive structure can occur.")
suite.add("17_memory", "largest_letter_table", block(
    [("a" * 10000, "a" * 9999 + "b") for _ in range(50)]))
suite.skip("18_precision",
           "The statement matches characters exactly and has no numeric or "
           "floating-point value to round.")
suite.skip("19_collision",
           "Matching is exact bit-parallel dynamic programming with no hash "
           "container that could collide.")
suite.add("20_heuristic_trap", "optional_not_single", block([
    ("a?b", "ab"), ("a?b", "acb"), ("a?b", "abb"), ("a?b", "abbb"),
    ("ab?c", "abc"), ("ab?c", "ac"), ("a?*b*", "ab"), ("a?*b*", "adb"),
    ("?a", "a"), ("a?", "a"), ("??", ""), ("??", "a"),
    ("a*b?c", "abc"), ("a*b?c", "abxc"),
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
