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
from spoj_hardcases import Suite, digest

PRIME_LIMIT = 10 ** 7
VALUE_LIMIT = 10 ** 8

sieve = bytearray([1]) * (PRIME_LIMIT + 1)
sieve[0] = sieve[1] = 0
for number in range(2, int(PRIME_LIMIT ** 0.5) + 1):
    if sieve[number]:
        start = number * number
        sieve[start::number] = bytes(len(range(start, PRIME_LIMIT + 1, number)))


def good(value):
    return 2 <= value <= PRIME_LIMIT and bool(sieve[value])


def naive(text):
    tokens = text.split()
    cursor = 0
    count = int(tokens[cursor])
    queries = int(tokens[cursor + 1])
    cursor += 2
    values = [int(tokens[cursor + offset]) for offset in range(count)]
    cursor += count
    answers = []
    for _ in range(queries):
        operation = tokens[cursor]
        cursor += 1
        if operation == "A":
            delta = int(tokens[cursor])
            position = int(tokens[cursor + 1])
            cursor += 2
            values[position - 1] += delta
        elif operation == "R":
            value = int(tokens[cursor])
            left = int(tokens[cursor + 1])
            right = int(tokens[cursor + 2])
            cursor += 3
            for index in range(left - 1, right):
                values[index] = value
        else:
            left = int(tokens[cursor])
            right = int(tokens[cursor + 1])
            cursor += 2
            answers.append(str(sum(1 for value in values[left - 1:right] if good(value))))
    return "\n".join(answers) + "\n"


def fast(text):
    tokens = text.split()
    cursor = 0
    count = int(tokens[cursor])
    queries = int(tokens[cursor + 1])
    cursor += 2
    values = [0] + [int(tokens[cursor + offset]) for offset in range(count)]
    cursor += count
    size = 4 * count + 4
    tree = [0] * size
    tag = [-1] * size

    def build(node, left, right):
        tag[node] = -1
        if left == right:
            tree[node] = 1 if good(values[left]) else 0
            return
        middle = (left + right) // 2
        build(node * 2, left, middle)
        build(node * 2 + 1, middle + 1, right)
        tree[node] = tree[node * 2] + tree[node * 2 + 1]

    def apply(node, left, right, value):
        tag[node] = value
        tree[node] = (right - left + 1) if good(value) else 0

    def push(node, left, right):
        if tag[node] < 0 or left == right:
            return
        middle = (left + right) // 2
        apply(node * 2, left, middle, tag[node])
        apply(node * 2 + 1, middle + 1, right, tag[node])
        tag[node] = -1

    def assign(node, left, right, query_left, query_right, value):
        if query_left <= left and right <= query_right:
            apply(node, left, right, value)
            return
        push(node, left, right)
        middle = (left + right) // 2
        if query_left <= middle:
            assign(node * 2, left, middle, query_left, query_right, value)
        if query_right > middle:
            assign(node * 2 + 1, middle + 1, right, query_left, query_right, value)
        tree[node] = tree[node * 2] + tree[node * 2 + 1]

    def add(node, left, right, position, delta):
        if left == right:
            current = tag[node] if tag[node] >= 0 else values[left]
            current += delta
            values[left] = current
            tag[node] = -1
            tree[node] = 1 if good(current) else 0
            return
        push(node, left, right)
        middle = (left + right) // 2
        if position <= middle:
            add(node * 2, left, middle, position, delta)
        else:
            add(node * 2 + 1, middle + 1, right, position, delta)
        tree[node] = tree[node * 2] + tree[node * 2 + 1]

    def query(node, left, right, query_left, query_right):
        if query_left <= left and right <= query_right:
            return tree[node]
        push(node, left, right)
        middle = (left + right) // 2
        result = 0
        if query_left <= middle:
            result += query(node * 2, left, middle, query_left, query_right)
        if query_right > middle:
            result += query(node * 2 + 1, middle + 1, right, query_left, query_right)
        return result

    build(1, 1, count)
    answers = []
    for _ in range(queries):
        operation = tokens[cursor]
        cursor += 1
        if operation == "A":
            delta = int(tokens[cursor])
            position = int(tokens[cursor + 1])
            cursor += 2
            add(1, 1, count, position, delta)
        elif operation == "R":
            value = int(tokens[cursor])
            left = int(tokens[cursor + 1])
            right = int(tokens[cursor + 2])
            cursor += 3
            assign(1, 1, count, left, right, value)
        else:
            left = int(tokens[cursor])
            right = int(tokens[cursor + 1])
            cursor += 2
            answers.append(str(query(1, 1, count, left, right)))
    return "\n".join(answers) + "\n"


