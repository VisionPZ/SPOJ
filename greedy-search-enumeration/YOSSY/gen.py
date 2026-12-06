#!/usr/bin/env python3
import heapq
import itertools
import math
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


def render(soldiers, food_supply, list_length):
    return (str(len(soldiers)) + "\n"
            + "".join(f"{power} {food}\n" for power, food in soldiers)
            + f"{food_supply}\n{list_length}\n")


def brute(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    count = tokens[cursor]
    cursor += 1
    soldiers = []
    for _ in range(count):
        soldiers.append((tokens[cursor], tokens[cursor + 1]))
        cursor += 2
    supply = tokens[cursor]
    cursor += 1
    length = tokens[cursor]
    powers = []
    for mask in range(1 << count):
        total_power = 0
        total_food = 0
        for index, (power, food) in enumerate(soldiers):
            if mask >> index & 1:
                total_power += power
                total_food += food
        if total_food <= supply:
            powers.append(total_power)
    powers.sort(reverse=True)
    answer = powers[:length]
    while len(answer) < length:
        answer.append(0)
    return "\n".join(str(value) for value in answer) + "\n"


def free_subsets(powers, length):
    distinct = set(powers)
    if len(distinct) <= 2 and (not distinct or max(distinct) == 0
                               or len([value for value in distinct if value > 0]) == 1):
        zero_count = sum(1 for value in powers if value == 0)
        positive = [value for value in powers if value > 0]
        if not positive:
            return "\n".join("0" for _ in range(length)) + "\n"
        single = positive[0]
        positive_count = len(positive)
        results = []
        for kept in range(positive_count, -1, -1):
            if zero_count >= 60:
                combinations = length + 1
            else:
                combinations = math.comb(positive_count, kept) * (1 << zero_count)
            take = min(combinations, length - len(results))
            results.extend([kept * single] * take)
            if len(results) >= length:
                break
        return "\n".join(str(value) for value in results[:length]) + "\n"
    ordered = sorted(powers, reverse=True)
    count = len(ordered)
    total = sum(ordered)
    results = []
    queue = [(-total, 0, total)]
    while queue and len(results) < length:
        neg_bound, index, bound = heapq.heappop(queue)
        if index == count:
            results.append(bound)
            continue
        heapq.heappush(queue, (-(bound - ordered[index]), index + 1,
                               bound - ordered[index]))
        heapq.heappush(queue, (-bound, index + 1, bound))
    while len(results) < length:
        results.append(0)
    return "\n".join(str(value) for value in results) + "\n"


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    count = tokens[cursor]
    cursor += 1
    soldiers = []
    for _ in range(count):
        soldiers.append((tokens[cursor], tokens[cursor + 1]))
        cursor += 2
    supply = tokens[cursor]
    cursor += 1
    length = tokens[cursor]
    if count <= 18:
        return brute(text)
    total_food = sum(food for _, food in soldiers)
    if total_food <= supply:
        return free_subsets([power for power, _ in soldiers], length)
    if all(food > supply for _, food in soldiers):
        return "\n".join("0" for _ in range(length)) + "\n"
    zero_food = [power for power, food in soldiers if food == 0]
    if sum(1 for _, food in soldiers if food != 0) == 0:
        return free_subsets(zero_food, length)
    raise ValueError("large mixed case needs an exact bounded oracle")


SAMPLE = """4
45 3
30 5
45 9
10 5
15
4
"""
SAMPLE_OUT = """90
85
75
75
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2\n10 5\n20 5\n10\n3\n") == "30\n20\n10\n"
assert oracle("3\n5 1\n6 1\n7 1\n2\n4\n") == "13\n12\n11\n7\n"
assert oracle("2\n0 0\n0 5\n5\n4\n") == "0\n0\n0\n0\n"
assert oracle("3\n9 2\n8 3\n7 4\n5\n3\n") == "17\n9\n8\n"
checker = random.Random(20269000)
for _ in range(300):
    count = checker.randint(1, 10)
    soldiers = [(checker.randint(0, 30), checker.randint(0, 8)) for _ in range(count)]
    supply = checker.randint(0, 20)
    length = checker.randint(1, 6)
    block = render(soldiers, supply, length)
    assert oracle(block) == brute(block)
assert free_subsets([5, 4, 3], 4) == "12\n9\n8\n7\n"
assert free_subsets([0, 0, 0], 2) == "0\n0\n"


def random_soldiers(rng, count):
    return [(rng.randint(0, 9999), rng.randint(0, 9999)) for _ in range(count)]


def random_block(rng, per_seed):
    count = rng.randint(1, 16)
    soldiers = random_soldiers(rng, count)
    supply = rng.randint(0, sum(food for _, food in soldiers))
    return render(soldiers, supply, rng.randint(1, 40))


def exhaustive_blocks():
    blocks = []
    index = 0
    for count in range(1, 4):
        for powers in itertools.product((0, 1), repeat=count):
            for foods in itertools.product((0, 1), repeat=count):
                for supply in (0, 1, 2):
                    soldiers = list(zip(powers, foods))
                    label = f"c{index:03d}"
                    blocks.append((label, render(soldiers, supply, 4)))
                    index += 1
    return blocks


def max_case(rng, count, zero_food, length=40):
    if zero_food:
        values = rng.sample(range(1, 10000), count)
        soldiers = [(values[index], 0) for index in range(count)]
        supply = 0
    else:
        values = rng.sample(range(1, 10000), count)
        soldiers = [(values[index], rng.randint(0, 499)) for index in range(count)]
        supply = sum(food for _, food in soldiers)
    return render(soldiers, supply, length)


max_rng = random.Random(20269001)
max_text = max_case(max_rng, 2000, True)
max_expected = free_subsets([int(line.split()[0]) for line in max_text.splitlines()[1:2001]], 40)

output_rng = random.Random(20269002)
output_text = render([(9999, 0)] * 2000, 0, 40)
output_expected = free_subsets([9999] * 2000, 40)
target_output = len(output_expected.encode())

suite = Suite("YOSSY", oracle, ROOT, level=2,
              max_input_bytes=len(max_text.encode()),
              max_output_bytes=target_output)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([(0, 0)], 0, 1),
    render([(5, 0)], 0, 1),
    render([(0, 5)], 0, 1),
    render([(1, 1)], 0, 3),
    render([(9999, 9999)], 9999, 3),
])

suite.add_many("03_boundary", [
    render([(9999, 9999)], 0, 40),
    render([(9999, 0)], 0, 40),
    render([(0, 9999)], 999999, 40),
    render([(9999, 9999)] * 2, 19998, 40),
    render([(9998, 0)] * 2000, 0, 40),
])

structured = [
    render([(9999 - index, 0) for index in range(60)], 0, 40),
    render([(index, 0) for index in range(1, 61)], 0, 40),
    render([(100, 0)] * 60, 0, 40),
    render([(100, 1)] * 60, 60, 40),
    render([(0 if index % 2 else 50, index % 3) for index in range(60)], 60, 40),
    render([(10000 - index, index) for index in range(60)], 1770, 40),
]
suite.add_many("04_structured", structured)

adversarial_rng = random.Random(20269003)
adversarial = [
    render([(100, 1)] * 40, 40, 40),
    render([(1000, 10), (60, 1)] + [(1, 0)] * 38, 11, 40),
    render([(9999, 9999), (9998, 9999)] + [(1, 0)] * 38, 19998, 40),
    render([(9999, 1)] + [(1, 0)] * 1999, 1, 40),
    render([(10000 - index, 0) for index in range(40)], 0, 40),
]
suite.add_many("05_adversarial", adversarial)

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}", random_block(rng, 100), seed=seed)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "max_soldiers", max_text)
suite.add("09_max_output", "full_40_sums", output_text)

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    "\n".join("  " + line + "   " for line in SAMPLE.splitlines()) + "\n",
    SAMPLE.replace(" ", "\t"),
])

state_rng = random.Random(20269004)
state_case = render([(100, 0)] * 30, 0, 40)
suite.add_many("11_state", [
    state_case + state_case,
    "0000004\n45 3\n30 5\n45 9\n10 5\n15\n4\n",
    "\n\n4\n45 3\n30 5\n45 9\n10 5\n15\n4\n\n",
])

suite.add_many("12_numeric", [
    render([(9997, 0)] * 2000, 0, 40),
    render([(9999, 9999)] * 2000, 0, 40),
    render([(9999, 0)] * 40 + [(0, 0)] * 1960, 0, 40),
])

suite.add("13_long_run", "max_repeat", max_case(random.Random(20269005), 2000, True))
suite.add("14_extreme", "max_supply", render(
    [(9999, 9999)] * 2000, 9999 * 2000, 40))

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf_no_final_newline",
          SAMPLE.rstrip("\n").replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "tabs_no_final_newline",
          SAMPLE.rstrip("\n").replace(" ", "\t"), raw=True)
suite.add("15_envelope", "huge_leading_zeros",
          "0000000004\n0000000045 0000000003\n0000000030 0000000005\n"
          "000000000000000045 000000000000000009\n"
          "0000000010 0000000005\n0000000000000015\n0000000004\n", raw=True)

suite.add("17_memory", "max_arrays", max_case(random.Random(20269006), 2000, False))

suite.skip("16_recursion",
           "The branch-and-bound search uses an explicit heap stack, so the legal two-thousand-soldier case cannot overflow the call stack.")
suite.skip("18_precision",
           "Powers, food portions and answers are all integers, so the statement has no floating-point rounding edge.")
suite.skip("19_collision",
           "The program sorts soldiers by a power-to-food ratio and uses arrays by index, not a hash table.")
suite.add("20_heuristic_trap", "greedy_fails", render(
    [(100, 10), (60, 1), (60, 1), (60, 1), (60, 1), (60, 1)] + [(0, 0)] * 10,
    5, 3))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
