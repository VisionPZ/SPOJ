#!/usr/bin/env python3
import random
import sys
from collections import deque
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_TESTS = 50
MAX_SOLDIERS = 20000
ALPHABET = "abcdefghijklmnopqrstuvwxyz"
SAMPLE = """2
3 2
rgg
3 3
rgg
"""


def brute_answer(colors, width):
    length = len(colors)
    full = (1 << length) - 1
    parts_by_color = {}
    for position, color in enumerate(colors):
        parts_by_color[color] = parts_by_color.get(color, 0) | (1 << position)
    windows = []
    window_bits = (1 << width) - 1
    for start in range(length - width + 1):
        window = window_bits << start
        windows.append((window, [window & parts for parts in parts_by_color.values()]))
    distance = [-1] * (full + 1)
    distance[0] = 0
    queue = deque([0])
    while queue:
        covered = queue.popleft()
        if covered == full:
            return distance[covered]
        step = distance[covered] + 1
        for window, color_parts in windows:
            next_covered = covered | window
            if distance[next_covered] >= 0:
                continue
            visible = window & ~covered
            if visible:
                allowed = False
                for part in color_parts:
                    if visible & ~part == 0:
                        allowed = True
                        break
                if not allowed:
                    continue
            distance[next_covered] = step
            queue.append(next_covered)
    return -1


def run_lengths(colors):
    return [len(list(group)) for _, group in groupby(colors)]


