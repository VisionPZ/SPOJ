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

MAX_N = 50000
BIG = 9000000000000000000


def brute_oracle(heights):
    count = len(heights)
    base = sum(abs(heights[index] - heights[index + 1])
               for index in range(count - 1))
    answers = []
    for fixed in range(count):
        best = base
        for other in range(count):
            if other == fixed:
                continue
            changed = list(heights)
            changed[fixed], changed[other] = changed[other], changed[fixed]
            disorder = sum(abs(changed[index] - changed[index + 1])
                           for index in range(count - 1))
            if disorder < best:
                best = disorder
        answers.append(best)
    return answers


def numpy_oracle(heights):
    import numpy as np
    count = len(heights)
    values = np.asarray(heights, dtype=np.int64)
    base = int(np.abs(np.diff(values)).sum())
    if count == 2:
        return [base, base]
    low = np.empty(count, dtype=np.int64)
    high = np.empty(count, dtype=np.int64)
    low[0] = high[0] = values[0]
    low[-1] = high[-1] = values[-1]
    low[1:-1] = np.minimum(values[:-2], values[2:])
    high[1:-1] = np.maximum(values[:-2], values[2:])
    interior = np.zeros(count, dtype=bool)
    interior[1:-1] = True
    distance = np.maximum(low - values, 0)
    distance = np.maximum(distance, values - high)
    middle = np.zeros(count, dtype=np.int64)
    middle[1:-1] = np.abs(values[:-2] - values[2:])
    local_at_home = np.where(interior, middle + 2 * distance, 0).astype(np.int64)
    local_at_home[0] = abs(int(values[1] - values[0]))
    local_at_home[-1] = abs(int(values[-2] - values[-1]))

    def local_vector(fixed):
        if fixed == 0:
            return np.abs(values[1] - values).astype(np.int64)
        if fixed == count - 1:
            return np.abs(values[-2] - values).astype(np.int64)
        return (middle[fixed] + 2 * np.maximum(low[fixed] - values, 0) +
                2 * np.maximum(values - high[fixed], 0)).astype(np.int64)

    answers = np.full(count, base, dtype=np.int64)
    for fixed in range(count):
        current = values[fixed]
        local_target = local_vector(fixed)
        local_source = np.where(
            interior,
            middle + 2 * np.maximum(np.maximum(low - current, 0), current - high),
            0).astype(np.int64)
        local_source[0] = abs(int(values[1] - current))
        local_source[-1] = abs(int(values[-2] - current))
        delta = local_target + local_source - local_at_home[fixed] - local_at_home
        mask = np.ones(count, dtype=bool)
        mask[fixed] = False
        if fixed > 0:
            mask[fixed - 1] = False
        if fixed < count - 1:
            mask[fixed + 1] = False
        delta = np.where(mask, delta, np.int64(BIG))
        best = int(delta.min())
        if best < answers[fixed] - base:
            answers[fixed] = base + best
    for fixed in range(count - 1):
        change = 0
        if fixed > 0:
            change += (abs(int(values[fixed - 1] - values[fixed + 1])) -
                       abs(int(values[fixed - 1] - values[fixed])))
        if fixed + 2 < count:
            change += (abs(int(values[fixed] - values[fixed + 2])) -
                       abs(int(values[fixed + 1] - values[fixed + 2])))
        candidate = base + change
        if candidate < answers[fixed]:
            answers[fixed] = candidate
        if candidate < answers[fixed + 1]:
            answers[fixed + 1] = candidate
    return [int(value) for value in answers]


def oracle(text):
    tokens = [int(value) for value in text.split()]
    count = tokens[0]
    heights = tokens[1:1 + count]
    if count <= 30:
        answers = brute_oracle(heights)
    else:
        answers = numpy_oracle(heights)
    return "\n".join(str(value) for value in answers) + "\n"


def render(heights):
    return str(len(heights)) + "\n" + " ".join(str(value) for value in heights) + "\n"


