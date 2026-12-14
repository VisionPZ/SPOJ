#!/usr/bin/env python3
import heapq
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

SAMPLE = "3\n2 3\n5\n10\n3 1000000\n1\n2\n3\n1 1000000000\n1000000000\n"

HEAP_LIMIT = 100000


def binary_answer(qualities, target):
    counts = {}
    for quality in qualities:
        counts[quality] = counts.get(quality, 0) + 1
    low, high = 1, min(qualities) * target
    while low < high:
        middle = (low + high) // 2
        produced = 0
        for quality, count in counts.items():
            produced += count * (middle // quality)
            if produced >= target:
                break
        if produced >= target:
            high = middle
        else:
            low = middle + 1
    return low


def heap_answer(qualities, target):
    heap = [(quality, quality) for quality in qualities]
    heapq.heapify(heap)
    produced = 0
    time = 0
    while produced < target:
        time, quality = heapq.heappop(heap)
        produced += 1
        heapq.heappush(heap, (time + quality, quality))
    return time


def answer(qualities, target):
    if target <= HEAP_LIMIT:
        return heap_answer(qualities, target)
    return binary_answer(qualities, target)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        target = int(tokens[position + 1])
        position += 2
        qualities = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(answer(qualities, target)))
    return "\n".join(lines) + "\n"


for trial in range(400):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 5)
    qualities = [generator.randint(1, 20) for _ in range(count)]
    target = generator.randint(1, 40)
    assert heap_answer(qualities, target) == binary_answer(qualities, target), (qualities, target)

for trial in range(40):
    generator = random.Random(4200 + trial)
    count = generator.randint(1, 4)
    qualities = [generator.randint(1, 1000) for _ in range(count)]
    target = generator.randint(1, 3000)
    assert heap_answer(qualities, target) == binary_answer(qualities, target), (qualities, target)

assert oracle(SAMPLE) == "10\n545455\n1000000000000000000\n"


def document(cases):
    text = f"{len(cases)}\n"
    for qualities, target in cases:
        text += f"{len(qualities)} {target}\n"
        text += " ".join(map(str, qualities)) + "\n"
    return text


max_generator = random.Random(20261214)
MAX_CASES = [
    ([max_generator.randint(1, 1000000000) for _ in range(10000)],
     max_generator.randint(1, 50))
    for _ in range(100)
]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([1000000000], 1000000000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

long_generator = random.Random(20261314)
LONG_CASES = [
    ([long_generator.randint(900000000, 1000000000) - offset for offset in range(10000)],
     1000000000)
    for _ in range(100)
]
LONG_INPUT = document(LONG_CASES)
LONG_EXPECTED = oracle(LONG_INPUT)

extreme_generator = random.Random(20261414)
EXTREME_CASES = [
    ([999999937 if extreme_generator.randint(0, 1) else 1000000000 for _ in range(10000)],
     1000000000)
    for _ in range(100)
]
EXTREME_INPUT = document(EXTREME_CASES)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

suite = Suite("CURDPROD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], 1)]),
    document([([1000000000], 1)]),
    document([([1], 1000000000)]),
    document([([2, 2], 3)]),
    document([([5], 2)]),
])
suite.add_many("03_boundary", [
    document([([1000000000, 1000000000], 1000000000)]),
    document([([1, 1000000000], 1000000000)]),
    document([([1000000000, 1], 1000000000)]),
    document([([999999937], 1000000000)]),
    document([([1, 2], 1000000000)]),
    document([([5, 10], 1)]),
    document([([5, 10], 2)]),
    document([([7], 3)]),
])
suite.add_many("04_structured", [
    document([(list(range(1, 1001)), 100000)]),
    document([(list(range(1000, 0, -1)), 100000)]),
    document([([7] * 100, 1000)]),
    document([([3] * 50, 100)]),
    document([([1, 1000000000] * 50, 500)]),
    document([([2 ** (index % 20) for index in range(200)], 5000)]),
])
suite.add_many("05_adversarial", [
    document([([1000000000] * 10000, 1000000000)]),
    document([([1000000000 - index for index in range(10000)], 1000000000)]),
    document([([index + 1 for index in range(10000)], 1000000000)]),
    document([([2] * 10000, 1000000000)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        machine_count = rng.randint(1, 40)
        qualities = [rng.randint(1, 1000000) for _ in range(machine_count)]
        target = rng.randint(1, 2000)
        cases.append((qualities, target))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=10)


def exhaustive_blocks():
    cases = []
    for quality in range(1, 5):
        for target in range(1, 6):
            cases.append(([quality], target))
    for first in range(1, 4):
        for second in range(1, 4):
            for target in range(1, 5):
                cases.append(([first, second], target))
    for first in range(1, 3):
        for second in range(1, 3):
            for third in range(1, 3):
                for target in range(1, 4):
                    cases.append(([first, second, third], target))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "single_max_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 2  3 \n 5 \n 10 \n 3 1000000\n 1 2 3\n 1 1000000000\n 1000000000 \n",
    "3\r\n2 3\r\n5\r\n10\r\n3 1000000\r\n1\r\n2\r\n3\r\n1 1000000000\r\n1000000000\r\n",
    "3\n2\t3\n5\t10\n3\t1000000\n1\t2\t3\n1\t1000000000\n1000000000\n",
    "2\n\n2 3\n\n5\n\n10\n\n1 7\n\n7\n",
])
suite.add_many("11_state", [
    document([([4, 6], 3), ([4, 6], 3), ([4, 6], 3)]),
    document([([2, 9], 5), ([9, 2], 5), ([2, 9], 5)]),
])
suite.add_many("12_numeric", [
    document([([1000000000], 1000000000), ([999999937], 1000000000)]),
    document([([1] * 10000, 1000000000)]),
])
suite.add("13_long_run", "hundred_slow_cases", LONG_INPUT, expected=LONG_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n2 3\n5\n10", raw=True)
suite.add_many("15_envelope", [
    "0002\n0002 0003\n0005\n0010\n0002 0005\n0003\n0004\n",
    "2\n2 3\n5 10 \n2 5\n3 4 \n",
    "1\n3 1000000000\n1000000000\n999999937\n1000000000",
])
suite.skip("16_recursion", "the algorithm is an iterative binary search with no recursion at all")
suite.add("17_memory", "largest_quality_array", document([([index + 1 for index in range(10000)], 1000000)]))
suite.add("18_precision", "floor_boundaries", document([([3, 7], 5), ([5], 2), ([6, 10], 2), ([2, 4, 8], 8)]))
suite.skip("19_collision", "no hash container or keyed lookup exists anywhere in the algorithm")
suite.add("20_heuristic_trap", "average_is_wrong", document([([4, 6], 3), ([6, 10], 2), ([1000000000, 1], 1000000000)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