def answer_from_runs(colors, width):
    lengths = run_lengths(colors)
    if max(lengths) < width:
        return -1
    return sum((length + width - 1) // width for length in lengths)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    cursor = 1
    answers = []
    for _ in range(count):
        length = int(tokens[cursor])
        width = int(tokens[cursor + 1])
        cursor += 2
        colors = tokens[cursor]
        cursor += 1
        if len(colors) != length:
            raise ValueError("case length mismatch")
        answers.append(str(brute_answer(colors, width)))
    return "\n".join(answers) + "\n"


def case_block(cases):
    lines = [str(len(cases))]
    for length, width, colors in cases:
        lines.append(f"{length} {width}")
        lines.append(colors)
    return "\n".join(lines) + "\n"


def expected_block(cases):
    answers = []
    for length, width, colors in cases:
        if len(colors) != length:
            raise ValueError("case length mismatch")
        answers.append(str(answer_from_runs(colors, width)))
    return "\n".join(answers) + "\n"


assert brute_answer("rgg", 2) == 2
assert brute_answer("rgg", 3) == -1
assert brute_answer("rgggr", 3) == 3
assert brute_answer("aab", 2) == 2
assert brute_answer("aabcdefg", 2) == 7
assert brute_answer("aaab", 2) == 3
assert brute_answer("aaaaa", 2) == 3

for length in range(1, 8):
    total = 1 << length
    for value in range(total):
        text = "".join("b" if (value >> position) & 1 else "a" for position in range(length))
        for width in range(1, length + 1):
            assert answer_from_runs(text, width) == brute_answer(text, width)

suite = Suite("AMR12I", oracle, ROOT)
suite.sample(SAMPLE)

tiny_cases = [
    (1, 1, "a"),
    (2, 1, "ab"),
    (2, 2, "aa"),
    (2, 2, "ab"),
    (3, 2, "aab"),
    (3, 2, "aba"),
    (3, 3, "aba"),
    (5, 3, "rgggr"),
    (5, 1, "abcde"),
    (8, 8, "zzzzzzzz"),
]
suite.add("02_tiny", "minmax", case_block(tiny_cases))

boundary_cases = [
    (1, 1, "a"),
    (1, 1, "z"),
    (2, 2, "ab"),
    (3, 2, "aab"),
    (MAX_SOLDIERS, MAX_SOLDIERS, "a" * MAX_SOLDIERS),
    (MAX_SOLDIERS, MAX_SOLDIERS - 1, "a" * MAX_SOLDIERS),
    (MAX_SOLDIERS - 1, MAX_SOLDIERS - 2, "b" * (MAX_SOLDIERS - 1)),
    (MAX_SOLDIERS, MAX_SOLDIERS, "a" * (MAX_SOLDIERS - 1) + "b"),
    (MAX_SOLDIERS, 1, "c" * MAX_SOLDIERS),
]
suite.add("03_boundary", "limits", case_block(boundary_cases),
          expected=expected_block(boundary_cases))

structured_cases = [
    (12, 3, "aaaaaaaaaaaa"),
    (12, 1, "abcdefghijkl"),
    (12, 2, "abababababab"),
    (12, 4, "aaabbbcccddd"),
    (12, 3, "aaabbbaaabbb"),
    (10, 3, "aaaaabbbbb"),
    (12, 2, "aabbaabbaabb"),
    (12, 5, "aaaaaaaaaaaa"),
]
suite.add("04_structured", "shapes", case_block(structured_cases))

adversarial_cases = [
    (3, 2, "aab"),
    (4, 2, "aaab"),
    (5, 3, "rgggr"),
    (8, 2, "aabcdefg"),
    (6, 3, "abbbba"),
    (7, 2, "baaaabb"),
    (9, 3, "aaabababa"),
]
suite.add("05_adversarial", "last-stroke", case_block(adversarial_cases))
scaled_adversarial = [
    (MAX_SOLDIERS, 3, "a" * (MAX_SOLDIERS - 2) + "bb"),
]
suite.add("05_adversarial", "scaled", case_block(scaled_adversarial),
          expected=expected_block(scaled_adversarial))


def random_block(rng, count):
    cases = []
    for _ in range(count):
        length = rng.randint(1, 10)
        width = rng.randint(1, length)
        alphabet = ALPHABET[:rng.choice((2, 2, 3, 4, 5))]
        colors = "".join(rng.choice(alphabet) for _ in range(length))
        cases.append((length, width, colors))
    return case_block(cases)


suite.random_cases(random_block, seeds=16, per_seed=MAX_TESTS)


def exhaustive_blocks():
    for length in range(1, 9):
        total = 1 << length
        for width in range(1, length + 1):
            for start in range(0, total, MAX_TESTS):
                cases = []
                for value in range(start, min(start + MAX_TESTS, total)):
                    colors = "".join("b" if (value >> position) & 1 else "a"
                                     for position in range(length))
                    cases.append((length, width, colors))
                yield f"n{length}_k{width}_{start:03d}", case_block(cases)


suite.exhaustive_cases(exhaustive_blocks)


def max_input_cases():
    cases = []
    for index in range(10):
        cases.append((MAX_SOLDIERS, MAX_SOLDIERS - index, "a" * MAX_SOLDIERS))
    left_lengths = [1, 2, 3, 4, 5, 9998, 9999, 10000, 19997, 19998]
    widths = [2, 3, 4, 5, 7, 2, 3, 4, 5, 7]
    for left, width in zip(left_lengths, widths):
        cases.append((MAX_SOLDIERS, width, "a" * left + "b" * (MAX_SOLDIERS - left)))
    block_lengths = [1, 2, 3, 5, 7, 13, 50, 100, 250, 500]
    for index, run_length in enumerate(block_lengths):
        block = "a" * run_length + "b" * run_length
        repeats = (MAX_SOLDIERS + len(block) - 1) // len(block)
        text = (block * repeats)[:MAX_SOLDIERS]
        width = run_length - 1 if index % 2 == 0 else run_length + 1
        cases.append((MAX_SOLDIERS, max(1, min(MAX_SOLDIERS, width)), text))
    rng = random.Random(424242)
    wide_widths = [1, 2, 3, 4, 5, 10, 50, 500, 5000, 19999]
    for width in wide_widths:
        text = "".join(rng.choice(ALPHABET[:4]) for _ in range(MAX_SOLDIERS))
        cases.append((MAX_SOLDIERS, width, text))
    narrow_widths = [1, 1, 2, 2, 3, 3, 7, 7, 19999, 20000]
    for width in narrow_widths:
        text = "".join(rng.choice(ALPHABET) for _ in range(MAX_SOLDIERS))
        cases.append((MAX_SOLDIERS, width, text))
    return cases


max_input_cases = max_input_cases()
suite.add("08_max_input", "full", case_block(max_input_cases),
          expected=expected_block(max_input_cases))

max_output_cases = [(MAX_SOLDIERS, 1, "a" * MAX_SOLDIERS)] * MAX_TESTS
suite.add("09_max_output", "answers", case_block(max_output_cases),
          expected=expected_block(max_output_cases))

suite.add_many("10_format", [
    "2\r\n3 2\r\nrgg\r\n3 3\r\nrgg\r\n",
    "2\n3  2\nrgg\n5   3\nrgggr\n",
    "2\n3 2\nrgg\n5 3\nrgggr\n",
    "1\n5 3\nrgggr\n\n",
])

repeat_cases = [(5, 3, "rgggr")] * 30
suite.add("11_state", "repeat", case_block(repeat_cases))
mixed_cases = []
for _ in range(10):
    mixed_cases.extend([(3, 2, "aab"), (3, 2, "aba"), (5, 3, "rgggr")])
suite.add("11_state", "mixed", case_block(mixed_cases))
alternating_cases = []
for index in range(25):
    alternating_cases.append((8, 2 + index % 7, ("ab" * 4 if index % 2 == 0 else "aabbccdd")))
suite.add("11_state", "settings", case_block(alternating_cases))

numeric_cases = [
    (MAX_SOLDIERS, 1, "a" * MAX_SOLDIERS),
    (MAX_SOLDIERS, MAX_SOLDIERS, "z" * MAX_SOLDIERS),
    (MAX_SOLDIERS, MAX_SOLDIERS - 1, "z" * MAX_SOLDIERS),
    (MAX_SOLDIERS - 1, MAX_SOLDIERS - 1, "y" * (MAX_SOLDIERS - 1)),
    (MAX_SOLDIERS, 9999, "a" * 10000 + "b" * 10000),
    (MAX_SOLDIERS, 2, "a" * (MAX_SOLDIERS - 1) + "b"),
    (MAX_SOLDIERS, MAX_SOLDIERS - 1, "a" * 10000 + "b" * 10000),
]
suite.add("12_numeric", "extremes", case_block(numeric_cases),
          expected=expected_block(numeric_cases))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
