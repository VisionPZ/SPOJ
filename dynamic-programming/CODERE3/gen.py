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

SAMPLE = "2\n10\n1 3 5 6 4 8 4 3 2 1\n6\n8 6 3 4 2 1\n"
VALUE_MAX = 1000
SIZE_MAX = 1000


def lis_lengths(values):
    tree = [0] * (VALUE_MAX + 1)
    lengths = []
    for value in values:
        best = 0
        index = value - 1
        while index > 0:
            best = max(best, tree[index])
            index -= index & -index
        lengths.append(best + 1)
        index = value
        while index <= VALUE_MAX:
            tree[index] = max(tree[index], best + 1)
            index += index & -index
    return lengths


def formula(values):
    if not values:
        return 0
    rising = lis_lengths(values)
    falling = lis_lengths(list(reversed(values)))[::-1]
    return max(up + down - 1 for up, down in zip(rising, falling))


def quadratic(values):
    count = len(values)
    rising = [1] * count
    falling = [1] * count
    for index in range(count):
        for earlier in range(index):
            if values[earlier] < values[index]:
                rising[index] = max(rising[index], rising[earlier] + 1)
    for index in range(count - 1, -1, -1):
        for later in range(index + 1, count):
            if values[later] < values[index]:
                falling[index] = max(falling[index], falling[later] + 1)
    return max((rising[index] + falling[index] - 1 for index in range(count)), default=0)


def is_bitonic(sequence):
    index = 0
    while index + 1 < len(sequence) and sequence[index] < sequence[index + 1]:
        index += 1
    while index + 1 < len(sequence) and sequence[index] > sequence[index + 1]:
        index += 1
    return index == len(sequence) - 1


def brute(values):
    best = 0
    for mask in range(1 << len(values)):
        picked = [values[index] for index in range(len(values)) if mask >> index & 1]
        if is_bitonic(picked):
            best = max(best, len(picked))
    return best


for trial in range(300):
    generator = random.Random(9000 + trial)
    values = [generator.randint(1, 4) for _ in range(generator.randint(1, 8))]
    assert formula(values) == quadratic(values) == brute(values), values


def mismatched_peak(values):
    count = len(values)
    rising = [1] * count
    falling = [1] * count
    for index in range(count):
        for earlier in range(index):
            if values[earlier] < values[index]:
                rising[index] = max(rising[index], rising[earlier] + 1)
    for index in range(count - 1, -1, -1):
        for later in range(index + 1, count):
            if values[later] < values[index]:
                falling[index] = max(falling[index], falling[later] + 1)
    return max(rising) + max(falling) - 1


def staircase_greedy(values):
    index = 0
    last = 0
    length = 0
    while index < len(values) and values[index] > last:
        last = values[index]
        index += 1
        length += 1
    while index < len(values) and values[index] < last:
        last = values[index]
        index += 1
        length += 1
    return length


PEAK_TRAP = list(next(values for values in itertools.product(range(1, 5), repeat=6)
                     if mismatched_peak(values) > formula(list(values))))
