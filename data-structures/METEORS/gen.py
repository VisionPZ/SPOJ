#!/usr/bin/env python3
import bisect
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

SAMPLE = "3 5\n1 3 2 1 3\n10 5 7\n3\n4 2 4\n1 3 1\n3 5 2\n"


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    state_count = tokens[position]
    sector_count = tokens[position + 1]
    position += 2
    owners = tokens[position:position + sector_count]
    position += sector_count
    needs = tokens[position:position + state_count]
    position += state_count
    shower_count = tokens[position]
    position += 1
    showers = []
    for _ in range(shower_count):
        showers.append((tokens[position], tokens[position + 1], tokens[position + 2]))
        position += 3
    sectors = [[] for _ in range(state_count + 1)]
    for sector, owner in enumerate(owners, 1):
        sectors[owner].append(sector)
    lines = []
    for state in range(1, state_count + 1):
        group = sectors[state]
        needed = needs[state - 1]
        collected = 0
        resolved = None
        for time, (left, right, amount) in enumerate(showers, 1):
            if left <= right:
                covered = bisect.bisect_right(group, right) - bisect.bisect_left(group, left)
            else:
                covered = (len(group) - bisect.bisect_left(group, left)
                           + bisect.bisect_right(group, right))
            collected += amount * covered
            if collected >= needed:
                resolved = time
                break
        lines.append("NIE" if resolved is None else str(resolved))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\nNIE\n1\n"


def document(state_count, sector_count, owners, needs, showers):
    text = f"{state_count} {sector_count}\n"
    text += " ".join(map(str, owners)) + "\n"
    text += " ".join(map(str, needs)) + "\n"
    text += f"{len(showers)}\n"
    for left, right, amount in showers:
        text += f"{left} {right} {amount}\n"
    return text


def random_case(rng):
    state_count = rng.randint(1, 5)
    sector_count = rng.randint(1, 8)
    owners = [rng.randint(1, state_count) for _ in range(sector_count)]
    needs = [rng.randint(1, 20) for _ in range(state_count)]
    showers = []
    for _ in range(rng.randint(1, 10)):
        left = rng.randint(1, sector_count)
        right = rng.randint(1, sector_count)
        showers.append((left, right, rng.randint(1, 10)))
    return document(state_count, sector_count, owners, needs, showers)


CHAIN_STATES = 300000
CHAIN_SECTORS = 300000
CHAIN_SHOWERS = 300000
CHAIN_INPUT = document(CHAIN_STATES, CHAIN_SECTORS, list(range(1, CHAIN_SECTORS + 1)),
                       [1] * CHAIN_STATES, [(time, time, 1) for time in range(1, CHAIN_SHOWERS + 1)])
CHAIN_EXPECTED = "".join(f"{state}\n" for state in range(1, CHAIN_STATES + 1))
assert oracle(document(4, 4, [1, 2, 3, 4], [1] * 4,
                       [(time, time, 1) for time in range(1, 5)])) == "1\n2\n3\n4\n"

WIDE_STATES = 299999
WIDE_SECTORS = 300000
WIDE_SHOWERS = 300000
WIDE_OWNERS = [sector if sector <= WIDE_STATES else 1 for sector in range(1, WIDE_SECTORS + 1)]
WIDE_INPUT = document(WIDE_STATES, WIDE_SECTORS, WIDE_OWNERS,
                      [1] * WIDE_STATES, [(time, time, 1) for time in range(1, WIDE_SHOWERS + 1)])
WIDE_EXPECTED = "".join(f"{state}\n" for state in range(1, WIDE_STATES + 1))
assert oracle(document(4, 5, [1, 2, 3, 4, 1], [1] * 4,
                       [(time, time, 1) for time in range(1, 6)])) == "1\n2\n3\n4\n"

