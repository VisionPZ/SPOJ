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

SAMPLE = "ab\nbc\ncd\nabacaba\nabaaba\nx\n"
MAX_LENGTH = 100000
MAX_INPUT_CASES = 10
OUTPUT_CASES = 100000
LONG_RUN_CASES = 5


def prefix_function(text):
    pi = [0] * len(text)
    for index in range(1, len(text)):
        fallback = pi[index - 1]
        while fallback > 0 and text[index] != text[fallback]:
            fallback = pi[fallback - 1]
        if text[index] == text[fallback]:
            fallback += 1
        pi[index] = fallback
    return pi


def overlap(left, right):
    return prefix_function(right + "#" + left)[-1]


def keep(strings):
    kept = []
    for index, value in enumerate(strings):
        inside = False
        for other_index, other in enumerate(strings):
            if index == other_index:
                continue
            if value in other:
                if len(other) == len(value) and other_index > index:
                    continue
                inside = True
                break
        if not inside:
            kept.append(value)
    return kept


def solve(strings):
    kept = keep(strings)
    best = None
    for order in itertools.permutations(range(len(kept))):
        total = len(kept[order[0]])
        for position in range(1, len(order)):
            total += len(kept[order[position]]) - overlap(
                kept[order[position - 1]], kept[order[position]])
        if best is None or total < best:
            best = total
    return best


def oracle(text):
    tokens = text.split()
    answers = []
    for index in range(0, len(tokens), 3):
        answers.append(str(solve(tokens[index:index + 3])))
    return "\n".join(answers) + "\n"


def brute(strings):
    best = None
    for order in itertools.permutations(strings):
        candidates = {order[0]}
        for value in order[1:]:
            following = set()
            for current in candidates:
                for size in range(min(len(current), len(value)), -1, -1):
                    if current.endswith(value[:size]):
                        following.add(current + value[size:])
                if current in value:
                    following.add(value)
            candidates = following
        for candidate in candidates:
            if best is None or len(candidate) < best:
                best = len(candidate)
    return best


def brute_bfs(strings):
    alphabet = sorted(set("".join(strings)))
    low = max(len(value) for value in strings)
    high = sum(len(value) for value in strings)
    for length in range(low, high + 1):
        for letters in itertools.product(alphabet, repeat=length):
            text = "".join(letters)
            if all(value in text for value in strings):
                return length
    return high


assert oracle(SAMPLE) == "4\n11\n"

for trial in range(300):
    generator = random.Random(4100 + trial)
    strings = ["".join(generator.choice("ab") for _ in range(generator.randint(1, 3)))
               for _ in range(3)]
    assert solve(strings) == brute(strings), strings
    if sum(len(value) for value in strings) <= 7 and len(set("".join(strings))) <= 2:
        assert solve(strings) == brute_bfs(strings), strings

SHORT = ["a", "b", "aa", "ab", "ba", "bb"]
for triple in itertools.product(SHORT, repeat=3):
    assert solve(list(triple)) == brute(list(triple)), triple
    assert solve(list(triple)) == brute_bfs(list(triple)), triple


def document(cases):
    return "".join("\n".join(case) + "\n" for case in cases)