SAMPLE = """5
7 4 5 2 5
"""
SAMPLE_OUT = """7
7
8
7
7
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2\n3 9\n") == "6\n6\n"
assert oracle("3\n1 2 3\n") == "2\n2\n2\n"
assert oracle("4\n5 5 5 5\n") == "0\n0\n0\n0\n"
checker = random.Random(20275000)
for _ in range(500):
    count = checker.randint(2, 12)
    heights = [checker.randint(1, 30) for _ in range(count)]
    candidates = numpy_oracle(heights)
    assert candidates == brute_oracle(heights)


def random_heights(rng, count):
    return [rng.randint(1, 100000000) for _ in range(count)]


def random_block(rng, per_seed):
    return render(random_heights(rng, min(per_seed, 200)))


def exhaustive_blocks():
    import itertools
    blocks = []
    index = 0
    for count in range(2, 5):
        for heights in itertools.product((1, 2, 3), repeat=count):
            if len(set(heights)) == 1:
                continue
            label = f"c{index:03d}"
            blocks.append((label, render(list(heights))))
            index += 1
    return blocks


max_rng = random.Random(20275001)
max_heights = random_heights(max_rng, MAX_N)
max_input_text = render(max_heights)
max_output_text = render(random_heights(max_rng, MAX_N))
max_output_expected = oracle(max_output_text)
max_input_expected = oracle(max_input_text)

suite = Suite("TREEOI14", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(max_output_expected.encode()))
suite.sample(SAMPLE)


def add_all(cls, items):
    for index, item in enumerate(items):
        suite.add(cls, f"c{index:03d}", item, raw=True, expected=oracle(item))


add_all("02_tiny", [
    render([1, 2, 3, 4, 5, 6]),
    render([6, 5, 4, 3, 2, 1]),
    render([1, 99999999]),
    render([5, 5, 5, 5]),
])

add_all("03_boundary", [
    render([1, 100000000]),
    render([100000000, 1, 100000000]),
    render(random_heights(random.Random(1), MAX_N)),
    render([1] * MAX_N),
])

structured = [
    render(list(range(1, 1001))),
    render(list(range(1000, 0, -1))),
    render([50] * 1000),
    render([1 if index % 2 == 0 else 100000000 for index in range(1000)]),
    render([index if index <= 500 else 1001 - index for index in range(1, 1001)]),
]
add_all("04_structured", structured)

adversarial = [
    render(random_heights(random.Random(11), MAX_N)),
    render([1, 100000000] * (MAX_N // 2)),
    render(list(range(1, 10001))),
    render([100000000 - index for index in range(10000)]),
]
add_all("05_adversarial", adversarial)

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    block = random_block(rng, 200)
    suite.add("06_random", f"s{seed:02d}", block, seed=seed,
              raw=True, expected=oracle(block))

add_all("07_exhaustive", [text for _, text in exhaustive_blocks()])

suite.add("08_max_input", "max_random", max_input_text, raw=True,
          expected=max_input_expected)
suite.add("09_max_output", "max_lines", max_output_text, raw=True,
          expected=max_output_expected)

add_all("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    "\n".join("  " + line + "   " for line in SAMPLE.splitlines()) + "\n",
])

add_all("11_state", [
    SAMPLE + SAMPLE,
    render([7, 4, 5, 2, 5, 7, 4, 5, 2, 5]),
    render([5, 5, 5, 5, 5, 5]),
])

add_all("12_numeric", [
    render([1, 100000000] + [1] * 20),
    render([100000000] * 20 + [1]),
    render([1, 100000000] * 100),
])

suite.add("13_long_run", "max_crlf", max_input_text.replace("\n", "\r\n"),
          raw=True, expected=max_input_expected)
extreme_text = render([100000000, 1] * (MAX_N // 2))
suite.add("14_extreme", "max_combined", extreme_text, raw=True,
          expected=oracle(extreme_text))

add_all("15_envelope", [
    SAMPLE.rstrip("\n"),
    SAMPLE.replace(" ", "\t").rstrip("\n"),
])

suite.add("17_memory", "max_no_newline", max_output_text.rstrip("\n"),
          raw=True, expected=max_output_expected)

suite.skip("16_recursion",
           "The sweep and segment trees use iterative loops over positions; the program has no recursion to deepen.")
suite.skip("18_precision",
           "Heights, swaps and disorder values are integers; the statement has no floating-point quantity.")
suite.skip("19_collision",
           "The nine segment trees are indexed by sorted height rank, not by a hash of the input values.")
suite.add("20_heuristic_trap", "neighbor_only_fails", render(
    [1, 100, 2, 99, 3] + [50] * 15), raw=True, expected=oracle(
        render([1, 100, 2, 99, 3] + [50] * 15)))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
