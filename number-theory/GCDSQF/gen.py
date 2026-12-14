#!/usr/bin/env python3
import math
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

SAMPLE = "2\n000111\n101\n11\n011\n"


def first_primes(count):
    limit = 64
    while True:
        flags = bytearray([1]) * (limit + 1)
        flags[0] = 0
        flags[1] = 0
        for value in range(2, int(limit ** 0.5) + 1):
            if flags[value]:
                for multiple in range(value * value, limit + 1, value):
                    flags[multiple] = 0
        primes = [value for value in range(2, limit + 1) if flags[value]]
        if len(primes) >= count:
            return primes[:count]
        limit *= 2


PRIMES = first_primes(1000)


def decode(bits):
    value = 1
    for index, character in enumerate(bits):
        if character == '1':
            value *= PRIMES[index]
    return value


def encode(value):
    if value == 1:
        return "relatively prime"
    last = -1
    for index, prime in enumerate(PRIMES):
        if value % prime == 0:
            last = index
    if last < 0:
        return str(value)
    bits = []
    remainder = value
    for index in range(last + 1):
        if remainder % PRIMES[index] == 0:
            bits.append('1')
            remainder //= PRIMES[index]
        else:
            bits.append('0')
    if remainder != 1:
        return str(value)
    return ''.join(bits)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        first = decode(tokens[position])
        second = decode(tokens[position + 1])
        position += 2
        common = math.gcd(first, second)
        least = first // common * second
        lines.append(encode(math.gcd(first + second, least)))
    return "\n".join(lines) + "\n"


assert decode("1101") == 42
assert decode("000111") == 1001
assert decode("101") == 10
assert oracle(SAMPLE) == "relatively prime\n01\n"


def intersection(first, second):
    width = max(len(first), len(second))
    common = []
    for index in range(width):
        first_bit = first[index] if index < len(first) else '0'
        second_bit = second[index] if index < len(second) else '0'
        common.append('1' if first_bit == '1' and second_bit == '1' else '0')
    last = ''.join(common).rstrip('0')
    return last if last else "relatively prime"


for trial in range(200):
    generator = random.Random(9100 + trial)
    first = ''.join(generator.choice('01') for _ in range(generator.randint(1, 7)))
    second = ''.join(generator.choice('01') for _ in range(generator.randint(1, 7)))
    assert oracle(f"1\n{first}\n{second}\n") == intersection(first, second) + "\n", (first, second)


def document(pairs):
    text = f"{len(pairs)}\n"
    for first, second in pairs:
        text += first + "\n" + second + "\n"
    return text


def patterned(length, seed):
    generator = random.Random(seed)
    return ''.join(generator.choice('01') for _ in range(length))


MAX_INPUT = document([(patterned(1000, 5000 + case), patterned(1000, 7000 + case))
                      for case in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("1" * 1000, "1" * 1000)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GCDSQF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("0", "0")]),
    document([("1", "1")]),
    document([("0", "1")]),
    document([("01", "10")]),
    document([("1", "01")]),
    document([("00", "00")]),
])
suite.add_many("03_boundary", [
    document([("1", "0" * 1000)]),
    document([("0" * 1000, "0" * 1000)]),
    document([("0" * 999 + "1", "0" * 999 + "1")]),
    document([("1" + "0" * 999, "1" + "0" * 999)]),
    document([("1" * 1000, "1")]),
])
suite.add_many("04_structured", [
    document([("1" * 20, "1" * 10)]),
    document([("101010", "101010")]),
    document([("101010", "010101")]),
    document([("1" * 10, "0" * 10)]),
    document([("0" * 10, "1" * 10)]),
    document([("11001100", "11000011")]),
])
suite.add_many("05_adversarial", [
    document([("1" + "0" * 998 + "1", "0" * 999 + "1")]),
    document([("1", "0" * 499 + "1")]),
    document([("1" * 1000, "0" * 500 + "1" * 500)]),
    document([("0" * 500 + "1" * 500, "1" * 500 + "0" * 500)]),
])


def random_block(generator, count):
    pairs = []
    for _ in range(generator.randint(1, 8)):
        first = ''.join('1' if generator.random() < generator.choice([0.05, 0.3, 0.7]) else '0'
                        for _ in range(generator.randint(1, 300)))
        second = ''.join('1' if generator.random() < generator.choice([0.05, 0.3, 0.7]) else '0'
                         for _ in range(generator.randint(1, 300)))
        pairs.append((first, second))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=8)


def exhaustive_blocks():
    values = ["0", "1", "00", "01", "10", "11"]
    pairs = [(first, second) for first in values for second in values]
    for index in range(0, len(pairs), 6):
        yield f"g{index:03d}", document(pairs[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_full_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 11 \n 011 \n\n",
    "1\n11\n\t011\t\n",
    "2\r\n11\r\n011\r\n1\r\n1\r\n",
    "\n\n1\n11\n011\n\n",
    "1 \n11 \n011 \n",
])
suite.add_many("11_state", [
    document([("11", "011"), ("11", "011")]),
    document([("11", "011"), ("011", "11")]),
    document([("1" * 50, "1" * 50), ("0" * 50, "0" * 50), ("1" * 50, "1" * 50)]),
])
suite.add_many("12_numeric", [
    document([("1" * 1000, "1" * 999 + "0")]),
    document([("0" * 999 + "1", "1" * 1000)]),
    document([("1" * 500, "1" * 500)]),
])
suite.add("13_long_run", "hundred_long_pairs", document([("1" * 999 + "0", "1" * 1000)] * 100))
suite.add("14_extreme", "combined_maxima", document([
    ("1" * 1000, "1" * 1000) if index % 2 == 0 else ("0" * 999 + "1", "1" * 1000)
    for index in range(100)
]))
suite.add_many("15_envelope", [
    ("tabs", "2\n\t11\t\n011\n\t1\t\n1\n", ""),
    ("leading_zeros", "1\n00000011\n00000011\n", ""),
    ("crlf", "2\r\n111\r\n0111\r\n1\r\n1\r\n", ""),
    ("trailing_spaces", "2\n11 \n011 \n1 \n1\n", ""),
])
suite.add("15_envelope", "no_final_newline", "1\n11\n011", raw=True)
suite.skip("16_recursion", "the solution scans two fixed character buffers, with no recursion")
suite.add("17_memory", "full_buffers", document([("0" * 1000, "0" * 1000)] * 100))
suite.skip("18_precision", "only exact bit strings are handled, with no rounding anywhere")
suite.skip("19_collision", "no hashing or key comparison happens in this linear scan")
suite.add_many("20_heuristic_trap", [
    document([("10", "01")]),
    document([("1", "0" * 999 + "1")]),
    document([("0" * 100 + "1", "0" * 100 + "1")]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
