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

INF = 10 ** 30


def case_text(values, target):
    return "1\n" + f"{len(values)} {target}\n" + " ".join(str(value) for value in values) + "\n"


def direct_dp(values, target):
    ordered = sorted(values)
    egg_count = len(ordered)
    previous = [0] * (egg_count + 1)
    for broken in range(1, target + 1):
        current = [INF] * (egg_count + 1)
        for available in range(broken, egg_count + 1):
            best = INF
            for first_group in range(broken, available + 1):
                candidate = previous[first_group - 1] + (available - first_group + 1) * ordered[first_group - 1]
                if candidate < best:
                    best = candidate
            current[available] = best
        previous = current
    return previous[egg_count]


def hull_dp(values, target):
    ordered = sorted(values)
    egg_count = len(ordered)
    previous = [0] * (egg_count + 1)
    current = [0] * (egg_count + 1)
    hull_slope = [0] * (egg_count + 2)
    hull_intercept = [0] * (egg_count + 2)
    for broken in range(1, target + 1):
        hull_count = 0
        for available in range(broken, egg_count + 1):
            slope = ordered[available - 1]
            intercept = previous[available - 1] - available * slope
            while hull_count >= 2:
                lower_slope = hull_slope[hull_count - 2]
                lower_intercept = hull_intercept[hull_count - 2]
                middle_slope = hull_slope[hull_count - 1]
                middle_intercept = hull_intercept[hull_count - 1]
                if middle_slope == lower_slope:
                    if middle_intercept >= lower_intercept:
                        hull_count -= 1
                        continue
                    break
                if slope == middle_slope:
                    if intercept <= middle_intercept:
                        hull_count -= 1
                        continue
                    break
                if (middle_intercept - intercept) * (middle_slope - lower_slope) >= \
                        (lower_intercept - middle_intercept) * (slope - middle_slope):
                    hull_count -= 1
                else:
                    break
            hull_slope[hull_count] = slope
            hull_intercept[hull_count] = intercept
            hull_count += 1
            query = available + 1
            while hull_count >= 2:
                top = hull_intercept[hull_count - 1] + hull_slope[hull_count - 1] * query
                below = hull_intercept[hull_count - 2] + hull_slope[hull_count - 2] * query
                if top >= below:
                    hull_count -= 1
                else:
                    break
            current[available] = hull_intercept[hull_count - 1] + hull_slope[hull_count - 1] * query
        previous, current = current, previous
    return previous[egg_count]


def oracle(text):
    tokens = [int(value) for value in text.split()]
    case_count = tokens[0]
    cursor = 1
    answers = []
    for _ in range(case_count):
        egg_count = tokens[cursor]
        target = tokens[cursor + 1]
        cursor += 2
        values = tokens[cursor:cursor + egg_count]
        cursor += egg_count
        answers.append(str(hull_dp(values, target)))
    return "\n".join(answers) + "\n"


