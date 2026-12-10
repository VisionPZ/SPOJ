#!/usr/bin/env python3
import random
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

PRICE_LIMIT = 1000000
CHUNK_SHIFT = 10
CHUNK_MASK = (1 << CHUNK_SHIFT) - 1
CHUNK_COUNT = (PRICE_LIMIT >> CHUNK_SHIFT) + 1


def parse_days(text):
    numbers = list(map(int, text.split()))
    day_count = numbers[0]
    position = 1
    days = []
    for _ in range(day_count):
        receipt_count = numbers[position]
        position += 1
        days.append(numbers[position:position + receipt_count])
        position += receipt_count
    return days


def brute_total(days):
    box = []
    total = 0
    for prices in days:
        box.extend(prices)
        box.sort()
        low = box.pop(0)
        high = box.pop()
        total += high - low
    return total


def fast_total(days):
    counts = [0] * (PRICE_LIMIT + 1)
    chunks = [0] * CHUNK_COUNT
    nonempty = 0
    total = 0
    for prices in days:
        for price in prices:
            if counts[price] == 0:
                chunk = price >> CHUNK_SHIFT
                if chunks[chunk] == 0:
                    nonempty |= 1 << chunk
                chunks[chunk] |= 1 << (price & CHUNK_MASK)
            counts[price] += 1
        low_chunk = (nonempty & -nonempty).bit_length() - 1
        low_bits = chunks[low_chunk]
        low = (low_chunk << CHUNK_SHIFT) + (low_bits & -low_bits).bit_length() - 1
        high_chunk = nonempty.bit_length() - 1
        high = (high_chunk << CHUNK_SHIFT) + chunks[high_chunk].bit_length() - 1
        total += high - low
        counts[low] -= 1
        if counts[low] == 0:
            chunk = low >> CHUNK_SHIFT
            chunks[chunk] &= ~(1 << (low & CHUNK_MASK))
            if chunks[chunk] == 0:
                nonempty &= ~(1 << chunk)
        counts[high] -= 1
        if counts[high] == 0:
            chunk = high >> CHUNK_SHIFT
            chunks[chunk] &= ~(1 << (high & CHUNK_MASK))
            if chunks[chunk] == 0:
                nonempty &= ~(1 << chunk)
    return total


def make_input(days):
    lines = [str(len(days))]
    for prices in days:
        lines.append(" ".join(str(value) for value in [len(prices)] + list(prices)))
    return "\n".join(lines) + "\n"


SAMPLE = """5
3 1 2 3
2 1 1
4 10 5 5 1
0
1 2
"""


def validate_days(days):
    assert 1 <= len(days) <= 5000
    total_bills = 0
    box_size = 0
    for prices in days:
        assert 0 <= len(prices) <= 100000
        total_bills += len(prices)
        assert total_bills <= 1000000
        box_size += len(prices)
        assert box_size >= 2
        box_size -= 2
        for price in prices:
            assert 1 <= price <= PRICE_LIMIT


def oracle(text):
    days = parse_days(text)
    validate_days(days)
    return str(fast_total(days)) + "\n"


assert oracle(SAMPLE) == "19\n"
assert brute_total(parse_days(SAMPLE)) == 19
assert oracle("1\n2 1000000 1\n") == "999999\n"
assert oracle("2\n2 1 3\n2 4 5\n") == "3\n"


def legal_random_days(rng, day_count, value_limit):
    days = []
    box_size = 0
    for _ in range(day_count):
        receipt_count = rng.randint(0, 4)
        while box_size + receipt_count < 2:
            receipt_count += 1
        prices = [rng.randint(1, value_limit) for _ in range(receipt_count)]
        days.append(prices)
        box_size += receipt_count - 2
    return days


for check_seed in range(300):
    check_rng = random.Random(check_seed)
    check_days = legal_random_days(check_rng, check_rng.randint(1, 5),
                                   check_rng.choice([2, 3, 6, 1000000]))
    validate_days(check_days)
    assert fast_total(check_days) == brute_total(check_days), check_days


def make_random_block(rng, day_count):
    days = []
    box_size = 0
    for _ in range(day_count):
        roll = rng.random()
        if roll < 0.25:
            value_limit = 3
        elif roll < 0.55:
            value_limit = 1000
        elif roll < 0.8:
            value_limit = 100000
        else:
            value_limit = 1000000
        receipt_count = rng.choice([0, 0, 1, 2, 3, 4, 6, 10, 25, 60])
        while box_size + receipt_count < 2:
            receipt_count += 1
        prices = [rng.randint(1, value_limit) for _ in range(receipt_count)]
        days.append(prices)
        box_size += receipt_count - 2
    return make_input(days)


def exhaustive_blocks():
    for size in (2, 3):
        for values in product((1, 2, 3), repeat=size):
            label = "n1k%d_%s" % (size, "_".join(map(str, values)))
            yield label, make_input([list(values)])
    for first in product((1, 2), repeat=2):
        for second in product((1, 2, 3), repeat=2):
            label = "n2_%s_%s" % ("_".join(map(str, first)), "_".join(map(str, second)))
            yield label, make_input([list(first), list(second)])