GREEDY_TRAP = [1, 5, 2, 3, 4]
assert mismatched_peak(PEAK_TRAP) > formula(PEAK_TRAP)
assert staircase_greedy(GREEDY_TRAP) < formula(GREEDY_TRAP)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(formula(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "9\n5\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261213)
MAX_INPUT = document([[VALUE_MAX] * SIZE_MAX for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([list(range(1, SIZE_MAX + 1)) for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 500
assert MAX_OUTPUT_EXPECTED == "1000\n" * 100

suite = Suite("CODERE3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[VALUE_MAX]]),
    document([[1, 1]]),
    document([[1, 2]]),
    document([[2, 1]]),
    document([[2, 2]]),
    document([[1, 2, 1]]),
    document([[2, 1, 2]]),
])
suite.add_many("03_boundary", [
    document([[1] * SIZE_MAX]),
    document([[VALUE_MAX] * SIZE_MAX]),
    document([[1, VALUE_MAX]]),
    document([[VALUE_MAX, 1]]),
    document([[VALUE_MAX - 1, VALUE_MAX]]),
    document([[VALUE_MAX, VALUE_MAX - 1]]),
])
suite.add_many("04_structured", [
    document([list(range(1, SIZE_MAX + 1))]),
    document([list(range(SIZE_MAX, 0, -1))]),
    document([[SIZE_MAX // 2] * SIZE_MAX]),
    document([[1, VALUE_MAX] * (SIZE_MAX // 2)]),
    document([list(range(1, 501)) + list(range(499, 0, -1))]),
    document([[index % 10 + 1 for index in range(SIZE_MAX)]]),
])
permutation = list(range(1, SIZE_MAX + 1))
generator.shuffle(permutation)
suite.add_many("05_adversarial", [
    document([permutation]),
    document([[index % 5 + 1 for index in range(SIZE_MAX)]]),
    document([[VALUE_MAX - index // 2 for index in range(SIZE_MAX)]]),
    document([[1, 2] * (SIZE_MAX // 2)]),
    document([[VALUE_MAX // 2 + (index % 3) - 1 for index in range(SIZE_MAX)]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, SIZE_MAX)
        span = rng.choice([1, 2, 5, 50, VALUE_MAX])
        base = rng.randint(1, VALUE_MAX - span + 1)
        cases.append([rng.randint(base, base + span - 1) for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[value] for value in range(1, 4)]
    cases += [[first, second] for first in range(1, 4) for second in range(1, 4)]
    cases += [[first, second, third]
              for first in range(1, 4) for second in range(1, 4) for third in range(1, 4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "increasing", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "\n\n1\n3\n1 2 3\n\n",
    "1\n3\n\t1\t2\t3\n",
    "2\n2\n1 2\n2\n2 1\n",
])
suite.add_many("11_state", [
    document([[1, 2, 3], [1, 2, 3]]),
    document([[1, 2, 3], [3, 2, 1]]),
    document([[VALUE_MAX] * SIZE_MAX, [1] * SIZE_MAX, [VALUE_MAX] * SIZE_MAX]),
    document([list(range(1, SIZE_MAX + 1)), list(range(SIZE_MAX, 0, -1)),
              list(range(1, SIZE_MAX + 1))]),
])
suite.add_many("12_numeric", [
    document([[VALUE_MAX, 1] * (SIZE_MAX // 2)]),
    document([[VALUE_MAX - index % 2 for index in range(SIZE_MAX)]]),
    document([[VALUE_MAX] * (SIZE_MAX - 1) + [1]]),
    document([[1] * (SIZE_MAX - 1) + [VALUE_MAX]]),
])
suite.add("13_long_run", "mountain_repeated",
          document([list(range(1, 501)) + list(range(499, 0, -1))] * 100))
suite.add("14_extreme", "alternating_maxima",
          document([[VALUE_MAX - index % 2 for index in range(SIZE_MAX)] for _ in range(100)]))
suite.add("15_envelope", "no_final_newline", SAMPLE[:-1], raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.add("15_envelope", "trailing_spaces", "1\n3\n1 2 3 \n")
suite.add("15_envelope", "leading_zeros", "1\n3\n001 002 003\n")
suite.add("15_envelope", "crlf", "2\r\n2\r\n1 2\r\n3\r\n3 2 1\r\n")
suite.skip("16_recursion", "the dynamic program is iterative with no recursion")
suite.skip("17_memory", "three fixed 1000-element int arrays are the whole state")
suite.skip("18_precision", "all arithmetic is exact small integers with no rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used in this program")
suite.add_many("20_heuristic_trap", [
    document([PEAK_TRAP]),
    document([GREEDY_TRAP]),
    document([GREEDY_TRAP, PEAK_TRAP]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
