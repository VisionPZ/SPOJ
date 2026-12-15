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

SAMPLE = "1\n2\n10\n20\n0\n"
MAX_N = 5000
TAB = chr(9)
CR = chr(13)
LF = chr(10)


def expand(word):
    parts = []
    for symbol in word:
        if symbol == "0":
            parts.append("012")
        elif symbol == "1":
            parts.append("02")
        else:
            parts.append("1")
    return "".join(parts)


def fixed_word(limit):
    word = "0"
    while len(word) < limit:
        word = expand(word)
    return word[:limit]


WORD = fixed_word(MAX_N).translate(str.maketrans("012", "NOP"))


def square_at(text):
    for end in range(len(text)):
        for half in range(1, (end + 1) // 2 + 1):
            if text[end + 1 - 2 * half:end + 1 - half] == text[end + 1 - half:end + 1]:
                return end, half
    return None


assert square_at(WORD) is None


def oracle(text):
    lines = []
    for token in text.split():
        length = int(token)
        if length == 0:
            break
        assert 1 <= length <= MAX_N, length
        lines.append(WORD[:length])
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


for length, line in zip((1, 2, 10, 20), oracle(SAMPLE).splitlines()):
    assert len(line) == length
    assert square_at(line) is None


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


MAX_OUTPUT = document([MAX_N] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
MAX_INPUT = "".join(f"{MAX_N} \n" for _ in range(1000)) + "0\n"
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert len(MAX_INPUT.encode("ascii")) == 6002
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 5001000

suite = Suite("GENETIC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0\n",
    document([1]),
    document([2]),
    document([3]),
])
suite.add_many("03_boundary", [
    document([MAX_N]),
    document([MAX_N - 1]),
    document([MAX_N - 2]),
    document([1, MAX_N]),
])
suite.add_many("04_structured", [
    document(list(range(MAX_N, MAX_N - 1000, -1))),
    document(list(range(1, 1001))),
    document([7] * 200),
    document([1, MAX_N] * 50),
])
suite.add_many("05_adversarial", [
    document([MAX_N, MAX_N]),
    document([4096]),
    document([2048, 2048]),
    document([MAX_N, 1, MAX_N]),
])

suite.random_cases(
    lambda rng, count: document([rng.randint(1, MAX_N) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 121))
    for index in range(0, len(values), 8):
        yield f"g{index:03d}", document(values[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "spaced_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_max_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 0 \n",
    f"1{CR}{LF}2{CR}{LF}0{CR}{LF}",
    f"5{TAB}4{TAB}0\n",
    "0001\n0002\n0\n",
])
suite.add_many("11_state", [
    document([2, 2, 2, 2]),
    document([3, 3, 3]),
    document([1, 2, 1, 2]),
])
suite.add_many("12_numeric", [
    document([MAX_N - 1, MAX_N]),
    document([4096, 2048, 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1]),
    document([MAX_N] * 3),
])
suite.add("13_long_run", "hundred_max_cases", document([MAX_N] * 100))
suite.add("14_extreme", "mixed_maxima", document([MAX_N] * 999 + [MAX_N - 1, 1]))
suite.add("15_envelope", "no_final_newline", "1\n2\n0", raw=True)
suite.add("15_envelope", "tabs", f"1{TAB}2{TAB}0\n")
suite.add("15_envelope", "leading_zeros", "0005000\n0\n")
suite.skip("16_recursion", "the morphism is iterated with loops and no recursive call")
suite.skip("17_memory", "the program keeps one 5000-character word and no other large structure")
suite.skip("18_precision", "there is no arithmetic beyond reading a length and counting characters")
suite.skip("19_collision", "the construction uses no hash table or keyed lookup at all")
suite.skip("20_heuristic_trap", "the morphism is fixed, so there is no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
