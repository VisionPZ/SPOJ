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

MOD = 1000000007
SAMPLE = "5\n5 2 1 4 3\n"


def document(heights):
    return f"{len(heights)}\n" + " ".join(str(value) for value in heights) + "\n"


def oracle(text):
    tokens = [int(value) for value in text.split()]
    count = tokens[0]
    heights = tokens[1:1 + count]
    stack = []
    result = 1
    for index in range(count - 1, -1, -1):
        while stack and heights[stack[-1]] <= heights[index]:
            stack.pop()
        blocker = heights[stack[-1]] if stack else 1
        result = result * blocker % MOD
        stack.append(index)
    return str(result) + "\n"


def brute(heights):
    result = 1
    for index, height in enumerate(heights):
        blocker = 1
        for following in range(index + 1, len(heights)):
            if heights[following] > height:
                blocker = heights[following]
                break
        result = result * blocker % MOD
    return result


for trial in range(300):
    generator = random.Random(9100 + trial)
    size = generator.randint(2, 8)
    values = generator.sample(range(1, 40), size)
    assert oracle(document(values)) == str(brute(values)) + "\n", values

assert oracle(SAMPLE) == "16\n"
assert oracle("5\n9 8 3 5 7\n") == "35\n"
assert oracle("10\n30 10 50 70 11 60 20 80 31 12\n") == "999962375\n"
assert oracle("2\n1 2\n") == "2\n"
assert oracle("3\n3 2 1\n") == "1\n"

generator = random.Random(20261214)
MAX_HEIGHTS = [1000000000] + list(range(999900001, 1000000000))
generator.shuffle(MAX_HEIGHTS)
MAX_INPUT = document(MAX_HEIGHTS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = "3\n1 2 500000003\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1000000006\n"

suite = Suite("THEATRE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1, 2]),
    document([2, 1]),
    document([1, 1000000000]),
    document([1000000000, 1]),
])
suite.add_many("03_boundary", [
    document([1000000000, 999999999]),
    document([999999999, 1000000000]),
    document([1, 2, 3]),
    document([3, 2, 1]),
    document([1000000000, 1, 999999999]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([500000 - index if index % 2 == 0 else 500000 + index for index in range(1000)]),
    document([index * 2 + 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document(list(range(1, 100001))),
    document(list(range(100000, 0, -1))),
    document([999999999 - index for index in range(100000)]),
    document(random.Random(777).sample(range(1, 1000000001), 100000)),
])

suite.random_cases(lambda rng, count: document(
    rng.sample(range(1, 1000000001), rng.randint(2, 1500))),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    permutations = [list(values) for values in itertools.permutations([1, 2, 3, 4])]
    for index, values in enumerate(permutations):
        yield f"g{index:03d}", document(values)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_heights", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_product", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 5  2 1 4 3 \n",
    "5\r\n5 2 1 4 3\r\n",
    "5\n5\t2\t1\t4\t3\n",
])
suite.add_many("11_state", [
    document([7, 1, 6, 2, 5, 3, 4]),
    document([7, 1, 6, 2, 5, 3, 8]),
])
suite.add_many("12_numeric", [
    document([1, 2, 1000000000]),
    document([1000000000, 2, 500000003, 1]),
])
suite.add_many("13_long_run", [
    document([1000000000 - index if index % 2 == 0 else index for index in range(100000)]),
    document(list(range(1, 50001)) + list(range(100000, 50000, -1))),
    document(list(range(50000, 0, -1)) + list(range(50001, 100001))),
])
suite.add("14_extreme", "near_max_random",
         document(random.Random(4242).sample(range(999000001, 1000000001), 100000)))
suite.add("15_envelope", "no_final_newline", "5\n5 2 1 4 3", raw=True)
suite.add("15_envelope", "tabs", "3\n3\t1\t2\n")
suite.add("17_memory", "max_stack_depth", document(list(range(2, 200002, 2))))
suite.add("18_precision", "long_product_chain", document(list(range(2, 100002))))
suite.skip("16_recursion", "the monotonic stack sweep is iterative with no recursion")
suite.skip("19_collision", "the monotonic stack performs no hashing anywhere")
suite.add("20_heuristic_trap", "nearest_is_not_leftmost", document([8, 1, 7, 2, 6, 3, 5, 4]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
