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


def match_pattern(pattern, text):
    pattern_length = len(pattern)

    def epsilon_closure(states):
        closed = set(states)
        stack = list(states)
        while stack:
            state = stack.pop()
            if state < pattern_length and pattern[state] in "?*":
                following = state + 1
                if following not in closed:
                    closed.add(following)
                    stack.append(following)
        return closed

    states = epsilon_closure({0})
    for character in text:
        following = set()
        for state in states:
            if state >= pattern_length:
                continue
            token = pattern[state]
            if token == '*':
                following.add(state)
            elif token == '?' or token == character:
                following.add(state + 1)
        states = epsilon_closure(following)
        if not states:
            return "No"
    return "Yes" if pattern_length in states else "No"


def oracle(input_text):
    tokens = input_text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    answers = []
    position = 1
    for _ in range(case_count):
        pattern = tokens[position]
        subject = tokens[position + 1]
        position += 2
        answers.append(match_pattern(pattern, subject))
    return "\n".join(answers) + "\n"


def block(cases):
    if not 1 <= len(cases) <= 50:
        raise ValueError(f"block has {len(cases)} cases, outside 1..50")
    lines = [str(len(cases))]
    for pattern, subject in cases:
        lines.append(pattern)
        lines.append(subject)
    return "\n".join(lines) + "\n"


assert oracle("""5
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
""") == "Yes\nNo\nYes\nYes\nNo\n"
assert [match_pattern(pattern, subject) for pattern, subject in [
    ("a?b", "ab"), ("a?b", "abbb"), ("a?*b*", "ab"), ("abb", "bb"),
]] == ["Yes", "No", "Yes", "No"]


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

suite = Suite("AUTOMATA", oracle, ROOT)
suite.sample(SAMPLE)

suite.add("02_tiny", "shapes", block([
    ("a", "a"), ("a", "b"), ("?", "a"), ("*", "a"), ("**", "ab"),
    ("a?", "a"), ("?a", "a"), ("a?b", "ab"), ("*a*", "a"),
    ("a*b", "ab"), ("a*b", "a"), ("ab", "abb"), ("ab", "a"),
    ("abc", "abc"), ("*?", "a"), ("?*", "a"), ("???", "ab"),
    ("a??b", "ab"), ("a??b", "axb"), ("a??b", "axxb"),
    ("?", "z"), ("*", "z"), ("a*a", "aa"), ("a*a", "aba"),
]))

suite.add("03_boundary", "minimums", block([
    ("a", "a"), ("?", "a"), ("*", "a"), ("a?", "a"), ("?a", "a"),
    ("a*", "a"), ("*a", "a"), ("ab", "ab"), ("ab", "ba"),
    ("a?b", "ab"), ("a?b", "b"), ("*", "z"),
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
    ("a" * 5000 + "?" + "b" * 4999, "a" * 5000 + "c" + "b" * 4998),
    ("a" * 5000 + "*" + "b" * 10, "a" * 5000 + "c" * 4980 + "b" * 10),
    ("a" * 5000 + "*" + "b" * 10, "a" * 5000 + "b" * 9),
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
    ("a" * 50 + "*" + "b" * 50 + "*" + "c" * 50, "a" * 50 + "b" * 50 + "c" * 50),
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

suite.add("05_adversarial", "zero_option_mix", block([
    ("a?b", "ab") if index % 3 == 0 else
    ("a?b", "abb") if index % 3 == 1 else
    ("a?b", "abbb")
    for index in range(50)
]))


def random_block(rng, count):
    alphabet = "abc"
    cases = []
    for _ in range(count):
        pattern_length = rng.randint(1, 40)
        parts = []
        for _ in range(pattern_length):
            choice = rng.random()
            if choice < 0.22:
                parts.append('?')
            elif choice < 0.38:
                parts.append('*')
            else:
                parts.append(rng.choice(alphabet))
        subject_length = rng.randint(1, 60)
        subject = "".join(rng.choice(alphabet) for _ in range(subject_length))
        cases.append(("".join(parts), subject))
    return block(cases)


suite.random_cases(random_block, seeds=16, per_seed=50)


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
    subjects = []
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


def maximal_cases():
    cases = []
    for _ in range(12):
        cases.append(("a" * 10000, "a" * 10000))
    for _ in range(12):
        cases.append(("a" * 9999 + "b", "a" * 10000))
    for _ in range(13):
        cases.append(("?" + "a" * 9999, "a" * 10000))
    for _ in range(13):
        cases.append(("*", "a" * 10000))
    return cases


suite.add("08_max_input", "legal_maximum", block(maximal_cases()))

suite.add("09_max_output", "fifty_yes", block([
    ("*", chr(97 + index % 26)) for index in range(50)
]))

suite.add("10_format", "crlf", "2\r\na?b\r\nab\r\n?\r\na\r\n")
suite.add("10_format", "blank_lines", "\n2\n\na?b\n\nab\n\n*\n\na\n\n")
suite.add("10_format", "sample_layout", "3\na?b\nacb\n\nabb\nbb\n\n*a*\nxxaxx\n")

suite.add("11_state", "repeated_mixed", block([
    ("a?b", ["ab", "abb", "abbb"][index % 3]) if index % 2 == 0 else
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

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
