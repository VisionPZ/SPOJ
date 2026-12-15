#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

FULL = 1023
SAMPLE = ("2\n4 5\n01234\n56789\n01456\n13452\n"
          "4 5\n11234\n56789\n01456\n13452\n")


def mask_of(number):
    mask = 0
    for character in number:
        mask |= 1 << (ord(character) - ord("0"))
    return mask


def number_from_mask(mask, digit_count):
    digits = [str(bit) for bit in range(10) if mask >> bit & 1]
    if not digits:
        digits = ["0"]
    if len(digits) > digit_count:
        raise ValueError("mask does not fit the digit count")
    while len(digits) < digit_count:
        digits.append(digits[0])
    return "".join(digits)


def maximal_masks(unique):
    counts = [0] * 1024
    for mask in unique:
        counts[mask] = 1
    for bit in range(10):
        step = 1 << bit
        for mask in range(1024):
            if not mask & step:
                counts[mask] += counts[mask | step]
    return [mask for mask in unique if counts[mask] == 1]


def best_cover(masks):
    unique = set(masks)
    if FULL in unique:
        return 1
    items = maximal_masks(unique)
    distance = [-1] * 1024
    distance[0] = 0
    queue = deque([0])
    while queue:
        state = queue.popleft()
        if state == FULL:
            return distance[state]
        for item in items:
            following = state | item
            if distance[following] < 0:
                distance[following] = distance[state] + 1
                queue.append(following)
    return -1


def greed_cover(masks):
    remaining = sorted(set(masks))
    covered = 0
    used = 0
    while covered != FULL and remaining:
        chosen = max(remaining, key=lambda mask: bin(mask & ~covered).count("1"))
        if chosen & ~covered == 0:
            return -1
        covered |= chosen
        remaining.remove(chosen)
        used += 1
    return used if covered == FULL else -1


