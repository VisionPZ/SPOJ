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

SAMPLE = "3\nababab\naaaa\nabcabc \n"
MAX_LENGTH = 1000000
MAX_CASES = 50
ALPHABET = "abcdefghijklmnopqrstuvwxyz"

MAX_INPUT_BYTES = len(str(MAX_CASES)) + 1 + MAX_CASES * (MAX_LENGTH + 1)
MAX_OUTPUT_BYTES = sum(len(f"Case {index}: {MAX_LENGTH - 1}\n")
                      for index in range(1, MAX_CASES + 1))


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    lines = []
    for case_index in range(case_count):
        word = tokens[case_index + 1]
        length = len(word)
        z = [0] * length
        left = 0
        right = 0
        borders = 0
        for index in range(1, length):
            if index < right:
                z[index] = min(right - index, z[index - left])
            while (index + z[index] < length
                   and word[z[index]] == word[index + z[index]]):
                z[index] += 1
            if index + z[index] > right:
                left = index
                right = index + z[index]
            if z[index] == length - index:
                borders += 1
        lines.append(f"Case {case_index + 1}: {borders}")
    return "\n".join(lines) + "\n"


def document(strings):
    return f"{len(strings)}\n" + "\n".join(strings) + "\n"


def repeat_pattern(pattern, length):
    return (pattern * (length // len(pattern) + 1))[:length]


assert oracle(SAMPLE) == "Case 1: 2\nCase 2: 3\nCase 3: 1\n"
assert oracle("1\naaaa\n") == "Case 1: 3\n"
assert oracle("1\nab\n") == "Case 1: 0\n"
assert oracle("1\nabcabc\n") == "Case 1: 1\n"
assert oracle(document(["a" * 1000])) == f"Case 1: {999}\n"

generator = random.Random(20261214)

MAX_INPUT_STRINGS = []
for index in range(MAX_CASES):
    alphabet = ALPHABET[:(2, 3, 5, 26)[index % 4]]
    MAX_INPUT_STRINGS.append("".join(generator.choices(alphabet, k=900001)))
MAX_INPUT = document(MAX_INPUT_STRINGS)

MAX_OUTPUT = document(["a" * MAX_LENGTH for _ in range(MAX_CASES)])

LONG_RUN = document([repeat_pattern("ab", MAX_LENGTH) for _ in range(12)])

EXTREME_STRINGS = [
    repeat_pattern("aab", MAX_LENGTH),
    "a" * MAX_LENGTH,
    repeat_pattern("abc", MAX_LENGTH),
    repeat_pattern("aabb", MAX_LENGTH),
    repeat_pattern("ab", MAX_LENGTH),
    repeat_pattern("aaab", MAX_LENGTH),
    "b" * MAX_LENGTH,
    ("a" * 500000) + ("b" * 500000),
    ("ab" * 250000) + ("ba" * 250000),
    ("a" * 999999) + "b",
]
EXTREME_STRINGS += ["".join(generator.choices(ALPHABET[:4], k=50000))
                    for _ in range(MAX_CASES - len(EXTREME_STRINGS))]
EXTREME = document(EXTREME_STRINGS)

suite = Suite("SUFEQPRE", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES,
              max_total_bytes=128 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\na\n",
    "1\nb\n",
    "1\naa\n",
    "1\nab\n",
    "2\na\nb\n",
    "2\naa\naa\n",
])
suite.add_many("03_boundary", [
    "1\nz\n",
    document(["b" * MAX_LENGTH]),
    document([("a" * (MAX_LENGTH - 1)) + "b"]),
    document(["ab", "ba"]),
])
suite.add_many("04_structured", [
    document(["z" * MAX_LENGTH]),
    document(["ab" * 500000]),
    document([repeat_pattern("abc", MAX_LENGTH)]),
    document([("a" * 500000) + ("b" * 500000)]),
])
suite.add_many("05_adversarial", [
    document([repeat_pattern("aaab", MAX_LENGTH)]),
    document([("a" * 500000) + "b" + ("a" * 499999)]),
    document([repeat_pattern("abaa", MAX_LENGTH)]),
])


def random_block(rng, count):
    words = []
    for _ in range(count):
        length = rng.choice([1, 2, 3, rng.randint(1, 50), rng.randint(1, 1000)])
        alphabet = ALPHABET[:rng.choice([1, 2, 3, 4, 26])]
        words.append("".join(rng.choices(alphabet, k=length)))
    return document(words)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    words = []
    for length in range(1, 7):
        words += ["".join(bits) for bits in itertools.product("ab", repeat=length)]
    for start in range(0, len(words), 25):
        yield f"b{start:03d}", document(words[start:start + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", MAX_INPUT)
suite.add("09_max_output", "full", MAX_OUTPUT)
suite.add_many("10_format", [
    " 1 \n a \n",
    "1\r\naa\r\n",
    "2\nabab\n\nab\n",
    "2\n\taa\n\tbb\n",
    "1\naa\n\n\n",
])
suite.add_many("11_state", [
    "3\nabab\nabab\nabab\n",
    "4\nabab\nba\nabab\nba\n",
    document(["a" * 1000, "a" * 1000]),
    document(["a" * 1000, "b" * 1000]),
])
suite.add_many("12_numeric", [
    document(["a"] * MAX_CASES),
    document(["aa"] * MAX_CASES),
    document([("a" * (MAX_LENGTH - 1)), "b" * 10]),
])
suite.add("13_long_run", "many_max", LONG_RUN)
suite.add("14_extreme", "combined", EXTREME)
suite.add("15_envelope", "no_newline", "1\nab", raw=True)
suite.add("15_envelope", "tabs", "2\taa\tbb\n", raw=True)
suite.add("15_envelope", "crlf", "1\nabab\r\n", raw=True)
suite.add("15_envelope", "leading_zero", "01\nabab\n", raw=True)
suite.add("15_envelope", "spaces", "1 \n abab \n", raw=True)
suite.add("17_memory", "max_prefix", document(["a" * MAX_LENGTH]))
suite.skip("16_recursion", "The border chain is a flat loop over the prefix array; the solution never recurses.")
suite.skip("18_precision", "All arithmetic is exact integer counting of borders; no floating point is involved.")
suite.skip("19_collision", "The solution uses an array-based prefix function and no hash container.")
suite.skip("20_heuristic_trap", "The border chain enumerates every border exactly; no greedy or heuristic choice is made.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
