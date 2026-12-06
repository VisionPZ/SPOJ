#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_BITS = 15
MAX_SYMBOLS = 1 << MAX_BITS
MAX_MESSAGE = 1000000
BRUTE_LEAF_LIMIT = 8


@lru_cache(maxsize=None)
def depth_profiles(leaf_count):
    if leaf_count == 1:
        return ((0,),)
    profiles = set()
    for left in range(1, leaf_count):
        for left_profile in depth_profiles(left):
            for right_profile in depth_profiles(leaf_count - left):
                profiles.add(tuple(sorted([d + 1 for d in left_profile] + [d + 1 for d in right_profile])))
    return tuple(profiles)


def brute_cost(counts):
    weights = sorted(counts, reverse=True)
    best = None
    for profile in depth_profiles(len(counts)):
        cost = sum(depth * weight for depth, weight in zip(profile, weights))
        if best is None or cost < best:
            best = cost
    return best


def merged_queue_cost(counts):
    leaves = sorted(counts)
    merged = []
    leaf_pos = 0
    merged_pos = 0
    total = 0
    while len(leaves) - leaf_pos + len(merged) - merged_pos > 1:
        picked = []
        for _ in range(2):
            if leaf_pos >= len(leaves):
                picked.append(merged[merged_pos])
                merged_pos += 1
            elif merged_pos >= len(merged):
                picked.append(leaves[leaf_pos])
                leaf_pos += 1
            elif leaves[leaf_pos] <= merged[merged_pos]:
                picked.append(leaves[leaf_pos])
                leaf_pos += 1
            else:
                picked.append(merged[merged_pos])
                merged_pos += 1
        merged.append(picked[0] + picked[1])
        total += merged[-1]
    return total


def case_cost(counts):
    if len(counts) <= BRUTE_LEAF_LIMIT:
        return brute_cost(counts)
    return merged_queue_cost(counts)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    pos = 0
    answers = []
    while True:
        alphabet_bits = tokens[pos]
        message_length = tokens[pos + 1]
        pos += 2
        if alphabet_bits == 0 and message_length == 0:
            break
        alphabet_size = 1 << alphabet_bits
        counts = [0] * alphabet_size
        for symbol in tokens[pos:pos + message_length]:
            counts[symbol] += 1
        pos += message_length
        answers.append(str(case_cost(counts)))
    return "\n".join(answers) + "\n" if answers else ""


def block(cases):
    text = ""
    for alphabet_bits, message in cases:
        text += f"{alphabet_bits} {len(message)}\n"
        text += " ".join(str(value) for value in message) + "\n"
    return text + "0 0\n"


def message_from_counts(counts, alphabet_bits):
    message = []
    for symbol, count in enumerate(counts):
        message.extend([symbol] * count)
    assert len(message) <= MAX_MESSAGE
    assert len(counts) <= 1 << alphabet_bits
    return alphabet_bits, message


def fibonacci_counts(total_limit, symbol_limit):
    counts = []
    previous, current = 1, 1
    while len(counts) < symbol_limit and sum(counts) + current <= total_limit:
        counts.append(current)
        previous, current = current, previous + current
    return counts


SAMPLE = "2 16\n0 0 0 0 1 1 1 1 0 0 0 0 2 2 3 3\n0 0\n"

assert oracle(SAMPLE) == "28\n"
assert oracle("2 6\n0 0 0 1 1 2\n0 0\n") == "10\n"
assert oracle("2 4\n0 0 1 1\n0 0\n") == "6\n"
assert oracle("1 4\n0 0 0 0\n0 0\n") == "4\n"
assert brute_cost([3, 2, 1, 0]) == 10
assert brute_cost([0, 0, 2, 2]) == 6

for leaf_count in range(2, BRUTE_LEAF_LIMIT + 1):
    probe = random.Random(leaf_count)
    for _ in range(40):
        weights = [probe.choice([0, 0, 1, 2, 3, 5, 8]) for _ in range(leaf_count)]
        if sum(weights) == 0:
            continue
        assert brute_cost(weights) == merged_queue_cost(weights)


def random_block(rng, case_count):
    cases = []
    for _ in range(case_count):
        roll = rng.random()
        if roll < 0.45:
            alphabet_bits = rng.randint(1, 4)
        elif roll < 0.8:
            alphabet_bits = rng.randint(5, 10)
        else:
            alphabet_bits = rng.randint(11, 15)
        alphabet_size = 1 << alphabet_bits
        length = rng.randint(1, 400)
        if rng.random() < 0.2:
            message = [rng.randrange(alphabet_size) for _ in range(length)]
        else:
            span = min(alphabet_size, rng.choice([1, 2, 3, 5, 17, alphabet_size]))
            base = rng.randrange(alphabet_size - span + 1)
            message = [base + rng.randrange(span) for _ in range(length)]
        cases.append((alphabet_bits, message))
    return block(cases)


def exhaustive_blocks():
    for length in range(1, 5):
        total = 4 ** length
        for start in range(0, total, 40):
            group = []
            for value in range(start, min(start + 40, total)):
                digits = []
                current = value
                for _ in range(length):
                    digits.append(current % 4)
                    current //= 4
                group.append((2, digits))
            yield f"q{length}_{start:03d}", block(group)
    for length in range(1, 7):
        total = 2 ** length
        for start in range(0, total, 40):
            group = []
            for value in range(start, min(start + 40, total)):
                digits = []
                current = value
                for _ in range(length):
                    digits.append(current % 2)
                    current //= 2
                group.append((1, digits))
            yield f"b{length}_{start:03d}", block(group)


