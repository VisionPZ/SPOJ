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

CODE = "IITD1"
MAX_VALUE = 10 ** 9
MAX_COUNT = 4000
SAMPLE = "5\n1\n2\n3\n4\n5\n"


def parse_values(text):
    tokens = text.split()
    count = int(tokens[0])
    return [int(tokens[1 + index]) for index in range(count)]


def literal_swaps(values):
    sequence = list(values)
    length = len(sequence)
    swaps = 0
    for leftIndex in range(length):
        for rightIndex in range(leftIndex + 1, length):
            if sequence[leftIndex] > sequence[rightIndex]:
                low = leftIndex
                high = rightIndex
                while low < high:
                    sequence[low], sequence[high] = sequence[high], sequence[low]
                    swaps += 1
                    low += 1
                    high -= 1
        for rightIndex in range(length - 2, leftIndex + 1, -1):
            low = leftIndex + 1
            high = rightIndex
            while low < high:
                sequence[low], sequence[high] = sequence[high], sequence[low]
                swaps += 1
                low += 1
                high -= 1
    return swaps


def rounded_swaps(values):
    sequence = list(values)
    length = len(sequence)
    swaps = 0
    for leftIndex in range(length):
        for rightIndex in range(leftIndex + 1, length):
            if sequence[leftIndex] > sequence[rightIndex]:
                low, high = leftIndex, rightIndex
                swaps += (high - low + 2) // 2
                while low < high:
                    sequence[low], sequence[high] = sequence[high], sequence[low]
                    low += 1
                    high -= 1
        for rightIndex in range(length - 2, leftIndex + 1, -1):
            low, high = leftIndex + 1, rightIndex
            swaps += (high - low + 2) // 2
            while low < high:
                sequence[low], sequence[high] = sequence[high], sequence[low]
                low += 1
                high -= 1
    return swaps


def fast_swaps(values):
    sequence = list(values)
    length = len(sequence)
    total = 0
    loop2prefix = [0] * (length + 2)
    for suffixLength in range(2, length + 1):
        loop2prefix[suffixLength] = loop2prefix[suffixLength - 1] + (suffixLength - 1) // 2
    for leftIndex in range(length):
        runningMin = sequence[leftIndex]
        recordHigh = []
        for rightIndex in range(leftIndex + 1, length):
            if runningMin > sequence[rightIndex]:
                recordHigh.append(rightIndex)
                runningMin = sequence[rightIndex]
        for high in recordHigh:
            total += (high - leftIndex + 1) // 2
        chunkLow = [0] * (length + 3)
        chunkHigh = [0] * (length + 3)
        chunkRev = [False] * (length + 3)
        front = 1
        back = 1
        chunkLow[1] = leftIndex
        chunkHigh[1] = leftIndex
        flip = False
        for recordIndex in range(1, len(recordHigh) + 1):
            flip = not flip
            low = recordHigh[recordIndex - 2] + 1 if recordIndex >= 2 else leftIndex + 1
            high = recordHigh[recordIndex - 1]
            if not flip:
                back += 1
                chunkLow[back] = low
                chunkHigh[back] = high
                chunkRev[back] = False
            else:
                front -= 1
                chunkLow[front] = low
                chunkHigh[front] = high
                chunkRev[front] = True
        flip = not flip
        order = []
        indices = range(front, back + 1) if not flip else range(back, front - 1, -1)
        for chunkIndex in indices:
            if chunkRev[chunkIndex] ^ flip:
                order.extend(range(chunkHigh[chunkIndex], chunkLow[chunkIndex] - 1, -1))
            else:
                order.extend(range(chunkLow[chunkIndex], chunkHigh[chunkIndex] + 1))
        arranged = sequence[:]
        place = leftIndex
        for sourceIndex in order:
            arranged[place] = sequence[sourceIndex]
            place += 1
        total += loop2prefix[length - 1 - leftIndex]
        suffixLength = length - 1 - leftIndex
        if suffixLength >= 2:
            peel = [0] * suffixLength
            low = 0
            high = suffixLength - 1
            position = suffixLength - 1
            takeHigh = True
            while position >= 2:
                if takeHigh:
                    peel[position] = high
                    high -= 1
                else:
                    peel[position] = low
                    low += 1
                takeHigh = not takeHigh
                position -= 1
            if (suffixLength - 2) % 2 == 1:
                peel[0] = high
                peel[1] = low
            else:
                peel[0] = low
                peel[1] = high
            sub = arranged[leftIndex + 1:]
            for offset in range(suffixLength):
                arranged[leftIndex + 1 + offset] = sub[peel[offset]]
        sequence = arranged
    return total


def oracle(text):
    values = parse_values(text)
    answer = literal_swaps(values) if len(values) <= 12 else fast_swaps(values)
    return f"{answer}\n"


