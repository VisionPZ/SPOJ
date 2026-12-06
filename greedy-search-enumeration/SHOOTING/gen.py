#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

sys.set_int_max_str_digits(100000)

SAMPLE_IN = """3
10 2
0 -1 -2 0 1 2 3 2 10 1
10 3
0 -1 -2 0 1 2 3 2 10 1
5 3
10 0 0 -1 -1
"""


def brute_force(values, groups):
    ordered = tuple(sorted(values))

    @lru_cache(None)
    def search(remaining, group_count):
        if group_count == 0:
            return 0 if len(remaining) == 0 else None
        if len(remaining) < group_count:
            return None
        if len(remaining) == group_count:
            return sum(remaining)
        first_value = remaining[0]
        rest = remaining[1:]
        count = len(rest)
        best = None
        for mask in range(1 << count):
            product = first_value
            leftover = []
            for index in range(count):
                if (mask >> index) & 1:
                    product *= rest[index]
                else:
                    leftover.append(rest[index])
            sub = search(tuple(leftover), group_count - 1)
            if sub is None:
                continue
            current = product + sub
            if best is None or current > best:
                best = current
        return best

    return search(ordered, groups)


def formula(values, groups):
    count = len(values)
    if groups == 1:
        result = 1
        for value in values:
            result *= value
        return result
    if len(set(values)) == 1:
        value = values[0]
        if value == 0:
            return 0
        if value >= 1:
            return value ** (count - groups + 1) + (groups - 1) * value
        if value == -1:
            odd_blocks = max(0, 2 * groups - count)
            if odd_blocks % 2 != count % 2:
                odd_blocks += 1
            if odd_blocks > groups:
                return None
            return groups - 2 * odd_blocks
        magnitude = -value
        if groups == count:
            return -magnitude * count
        if (count - groups + 1) % 2 == 0:
            return magnitude ** (count - groups + 1) - (groups - 1) * magnitude
        return magnitude ** (count - groups) + magnitude * magnitude - (groups - 2) * magnitude
    zero_count = values.count(0)
    if zero_count > 0 and all(value == 1 for value in values if value != 0):
        return min(values.count(1), groups - 1)
    return None


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        bullet_count = int(tokens[position])
        group_count = int(tokens[position + 1])
        position += 2
        values = [int(token) for token in tokens[position:position + bullet_count]]
        position += bullet_count
        if bullet_count <= 12:
            answers.append(str(brute_force(values, group_count)))
            continue
        fast = formula(values, group_count)
        if fast is not None:
            answers.append(str(fast))
            continue
        raise ValueError(f"oracle has no independent path for n={bullet_count}")
    return "\n".join(answers) + "\n"


def case_text(cases):
    lines = [str(len(cases))]
    for values, groups in cases:
        lines.append(f"{len(values)} {groups}")
        lines.append(" ".join(str(value) for value in values))
    return "\n".join(lines) + "\n"


def single(values, groups):
    return case_text([(values, groups)])


assert oracle(SAMPLE_IN) == "240\n241\n11\n"
assert oracle(single([1, 2, 3], 1)) == "6\n"
assert oracle(single([-2, -3, 4], 2)) == "10\n"
assert oracle(single([0, 0, 0], 2)) == "0\n"
assert oracle(single([-1, -1, -1], 2)) == "0\n"
assert oracle(single([9999] * 20, 1)) == str(9999 ** 20) + "\n"

random.seed(20261203)
for value in (-9999, -3, -1, 0, 1, 2, 9999):
    for size in (1, 2, 5, 9):
        for group_count in range(1, size + 1):
            formula_answer = formula([value] * size, group_count)
            reference = brute_force([value] * size, group_count)
            assert formula_answer == reference, (value, size, group_count)

suite = Suite("SHOOTING", oracle, ROOT, level=2,
              max_input_bytes=500503, max_output_bytes=400050)
suite.sample(SAMPLE_IN)

suite.add_many("02_tiny", [
    single([7], 1),
    single([-7], 1),
    single([9999], 1),
    single([-9999], 1),
    single([7, 7], 2),
    single([7, 7], 1),
    single([-7, -7], 1),
    single([-7, -7], 2),
    single([7, 0], 1),
    single([7, 0], 2),
    single([-3, 3, 0], 1),
    single([-9999, 9999], 1),
    single([5, 0], 2),
    single([-5, 0, 5], 2),
])

suite.add_many("03_boundary", [
    single([9999] * 10, 1),
    single([9999] * 10, 10),
    single([-9999] * 10, 1),
    single([-9999] * 10, 10),
    single([9999, -9999] * 5, 1),
    single([-1] * 9, 1),
    single([-1] * 9, 9),
    single([0] * 10, 1),
    single([1] * 10, 10),
    single([9999] * 2000, 1),
    single([9999] * 2000, 2000),
    single([9999] * 2000, 1000),
    single([-1] * 2000, 1),
    single([-1] * 2000, 2000),
    single([1] * 2000, 1000),
])