suite = Suite("CODING2", oracle, ROOT, level=2,
              max_input_bytes=5700000, max_output_bytes=300000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(1, [0])]),
    block([(1, [1])]),
    block([(1, [0, 1])]),
    block([(2, [0])]),
    block([(15, [32767])]),
    block([(2, [0, 0])]),
    block([(3, [0, 1, 2])]),
    block([(1, [0] * 8)]),
    block([(4, [15])]),
])

suite.add_many("03_boundary", [
    block([(1, [0]), (1, [1]), (1, [0, 1])]),
    block([(15, [0]), (15, [32767])]),
    block([(15, [0, 32767])]),
    block([(2, [0]), (15, [0]), (1, [0])]),
    block([(14, [16383, 0]), (13, [8191])]),
    block([(1, [index % 2 for index in range(MAX_MESSAGE)])]),
    block([(15, list(range(MAX_SYMBOLS)))]),
])

suite.add_many("04_structured", [
    block([(15, [7] * 1000)]),
    block([(4, list(range(16)))]),
    block([message_from_counts([index + 1 for index in range(40)], 8)]),
    block([message_from_counts([40 - index for index in range(40)], 8)]),
    block([(1, [index % 2 for index in range(1000)])]),
    block([(15, [0] * 500000 + [1] * 500000)]),
    block([message_from_counts([100000] + [1] * 100, 10)]),
    block([message_from_counts([1 << index for index in range(16)], 4)]),
])

suite.add_many("05_adversarial", [
    block([(2, [0, 0, 0, 1, 1, 2])]),
    block([(2, [0, 0, 1, 1])]),
    block([(2, [0, 1])]),
    block([(15, [3] * 2)]),
    block([(15, [0] * 400000 + [1] * 600000)]),
    block([(15, list(range(1000)))]),
    block([message_from_counts(fibonacci_counts(900000, 30), 15)]),
    block([message_from_counts([900000] + [1] * 200, 15)]),
])

suite.random_cases(random_block, seeds=32, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)

max_random = random.Random(20261203)
suite.add("08_max_input", "zeros", block([(15, [0] * MAX_MESSAGE)]))
suite.add("08_max_input", "random", block([(15, [max_random.randrange(MAX_SYMBOLS) for _ in range(MAX_MESSAGE)])]))
suite.add("08_max_input", "cycle", block([(15, [index % MAX_SYMBOLS for index in range(MAX_MESSAGE)])]))

suite.add("09_max_output", "many", block([(1, [0])] * 120000 + [(2, [0, 1])] * 30000))

suite.add_many("10_format", [
    "2    16\n  0 0 0 0 1 1 1 1 0 0 0 0 2 2 3 3\n\n0  0\n",
    "2 4\r\n0 0 1 1\r\n0 0\r\n",
    "1 3\n0 1 1\n0 0",
])

suite.add_many("11_state", [
    block([(2, [0, 1, 2, 3])] * 300),
    block([(15, [0]), (1, [0, 1, 0]), (4, [1, 1, 2]), (15, [3]), (1, [1])] * 150),
    block([(2, [0, 1, 2, 3]), (2, [3]), (3, [1, 1]), (2, [3]), (2, [0, 0, 0])] * 100),
    block([(15, list(range(MAX_SYMBOLS))), (1, [0]), (15, list(range(MAX_SYMBOLS)))]),
])

suite.add_many("12_numeric", [
    block([(15, [0] * 999999)]),
    block([(15, [0] * 499999 + [1] * 500001)]),
    block([(15, list(reversed(range(MAX_SYMBOLS))))]),
    block([message_from_counts(fibonacci_counts(300000, 40), 15)]),
    block([message_from_counts([999999, 1], 15)]),
    block([(15, [(index * 7 + 3) % MAX_SYMBOLS for index in range(100000)])]),
])

long_run = []
long_rng = random.Random(424242)
for case_index in range(100):
    length = 10000
    long_run.append((15, [long_rng.randrange(MAX_SYMBOLS) for _ in range(length)]))
suite.add("13_long_run", "many_cases", block(long_run))
suite.add("14_extreme", "max_case", block([(15, [(index * 1103515245 + 12345) % MAX_SYMBOLS for index in range(MAX_MESSAGE)])]))
suite.add("15_envelope", "no_newline", "1 1\n0\n0 0", raw=True)
suite.add("15_envelope", "tabs", "1\t1\n0\n0\t0\n", raw=True)
suite.add("15_envelope", "crlf", "2 2\r\n0 1\r\n0 0\r\n", raw=True)
suite.add("17_memory", "max_alphabet", block([(15, [0] * 999999 + [32767])]))
suite.skip("16_recursion", "The Huffman merge uses an explicit heap loop; the statement has no recursive structure.")
suite.skip("18_precision", "All weights and bit costs are integers; the statement has no floating-point values.")
suite.skip("19_collision", "The priority queue is an array heap, not a hash container, so collisions cannot occur.")
suite.skip("20_heuristic_trap", "Huffman merging is provably optimal; the statement has no heuristic choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