MAX_INPUT_BYTES = 8025005
MAX_OUTPUT_BYTES = 11


def max_input_text():
    rng = random.Random(20261203)
    prices = []
    for _ in range(1000000):
        if rng.random() < 0.4:
            prices.append(1000000)
        else:
            prices.append(rng.randint(100000, 999999))
    days = [prices[start:start + 200] for start in range(0, 1000000, 200)]
    return make_input(days)


def max_memory_text():
    rng = random.Random(7717)
    days = []
    for _ in range(10):
        days.append([rng.randint(1, 1000000) for _ in range(100000)])
    return make_input(days)


def extreme_text():
    return make_input([[1, 1000000] * 100 for _ in range(5000)])


ENVELOPE_CRLF = (
    "\r\n5\r\n\t3  0001 2 3   \r\n2\t1 1\r\n4 10 05 5 00001\r\n0\r\n1 2")
ENVELOPE_ZEROS = (
    "2\n"
    "0000000000000000000000000000000000000000000000000000000000000002 1 1000000\n"
    "0002 5 6")


def ladder(repetitions, low_price, high_price):
    return make_input([[low_price, high_price]] * repetitions)


suite = Suite("PRO", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    make_input([[5, 5]]),
    make_input([[1, 1000000]]),
    make_input([[7, 7, 7]]),
    make_input([[2, 2, 3, 3]]),
    make_input([[9, 1, 5], [2]]),
    make_input([[1, 2, 3, 4], []]),
    make_input([[1, 1, 2, 2], [3], [5]]),
    make_input([[1000000, 1000000]]),
])

suite.add_many("03_boundary", [
    make_input([[1000000, 1]]),
    make_input([[1, 1], [1000000, 1000000]]),
    make_input([list(range(1, 100001))]),
    make_input([[1] * 50000 + [1000000] * 50000]),
    make_input([[1000000] * 100000]),
    make_input([[999999, 1000000]]),
    make_input([[1, 2, 3, 4, 5, 6, 7, 8], [], [], []]),
    make_input([[1, 1000000], [1, 1000000]]),
])

suite.add_many("04_structured", [
    make_input([list(range(100000, 0, -1))]),
    make_input([[777777] * 100000]),
    make_input([[500000] * 50000 + [500001] * 50000]),
    make_input([[1, 1000000] * 50000]),
    make_input([[1] * 1000 + [500000] * 1000 + [1000000] * 1000 + [2] * 997]),
    make_input([[value, value + 1] for value in range(1, 200, 2)]),
    make_input([list(range(1, 101))] + [[]] * 49),
])

suite.add_many("05_adversarial", [
    make_input([[1, 3], [4, 5]]),
    make_input([[3, 1], [6, 5]]),
    make_input([[1, 2], [5, 6], [9, 10]]),
    make_input([[1, 2, 3, 4], [], [10, 20]]),
    make_input([[1, 5], [6, 10], [11, 20], [2, 3]]),
    ladder(5000, 1, 999999),
    make_input(([[1, 2, 3, 4], [], [100, 200]]) * 700),
])

suite.random_cases(make_random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "max", max_input_text())
suite.add("09_max_output", "max", ladder(5000, 1, 1000000))

suite.add_many("10_format", [
    make_input([[1, 2, 3, 4, 5, 6], [], []]),
    make_input([list(range(2, 100002))]),
    make_input([[1, 999999]]),
    make_input([list(range(1, 10001))] + [[]] * 4999),
])

suite.add_many("11_state", [
    make_input(([[1, 3], [4, 5]]) * 1000),
    make_input(([[1, 2, 3, 4], [], [2, 5]]) * 400),
    make_input(([[3, 1, 2, 3], [2, 1, 1], [4, 10, 5, 5, 1], [], [1, 2]]) * 100),
    make_input(([[10, 20, 30, 40], [], [1, 1000000]]) * 500),
])

suite.add_many("12_numeric", [
    ladder(2147, 1, 1000000),
    ladder(2148, 1, 1000000),
    ladder(3000, 1, 1000000),
    ladder(4500, 1, 1000000),
    make_input([[1, 1000000] * 5000] * 100),
])

suite.add("13_long_run", "max_repeat", make_input([[2, 999998]] * 5000))
suite.add("14_extreme", "all_max", extreme_text())
suite.add("15_envelope", "crlf_tabs_zeros", ENVELOPE_CRLF, raw=True)
suite.add("15_envelope", "leading_zero_token", ENVELOPE_ZEROS, raw=True)
suite.add("17_memory", "max_live_heap", max_memory_text())

suite.skip("16_recursion", "the program is iterative: the box is handled by two heaps and a count array, so call depth never grows with the input")
suite.skip("18_precision", "every value is an integer and the prize is an exact integer difference, so the statement has no rounding at all")
suite.skip("19_collision", "the box uses a min-heap, a max-heap and a direct price count array, so the statement never asks for a hash container")
suite.skip("20_heuristic_trap", "the two heaps always return the true cheapest and dearest receipt, so the statement has no greedy or approximate choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
