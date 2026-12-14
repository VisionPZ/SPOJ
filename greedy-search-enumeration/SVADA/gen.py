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

SAMPLE = "20\n2\n3 2\n1 3\n3\n3 1\n4 1\n5 1\n"
SIM_LIMIT = 20000
LIMIT = 10 ** 9


def produced_by(time, monkeys):
    total = 0
    for start, step in monkeys:
        if time >= start:
            total += (time - start) // step + 1
    return total


def kth_by_count(count, monkeys):
    if count <= 0:
        return 0
    low = 0
    high = min(start + (count - 1) * step for start, step in monkeys)
    while low < high:
        middle = (low + high) // 2
        if produced_by(middle, monkeys) >= count:
            high = middle
        else:
            low = middle + 1
    return low


def kth_by_heap(count, monkeys):
    heap = list(monkeys)
    heapq.heapify(heap)
    for _ in range(count - 1):
        time, step = heapq.heappop(heap)
        heapq.heappush(heap, (time + step, step))
    return heap[0][0]


def solve_small(total_time, first, second):
    first_heap = list(first)
    second_heap = list(second)
    heapq.heapify(first_heap)
    heapq.heapify(second_heap)
    pick_time = 0
    open_time = 0
    while pick_time + open_time < total_time:
        pick_time, step = heapq.heappop(first_heap)
        heapq.heappush(first_heap, (pick_time + step, step))
        open_time, step = heapq.heappop(second_heap)
        heapq.heappush(second_heap, (open_time + step, step))
    return pick_time


def solve_big(total_time, first, second):
    low = 0
    high = total_time
    while low < high:
        middle = (low + high) // 2
        picked = produced_by(middle, first)
        opened = kth_by_count(picked, second) if picked else 0
        if middle + opened >= total_time:
            high = middle
        else:
            low = middle + 1
    return low


def parse(text):
    tokens = text.split()
    cursor = 0
    total_time = int(tokens[cursor])
    cursor += 1
    first = []
    first_count = int(tokens[cursor])
    cursor += 1
    for _ in range(first_count):
        first.append((int(tokens[cursor]), int(tokens[cursor + 1])))
        cursor += 2
    second = []
    second_count = int(tokens[cursor])
    cursor += 1
    for _ in range(second_count):
        second.append((int(tokens[cursor]), int(tokens[cursor + 1])))
        cursor += 2
    return total_time, first, second


def solve(text):
    total_time, first, second = parse(text)
    if total_time <= SIM_LIMIT:
        return solve_small(total_time, first, second)
    return solve_big(total_time, first, second)


def oracle(text):
    return f"{solve(text)}\n"


def document(total_time, first, second):
    lines = [str(total_time), str(len(first))]
    lines.extend(f"{start} {step}" for start, step in first)
    lines.append(str(len(second)))
    lines.extend(f"{start} {step}" for start, step in second)
    return "\n".join(lines) + "\n"


def valid(first, second, count):
    return document(kth_by_count(count, first) + kth_by_count(count, second),
                    first, second)


assert solve(SAMPLE) == 13
assert solve_small(2, [(1, 1)], [(1, 1)]) == 1
assert kth_by_count(3, [(1, 2), (5, 7)]) == kth_by_heap(3, [(1, 2), (5, 7)])

for trial in range(200):
    generator = random.Random(9000 + trial)
    first = [(generator.randint(1, 50), generator.randint(1, 6))
             for _ in range(generator.randint(1, 4))]
    second = [(generator.randint(1, 50), generator.randint(1, 6))
              for _ in range(generator.randint(1, 4))]
    count = generator.randint(1, 40)
    expected = kth_by_heap(count, first)
    assert expected == kth_by_count(count, first)
    total_time = expected + kth_by_heap(count, second)
    assert solve_small(total_time, first, second) == expected
    assert solve_big(total_time, first, second) == expected

MAX_FIRST = [(500000000, 999999999)] + [
    (10 ** 9 - index, 10 ** 9) for index in range(1, 100)]
MAX_SECOND = [(500000000, 7)] + [
    (10 ** 9 - index, 10 ** 9) for index in range(1, 100)]
