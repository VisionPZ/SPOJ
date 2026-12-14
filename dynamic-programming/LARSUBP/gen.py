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

MOD = 10**9 + 7
SAMPLE = "2\n4\n7598\n"
MAX_CASES = 1000
MAX_LENGTH = 10000


def count_increasing(text):
    dp = [0] * 10
    for ch in text:
        digit = ord(ch) - 48
        ways = 1
        for previous in range(digit):
            ways += dp[previous]
        dp[digit] = (dp[digit] + ways) % MOD
    return sum(dp) % MOD


def brute(text):
    total = 0
    size = len(text)
    for mask in range(1, 1 << size):
        previous = -1
        ok = True
        for index in range(size):
            if mask >> index & 1:
                digit = ord(text[index]) - 48
                if digit <= previous:
                    ok = False
                    break
                previous = digit
        if ok:
            total += 1
    return total


for trial in range(300):
    generator = random.Random(4100 + trial)
    length = generator.randint(1, 10)
    text = generator.choice("123456789") + "".join(
        generator.choice("0123456789") for _ in range(length - 1))
    assert count_increasing(text) == brute(text), text


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for case in range(1, int(tokens[0]) + 1):
        current = tokens[position]
        position += 1
        lines.append(f"Case {case}: {count_increasing(current)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 1\nCase 2: 8\n"


def document(strings):
    assert 1 <= len(strings) <= MAX_CASES
    for text in strings:
        assert 1 <= len(text) <= MAX_LENGTH
        assert text[0] != "0"
    return f"{len(strings)}\n" + "".join(text + "\n" for text in strings)


generator = random.Random(20261214)
MAX_INPUT = document([
    generator.choice("123456789") + "".join(
        generator.choice("0123456789") for _ in range(MAX_LENGTH - 1))
    for _ in range(MAX_CASES)
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
BIG = "1234567890" * 1000
MAX_OUTPUT = document([BIG] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert all(len(line.split(": ")[1]) == 9 for line in MAX_OUTPUT_EXPECTED.splitlines())


def nearest_mod():
    generator = random.Random(777)
    best = (0, "1")
    for _ in range(4000):
        text = "1" + "".join(generator.choice("0123456789")
                            for _ in range(generator.randint(20, 60)))
        value = count_increasing(text)
        if value > best[0]:
            best = (value, text)
    return best[1]


NEAR_MOD = nearest_mod()

suite = Suite("LARSUBP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["9"]),
    document(["1"]),
    document(["10"]),
    document(["99"]),
    document(["1", "9"]),
    document(["9", "1"]),
])
suite.add_many("03_boundary", [
    document(["1" * MAX_LENGTH]),
    document(["9" * MAX_LENGTH]),
    document(["1" + "0" * (MAX_LENGTH - 1)]),
    document(["9" + "0" * (MAX_LENGTH - 1)]),
])
suite.add_many("04_structured", [
    document([BIG]),
    document(["9876543210" * 1000]),
    document(["123456789" * 1111 + "1"]),
    document(["5" * MAX_LENGTH]),
    document(["12" * 5000]),
    document(["13579" * 2000]),
])
suite.add_many("05_adversarial", [
    document(["9" * 5000 + "0" * 5000]),
    document(["123456789" * 1111 + "9"]),
    document(["1928374650" * 1000]),
])


def random_block(rng, count):
    strings = []
    for _ in range(count):
        length = rng.randint(1, 300)
        alphabet = rng.choice(["01", "0123", "0123456789"])
        first = rng.choice("123456789")
        strings.append(first + "".join(rng.choice(alphabet) for _ in range(length - 1)))
    return document(strings)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    strings = []
    for length in range(1, 5):
        for combo in itertools.product("012", repeat=length):
            text = "".join(combo)
            if text[0] != "0":
                strings.append(text)
    for index in range(0, len(strings), 40):
        yield f"g{index:03d}", document(strings[index:index + 40])
    strings = []
    for length in range(1, 4):
        for combo in itertools.product("0123", repeat=length):
            text = "".join(combo)
            if text[0] != "0":
                strings.append(text)
    for index in range(0, len(strings), 30):
        yield f"h{index:03d}", document(strings[index:index + 30])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases_max_length", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 4 \n 7598 \n",
    "2\r\n4\r\n7598\r\n",
    "1\n1\n7\n\n",
    "2\n\t4\n\t7598\n",
])
suite.add_many("11_state", [
    document(["7598", "7598"]),
    document(["7598", "8957"]),
    document(["123", "123", "123"]),
    document(["9" * 100, "9" * 100, "1" * 100]),
])
suite.add_many("12_numeric", [
    document([NEAR_MOD]),
    document(["123456789" * 100]),
    document(["987654321" * 100]),
    document(["9" * 999]),
    document(["1" * 9999]),
    document(["10" * 5000]),
])
suite.add("13_long_run", "max_length_repeated", document([BIG] * 100))
suite.add("13_long_run", "single_digit_repeated", document(["7" * MAX_LENGTH] * 100))
suite.add("14_extreme", "max_cases_max_length",
          document([("9876543210" * 1000) if index % 2 else BIG
                    for index in range(MAX_CASES)]))
suite.add("15_envelope", "no_final_newline", "1\n4\n7598", raw=True)
suite.add("15_envelope", "tabs", "2\n4\n7598\n\t1234\n")
suite.add("15_envelope", "leading_zeros", "1\n0123\n")
suite.add("15_envelope", "trailing_spaces", "2 \n4 \n7598 \n")
suite.skip("16_recursion", "the scan is one flat iterative loop, so no recursion depth can arise")
suite.add("17_memory", "max_buffer", document(["8" + "7" * (MAX_LENGTH - 1)]))
suite.add_many("18_precision", [
    document(["123456789" * 500]),
    document(["9182736450" * 1000]),
])
suite.add_many("19_collision", [
    document(["1" * 5000 + "2" * 5000]),
    document(["9" * 1000 + "8" * 1000 + "7" * 1000 + "6" * 1000 + "5" * 1000
              + "4" * 1000 + "3" * 1000 + "2" * 1000 + "1" * 1000 + "0" * 1000]),
    document(["1212121212" * 500]),
])
suite.add_many("20_heuristic_trap", [
    document(["219"]),
    document(["3219"]),
    document(["1324"]),
    document(["219", "3219", "1324", "9990"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
