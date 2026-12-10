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

UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LOWER = "abcdefghijklmnopqrstuvwxyz"
MAX_LENGTH = 50000
MAX_CASES = 20


def suffix_array(text):
    n = len(text)
    if n <= 1:
        return [0] if n else []
    order = {character: index for index, character in enumerate(sorted(set(text)))}
    rank = [order[character] for character in text]
    positions = list(range(n))
    step = 1
    base = n + 1
    while True:
        keys = [(rank[i] + 1) * base + (rank[i + step] + 1 if i + step < n else 0) for i in range(n)]
        positions.sort(key=keys.__getitem__)
        next_rank = [0] * n
        classes = 0
        previous = -1
        for index in positions:
            key = keys[index]
            if key != previous:
                classes += 1
                previous = key
            next_rank[index] = classes - 1
        rank = next_rank
        if classes == n:
            return positions
        step <<= 1


def lcp_total(text, positions):
    n = len(text)
    rank = [0] * n
    for order_index, start in enumerate(positions):
        rank[start] = order_index
    total = 0
    height = 0
    for start in range(n):
        if rank[start] > 0:
            other = positions[rank[start] - 1]
            while start + height < n and other + height < n and text[start + height] == text[other + height]:
                height += 1
            total += height
            if height:
                height -= 1
        else:
            height = 0
    return total


def distinct_substrings(text):
    n = len(text)
    if n == 0:
        return 0
    return n * (n + 1) // 2 - lcp_total(text, suffix_array(text))


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    answers = [str(distinct_substrings(token)) for token in tokens[1:1 + count]]
    return "\n".join(answers) + "\n" if answers else ""


def brute_force(text):
    return len({text[i:j] for i in range(len(text)) for j in range(i + 1, len(text) + 1)})


assert distinct_substrings("ABABA") == 9
assert distinct_substrings("CCCCC") == 5
assert distinct_substrings("AAAA") == 4
assert distinct_substrings("ABC") == 6
assert oracle("2\nCCCCC\nABABA\n") == "5\n9\n"
assert oracle("0\n") == ""

checking = random.Random(4242)
for _ in range(120):
    sample = "".join(checking.choice("ABC") for _ in range(checking.randint(1, 9)))
    assert distinct_substrings(sample) == brute_force(sample), sample


def case_file(texts):
    return str(len(texts)) + "\n" + "".join(text + "\n" for text in texts)


def random_texts(rng, count, low, high, alphabet):
    return ["".join(rng.choice(alphabet) for _ in range(rng.randint(low, high))) for _ in range(count)]


def random_block(rng, count):
    texts = []
    for _ in range(count):
        length = rng.choice([rng.randint(1, 30), rng.randint(1, 200), rng.randint(1, 600)])
        alphabet_size = rng.randint(1, 26)
        if rng.random() < 0.5:
            alphabet = UPPER[:alphabet_size]
        else:
            alphabet = LOWER[:alphabet_size]
        texts.append("".join(rng.choice(alphabet) for _ in range(length)))
    return case_file(texts)


def exhaustive_blocks():
    binary = "AB"
    for length in range(1, 8):
        total = 2 ** length
        for start in range(0, total, 20):
            group = []
            for value in range(start, min(start + 20, total)):
                digits = []
                current = value
                for _ in range(length):
                    digits.append(binary[current % 2])
                    current //= 2
                group.append("".join(reversed(digits)))
            yield f"binary_l{length}_{start:03d}", case_file(group)
    ternary = "ABC"
    for length in range(1, 5):
        total = 3 ** length
        for start in range(0, total, 20):
            group = []
            for value in range(start, min(start + 20, total)):
                digits = []
                current = value
                for _ in range(length):
                    digits.append(ternary[current % 3])
                    current //= 3
                group.append("".join(reversed(digits)))
            yield f"ternary_l{length}_{start:03d}", case_file(group)