for trial in range(200):
    checker = random.Random(9000 + trial)
    size = checker.randint(1, 6)
    start = [checker.randint(0, 20) for _ in range(size)]
    operations = []
    for _ in range(checker.randint(1, 15)):
        kind = checker.choice("AARQ")
        left = checker.randint(1, size)
        right = checker.randint(left, size)
        if kind == "A":
            operations.append(f"A {checker.randint(0, 5)} {checker.randint(1, size)}")
        elif kind == "R":
            operations.append(f"R {checker.randint(0, 20)} {left} {right}")
        else:
            operations.append(f"Q {left} {right}")
    if not any(operation.startswith("Q") for operation in operations):
        operations.append(f"Q 1 {size}")
    sample_text = (f"{size} {len(operations)}\n" + " ".join(map(str, start)) + "\n"
                   + "\n".join(operations) + "\n")
    assert naive(sample_text) == fast(sample_text), sample_text


def document(values, operations):
    operations = list(operations)
    if not any(operation.startswith("Q") for operation in operations):
        operations.append(f"Q 1 {len(values)}")
    lines = [f"{len(values)} {len(operations)}", " ".join(map(str, values))]
    lines.extend(operations)
    return "\n".join(lines) + "\n"


def random_document(rng, size, queries):
    style = rng.randrange(4)
    if style == 0:
        values = [rng.randint(0, 100) for _ in range(size)]
    elif style == 1:
        values = [rng.choice([0, 1, 2, 3, 10000000, 10000001, 9999991, 100000000])
                  for _ in range(size)]
    elif style == 2:
        values = [rng.randint(0, PRIME_LIMIT) for _ in range(size)]
    else:
        values = [rng.randint(9999900, 10000100) for _ in range(size)]
    operations = []
    for _ in range(queries):
        kind = rng.choice("AARQ")
        left = rng.randint(1, size)
        right = rng.randint(left, size)
        if kind == "A":
            operations.append(f"A {rng.randint(0, 1000)} {rng.randint(1, size)}")
        elif kind == "R":
            operations.append(f"R {rng.randint(0, PRIME_LIMIT)} {left} {right}")
        else:
            operations.append(f"Q {left} {right}")
    return document(values, operations)


def first_prime_above(limit):
    candidate = limit + 1
    while True:
        divisor = 2
        while divisor * divisor <= candidate and candidate % divisor:
            divisor += 1
        if divisor * divisor > candidate:
            return candidate
        candidate += 1


SAMPLE = ("5 10\n1 2 3 4 5\nA 3 1\nQ 1 3\nR 5 2 4\nA 1 1\n"
          "Q 1 1\nQ 1 2\nQ 1 4\nA 3 5\nQ 5 5\nQ 1 5\n")
assert fast(SAMPLE) == "2\n1\n2\n4\n0\n4\n"

BIG_PRIME = first_prime_above(PRIME_LIMIT)
assert BIG_PRIME > PRIME_LIMIT and not good(BIG_PRIME)

MAX_SIZE = 100000
MAX_QUERIES = 100000

input_rng = random.Random(20261214)
MAX_INPUT_VALUES = [input_rng.randint(0, VALUE_LIMIT) for _ in range(MAX_SIZE)]
MAX_INPUT_OPERATIONS = []
for index in range(MAX_QUERIES):
    if index % 20 == 0:
        left = input_rng.randint(1, MAX_SIZE)
        right = input_rng.randint(left, MAX_SIZE)
        MAX_INPUT_OPERATIONS.append(f"Q {left} {right}")
    elif index % 10 == 0:
        MAX_INPUT_OPERATIONS.append(f"A {input_rng.randint(0, 1000)} {input_rng.randint(1, MAX_SIZE)}")
    else:
        left = input_rng.randint(1, MAX_SIZE)
        right = input_rng.randint(left, MAX_SIZE)
        MAX_INPUT_OPERATIONS.append(f"R {PRIME_LIMIT} {left} {right}")
MAX_INPUT = document(MAX_INPUT_VALUES, MAX_INPUT_OPERATIONS)
MAX_INPUT_EXPECTED = fast(MAX_INPUT)