def brute_cover(masks):
    unique = sorted(set(masks))
    for size in range(1, len(unique) + 1):
        for combination in itertools.combinations(unique, size):
            covered = 0
            for mask in combination:
                covered |= mask
            if covered == FULL:
                return size
    return -1


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 2
        masks = [mask_of(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(best_cover(masks)))
    return "\n".join(lines) + "\n"


def document(number_lists):
    text = f"{len(number_lists)}\n"
    for numbers in number_lists:
        digit_count = max(len(number) for number in numbers)
        text += f"{len(numbers)} {digit_count}\n"
        for number in numbers:
            text += number + number[0] * (digit_count - len(number)) + "\n"
    return text


check = random.Random(4242)
for _ in range(200):
    count = check.randint(1, 6)
    masks = [check.randint(0, FULL) for _ in range(count)]
    assert best_cover(masks) == brute_cover(masks), masks
assert oracle(SAMPLE) == "2\n3\n"


def trap_masks(seed):
    rng = random.Random(seed)
    for _ in range(5000):
        count = rng.randint(5, 9)
        masks = [rng.randint(1, FULL) for _ in range(count)]
        exact = best_cover(masks)
        greedy = greed_cover(masks)
        if exact > 0 and greedy > exact:
            return masks
    raise RuntimeError("no greedy trap found")


generator = random.Random(20261215)


def big_document(case_count, number_count, digit_count, pool_size):
    lists = []
    pools = []
    for _ in range(case_count):
        pool = [generator.randint(1, FULL) for _ in range(pool_size)]
        lists.append([number_from_mask(pool[index % pool_size], digit_count)
                      for index in range(number_count)])
        pools.append(pool)
    text = document(lists)
    expected = "".join(f"{best_cover(pool)}\n" for pool in pools)
    return text, expected


MAX_INPUT, MAX_INPUT_EXPECTED = big_document(20, 1000, 1000, 8)
MAX_OUTPUT = document([["0123456789"[index] for index in range(10)] for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN, LONG_RUN_EXPECTED = big_document(5, 1000, 1000, 6)
EXTREME, EXTREME_EXPECTED = big_document(100, 1000, 100, 5)

suite = Suite("THECODE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([["0"]]),
    document([["9"]]),
    document([["0123456789"]]),
    document([["0", "1"]]),
    document([["01234", "56789"]]),
    document([["0" * 1000]]),
    document([["0123456789" * 100]]),
    document([["5", "5"]]),
])
suite.add_many("03_boundary", [
    document([["5"] * 1000]),
    document([[str(index % 10) for index in range(1000)]]),
    document([["0123456789"] * 1000]),
    document([["0" * 1000] * 1000]),
    document([[["01", "23", "45", "67", "89"][index % 5] for index in range(1000)]]),
    document([["9" * 1000]]),
])
suite.add_many("04_structured", [
    document([[str(digit) for digit in range(10)]]),
    document([[str(digit) for digit in range(9, -1, -1)]]),
    document([["777"] * 50]),
    document([["0123"] * 10 + ["456789"]]),
    document([["13579" if index % 2 else "02468" for index in range(100)]]),
    document([["0123", "4567", "89"]]),
])
suite.add_many("05_adversarial", [
    document([[str(digit) for digit in (3, 7, 1, 9, 0, 5, 2, 8, 4, 6)]]),
    document([["01", "23", "45", "67", "89"]]),
    document([["0123456789"[:6], "456789"]]),
    document([["0123456789"[:index] + "0123456789"[index + 1:] for index in range(10)]]),
    document([["01234", "56789", "01234", "56789"]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 12)
        digit_count = rng.randint(1, 7)
        cases.append(["".join(str(rng.randint(0, 9)) for _ in range(digit_count))
                      for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=3)


def exhaustive_blocks():
    entries = [[str(first) + str(second)] for first in range(3) for second in range(3)]
    yield "two_digit", document(entries)
    entries = [[str(first), str(second)] for first in range(3) for second in range(3)]
    yield "two_numbers", document(entries)
    numbers = ["".join(digits) for digits in itertools.product("0123", repeat=3)]
    for index in range(0, len(numbers), 16):
        yield f"three_digit_{index:03d}", document([[number] for number in numbers[index:index + 16]])
    entries = [[str(first), str(second)] for first in range(5) for second in range(5)]
    yield "five_pairs", document(entries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_ten_line_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 4 5 \n 01234 \n 56789 \n 01456 \n 13452 \n 4 5 \n 11234 \n 56789 \n 01456 \n 13452 \n",
    "2\r\n4 5\r\n01234\r\n56789\r\n01456\r\n13452\r\n4 5\r\n11234\r\n56789\r\n01456\r\n13452\r\n",
    "2\n4 5\n01234\t56789\t01456\t13452\n4 5\n11234\t56789\t01456\t13452\n",
    "2\n\n4 5\n\n01234\n56789\n\n01456\n13452\n\n4 5\n11234\n56789\n01456\n13452\n",
    "2 \n4 5 \n01234 \n56789 \n01456 \n13452 \n4 5 \n11234 \n56789 \n01456 \n13452 \n",
])
suite.add_many("11_state", [
    document([["01234", "56789"], ["56789", "01234"], ["01234", "56789"]]),
    document([["0"], ["0123456789"], ["0"], ["0123456789"]]),
    document([["5"] * 200, ["0123456789"], ["5"] * 200]),
    document([["0123", "456789"], ["89", "01234567"]]),
])
suite.add_many("12_numeric", [
    document([["0" * 999]]),
    document([["9" * 999]]),
    document([["0123456789" * 99 + "0"]]),
    document([["0" * 999 + "9"]]),
    document([["00000123456789"]]),
    document([[str(9 - index % 10) for index in range(1000)]]),
])
suite.add("13_long_run", "five_max_runs", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "hundred_max_cases", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n1 10\n0123456789", raw=True)
suite.add("15_envelope", "tabs", "1\n2 5\n01234\t56789\n")
suite.add("15_envelope", "trailing_spaces", "1\n2 5\n01234 \n56789 \n")
suite.add("15_envelope", "leading_zeros", "1\n2 2\n00 01\n")
suite.add("15_envelope", "crlf", "1\n1 10\r\n0123456789\r\n")
suite.skip("16_recursion", "the breadth-first search over 1024 masks is fully iterative")
suite.skip("17_memory", "the whole state is four 1024-entry arrays of 32-bit integers")
suite.skip("18_precision", "every count is a subset size of at most 10, exact in plain integers")
suite.skip("19_collision", "digit masks are exact bit sets, with no hashing anywhere")
suite.add("20_heuristic_trap", "greedy_misses", document([
    [number_from_mask(mask, 10) for mask in trap_masks(17)],
    [number_from_mask(mask, 10) for mask in trap_masks(29)],
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
