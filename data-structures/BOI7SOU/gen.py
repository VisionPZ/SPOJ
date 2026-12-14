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

SAMPLE = "7 2 0\n0 1 1 2 3 2 2\n"
BRUTE_LIMIT = 3000


def document(n, m, c, values):
    return f"{n} {m} {c}\n" + " ".join(map(str, values)) + "\n"


def brute_indices(values, m, c):
    n = len(values)
    answer = []
    for start in range(n - m + 1):
        window = values[start:start + m]
        if max(window) - min(window) <= c:
            answer.append(start + 1)
    return answer


def block_extrema(values, m, use_max):
    n = len(values)
    prefix = [0] * n
    suffix = [0] * n
    for i in range(n):
        if i % m == 0:
            prefix[i] = values[i]
        elif use_max:
            prefix[i] = prefix[i - 1] if prefix[i - 1] >= values[i] else values[i]
        else:
            prefix[i] = prefix[i - 1] if prefix[i - 1] <= values[i] else values[i]
    for i in range(n - 1, -1, -1):
        if i % m == m - 1 or i == n - 1:
            suffix[i] = values[i]
        elif use_max:
            suffix[i] = suffix[i + 1] if suffix[i + 1] >= values[i] else values[i]
        else:
            suffix[i] = suffix[i + 1] if suffix[i + 1] <= values[i] else values[i]
    extrema = [0] * (n - m + 1)
    for start in range(n - m + 1):
        end = start + m - 1
        left = suffix[start]
        right = prefix[end]
        if use_max:
            extrema[start] = left if left >= right else right
        else:
            extrema[start] = left if left <= right else right
    return extrema


def fast_indices(values, m, c):
    if m > len(values):
        return []
    maximums = block_extrema(values, m, True)
    minimums = block_extrema(values, m, False)
    return [start + 1 for start in range(len(values) - m + 1)
            if maximums[start] - minimums[start] <= c]


def indices(values, m, c):
    if len(values) <= BRUTE_LIMIT:
        return brute_indices(values, m, c)
    return fast_indices(values, m, c)


def render(answer):
    if not answer:
        return "NONE\n"
    return "\n".join(map(str, answer)) + "\n"


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    c = int(tokens[2])
    values = [int(token) for token in tokens[3:3 + n]]
    assert len(values) == n
    return render(indices(values, m, c))


for trial in range(300):
    generator = random.Random(7100 + trial)
    case_n = generator.randint(1, 40)
    case_values = [generator.randint(0, 8) for _ in range(case_n)]
    case_m = generator.randint(1, 12)
    case_c = generator.randint(0, 8)
    assert brute_indices(case_values, case_m, case_c) == fast_indices(case_values, case_m, case_c)

assert oracle(SAMPLE) == "2\n6\n"
assert oracle("1 5 0\n0\n") == "NONE\n"
assert oracle("3 3 10000\n0 10000 0\n") == "1\n"