MAX_OUTPUT_VALUES = [2] * MAX_SIZE
MAX_OUTPUT_OPERATIONS = ["Q 1 100000"] * MAX_QUERIES
MAX_OUTPUT = document(MAX_OUTPUT_VALUES, MAX_OUTPUT_OPERATIONS)
MAX_OUTPUT_EXPECTED = fast(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "100000\n" * MAX_QUERIES

LONG_RUN_VALUES = [2] * MAX_SIZE
LONG_RUN_OPERATIONS = []
for index in range(MAX_QUERIES):
    if index % 2 == 0:
        LONG_RUN_OPERATIONS.append(f"A 1 {index % MAX_SIZE + 1}")
    else:
        LONG_RUN_OPERATIONS.append(f"Q 1 {MAX_SIZE}")
LONG_RUN = document(LONG_RUN_VALUES, LONG_RUN_OPERATIONS)

EXTREME_VALUES = [VALUE_LIMIT] * MAX_SIZE
EXTREME_OPERATIONS = []
extreme_rng = random.Random(777)
for index in range(MAX_QUERIES):
    if index % 4 == 0:
        EXTREME_OPERATIONS.append("Q 1 100000")
    elif index % 4 == 1:
        left = extreme_rng.randint(1, MAX_SIZE)
        right = extreme_rng.randint(left, MAX_SIZE)
        EXTREME_OPERATIONS.append(f"R {PRIME_LIMIT} {left} {right}")
    else:
        EXTREME_OPERATIONS.append(f"A 1000 {extreme_rng.randint(1, MAX_SIZE)}")
EXTREME = document(EXTREME_VALUES, EXTREME_OPERATIONS)

suite = Suite("PRMQUER", fast, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0], ["Q 1 1"]),
    document([1], ["Q 1 1"]),
    document([2], ["Q 1 1"]),
    document([4], ["Q 1 1"]),
    document([PRIME_LIMIT], ["Q 1 1"]),
    document([0], ["A 1000 1", "Q 1 1"]),
    document([2], ["R 0 1 1", "Q 1 1"]),
    document([2, 3], ["Q 1 2"]),
    document([0, 0], ["R 10000000 1 2", "Q 1 2"]),
    document([1], ["R 2 1 1", "A 0 1", "Q 1 1"]),
])
suite.add_many("03_boundary", [
    document([VALUE_LIMIT], ["Q 1 1"]),
    document([PRIME_LIMIT], ["A 1000 1", "Q 1 1"]),
    document([PRIME_LIMIT + 1], ["Q 1 1"]),
    document([PRIME_LIMIT - 1], ["Q 1 1"]),
    document([0, 1, 2, 3, PRIME_LIMIT, PRIME_LIMIT + 1], ["Q 1 6"]),
    document([2] * 1000, ["R 10000000 1 1000", "Q 1 1000"]),
    document([2] * 1000, ["R 0 1 1000", "Q 1 1000"]),
    document([2] * 1000, ["Q 1 1", "Q 1000 1000", "Q 500 500"]),
    document([VALUE_LIMIT] * 500, ["Q 1 500", "A 1000 500", "Q 500 500"]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001)), ["Q 1 1000", "Q 1 500", "Q 501 1000"]),
    document(list(range(1000, 0, -1)), ["Q 1 1000", "Q 2 999"]),
    document([2] * 1000, ["Q 1 1000"]),
    document([4] * 1000, ["Q 1 1000"]),
    document([2 if index % 2 else 4 for index in range(1000)], ["Q 1 1000", "Q 1 2"]),
    document([2, 2, 3, 3, 4, 4, 5, 5] * 100, ["Q 1 800", "A 1 800", "Q 1 800"]),
    document([PRIME_LIMIT] * 500 + [2] * 500, ["Q 1 1000", "R 3 1 1000", "Q 1 1000"]),
])
suite.add_many("05_adversarial", [
    document([2] * 1000, ["R 3 1 1000", "A 1000 1", "A 1000 1000", "Q 1 1000"]),
    document([2] * 1000, ["R 3 1 1000", "Q 1 500", "Q 501 1000", "Q 1 1000"]),
    document([2] * 1000, ["R 5 1 1000", "R 7 250 750", "Q 1 1000", "Q 1 249", "Q 751 1000"]),
    document([2] * 1000, ["R 2 1 500", "R 3 500 1000", "Q 1 1000", "A 1 500", "Q 1 1000"]),
    document([4] * 1000, ["A 1 500"] + ["Q 1 1000"] * 3),
    document([2] * 1000, ["R 0 1 1000"] + ["A 2 1", "Q 1 1000"] * 2),
    document([0] * 1000, ["A 2 500", "A 2 500", "Q 1 1000", "R 3 1 1000", "A 2 500", "Q 1 1000"]),
])
suite.random_cases(lambda rng, per_seed: random_document(
    rng, rng.randint(1, 12), rng.randint(1, 25)),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    candidates = []
    for value in (0, 1, 2, 4, PRIME_LIMIT):
        for operation in ("Q 1 1", "A 1 1", "A 1000 1", "R 0 1 1", "R 2 1 1",
                          "R 10000000 1 1"):
            candidates.append((f"n1_{value}_{operation.replace(' ', '')}",
                               document([value], [operation])))
    for first in (0, 2, 3):
        for second in (0, 2, 3):
            for operation in ("Q 1 2", "R 2 1 2", "A 3 2", "Q 2 2"):
                candidates.append((f"n2_{first}_{second}_{operation.replace(' ', '')}",
                                   document([first, second], [operation])))
    seen = set(suite.input_hashes)
    for label, text in candidates:
        key = digest(text)
        if key not in seen:
            seen.add(key)
            yield label, text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "5  10\n1  2 3 4 5\nA 3 1\nQ 1 3\nR 5 2 4\nA 1 1\nQ 1 1\nQ 1 2\nQ 1 4\nA 3 5\nQ 5 5\nQ 1 5\n",
    "5\t1\n1\t2\t3\t4\t5\nQ\t1\t5\n",
    "5 1\r\n1 2 3 4 5\r\nQ 1 5\r\n",
    "05 03\n1 2 3 4 5\nQ 01 05\nR 5 02 04\nQ 1 5\n",
    "\n5 1\n\n1 2 3 4 5\n\nQ 1 5\n\n",
    "5 1 \n1 2 3 4 5 \nQ 1 5 \n",
])
suite.add_many("11_state", [
    document([2, 3, 4, 5], ["R 0 1 4", "Q 1 4", "R 0 1 4", "Q 1 4",
                           "A 2 2", "Q 1 4", "R 0 1 4", "Q 1 4"]),
    document([2, 3, 4, 5], ["R 7 1 2", "A 1 1", "R 7 1 2", "Q 1 2", "Q 1 4"]),
    document([2, 3], ["A 1 1", "A 1 1", "R 5 1 2", "A 1 1", "Q 1 2", "R 5 1 2", "Q 1 2"]),
])
suite.add_many("12_numeric", [
    document([VALUE_LIMIT] * 100, ["Q 1 100", "A 1000 1"] * 50),
    document([PRIME_LIMIT - 1, PRIME_LIMIT, PRIME_LIMIT + 1],
             ["Q 1 3", "R 10000000 1 3", "Q 1 3"]),
    document([PRIME_LIMIT] * 1000, ["A 1000 1"] * 1000 + ["Q 1 1000"]),
])
suite.add("13_long_run", "alternating_add_query", LONG_RUN)
suite.add("14_extreme", "combined_maxima", EXTREME)
suite.add("15_envelope", "no_final_newline", "3 2\n2 3 4\nQ 1 3\nQ 2 2", raw=True)
suite.add("15_envelope", "tabs", "3\t1\n2\t3\t4\nQ\t1\t3\n", raw=True)
suite.add("15_envelope", "crlf", "3 1\r\n2 3 4\r\nQ 1 3\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "003 001\n0002 0003 0004\nQ 001 003\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "3 1 \n2 3 4 \nQ 1 3 \n", raw=True)
suite.skip("16_recursion", "the segment tree recurses only O(log N) deep, at most 17 levels for N = 100000")
suite.skip("17_memory", "the sieve is one bitset and the tree is four int arrays of 4N entries, all statically bounded")
suite.skip("18_precision", "all values are integers below 2^31, so there is no floating-point rounding to test")
suite.skip("19_collision", "the solution uses no hash container; every access is a direct array offset")
suite.add_many("20_heuristic_trap", [
    document([BIG_PRIME], ["Q 1 1"]),
    document([PRIME_LIMIT, BIG_PRIME, 2], ["Q 1 3"]),
    document([2] * 100, ["R 10000000 1 100", "Q 1 100"]),
    document([4, 6], ["A 1 1", "Q 1 2"]),
    document([2], ["R 3 1 1", "A 1 1", "Q 1 1"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
