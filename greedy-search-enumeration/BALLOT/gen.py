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

SAMPLE = "2 7\n200000\n500000\n\n4 6\n120\n2680\n3400\n200\n\n-1 -1\n"


def minimum_maximum(populations, boxes):
    low = 1
    high = max(populations)
    while low < high:
        middle = (low + high) // 2
        needed = sum((value + middle - 1) // middle for value in populations)
        if needed <= boxes:
            high = middle
        else:
            low = middle + 1
    return low


def brute(populations, boxes):
    count = len(populations)
    best = [None]

    def distribute(index, remaining, current):
        if best[0] is not None and current >= best[0]:
            return
        if index == count - 1:
            if remaining >= 1:
                value = max(current,
                            (populations[index] + remaining - 1) // remaining)
                if best[0] is None or value < best[0]:
                    best[0] = value
            return
        for assigned in range(1, remaining - (count - index - 1) + 1):
            distribute(index + 1, remaining - assigned,
                       max(current,
                           (populations[index] + assigned - 1) // assigned))

    distribute(0, boxes, 0)
    return best[0]


for trial in range(200):
    generator = random.Random(4100 + trial)
    count = generator.randint(1, 4)
    populations = [generator.randint(1, 6) for _ in range(count)]
    boxes = generator.randint(count, count + 5)
    assert minimum_maximum(populations, boxes) == brute(populations, boxes), \
        (populations, boxes)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 1 < len(tokens):
        cities = int(tokens[position])
        boxes = int(tokens[position + 1])
        position += 2
        if cities == -1 and boxes == -1:
            break
        populations = [int(tokens[position + offset]) for offset in range(cities)]
        position += cities
        lines.append(str(minimum_maximum(populations, boxes)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "100000\n1700\n"


def document(cases):
    text = ""
    for populations, boxes in cases:
        text += f"{len(populations)} {boxes}\n"
        text += "".join(f"{value}\n" for value in populations)
        text += "\n"
    return text + "-1 -1\n"


generator = random.Random(20261213)
MAX_POPULATIONS = [5000000 - (index % 977) for index in range(500000)]
MAX_INPUT = document([(MAX_POPULATIONS, 2000000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [([5000000], 1) for _ in range(1000)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BALLOT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], 1)]),
    document([([1], 2000000)]),
    document([([5000000], 1)]),
    document([([1, 1], 2)]),
    document([([2, 1], 2)]),
])
suite.add_many("03_boundary", [
    document([([5000000], 2000000)]),
    document([([5000000, 5000000], 500000)]),
    document([([5000000, 5000000], 2)]),
    document([([5000000, 1], 2)]),
    document([([5000000, 5000000], 2000000)]),
])
suite.add_many("04_structured", [
    document([([index + 1 for index in range(1000)], 5000)]),
    document([([1000 - index for index in range(1000)], 5000)]),
    document([([7] * 1000, 5000)]),
    document([([1 if index % 2 == 0 else 5000000 for index in range(1000)],
               100000)]),
    document([([index % 97 + 1 for index in range(1000)], 3000)]),
])
suite.add_many("05_adversarial", [
    document([([1, 5000000], 2)]),
    document([([5000000, 1, 5000000], 4)]),
    document([([999999, 1000000], 3)]),
    document([([5000000] * 100000, 200000)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        cities = rng.randint(2, 6)
        populations = [rng.randint(1, 60) for _ in range(cities)]
        cases.append((populations, rng.randint(cities, cities + 20)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=10)


def product(values, count):
    result = [[]]
    for _ in range(count):
        result = [prefix + [value] for prefix in result for value in values]
    return result


def exhaustive_blocks():
    cases = []
    for cities in range(1, 4):
        for populations in product(range(1, 4), cities):
            for boxes in range(cities, cities + 4):
                cases.append((list(populations), boxes))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "one_max_case", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_single_city_cases", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  7 \n200000\n500000\n\n4 6\n120\n2680\n3400\n200\n\n-1  -1 \n",
    SAMPLE.replace("\n", "\r\n"),
    "1\t1\n5000000\n\n-1\t-1\n",
])
suite.add_many("11_state", [
    document([([3, 5], 4), ([3, 5], 4)]),
    document([([3, 5], 4), ([5, 3], 4)]),
])
suite.add_many("12_numeric", [
    document([([5000000, 5000000, 5000000], 3)]),
    document([([4999999, 5000000], 1000000)]),
    document([([5000000] * 100, 5000)]),
])
suite.add("13_long_run", "repeated_large_cases",
          document([([1000] * 10000, 5000000)] * 20))
suite.add("14_extreme", "max_cities_one_box_each",
          document([([5000000] * 500000, 500000)]))
suite.add("15_envelope", "no_final_newline", "1 1\n5000000\n\n-1 -1", raw=True)
suite.add_many("15_envelope", [
    "1 1 \n5000000 \n\n-1 -1 \n",
    "01 01\n0005000000\n\n-1 -1\n",
    "\n\n1 1\n\n5000000\n\n\n-1 -1\n\n",
])
suite.skip("16_recursion", "the binary search is iterative over a bounded range")
suite.skip("17_memory", "the only allocation is one 500000 entry input array")
suite.skip("18_precision", "all arithmetic is exact integer division with no rounding")
suite.skip("19_collision", "no hashing or keyed container is used by the algorithm")
suite.add_many("20_heuristic_trap", [
    document([([100, 1], 10)]),
    document([([1, 1000000], 2)]),
    document([([700, 300, 200], 4)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