suite = Suite("METEORS", oracle, ROOT, level=2,
              max_input_bytes=len(CHAIN_INPUT.encode("ascii")),
              max_output_bytes=len(CHAIN_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, 1, [1], [5], [(1, 1, 10)]),
    document(1, 1, [1], [5], [(1, 1, 1)]),
    document(1, 2, [1, 1], [3], [(1, 2, 2)]),
    document(2, 2, [1, 2], [1, 1], [(2, 2, 1), (1, 1, 1)]),
])
suite.add_many("03_boundary", [
    document(1, 1, [1], [1000000000], [(1, 1, 1000000000)]),
    document(1, 5, [1, 1, 1, 1, 1], [1000000000], [(1, 1, 999999999)]),
    document(2, 4, [1, 2, 1, 2], [3, 5], [(3, 1, 2), (2, 4, 3)]),
    document(3, 3, [1, 2, 3], [1, 1, 1], [(2, 1, 1)]),
])
suite.add_many("04_structured", [
    document(3, 6, [1, 2, 3, 1, 2, 3], [1, 2, 3], [(1, 6, 1)] * 5),
    document(4, 4, [1, 1, 1, 1], [1, 2, 3, 4], [(1, 4, 1)] * 4),
    document(3, 5, [1, 2, 3, 2, 1], [9, 9, 9], [(1, 5, 1)] * 9),
])
suite.add_many("05_adversarial", [
    document(2, 6, [1, 2, 1, 2, 1, 2], [5, 5], [(6, 2, 2), (3, 1, 3), (5, 5, 1)]),
    document(2, 3, [1, 1, 2], [3, 4], [(1, 2, 1), (3, 3, 1), (2, 1, 1)]),
    document(1, 4, [1, 1, 1, 1], [10], [(1, 4, 9), (4, 1, 1)]),
])
suite.random_cases(lambda rng, count: random_case(rng), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for state_count in (1, 2):
        for sector_count in (1, 2, 3):
            for shower_count in (1, 2, 3):
                owners = [(sector - 1) % state_count + 1 for sector in range(1, sector_count + 1)]
                needs = [1] * state_count
                showers = [((time - 1) % sector_count + 1,
                            min(sector_count, (time - 1) % sector_count + 2), time)
                           for time in range(1, shower_count + 1)]
                cases.append(document(state_count, sector_count, owners, needs, showers))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", cases[index]


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "chain_of_single_sectors", CHAIN_INPUT, expected=CHAIN_EXPECTED)
suite.add("09_max_output", "wide_answer_set", WIDE_INPUT, expected=WIDE_EXPECTED)
suite.add_many("10_format", [
    " 3  5 \n 1 3 2 1 3 \n 10 5 7 \n 3 \n 4 2 4 \n 1 3 1 \n 3 5 2 \n",
    "3 5\r\n1 3 2 1 3\r\n10 5 7\r\n3\r\n4 2 4\r\n1 3 1\r\n3 5 2\r\n",
])
suite.add_many("11_state", [
    document(2, 3, [1, 2, 1], [2, 2], [(1, 1, 1), (2, 2, 1), (1, 1, 1)]),
    document(2, 3, [1, 2, 1], [2, 2], [(1, 1, 1), (1, 1, 1), (2, 2, 1)]),
])
suite.add_many("12_numeric", [
    document(2, 4, [1, 2, 1, 2], [1000000000, 999999999], [(1, 4, 1000000000)] * 5),
    document(1, 100000, [1] * 100000, [1000000000], [(1, 100000, 1000000000)] * 100000),
])
suite.add("13_long_run", "hundred_states", document(
    50, 500, [index % 50 + 1 for index in range(500)], [index + 1 for index in range(50)],
    [(index % 500 + 1, (index * 7) % 500 + 1, index % 100 + 1) for index in range(500)]))
suite.add("14_extreme", "combined_large", document(
    100, 1000, [index % 100 + 1 for index in range(1000)],
    [index * 3 + 1 for index in range(100)],
    [(index % 1000 + 1, (index * 13) % 1000 + 1, index % 1000 + 1) for index in range(1000)]))
suite.add("15_envelope", "no_final_newline",
          "1 2\n1 1\n10\n2\n1 2 3\n2 1 4", raw=True)
suite.add("15_envelope", "tabs", "1\t2\n1\t1\n10\n2\n1\t2\t3\n2\t1\t4\n")
suite.add("15_envelope", "leading_zeros", "01 002\n001 001\n00010\n02\n01 02 003\n002 01 004\n")
suite.skip("16_recursion", "the input is flat: showers and sectors have no nested structure")
suite.skip("17_memory", "the arrays are linear in the sector count, covered by the max case")
suite.add("18_precision", "sixty_four_bit_sums", document(
    1, 2, [1, 1], [1000000000], [(1, 2, 1000000000)] * 2000))
suite.skip("19_collision", "the solution stores sectors in dense arrays and uses no hashing")
suite.add("20_heuristic_trap", "late_shower", document(
    2, 3, [1, 2, 1], [5, 1], [(2, 2, 1), (1, 1, 1), (1, 1, 4)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