SAMPLE = """3
2 1
5 8
2 1
5 58
3 2
1 2 3
"""
SAMPLE_OUT = """8
10
5
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert hull_dp([5, 8], 1) == 8
assert hull_dp([5, 58], 1) == 10
assert hull_dp([1, 2, 3], 2) == 5
assert hull_dp([42], 1) == 42

rng_check = random.Random(20261203)
for _ in range(300):
    size = rng_check.randint(1, 40)
    values = [rng_check.randint(1, 1000000) for _ in range(size)]
    target = rng_check.randint(1, size)
    expected = direct_dp(values, target)
    assert hull_dp(values, target) == expected

suite = Suite("BUNNIES", oracle, ROOT, level=2,
              max_input_bytes=240000, max_output_bytes=120)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([1], 1),
    case_text([1000000], 1),
    case_text([1, 1], 1),
    case_text([1, 2], 2),
    case_text([5, 5], 1),
    case_text([5, 5], 2),
    case_text([1, 1, 1], 3),
    case_text([999999, 1000000], 1),
    case_text([999999, 1000000], 2),
])
suite.add_many("03_boundary", [
    case_text([1, 1000000], 1),
    case_text([1, 1000000], 2),
    case_text([1000000] * 10, 1),
    case_text([1000000] * 10, 10),
    case_text([1] * 3000, 1),
    case_text([1] * 3000, 1500),
    case_text([1] * 3000, 3000),
    case_text([1000000] * 3000, 1),
    case_text(list(range(1, 3001)), 1500),
])
suite.add_many("04_structured", [
    case_text(list(range(1, 101)), 50),
    case_text(list(range(100, 0, -1)), 50),
    case_text([7] * 100, 50),
    case_text([1, 2] * 50, 50),
    case_text([1] * 50 + [1000000] * 50, 50),
    case_text([1, 1000000] * 50, 33),
    case_text([1] * 99 + [1000000], 50),
    case_text([1000000] * 99 + [1], 50),
])
suite.add_many("05_adversarial", [
    case_text([1000000] * 3000, 3000),
    case_text([1000000] * 3000, 1500),
    case_text([1] * 3000, 2999),
    case_text([500000 + (index % 1000) for index in range(3000)], 3000),
    case_text([(index * 7919) % 1000000 + 1 for index in range(3000)], 2211),
    case_text([1] * 2999 + [1000000], 1500),
])


def random_block(rng, per_seed):
    size = rng.randint(per_seed // 2, per_seed)
    target = rng.randint(1, size)
    mode = rng.randint(0, 3)
    if mode == 0:
        values = [rng.randint(1, 10) for _ in range(size)]
    elif mode == 1:
        values = [rng.randint(1, 1000) for _ in range(size)]
    elif mode == 2:
        values = [rng.randint(1, 1000000) for _ in range(size)]
    else:
        values = [rng.randint(1, 1000000) if rng.random() < 0.2 else rng.randint(1, 5)
                  for _ in range(size)]
    return case_text(values, target)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for size in range(1, 5):
        for mask in range(3 ** size):
            values = []
            remainder = mask
            for _ in range(size):
                values.append(remainder % 3 + 2)
                remainder //= 3
            for target in range(1, size + 1):
                label = f"n{size}_{''.join(str(value) for value in values)}_{target}"
                yield label, case_text(values, target)


suite.exhaustive_cases(exhaustive_cases)

suite.add(
    "08_max_input",
    "ten_max_tests",
    "10\n" + "".join(
        f"3000 {1500 + index}\n" + " ".join(str(1000000 - (offset * 997) % 1000000) for offset in range(3000)) + "\n"
        for index in range(10)
    ),
)
suite.add(
    "09_max_output",
    "ten_max_answers",
    "10\n" + "".join(f"3000 3000\n" + " ".join(["1000000"] * 3000) + "\n" for _ in range(10)),
)
suite.add_many("10_format", [
    "3\r\n2 1\r\n5 8\r\n2 1\r\n5 58\r\n3 2\r\n1 2 3\r\n",
    "  3 \n 2  1 \n5  8\n2 1\n5 58\n3 2\n1 2 3\n",
    "3\n2\t1\n5\t8\n2\t1\n5\t58\n3\t2\n1\t2\t3\n",
    "3\n\n2 1\n5 8\n\n2 1\n5 58\n3 2\n1 2 3\n",
    "1\n3 2\n1 2 3",
])
suite.add_many("11_state", [
    "3\n2 1\n5 8\n3 2\n1 2 3\n2 1\n5 58\n",
    case_text([1000000] * 100, 100),
    case_text([1] * 100, 100),
    case_text([5, 8] * 100, 100),
])
suite.add_many("12_numeric", [
    case_text([1000000] * 3000, 2998),
    case_text([1000000] * 2999, 1),
    case_text([1] * 3000, 2998),
    case_text([999999, 1000000] * 1500, 3000),
    case_text([1] * 2999 + [1000000], 2998),
])
suite.add(
    "13_long_run",
    "max_repeated",
    "10\n" + "".join(
        f"3000 {1000 + index * 100}\n" + " ".join(str((offset * 7919 + index) % 1000000 + 1) for offset in range(3000)) + "\n"
        for index in range(10)
    ),
)
suite.add(
    "14_extreme",
    "all_max",
    "10\n" + "".join(
        f"3000 3000\n" + " ".join(["1000000"] * 2999 + [str(999999 - index)]) + "\n"
        for index in range(10)
    ),
)
suite.add("15_envelope", "no_newline", "2\n2 1\n5 8\n2 1\n5 58", raw=True)
suite.add("15_envelope", "tabs", "2\t\n2\t1\t\n5\t8\n2 1\n5 58\n", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n2\n\n2 1\n\n5 8\n\n2 1\n5 58\n\n", raw=True)
suite.add("17_memory", "max_rows", case_text([1000000 - (index % 2) for index in range(3000)], 3000))
suite.skip("16_recursion", "The dynamic program is an explicit iterative loop over eggs and groups; the statement has no recursion.")
suite.skip("18_precision", "Every tap count is an integer and the DP uses only addition and multiplication.")
suite.skip("19_collision", "The statement has plain integer tap counts and no hash container or adversary-chosen keys.")
suite.add(
    "20_heuristic_trap",
    "greedy_taps_smallest",
    "1\n2 1\n5 58\n",
)

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
