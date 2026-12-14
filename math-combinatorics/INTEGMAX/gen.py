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

SAMPLE = "2\n1 2\n1 2\n4\n2 3 5 6\n1 2 1 2\n-1\n"


def twice_integral(xs, ys):
    n = len(xs)
    weight = []
    for i in range(n):
        low = xs[i - 1] if i > 0 else xs[i]
        high = xs[i + 1] if i + 1 < n else xs[i]
        weight.append(high - low)
    weight.sort()
    ordered = sorted(ys)
    return sum(w * y for w, y in zip(weight, ordered))


def format_twice(twice):
    return f"{twice // 2}.{5 if twice % 2 else 0}"


def brute(xs, ys):
    best = 0
    for perm in itertools.permutations(ys):
        twice = sum((xs[i + 1] - xs[i]) * (perm[i] + perm[i + 1])
                    for i in range(len(xs) - 1))
        best = max(best, twice)
    return best


for trial in range(200):
    generator = random.Random(6800 + trial)
    count = generator.randint(2, 6)
    xs = sorted(generator.sample(range(1, 12), count))
    ys = [generator.randint(1, 6) for _ in range(count)]
    assert twice_integral(xs, ys) == brute(xs, ys), (xs, ys)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == -1:
            break
        xs = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        ys = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(format_twice(twice_integral(xs, ys)))
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "1.5\n7.0\n"


def document(cases):
    text = ""
    for xs, ys in cases:
        text += f"{len(xs)}\n"
        text += " ".join(map(str, xs)) + "\n"
        text += " ".join(map(str, ys)) + "\n"
    return text + "-1\n"


generator = random.Random(20261210)
MAX_CASES = [(list(range(1, 10001)),
              [generator.randint(1, 10000) for _ in range(10000)])
             for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([1, 10000], [10000, 10000]) for _ in range(4000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("INTEGMAX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1, 2], [1, 2])]),
    document([([1, 10000], [1, 1])]),
    document([([5, 7], [3, 9])]),
])
suite.add_many("03_boundary", [
    document([([1, 2], [1, 1])]),
    document([([1, 10000], [10000, 10000])]),
    document([([9999, 10000], [1, 10000])]),
])
suite.add_many("04_structured", [
    document([(list(range(1, 101)), list(range(1, 101)))]),
    document([(list(range(1, 101)), list(range(100, 0, -1)))]),
    document([(list(range(1, 101)), [7] * 100)]),
    document([(list(range(1, 101)), [1 + index % 2 for index in range(100)])]),
])
suite.add_many("05_adversarial", [
    document([([1, 2, 3, 4, 5], [5, 1, 4, 2, 3])]),
    document([([1, 2, 3, 4], [1, 2, 3, 100])]),
    document([([1, 2, 9999, 10000], [10000, 1, 1, 10000])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, count)):
        size = rng.randint(2, 30)
        xs = sorted(rng.sample(range(1, 10001), size))
        ys = [rng.randint(1, 10000) for _ in range(size)]
        cases.append((xs, ys))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=6)


def exhaustive_blocks():
    items = []
    for first, second in itertools.combinations(range(1, 4), 2):
        for low in range(1, 4):
            for high in range(1, 4):
                items.append(([first, second], [low, high]))
    for index in range(0, len(items), 9):
        yield f"g{index:03d}", document(items[index:index + 9])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_short", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 4 \n 1 2 \n -1 \n",
    "2\r\n1 4\r\n3 2\r\n-1\r\n",
])
suite.add_many("11_state", [
    document([([1, 4], [1, 2]), ([1, 4], [1, 2])]),
    document([([1, 4], [2, 1]), ([1, 4], [1, 2])]),
])
suite.add("12_numeric", "largest_values",
          document([([1, 5000, 10000], [10000, 10000, 10000])]))
LONG_CASES = [(list(range(1, 10001)),
               [(index * 7919) % 10000 + 1 for index in range(10000)])
              for _ in range(20)]
suite.add("13_long_run", "twenty_max_cases", document(LONG_CASES))
suite.add("14_extreme", "combined_maxima",
          document([(list(range(1, 10001)), [10000] * 10000),
                    ([1, 10000], [9999, 10000])]))
suite.add("15_envelope", "no_final_newline", "2\n1 4\n1 2\n-1", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t4\n3\t2\n-1\n")
suite.skip("16_recursion", "the solution is a loop over test cases; the statement has no recursion")
suite.skip("17_memory", "the working set is three vectors of at most 10000 elements")
suite.add("18_precision", "half_values", document([([1, 2], [2, 3])]))
suite.add("18_precision", "long_odd_chain",
          document([(list(range(1, 10001)),
                     [9999 + index % 2 for index in range(10000)])]))
suite.skip("19_collision", "no hashing or associative lookup is used anywhere in this arithmetic")
suite.add("20_heuristic_trap", "input_order_pairing", document([([1, 2, 3, 4], [100, 3, 2, 1])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