def block(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def random_block(rng, per_seed):
    count = per_seed
    if rng.random() < 0.5:
        values = [rng.randint(0, 9) for _ in range(count)]
    else:
        values = [rng.randint(0, MAX_VALUE) for _ in range(count)]
    return block(values)


def exhaustive_inputs():
    for length in range(1, 5):
        for combination in itertools.product(range(3), repeat=length):
            label = f"n{length}_" + "".join(str(digit) for digit in combination)
            yield label, block(list(combination))


# The sample pins the reading of (i+j-1)/2 in reverse(): integer floor gives 4,
# while rounding a .5 up would give 6, so the division is floor.
assert literal_swaps([1, 2, 3, 4, 5]) == 4
assert rounded_swaps([1, 2, 3, 4, 5]) == 6
assert oracle(SAMPLE) == "4\n"
for length in range(1, 7):
    for permutation in itertools.permutations(range(length)):
        assert literal_swaps(permutation) == fast_swaps(permutation), permutation
checker = random.Random(90210)
for _ in range(500):
    size = checker.randint(1, 9)
    values = [checker.randint(0, 4) for _ in range(size)]
    assert literal_swaps(values) == fast_swaps(values), values

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=5 + MAX_COUNT * 11, max_output_bytes=12)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n1000000000\n",
    "2\n1000000000\n1000000000\n",
    "3\n5\n5\n5\n",
    "2\n5\n0\n",
])

suite.add_many("03_boundary", [
    "1\n999999999\n",
    "2\n1000000000\n0\n",
    "2\n0\n1000000000\n",
    "3\n0\n1000000000\n0\n",
    block([0] * MAX_COUNT),
])

suite.add_many("04_structured", [
    block(list(range(200))),
    block(list(range(200, 0, -1))),
    block([7] * 200),
    block([0, MAX_VALUE] * 100),
    block([MAX_VALUE, 0] * 100),
    block([3, 3, 1, 1, 2, 2] * 30),
    block([(index * 37) % 11 for index in range(200)]),
])

suite.add_many("05_adversarial", [
    block(list(range(3999, 0, -1))),
    block(list(range(2000, 0, -1)) + list(range(1, 2001))),
    block([index // 2 if index % 2 == 0 else MAX_VALUE - index for index in range(1000)]),
    block([(1000 - index) for index in range(1000)] * 2),
])

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_inputs)

suite.add("08_max_input", "all_max_values", block([MAX_VALUE] * MAX_COUNT))

suite.add("09_max_output", "full_descending", block(list(range(MAX_COUNT, 0, -1))))

suite.add_many("10_format", [
    "5\n1\t2\t3\t4\t5\n",
    "5\r\n1\r\n2\r\n3\r\n4\r\n5\r\n",
    " 5 \n 1 \n 2 \n 3 \n 4 \n 5 \n",
    "\n5\n\n1\n\n2\n3\n4\n5\n",
    "5\n00001\n00002\n00003\n00004\n00005\n",
    "3\n10\n\n20\n\n\n30\n",
])

suite.add_many("11_state", [
    block([1, 2, 3] * 100),
    block([1, 2, 3, 3, 2, 1] * 50),
    block([7] * 300),
    block([0, 1] * 200),
])

suite.add_many("12_numeric", [
    block([MAX_VALUE] * 3999),
    block([MAX_VALUE, 0] * 150),
    block([999999999] * 500),
    block(list(range(3500, 0, -1))),
    block([0, MAX_VALUE] + [1] * 398),
])

suite.add("13_long_run", "digit_cycle", block([index % 10 for index in range(MAX_COUNT)]))

suite.add("14_extreme", "alternating_max", block([MAX_VALUE if index % 2 == 0 else 0
                                                   for index in range(MAX_COUNT)]))

suite.add("15_envelope", "no_trailing_newline", "5\n1\n2\n3\n4\n5", raw=True)
suite.add("15_envelope", "leading_zeros", "5\n0000000001\n0000000002\n0000000003\n0000000004\n0000000005\n", raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\t3\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "3\n1 \n2 \n3 \n", raw=True)
suite.add("15_envelope", "blank_separators", "3\n\n1\n\n2\n\n3\n\n", raw=True)
suite.add("15_envelope", "huge_single_token", "1\n00000000001000000000\n", raw=True)

suite.add("17_memory", "full_mixed", block([(index * 97) % MAX_VALUE for index in range(MAX_COUNT)]))

suite.skip("16_recursion", "the solution runs flat loops over an array; the statement has no recursion")
suite.skip("18_precision", "all values and the swap count are integers; the statement has no floating point")
suite.skip("19_collision", "the solution uses plain arrays indexed by position; no hash container is involved")
suite.skip("20_heuristic_trap", "the algorithm is fully determined by the pseudocode; there is no heuristic choice")

report = suite.write()
print(f"generated {report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes with {report['random_seed_count']} seeds")
