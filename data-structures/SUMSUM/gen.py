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

BITS = 27
N_MAX = 100000
Q_MAX = 100000
SAMPLE = "4 3\n10 20 30 40\n2 OR 1 3\n1 0 1\n2 OR 1 3\n"
POPCOUNT = int.bit_count if hasattr(int, "bit_count") else (lambda value: bin(value).count("1"))


class State:
    def __init__(self, values):
        self.count = len(values)
        self.values = [0] + list(values)
        width = (self.count + 8) // 8
        self.masks = []
        for bit in range(BITS):
            data = bytearray(width)
            for index in range(1, self.count + 1):
                if (self.values[index] >> bit) & 1:
                    data[(index - 1) >> 3] |= 1 << ((index - 1) & 7)
            self.masks.append(int.from_bytes(data, "little"))

    def update(self, index, value):
        changed = self.values[index] ^ value
        self.values[index] = value
        for bit in range(BITS):
            if (changed >> bit) & 1:
                if (value >> bit) & 1:
                    self.masks[bit] |= 1 << (index - 1)
                else:
                    self.masks[bit] &= ~(1 << (index - 1))

    def query(self, operation, left, right):
        length = right - left + 1
        span = ((1 << right) - 1) ^ ((1 << (left - 1)) - 1)
        total = length * (length - 1) // 2
        answer = 0
        for bit in range(BITS):
            ones = POPCOUNT(self.masks[bit] & span)
            zeroes = length - ones
            if operation == "OR":
                pairs = total - zeroes * (zeroes - 1) // 2
            elif operation == "AND":
                pairs = ones * (ones - 1) // 2
            else:
                pairs = ones * zeroes
            answer += pairs << bit
        return answer


def brute_pair_sum(values, operation, left, right):
    total = 0
    for first in range(left - 1, right):
        for second in range(first + 1, right):
            if operation == "OR":
                total += values[first] | values[second]
            elif operation == "AND":
                total += values[first] & values[second]
            else:
                total += values[first] ^ values[second]
    return total


for trial in range(300):
    generator = random.Random(9100 + trial)
    size = generator.randint(1, 6)
    numbers = [generator.randint(0, 31) for _ in range(size)]
    state = State(numbers)
    for _ in range(8):
        if generator.random() < 0.35:
            position = generator.randint(1, size)
            fresh = generator.randint(0, 31)
            state.update(position, fresh)
            numbers[position - 1] = fresh
        else:
            left = generator.randint(1, size)
            right = generator.randint(left, size)
            operation = generator.choice(["XOR", "OR", "AND"])
            assert state.query(operation, left, right) == brute_pair_sum(
                numbers, operation, left, right)


def oracle(text):
    tokens = text.split()
    position = 0
    size = int(tokens[position])
    position += 1
    count = int(tokens[position])
    position += 1
    state = State([int(token) for token in tokens[position:position + size]])
    position += size
    lines = []
    for _ in range(count):
        kind = int(tokens[position])
        if kind == 1:
            value = int(tokens[position + 1])
            index = int(tokens[position + 2])
            position += 3
            state.update(index, value)
        else:
            operation = tokens[position + 1]
            left = int(tokens[position + 2])
            right = int(tokens[position + 3])
            position += 4
            lines.append(str(state.query(operation, left, right)))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "90\n80\n"


def document(values, queries):
    lines = [f"{len(values)} {len(queries)}", " ".join(map(str, values))]
    lines.extend(queries)
    return "\n".join(lines) + "\n"


generator = random.Random(20261214)
MAX_VALUES = [99999999] * N_MAX
MAX_INPUT = document(MAX_VALUES, ["1 100000000 100000"] * Q_MAX)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
OUTPUT_VALUES = [100000000] * N_MAX
MAX_OUTPUT = document(OUTPUT_VALUES, ["2 OR 1 100000"] * Q_MAX)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SUMSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([5], []),
    document([5], ["2 OR 1 1", "2 XOR 1 1", "2 AND 1 1"]),
    document([1, 2], ["2 OR 1 2", "2 AND 1 2", "2 XOR 1 2"]),
    document([100000000, 1], ["2 AND 1 2", "2 XOR 1 2", "1 0 1", "2 OR 1 2"]),
])
suite.add_many("03_boundary", [
    document([1], ["2 OR 1 1", "1 100000000 1", "2 OR 1 1", "1 0 1", "2 XOR 1 1"]),
    document([100000000], ["2 AND 1 1", "2 XOR 1 1", "1 0 1", "2 AND 1 1"]),
    document(list(range(1, N_MAX + 1)),
             ["2 OR 1 100000", "2 AND 1 100000", "2 XOR 1 100000",
              "1 100000000 1", "1 0 100000", "2 XOR 2 99999"]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001)),
             ["2 OR 1 1000", "2 AND 1 1000", "2 XOR 1 1000", "2 XOR 250 750"]),
    document(list(range(1000, 0, -1)),
             ["2 OR 1 1000", "2 AND 1 1000", "2 XOR 1 1000"]),
    document([77777] * 1000, ["2 OR 1 1000", "2 AND 1 1000", "2 XOR 1 1000"]),
    document([(index % 2) * 99999999 + 1 for index in range(1000)],
             ["2 XOR 1 1000", "2 OR 1 1000", "2 AND 1 1000"]),
    document([1 if index % 3 == 0 else 100000000 for index in range(1000)],
             ["2 OR 1 1000", "2 AND 1 1000", "2 XOR 1 1000"]),
])
suite.add_many("05_adversarial", [
    document([1] * 1000, ["2 AND 1 1000", "2 AND 1 1000", "2 XOR 1 1000"]),
    document([100000000] * 1000, ["2 OR 1 1000", "2 OR 1 1000", "2 AND 1 1000"]),
    document([(index * 2654435761) % 100000000 + 1 for index in range(1000)],
             ["2 XOR 1 1000", "1 0 1", "2 OR 1 1000", "1 100000000 1000",
              "2 AND 1 1000"]),
    document([((1 << bit) % 100000000) + 1 for bit in range(27)] * 2,
             ["2 OR 1 54", "2 XOR 1 54", "2 AND 1 54"]),
])


