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

CODE = "TELECOM"
MESSAGE_BITS = 64
CODE_LENGTH = 71
PARITY_POSITIONS = (1, 2, 4, 8, 16, 32, 64)
MASK64 = (1 << 64) - 1
MAX_MESSAGE = (1 << 64) - 1
SAMPLE = "0\n81\n-1\n"
MAX_INPUT_BYTES = 2000000
MAX_OUTPUT_BYTES = 2000000


def data_positions():
    return [position for position in range(1, CODE_LENGTH + 1)
            if position not in PARITY_POSITIONS]


DATA_POSITIONS = data_positions()
PARITY_MASKS = [
    sum(1 << (position - 1) for position in range(1, CODE_LENGTH + 1)
        if position & parity)
    for parity in PARITY_POSITIONS
]


def encode(message):
    message &= MASK64
    codeword = 0
    for index, position in enumerate(DATA_POSITIONS):
        if (message >> index) & 1:
            codeword |= 1 << (position - 1)
    for parity in PARITY_POSITIONS:
        check = 0
        for position in range(1, CODE_LENGTH + 1):
            if position & parity:
                check ^= (codeword >> (position - 1)) & 1
        if check:
            codeword |= 1 << (parity - 1)
    return codeword


def extract(codeword):
    message = 0
    for index, position in enumerate(DATA_POSITIONS):
        if (codeword >> (position - 1)) & 1:
            message |= 1 << index
    return message


def decode(received):
    error = 0
    for index, mask in enumerate(PARITY_MASKS):
        if (received & mask).bit_count() & 1:
            error |= 1 << index
    corrected = received ^ (1 << (error - 1)) if error else received
    message = extract(corrected)
    assert encode(message) == corrected, received
    return message


def transmit(message, error):
    value = encode(message)
    if error >= 0:
        value ^= 1 << error
    return value


def parse_values(text):
    values = []
    for token in text.split():
        if token.startswith("-"):
            break
        values.append(int(token))
    return values


def oracle(text):
    return "".join(f"{decode(value)}\n" for value in parse_values(text))


def block(entries):
    return "".join(f"{transmit(message, error)}\n" for message, error in entries) + "-1\n"


def raw_block(values, separator="\n", terminator="-1\n"):
    return separator.join(str(value) for value in values) + "\n" + terminator


assert encode(11) == 85
assert decode(81) == 11
assert decode(encode(0)) == 0
assert decode(encode(MAX_MESSAGE)) == MAX_MESSAGE
assert oracle(SAMPLE) == "0\n11\n"

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "-1\n",
    block([(0, -1)]),
    block([(1, -1)]),
    block([(0, 0)]),
    block([(1, 70)]),
    block([(0, -1), (1, -1), (0, 0)]),
])

suite.add_many("03_boundary", [
    block([(0, -1), (1, -1), (1 << 62, -1), ((1 << 63) - 1, -1), (1 << 63, -1), (MAX_MESSAGE, -1)]),
    block([(1, 0)]),
    block([(MAX_MESSAGE, 70)]),
    block([(MAX_MESSAGE, 63)]),
    block([(MAX_MESSAGE, 0)]),
    block([(1 << 63, 70), ((1 << 63) - 1, 70), (MAX_MESSAGE, 69), (MAX_MESSAGE, 64)]),
])

suite.add_many("04_structured", [
    block([(message, -1) for message in range(64)]),
    block([(message, -1) for message in range(63, -1, -1)]),
    block([(12345678901234567, -1)] * 64),
    block([((message * 2654435761) & MASK64, -1) for message in range(64)]),
    block([(0 if index % 2 == 0 else MAX_MESSAGE, -1) for index in range(64)]),
    block([((1 << 63) + index, -1) for index in range(64)]),
])

suite.add_many("05_adversarial", [
    block([(MAX_MESSAGE, -1)] * 5000),
    block([(MAX_MESSAGE, 70)] * 5000),
    block([(MAX_MESSAGE, 0)] * 5000),
    block([(MAX_MESSAGE, 63)] * 5000),
    block([((1 << 63) | index, index % 71) for index in range(5000)]),
])

suite.random_cases(
    lambda rng, count: block([
        (rng.getrandbits(64), rng.randrange(-1, 71)) for _ in range(count)
    ]),
    seeds=32, per_seed=200)

exhaustive_entries = [(message, error) for message in range(16)
                      for error in [-1] + list(range(71))]
suite.exhaustive_cases(lambda: [
    (f"c{start:03d}", block(exhaustive_entries[start:start + 384]))
    for start in range(0, len(exhaustive_entries), 384)
])

def max_input_block():
    rng = random.Random(424242)
    count = MAX_INPUT_BYTES // 23
    entries = []
    for index in range(count):
        message = rng.getrandbits(64) | (1 << 63)
        error = -1 if index % 5 else rng.randrange(0, 70)
        entries.append((message, error))
    return block(entries)

suite.add("08_max_input", "full", max_input_block())

def max_output_block():
    rng = random.Random(777777)
    count = MAX_OUTPUT_BYTES // 21
    entries = []
    for index in range(count):
        message = rng.randrange(10 ** 19, 1 << 64)
        error = -1 if index % 7 else rng.randrange(0, 71)
        entries.append((message, error))
    return block(entries)

suite.add("09_max_output", "full", max_output_block())

suite.add_many("10_format", [
    "0\n\n\n81\n-1\n",
    " 0   81 \n-1\n",
    "0\r\n81\r\n81\r\n-1\r\n",
    "0\n81\n81\n0\n-1\n",
    "0 81 -1",
])

suite.add_many("11_state", [
    block([(987654321, 5)] * 20000),
    block([(987654321, 5), (123456789, 5)] * 10000),
    block([(index % 97, index % 71) for index in range(20000)]),
])

suite.add_many("12_numeric", [
    block([((1 << 63) - 1, -1), (1 << 63, -1), (MAX_MESSAGE, -1)]),
    block([(1 << power, -1) for power in range(64)]),
    block([(MAX_MESSAGE, error) for error in range(71)]),
    block([(0, -1), (MAX_MESSAGE, -1), (0, 0), (MAX_MESSAGE, 70)]),
])

suite.add("13_long_run", "repeated", block(
    [((1 << 64) - 1 - (index % 64), index % 71) for index in range(30000)]))

suite.add("14_extreme", "combined", block(
    [(MAX_MESSAGE, 70)] * 30000 + [(MAX_MESSAGE, -1)] * 10000))

suite.add("15_envelope", "no_newline", "0\n81\n-1", raw=True)
suite.add("15_envelope", "leading_zeros", "00000000000000000000081\n00000000000000000000000\n-1\n", raw=True)
suite.add("15_envelope", "tabs", "0\t81\t-1\n", raw=True)
suite.add("15_envelope", "crlf", "0\r\n81\r\n-1\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "0   \n81   \n-1   \n", raw=True)
suite.add("15_envelope", "blank_separators", "0\n\n\n\n81\n\n-1\n", raw=True)
suite.add("15_envelope", "huge_token", f"{transmit(MAX_MESSAGE, -1)}\n-1\n", raw=True)

suite.skip("16_recursion", "The statement describes iterative bit placement and parity checks, with no recursive structure.")
suite.skip("17_memory", "Each message is a single 71-bit value held in a scalar, so there is no per-case table or graph to allocate.")
suite.skip("18_precision", "The statement works on exact bits and unsigned integers, so no floating-point rounding exists.")
suite.skip("19_collision", "The program uses no hash container, so there are no keys to collide.")
suite.skip("20_heuristic_trap", "Hamming decoding is exact for a single error, so there is no greedy or approximate choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