def repeat_to(pattern, length):
    return (pattern * (length // len(pattern) + 1))[:length]


def fibonacci_word(length):
    previous = "a"
    current = "ab"
    while len(current) < length:
        previous, current = current, current + previous
    return current[:length]


generator = random.Random(20261214)

MAX_INPUT_DOCUMENT = []
for index in range(MAX_INPUT_CASES):
    pattern = ("a", "ab", "abc")[index % 3]
    MAX_INPUT_DOCUMENT.append([
        repeat_to(pattern, MAX_LENGTH),
        "".join(generator.choices("ab", k=MAX_LENGTH)),
        "".join(generator.choices("abcdefghijklmnopqrstuvwxyz", k=MAX_LENGTH)),
    ])
MAX_INPUT = document(MAX_INPUT_DOCUMENT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_DOCUMENT = []
for index in range(OUTPUT_CASES):
    shape = index % 4
    if shape == 0:
        MAX_OUTPUT_DOCUMENT.append(["a", "a", "a"])
    elif shape == 1:
        MAX_OUTPUT_DOCUMENT.append(["ab", "ab", "ab"])
    elif shape == 2:
        MAX_OUTPUT_DOCUMENT.append(["a", "b", "c"])
    else:
        MAX_OUTPUT_DOCUMENT.append(["aa", "a", "ab"])
MAX_OUTPUT = document(MAX_OUTPUT_DOCUMENT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

LONG_RUN = document([[repeat_to(pattern, MAX_LENGTH)] * 3
                     for pattern in ("ab", "abc", "aab", "ba", "abcd")])

EXTREME = document([[
    "a" * MAX_LENGTH,
    repeat_to("ab", MAX_LENGTH),
    repeat_to("aab", MAX_LENGTH),
]])

MEMORY = document([
    [repeat_to("z", MAX_LENGTH), repeat_to("zy", MAX_LENGTH),
     repeat_to("zyx", MAX_LENGTH)],
    [fibonacci_word(MAX_LENGTH), fibonacci_word(MAX_LENGTH)[::-1],
     repeat_to("abc", MAX_LENGTH)],
    ["".join(generator.choices("ab", k=MAX_LENGTH)) for _ in range(3)],
])

suite = Suite("CF25E", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["a", "a", "a"]]),
    document([["a", "b", "a"]]),
    document([["a", "b", "c"]]),
    document([["ab", "a", "b"]]),
    document([["a", "aa", "aaa"]]),
    document([["z", "z", "z"]]),
])
suite.add_many("03_boundary", [
    document([["a", "b", "z"]]),
    document([["z", "z" * MAX_LENGTH, "z" * (MAX_LENGTH - 1)]]),
    document([["a" * MAX_LENGTH, "b" * MAX_LENGTH, "c" * MAX_LENGTH]]),
    document([["a", "a" * MAX_LENGTH, "a" * (MAX_LENGTH - 1)]]),
])
suite.add_many("04_structured", [
    document([["abc" * 1000] * 3]),
    document([["ab", "abc", "abcd"]]),
    document([["abcd", "abc", "ab"]]),
    document([[repeat_to("ab", 1000), repeat_to("ba", 1000),
               repeat_to("ab", 999) + "a"]]),
    document([["abc", "abc", "abd"]]),
])
suite.add_many("05_adversarial", [
    document([["a" * MAX_LENGTH] * 3]),
    document([["a" * (MAX_LENGTH - 1) + "b"] * 3]),
    document([[fibonacci_word(MAX_LENGTH), fibonacci_word(MAX_LENGTH)[:50000],
               fibonacci_word(MAX_LENGTH)[:MAX_LENGTH - 1]]]),
    document([[repeat_to("ab", MAX_LENGTH), repeat_to("ab", MAX_LENGTH - 1) + "a",
               repeat_to("ba", MAX_LENGTH)]]),
    document([["x" * (MAX_LENGTH - 2), "x" * (MAX_LENGTH - 2) + "y",
               "x" * (MAX_LENGTH - 2) + "z"]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, count)):
        alphabet = "ab"[:rng.randint(1, 2)] + "c"[:rng.randint(0, 1)]
        cases.append(["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 60)))
                      for _ in range(3)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    triples = list(itertools.product(SHORT, repeat=3))
    for index in range(0, len(triples), 12):
        yield f"g{index:03d}", document([list(triple) for triple in triples[index:index + 12]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "ab\tbc\tcd\n",
    "ab\r\nbc\r\ncd\r\n",
    "ab\nbc\ncd\n\nx\ny\nz\n",
    "ab \nbc \ncd \n",
    "  ab\n  bc\n  cd\n",
    "ab  bc   cd\n",
])
suite.add_many("11_state", [
    document([["ab", "bc", "cd"]] * 40),
    document([["ab", "bc", "cd"], ["cd", "bc", "ab"]] * 20),
    document([["a", "b", "c"], ["c", "b", "a"]] * 20),
])
suite.add_many("12_numeric", [
    document([["m" * MAX_LENGTH] * 3]),
    document([["a" * MAX_LENGTH, "a" * (MAX_LENGTH - 1), "a" * (MAX_LENGTH - 2)]]),
    document([["a", "a" * MAX_LENGTH, "a" * 50000]]),
])
suite.add("13_long_run", "five_max_cases", LONG_RUN)
suite.add("14_extreme", "combined_maxima", EXTREME)
suite.add("15_envelope", "no_final_newline", "xy\nyz\nzx", raw=True)
suite.add_many("15_envelope", [
    "xy\tyz\tzx\n",
    "pq\r\nqr\r\nrp\r\n",
    "pq \nqr \nrp \n",
    "\npq\nqr\nrp\n",
])
suite.skip("16_recursion", "the KMP prefix scan is iterative and the statement has no recursive structure")
suite.add("17_memory", "three_max_cases", MEMORY)
suite.skip("18_precision", "all arithmetic is exact integer string lengths; the statement has no floating-point values")
suite.add_many("19_collision", [
    document([["a" * 1000, "a" * 1000 + "b", "a" * 1000 + "c"]]),
    document([[repeat_to("ab", 1000), repeat_to("ba", 1000), "a" * 1000 + "b" * 1000]]),
])
suite.add_many("20_heuristic_trap", [
    document([["aba", "ba", "ab"]]),
    document([["xabcdef", "bcdefabcde", "abcdefy"]]),
])

assert solve(["aba", "ba", "ab"]) == 3
assert solve(["xabcdef", "bcdefabcde", "abcdefy"]) == 14

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