MAX_INPUT = document(LIMIT, MAX_FIRST, MAX_SECOND)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(LIMIT, [(999999999, 1)], [(1, 1)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)


def random_document(generator, _count):
    first_size = generator.randint(1, 100)
    second_size = generator.randint(1, 100)
    scale = generator.choice([10, 1000, 1000000, 10 ** 9])
    start_scale = min(scale, 500000000)
    first = [(generator.randint(1, start_scale), generator.randint(1, scale))
             for _ in range(first_size)]
    second = [(generator.randint(1, start_scale), generator.randint(1, scale))
              for _ in range(second_size)]
    count = generator.randint(1, 100000)
    total_time = kth_by_count(count, first) + kth_by_count(count, second)
    while total_time > LIMIT:
        count = max(1, count // 2)
        total_time = kth_by_count(count, first) + kth_by_count(count, second)
    return document(total_time, first, second)


def exhaustive_blocks():
    seen = set()
    index = 0
    for first_start in range(2, 5):
        for second_start in range(2, 5):
            for first_step in (1, 2):
                for second_step in (1, 2):
                    for count in (1, 2):
                        text = valid([(first_start, first_step)],
                                     [(second_start, second_step)], count)
                        if text in seen:
                            continue
                        seen.add(text)
                        yield f"g{index:03d}", text
                        index += 1


suite = Suite("SVADA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(2, [(1, 1)], [(1, 1)]),
    document(2, [(1, 1)] * 100, [(1, 1)] * 100),
    valid([(1, 2)], [(2, 1)], 1),
    document(2, [(1, 10 ** 9)], [(1, 10 ** 9)]),
])

suite.add_many("03_boundary", [
    document(LIMIT, [(999999999, 2)], [(1, 1)]),
    document(LIMIT, [(500000000, 10 ** 9)], [(500000000, 10 ** 9)]),
    document(LIMIT, [(1, 10 ** 9)], [(999999999, 10 ** 9)]),
    document(4, [(1, 1)], [(1, 1)]),
])

structured = [
    ([(index, 1) for index in range(1, 101)],
     [(index, 2) for index in range(1, 101)], 100),
    ([(101 - index, 2) for index in range(1, 101)],
     [(101 - index, 3) for index in range(1, 101)], 50),
    ([(7, 3)] * 100, [(5, 2)] * 100, 1000),
    ([(index, index) for index in range(1, 101)],
     [(index, 101 - index) for index in range(1, 101)], 77),
    ([(1, 1000), (1000, 1)] * 50, [(2, 999), (999, 2)] * 50, 150),
    ([(index % 10 + 1, index % 10 + 1) for index in range(100)],
     [(index % 7 + 1, index % 7 + 2) for index in range(100)], 500),
]
suite.add_many("04_structured", [valid(*item) for item in structured])

adversarial = [
    ([(1, 1)] * 100, [(1, 1)] * 100, 4 * 10 ** 10),
    ([(500000000, 10 ** 9)] * 100, [(500000000, 10 ** 9)] * 100, 100),
    ([(1, 10 ** 9)] * 100, [(1, 10 ** 9)] * 100, 100),
    ([(index * 10 ** 7, 1) for index in range(1, 101)],
     [(index * 10 ** 7, 1) for index in range(1, 101)], 200),
]
suite.add_many("05_adversarial", [valid(*item) for item in adversarial])

suite.random_cases(random_document, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "max_size", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answer", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 20 \n2\n 3 2 \n1  3\n3\n3 1\n4 1 \n5 1\n",
    "20\r\n2\r\n3 2\r\n1 3\r\n3\r\n3 1\r\n4 1\r\n5 1\r\n",
    "20\n\n2\n3 2\n1 3\n\n3\n3 1\n4 1\n5 1\n",
])

suite.add_many("11_state", [
    document(20, [(1, 3), (3, 2)], [(5, 1), (4, 1), (3, 1)]),
    valid([(2, 5)] * 100, [(3, 7)] * 100, 600),
    valid([(1, 10), (10, 1)] * 50, [(10, 1), (1, 10)] * 50, 300),
])

suite.add_many("12_numeric", [
    document(LIMIT, [(999999999, 10 ** 9)], [(1, 10 ** 9)]),
    valid([(1, 3)], [(1, 2)], 6),
    document(LIMIT, [(500000000, 10 ** 9), (10 ** 9, 10 ** 9)],
             [(500000000, 10 ** 9), (10 ** 9, 10 ** 9)]),
])

suite.add("13_long_run", "max_count",
          document(LIMIT, [(1, 1)] * 100, [(1, 1)] * 100))
suite.add("14_extreme", "combined_maxima",
          valid([(1, 1)] * 100, [(1, 2)] * 100, 3 * 10 ** 10))

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", SAMPLE.replace(" ", "\t"))
suite.add("15_envelope", "leading_zeros",
          "0020\n02\n03 02\n01 03\n03\n03 01\n04 01\n05 01\n")

suite.skip("16_recursion", "the statement has no recursion; the solution is iterative binary search")
suite.skip("17_memory", "the whole state is a few 100-entry 64-bit arrays")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer counting")
suite.skip("19_collision", "no hash container is used anywhere in the solution")
suite.skip("20_heuristic_trap", "binary search over a monotone predicate is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