def random_block(rng, count):
    size = rng.randint(1, 300)
    queries = rng.randint(1, 40)
    values = [rng.randint(1, 100000000) for _ in range(size)]
    lines = []
    for _ in range(queries):
        if rng.random() < 0.4:
            lines.append(f"1 {rng.randint(0, 100000000)} {rng.randint(1, size)}")
        else:
            left = rng.randint(1, size)
            right = rng.randint(left, size)
            lines.append(f"2 {rng.choice(['XOR', 'OR', 'AND'])} {left} {right}")
    return document(values, lines)


suite.random_cases(random_block, seeds=32, per_seed=10)


def exhaustive_blocks():
    for first in range(0, 4):
        for second in range(0, 4):
            yield f"n2_{first}_{second}", document(
                [first, second], ["2 XOR 1 2", "2 OR 1 2", "2 AND 1 2"])
    for first in range(0, 3):
        for second in range(0, 3):
            for third in range(0, 3):
                yield f"n3_{first}_{second}_{third}", document(
                    [first, second, third],
                    ["2 XOR 1 3", "2 OR 2 3", "2 AND 1 2", "2 XOR 1 1",
                     "1 0 2", "2 XOR 1 3"])


suite.exhaustive_cases(exhaustive_blocks)
suite.add_many("10_format", [
    "  4   3 \n10  20 30 40\n2   OR 1 3\n1 0 1\n2 OR 1 3\n",
    "4\t3\n10\t20\t30\t40\n2\tOR\t1\t3\n1\t0\t1\n2\tOR\t1\t3\n",
    "4 3\r\n10 20 30 40\r\n2 OR 1 3\r\n1 0 1\r\n2 OR 1 3\r\n",
    "000004 000003\n000000010 000020 000030 000040\n"
    "000002 OR 000001 000003\n000001 000000000 000001\n"
    "000002 OR 000001 000003\n",
    "\n\n4 3\n\n10 20 30 40\n\n2 OR 1 3\n1 0 1\n2 OR 1 3\n",
])
suite.add_many("11_state", [
    document([5, 9, 3], ["2 XOR 1 3", "2 XOR 1 3", "2 XOR 1 3",
                         "2 OR 1 3", "2 AND 2 3"]),
    document([100000000, 1, 7], ["1 0 2", "2 XOR 1 3", "1 7 2",
                                 "2 XOR 1 3", "2 OR 1 3"]),
])
suite.add_many("12_numeric", [
    document([100000000] * 1000, ["2 OR 1 1000", "2 AND 1 1000", "2 XOR 1 1000"]),
    document([0 if index % 2 else 100000000 for index in range(1000)],
             ["2 XOR 1 1000", "2 OR 1 1000", "2 AND 1 1000"]),
    document([99999999] * 1000, ["2 OR 1 1000", "2 AND 1 1000", "2 XOR 1 1000"]),
])

generator = random.Random(424242)
LONG_VALUES = [generator.randint(1, 100000000) for _ in range(N_MAX)]
LONG_QUERIES = []
for step in range(Q_MAX):
    if step % 2 == 0:
        LONG_QUERIES.append(f"2 {('XOR', 'OR', 'AND')[step % 3]} 1 {N_MAX}")
    else:
        LONG_QUERIES.append(f"1 {generator.randint(0, 100000000)} {generator.randint(1, N_MAX)}")
suite.add("13_long_run", "half_updates", document(LONG_VALUES, LONG_QUERIES))
suite.add("14_extreme", "combined_maxima",
          document([100000000] * N_MAX, ["2 AND 1 100000"] * Q_MAX))
suite.add("15_envelope", "no_final_newline",
          "4 3\n10 20 30 40\n2 OR 1 3\n1 0 1\n2 OR 1 3", raw=True)
suite.add("15_envelope", "tabs_crlf",
          "4\t3\r\n10\t20\t30\t40\r\n2\tXOR\t1\t3\r\n1\t0\t1\r\n2\tXOR\t1\t3\r\n")
suite.skip("16_recursion", "the Fenwick walk is iterative, so there is no recursion depth to exercise")
suite.add("17_memory", "max_allocation", document([12345678] * N_MAX, []))
suite.skip("18_precision", "all arithmetic is exact 64-bit integer counting, with no floating point")
suite.skip("19_collision", "no hashing or keyed lookups are used anywhere in the solution")
suite.skip("20_heuristic_trap", "the per-bit pair counts are exact combinatorics, not a greedy heuristic")
suite.add("08_max_input", "all_updates", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_or_full_range", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