max_input = random_texts(random.Random(908070), MAX_CASES, MAX_LENGTH, MAX_LENGTH, UPPER)
max_output = random_texts(random.Random(807060), MAX_CASES, MAX_LENGTH, MAX_LENGTH, UPPER)
MAX_INPUT = case_file(max_input)
MAX_OUTPUT = case_file(max_output)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
PRINTABLE = "".join(chr(code) for code in range(33, 127))
MAX_MEMORY = case_file([PRINTABLE * (MAX_LENGTH // len(PRINTABLE) + 1),
                        PRINTABLE[::-1] * (MAX_LENGTH // len(PRINTABLE) + 1)])

suite = Suite("SUBST1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("latin-1")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample("2\nCCCCC\nABABA\n")

suite.add_many("02_tiny", [
    case_file(["A"]),
    case_file(["B"]),
    case_file(["A"] * MAX_CASES),
    case_file(["AA"]),
    case_file(["AAAA", "ABAB", "AABB"]),
    "0\n",
])

suite.add_many("03_boundary", [
    case_file(["A" * (MAX_LENGTH - 1)]),
    case_file(["A" * MAX_LENGTH]),
    case_file(["B" * MAX_LENGTH, "C" * (MAX_LENGTH - 1)]),
    case_file(list(UPPER[:MAX_CASES])),
    case_file(["AB"]),
    case_file(["BA"]),
    case_file(["A" * MAX_CASES]),
    case_file([UPPER[length % 26] * length for length in range(1, MAX_CASES + 1)]),
])

suite.add_many("04_structured", [
    case_file(["A" * 1000]),
    case_file(["a" * 1000]),
    case_file([(UPPER * 39)[:1000]]),
    case_file([UPPER[::-1] * 39]),
    case_file(["AB" * 500]),
    case_file(["A" * 400 + "B" * 400 + "A" * 200]),
    case_file(["ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 38 + "ABCDEFGHIJKLMNOPQRST"]),
    case_file(["aAbBcC" * 160]),
    case_file([("ABCDEFGHIJ" * 100)]),
    case_file([("ABCDEFGHIJ" * 90) + "X" + ("ABCDEFGHIJ" * 10)]),
    case_file(["A" * 200, "B" * 200, "AB" * 100, "BA" * 100, "AABB" * 50]),
    case_file(["AAAAABBBBB" * 100]),
])

adversarial = random.Random(20260601)
lower_max = random_texts(adversarial, MAX_CASES, MAX_LENGTH, MAX_LENGTH, LOWER)
upper_max = random_texts(adversarial, MAX_CASES, MAX_LENGTH, MAX_LENGTH, UPPER)
binary_max = random_texts(adversarial, MAX_CASES, MAX_LENGTH, MAX_LENGTH, "ab")
suite.add_many("05_adversarial", [
    case_file(lower_max),
    case_file(upper_max),
    case_file(binary_max),
])

suite.random_cases(random_block, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)

max_input = random_texts(random.Random(908070), MAX_CASES, MAX_LENGTH, MAX_LENGTH, UPPER)
suite.add("08_max_input", "random", MAX_INPUT)

max_output = random_texts(random.Random(807060), MAX_CASES, MAX_LENGTH, MAX_LENGTH, UPPER)
suite.add("09_max_output", "random", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "2\r\nCCCCC\r\nABABA\r\n",
    " 2 \nCCCCC\nABABA\n",
    "2\n\nCCCCC\n\nABABA\n",
    "3\nABABA\nABABA\nABABA\n",
    "20\n" + "".join(("A" if index % 2 == 0 else "AA") + "\n" for index in range(MAX_CASES)),
])

state_rng = random.Random(112233)
state_block = "".join(state_rng.choice(UPPER) for _ in range(2000))
state_other = "".join(state_rng.choice(UPPER) for _ in range(1500))
suite.add_many("11_state", [
    case_file([state_block] * MAX_CASES),
    case_file([state_block, state_other] * (MAX_CASES // 2)),
    case_file([state_block, "A" * 2000, state_block, "B" * 2000] * 5),
    case_file(["A" * 2000, "A" * 2000, "AB" * 1000, "AB" * 1000] * 5),
])

numeric_rng = random.Random(445566)
suite.add_many("12_numeric", [
    case_file(["A" * MAX_LENGTH, "AB" * (MAX_LENGTH // 2), "".join(numeric_rng.choice(UPPER) for _ in range(MAX_LENGTH))]),
    case_file(["".join(numeric_rng.choice(UPPER) for _ in range(MAX_LENGTH)) for _ in range(2)]),
    case_file(["Z" * MAX_LENGTH, "ZY" * (MAX_LENGTH // 2)]),
])

suite.add("13_long_run", "twenty_max", case_file(
    [("ABCDEFGHIJKLMNOPQRSTUVWXYZ" * (MAX_LENGTH // 26 + 1))[:MAX_LENGTH]] * MAX_CASES))
suite.add("14_extreme", "combined_maximum", case_file(
    [("AB" * (MAX_LENGTH // 2)) if index % 2 == 0 else (UPPER * (MAX_LENGTH // 26 + 1))[:MAX_LENGTH]
     for index in range(MAX_CASES)]))
suite.add("15_envelope", "no_final_newline", "2\nCCCCC\nABABA", raw=True)
suite.add("15_envelope", "huge_single_token", "1\n" + "A" * MAX_LENGTH, raw=True)
suite.add("15_envelope", "tabs_crlf", "2\r\nABABA\r\nCCCCC\r\n", raw=True)
suite.add("15_envelope", "leading_spaces", " 2\n  CCCCC\n  ABABA\n")
suite.skip("16_recursion",
           "the suffix automaton is built by an iterative extend loop with no recursion")
suite.add("17_memory", "printable_alphabet", MAX_MEMORY)
suite.skip("18_precision",
           "the answer is an exact 64-bit integer count of substrings with no floating point")
suite.skip("19_collision",
           "transitions are a flat indexed array, not a hash container, so no key set can collide")
suite.skip("20_heuristic_trap",
           "the automaton counts every distinct substring exactly, so there is no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