MAX_SAMPLES = 1000000
max_input_values = [1000000 if index % 5000 else 0 for index in range(MAX_SAMPLES)]
MAX_INPUT = document(MAX_SAMPLES, 10000, 0, max_input_values)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert MAX_INPUT_EXPECTED == "NONE\n"
MAX_OUTPUT = document(MAX_SAMPLES, 1, 0, [0] * MAX_SAMPLES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED.startswith("1\n2\n3\n")
assert MAX_OUTPUT_EXPECTED.endswith("999999\n1000000\n")

suite = Suite("BOI7SOU", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 1 0\n0\n",
    "1 5 0\n0\n",
    "2 1 0\n5 9\n",
    "3 3 0\n0 0 0\n",
    "3 3 0\n0 0 1\n",
    "2 2 10000\n1000000 0\n",
    "1 1 10000\n1000000\n",
])
suite.add_many("03_boundary", [
    document(10000, 10000, 0, [0] * 10000),
    document(10000, 9999, 0, [0] * 10000),
    document(10000, 10000, 0, [0 if index % 2 else 1 for index in range(10000)]),
    document(10000, 10000, 10000, [0 if index % 2 else 1000000 for index in range(10000)]),
    document(10000, 10000, 9999, [0 if index % 2 else 1000000 for index in range(10000)]),
    document(2, 1, 0, [0, 1000000]),
    document(2, 1, 10000, [0, 1000000]),
])
suite.add_many("04_structured", [
    document(1000, 50, 10, list(range(1000))),
    document(1000, 50, 10, list(range(1000, 0, -1))),
    document(1000, 50, 0, [7] * 1000),
    document(1000, 10, 0, [0 if index % 2 else 1000000 for index in range(1000)]),
    document(1000, 100, 100, [index % 7 for index in range(1000)]),
    document(1000, 100, 0, [index % 100 for index in range(1000)]),
    document(1000, 3, 5, [index % 4 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document(100000, 10000, 0, list(range(100000))),
    document(100000, 10000, 0, list(range(100000, 0, -1))),
    document(100000, 10000, 0, [0 if index % 2 else 1000000 for index in range(100000)]),
])


def random_document(generator, count):
    case_n = generator.randint(1, 400)
    case_m = generator.randint(1, case_n + 5)
    case_c = generator.choice([0, 1, 5, 100, 10000, generator.randint(0, 10000)])
    top = generator.choice([3, 10, 1000, 1000000])
    values = [generator.randint(0, top) for _ in range(case_n)]
    return document(case_n, case_m, case_c, values)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    seen = {case["text"] for case in suite.cases}
    counter = 0
    for case_n in range(1, 4):
        for values in itertools.product(range(3), repeat=case_n):
            for case_m in range(1, case_n + 1):
                for case_c in range(2):
                    counter += 1
                    text = document(case_n, case_m, case_c, list(values))
                    if text in seen:
                        continue
                    seen.add(text)
                    yield f"e{counter:04d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_samples", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "every_window", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 7  2  0 \n 0 1 1 2 3 2 2 \n",
    "7\t2\t0\n0\t1\t1\t2\t3\t2\t2\n",
    "7 2 0\r\n0 1 1 2 3 2 2\r\n",
    "7 2 0\n\n0 1 1 2 3 2 2\n",
    "007 02 00\n000 001 001 002 003 002 002\n",
])
suite.add_many("11_state", [
    document(5, 2, 0, [100, 1, 1, 1, 1]),
    document(5, 2, 0, [1, 1, 1, 1, 100]),
    document(20, 5, 0, [1, 2, 3, 4, 5] * 4),
    document(10, 3, 0, [5, 5, 5, 1, 5, 5, 5, 1, 5, 5]),
])
suite.add_many("12_numeric", [
    document(10000, 10000, 0, [1000000] * 10000),
    document(10000, 10000, 10000, [1000000] * 5000 + [990000] * 5000),
    document(10000, 5000, 10000, [index % 10001 for index in range(10000)]),
    document(10000, 1, 10000, [1000000 - index for index in range(10000)]),
])
suite.add("13_long_run", "million_increasing", document(1000000, 10000, 0, list(range(1000000))))
extreme_generator = random.Random(20261214)
extreme_values = [extreme_generator.randint(0, 10000) for _ in range(1000000)]
suite.add("14_extreme", "all_valid", document(1000000, 10000, 10000, extreme_values))
suite.add("15_envelope", "no_final_newline", "7 2 0\n0 1 1 2 3 2 2", raw=True)
suite.add("15_envelope", "trailing_spaces", "7 2 0 \n0 1 1 2 3 2 2 \n")
suite.add("15_envelope", "blank_tail", "7 2 0\n0 1 1 2 3 2 2\n\n\n")
suite.skip("16_recursion", "the scan is one flat loop over the samples, so nothing recurses")
suite.skip("17_memory", "the input is streamed into one buffer and only two deques of at most m samples are kept")
suite.skip("18_precision", "every value is an integer at most 10^6 and all arithmetic is exact")
suite.skip("19_collision", "the deques store positions and values directly, so no hashing is involved")
suite.add_many("20_heuristic_trap", [
    "3 3 10000\n0 10000 0\n",
    "6 3 0\n1 2 2 3 2 2\n",
    "5 2 0\n1 2 1 1 0\n",
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