suite.add_many("04_structured", [
    single(list(range(1, 13)), 1),
    single(list(range(12, 0, -1)), 5),
    single([5] * 12, 1),
    single([5] * 12, 4),
    single([5] * 12, 12),
    single([-5] * 12, 1),
    single([-5] * 12, 2),
    single([-5] * 12, 12),
    single([-3, 3] * 6, 1),
    single([-3, 3] * 6, 6),
    single([-3, 3] * 6, 12),
    single([0, 1, 2, 3] * 3, 1),
    single([0, 1, 2, 3] * 3, 6),
    single([0, 1, 2, 3] * 3, 12),
    single([-9999, -1, 0, 1, 9999] * 2, 1),
    single([-9999, -1, 0, 1, 9999] * 2, 5),
    single([2, 2, 3, 3, 5, 5], 3),
    single([-2, -3, -5, -7] * 3, 1),
    single([-2, -3, -5, -7] * 3, 6),
    single([-2, -3, -5, -7] * 3, 12),
    single([7] * 2000, 700),
    single([3] * 2000, 1000),
    single([5] * 2000, 1),
    single([0] * 1000 + [1] * 1000, 500),
    single([-7] * 2000, 2),
    single([-7] * 2000, 1),
])

suite.add_many("05_adversarial", [
    single([9998] * 2000, 1000),
    single([9997] * 2000, 1),
    single([0] * 500 + [1] * 1500, 1000),
    single([-1] * 2000, 999),
    single([9999] * 2000, 3),
    single([9999] * 1999 + [0], 1),
    single([-9999] * 2000, 2),
    single([7] * 2000, 1500),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        size = rng.randint(5, 8)
        if rng.random() < 0.5:
            values = [rng.randint(-9999, 9999) for _ in range(size)]
        else:
            values = [rng.choice([-3, -2, -1, 0, 0, 1, 1, 2, 3]) for _ in range(size)]
        cases.append((values, rng.randint(1, size)))
    return case_text(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    from itertools import combinations_with_replacement
    labels = 0
    for size in range(1, 5):
        for values in combinations_with_replacement([-2, -1, 0, 1, 2], size):
            for group_count in range(1, size + 1):
                labels += 1
                yield f"m{labels:04d}", single(list(values), group_count)


suite.exhaustive_cases(exhaustive_blocks)

max_cases = [([9999] * 2000, 1000) for _ in range(50)]
suite.add("08_max_input", "fifty", case_text(max_cases))
output_cases = [([9999] * 2000, 1) for _ in range(50)]
suite.add("09_max_output", "fifty", case_text(output_cases))

suite.add_many("10_format", [
    "1\r\n3 2\r\n1 2 3\r\n",
    "2\n2 1\n1 2\n\n3 3\n1 2 3\n",
    "1\n  3   2 \n 1 2 3 \n",
    "\n\n1\n3 2\n-9999 0 9999\n",
    "2\r\n1 1\r\n-9999\r\n2 2\r\n0 0\r\n",
    "1\n4 3\n-1  0  0  1\n",
])

state_cases = [([1, 2, 3], 2)] * 30
suite.add("11_state", "repeat", case_text(state_cases))
mixed_cases = []
for index in range(20):
    mixed_cases.append(([1, -1, 0, 2, -2], (index % 5) + 1))
    mixed_cases.append(([9999, -9999], 1 + (index % 2)))
suite.add("11_state", "mixed", case_text(mixed_cases))
suite.add("11_state", "triple", case_text([([3, -2, 0, 5], 3), ([3, -2, 0, 5], 3), ([3, -2, 0, 5], 2)]))

suite.add_many("12_numeric", [
    single([9999] * 20, 1),
    single([-9999] * 20, 1),
    single([9999] * 20, 20),
    single([-9999] * 20, 20),
    single([9999, -9999] * 10, 1),
    single([9999, -9999] * 5, 5),
    single([9999] * 2000, 1999),
    single([-9999] * 2000, 1),
    single([9999] * 2000, 1998),
    single([-9999] * 2000, 2000),
    single([-1] * 2000, 1000),
    single([9999, -9999, 0] * 4, 6),
])

suite.add("13_long_run", "big_groups", case_text([([9996] * 2000, 1000)] * 50))
suite.add("14_extreme", "max_targets", case_text([([9999] * 2000, 1999)] * 50))
suite.add("15_envelope", "crlf_mixed", "1\r\n4 3\r\n-1 0 0 1\r\n")
suite.add("15_envelope", "tabbed", "1\n\t3\t2\n\t1 2 3\n")
suite.add("15_envelope", "no_final_newline", "1\n3 2\n1 2 3", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n1\n\n3 2\n\n1 2 3\n\n")
suite.add("17_memory", "big_products", case_text([([8888] * 2000, 1)] * 50))
suite.add_many("18_precision", [
    single([10] * 31, 1),
    single([10] * 32, 1),
    single([10] * 31, 16),
    single([10] * 62, 32),
])
suite.add("19_collision", "clustered_keys", case_text([([8191] * 2000, 1000)] * 50))
suite.add_many("20_heuristic_trap", [
    single([2, 2, 2, 2, 3], 3),
    single([-5, -5, -5, 2, 2], 3),
    single([1, 1, 1, 2, 2, 2], 2),
])
suite.skip("16_recursion", "the solver enumerates cut points with loops and never calls itself")

if __name__ == "__main__":
    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
