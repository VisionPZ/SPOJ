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

SAMPLE1 = "4\n5000 3000\n6000 2000\n8000 1000\n9000 6000\n"
SAMPLE2 = "6\n10000 7000\n9000 3000\n6000 4000\n5000 1000\n9000 3000\n8000 6000\n"

MAX_N = 10000
MAX_X = 100000
MAX_Y = 99999


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    return [(int(tokens[1 + 2 * i]), int(tokens[2 + 2 * i])) for i in range(count)]


def oracle(text):
    pairs = parse(text)
    total = sum(x for x, _ in pairs)
    heap = []
    saved = 0
    for m in range(1, len(pairs) + 1):
        x, y = pairs[len(pairs) - m]
        gain = x - y
        heapq.heappush(heap, gain)
        saved += gain
        if len(heap) > m // 2:
            saved -= heapq.heappop(heap)
    return str(total - saved) + "\n"


def brute(pairs):
    count = len(pairs)
    best = None
    for mask in range(1 << count):
        if bin(mask).count("1") != count // 2:
            continue
        open_slots = 0
        cost = 0
        ok = True
        for i in range(count):
            if mask >> i & 1:
                if open_slots == 0:
                    ok = False
                    break
                open_slots -= 1
                cost += pairs[i][0]
            else:
                open_slots += 1
                cost += pairs[i][1]
        if ok and open_slots == 0:
            best = cost if best is None else min(best, cost)
    return best


assert oracle(SAMPLE1) == "19000\n"
assert oracle(SAMPLE2) == "32000\n"

for trial in range(200):
    generator = random.Random(9300 + trial)
    count = generator.randrange(1, 6) * 2
    pairs = []
    for _ in range(count):
        y = generator.randint(1, 10)
        x = generator.randint(y + 1, 12)
        pairs.append((x, y))
    text = f"{count}\n" + "".join(f"{x} {y}\n" for x, y in pairs)
    assert int(oracle(text)) == brute(pairs), pairs


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{x} {y}\n" for x, y in pairs)


def uniform(count, x, y):
    return [(x, y)] * count


MAX_INPUT = document(uniform(MAX_N, MAX_X, MAX_Y))
MAX_OUTPUT = document(uniform(MAX_N, MAX_X, MAX_Y - 1))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MPILOT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.add("01_sample", "sample1", SAMPLE1)
suite.add("01_sample", "sample2", SAMPLE2)
suite.add_many("02_tiny", [
    document([(3, 2)]),
    document([(2, 1), (3, 2)]),
    document([(5, 4), (3, 1), (6, 2), (4, 3)]),
])
suite.add_many("03_boundary", [
    document([(MAX_X, MAX_Y)]),
    document([(2, 1), (2, 1)]),
    document([(MAX_X, MAX_Y), (MAX_X, MAX_Y), (MAX_X, MAX_Y), (MAX_X, MAX_Y)]),
    document([(3, 1), (2, 1), (4, 1), (5, 1)]),
])
suite.add_many("04_structured", [
    document([(i + 2, 1) for i in range(1000)]),
    document([(1002 - i, 1) for i in range(1000)]),
    document(uniform(1000, 500, 400)),
    document([(500 + (i % 3), 400) for i in range(1000)]),
    document([(100 if i % 2 == 0 else 3, 1 if i % 2 == 0 else 2) for i in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([(2, 1), (101, 1), (2, 1), (101, 1)]),
    document([(2, 1), (101, 1), (2, 1), (101, 1), (2, 1), (101, 1)]),
    document([(100000 - i, 1) if i % 2 == 0 else (2, 1) for i in range(MAX_N)]),
])


def random_block(rng, per_seed):
    count = rng.randrange(1, 31) * 2
    pairs = []
    for _ in range(count):
        y = rng.randint(1, MAX_Y)
        x = rng.randint(y + 1, MAX_X)
        pairs.append((x, y))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    index = 0
    for x in (2, 3):
        yield f"e{index:03d}", document([(x, 1)])
        index += 1
    for values in itertools.product((2, 3), repeat=4):
        yield f"e{index:03d}", document([(value, 1) for value in values])
        index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_total", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 5000  3000 \n 6000 2000 \n 8000 1000 \n 9000 6000 \n",
    "4\r\n5000 3000\r\n6000 2000\r\n8000 1000\r\n9000 6000\r\n",
])
suite.add_many("12_numeric", [
    document([(MAX_X, MAX_Y), (MAX_X, MAX_Y)]),
    document([(MAX_X, 1), (MAX_X, 1), (MAX_X, 1), (MAX_X, 1)]),
])
suite.add("13_long_run", "repeating_pattern",
          document([(100 + i % 7, 1 + i % 5) for i in range(MAX_N)]))
suite.add("14_extreme", "combined_maxima",
          document([(MAX_X, MAX_Y) if i % 2 == 0 else (MAX_X - 1, 2)
                    for i in range(MAX_N)]))
suite.add_many("15_envelope", [
    "2\n2 1\n3 1",
    "2\n2\t1\n3\t1\n",
    "0004\n5000 3000\n6000 2000\n8000 1000\n9000 6000\n",
])
suite.add("17_memory", "largest_array",
          document([(50000 + i % 1000, 1 + i % 997) for i in range(MAX_N)]))
suite.add_many("20_heuristic_trap", [
    document([(100, 1), (100, 1), (100, 99), (100, 1)]),
    document([(100, 99), (100, 1), (100, 99), (100, 1)]),
    document([(10, 9), (10, 1), (10, 9), (10, 1), (10, 9), (10, 1)]),
])
suite.skip("11_state", "the input is a single case, so no state survives between cases")
suite.skip("16_recursion", "the solution is an iterative heap scan with no recursion")
suite.skip("18_precision", "all salaries are integers and the answer is exact in 64 bits")
suite.skip("19_collision", "no hashing is used; pilots are addressed by index")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
