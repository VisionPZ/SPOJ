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

SAMPLE = "axb\nyab\nab\ncd\nko\np\nabcd\nacdb\n#\n"

COST_FIRST = 15
COST_SECOND = 30


def lcs_length(first, second):
    if len(first) < len(second):
        first, second = second, first
    previous = [0] * (len(second) + 1)
    current = [0] * (len(second) + 1)
    for left in first:
        current[0] = 0
        for index in range(1, len(second) + 1):
            if left == second[index - 1]:
                current[index] = previous[index - 1] + 1
            else:
                current[index] = max(previous[index], current[index - 1])
        previous, current = current, previous
    return previous[len(second)]


def is_subsequence(candidate, text):
    index = 0
    for symbol in text:
        if index < len(candidate) and candidate[index] == symbol:
            index += 1
    return index == len(candidate)


def brute_length(first, second):
    shorter = first if len(first) <= len(second) else second
    longer = second if shorter is first else first
    best = 0
    for length in range(len(shorter) + 1):
        for positions in itertools.combinations(range(len(shorter)), length):
            if is_subsequence("".join(shorter[p] for p in positions), longer):
                best = length
    return best


for trial in range(120):
    generator = random.Random(9000 + trial)
    first = "".join(generator.choice("abc") for _ in range(generator.randint(0, 5)))
    second = "".join(generator.choice("abc") for _ in range(generator.randint(0, 5)))
    assert lcs_length(first, second) == brute_length(first, second), (first, second)


def oracle(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]
    answers = []
    index = 0
    while index + 1 < len(lines):
        first = lines[index]
        if first.startswith("#"):
            break
        second = lines[index + 1]
        common = lcs_length(first, second)
        answers.append(str(COST_FIRST * (len(first) - common)
                           + COST_SECOND * (len(second) - common)))
        index += 2
    return "\n".join(answers) + ("\n" if answers else "")


assert oracle(SAMPLE) == "45\n90\n60\n45\n"


def document(pairs, terminate=True):
    text = "".join(f"{first}\n{second}\n" for first, second in pairs)
    if terminate:
        text += "#\n"
    return text


def random_string(generator, length, alphabet="abcdefghijklmnopqrstuvwxyz"):
    return "".join(generator.choice(alphabet) for _ in range(length))


MAX_INPUT = document([
    (random_string(random.Random(7788 + seed), 50), random_string(random.Random(9900 + seed), 50))
    for seed in range(1024)
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("a" * 50, "b" * 50) for _ in range(1024)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("utf-8")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("utf-8")),
                                   len(MAX_OUTPUT_EXPECTED.encode("utf-8"))))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([("a", "a")]),
    document([("a", "b")]),
    document([("", "a")]),
    document([("a", "")]),
    document([("", "")]),
    document([("a", "aa")]),
    document([("ab", "ba")]),
])

suite.add_many("03_boundary", [
    document([("a" * 1000, "a" * 1000)]),
    document([("a" * 1000, "b" * 1000)]),
    document([("a" * 1000, "a" * 999 + "b")]),
    document([("", "x" * 1000)]),
    document([("x", "y" * 1000)]),
])

suite.add_many("04_structured", [
    document([("".join(chr(97 + index % 26) for index in range(1000)),
              "".join(chr(97 + (999 - index) % 26) for index in range(1000)))]),
    document([("ab" * 500, "ba" * 500)]),
    document([("a" * 500 + "b" * 500, "b" * 500 + "a" * 500)]),
    document([("abcdefghij" * 100, "jihgfedcba" * 100)]),
    document([("abcabcabcx" * 100, "abcabcabc" * 100)]),
])

generator = random.Random(555)
suite.add_many("05_adversarial", [
    document([("AGGTAB", "GXTXAYB")]),
    document([("a" * 1000, "ab" * 500)]),
    document([(random_string(generator, 1000), random_string(generator, 1000))]),
    document([("ab" * 500, "cd" * 500)]),
])

suite.random_cases(lambda rng, count: document([
    (random_string(rng, rng.randint(0, 60)), random_string(rng, rng.randint(0, 60)))
    for _ in range(count)
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    strings = ["".join(chars) for length in range(4)
               for chars in itertools.product("ab", repeat=length)]
    pairs = [(first, second) for first in strings for second in strings]
    for index in range(0, len(pairs), 25):
        yield f"g{index:03d}", document(pairs[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "disjoint_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " axb \nyab\n#\n",
    "axb\r\nyab\r\n#\r\n",
    document([("a\tb", "ab")]),
    document([("a#b", "a#b")]),
    "#\nignored\npair\n",
])

suite.add_many("11_state", [
    document([("abc", "abd"), ("abc", "abd"), ("abc", "abd")]),
    document([("ab", "ba"), ("ba", "ab"), ("ab", "ba"), ("ba", "ab")]),
    document([("xyz", "xy"), ("xy", "xyz")]),
])

suite.add_many("12_numeric", [
    document([("a" * 1000, "c" * 1000)]),
    document([("b" * 1000, "b" * 1000)]),
    document([("a", "ab")]),
    document([("ab", "a")]),
])

generator = random.Random(1342)
suite.add("13_long_run", "max_length_repeated", document([
    (random_string(generator, 1000), random_string(generator, 1000))
    for _ in range(6)
]))

suite.add("14_extreme", "combined_maxima",
          document([("a" * 1000, "b" * 1000), ("ab" * 500, "ba" * 500)]))

suite.add("15_envelope", "no_final_newline", "axb\nyab\nab\ncd", raw=True,
          expected=oracle("axb\nyab\nab\ncd"))
suite.add_many("15_envelope", [
    "axb\r\nyab\r\nab\r\ncd\r\n",
    document([("a\tb", "a\tb")]),
    "  a  \n a \n#\n",
    "#rest\nignored\n",
])

suite.skip("16_recursion", "the dynamic program is iterative with two rows, no recursion")
suite.skip("17_memory", "two rows of at most 1001 integers are the whole DP state")
suite.skip("18_precision", "the cost is an exact integer of at most 45000, no floating point")
suite.skip("19_collision", "no hashing or associative container is used anywhere")


def greedy_length(first, second):
    position = 0
    matched = 0
    for symbol in first:
        found = second.find(symbol, position)
        if found >= 0:
            matched += 1
            position = found + 1
    return matched


assert greedy_length("abcbdab", "bdcaba") < lcs_length("abcbdab", "bdcaba")
suite.add("20_heuristic_trap", "greedy_matches_less", document([("abcbdab", "bdcaba")]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
