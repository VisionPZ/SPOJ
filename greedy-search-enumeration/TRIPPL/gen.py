#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for parent in ROOT.parents:
    candidate = parent / "skills" / "spoj" / "tools"
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite


def choose_two(value):
    return value * (value - 1) // 2


def choose_three(value):
    return value * (value - 1) * (value - 2) // 6


def count_cycles(wins):
    team_count = len(wins)
    cyclic = 0
    for first in range(team_count):
        for second in range(first + 1, team_count):
            for third in range(second + 1, team_count):
                if wins[first][second] and wins[second][third] and wins[third][first]:
                    cyclic += 1
                elif wins[second][first] and wins[third][second] and wins[first][third]:
                    cyclic += 1
    return cyclic


def brute_answer(team_count):
    if team_count < 3:
        return 0
    pairs = [(first, second) for first in range(team_count)
             for second in range(first + 1, team_count)]
    best = 0
    for mask in range(1 << len(pairs)):
        wins = [[False] * team_count for _ in range(team_count)]
        for edge_index, (first, second) in enumerate(pairs):
            if (mask >> edge_index) & 1:
                wins[first][second] = True
            else:
                wins[second][first] = True
        cyclic = count_cycles(wins)
        if cyclic > best:
            best = cyclic
    return best


def carousel(team_count):
    wins = [[False] * team_count for _ in range(team_count)]
    half = team_count // 2
    if team_count % 2 == 1:
        for vertex in range(team_count):
            for step in range(1, half + 1):
                wins[vertex][(vertex + step) % team_count] = True
        return wins
    for vertex in range(team_count):
        for step in range(1, half):
            wins[vertex][(vertex + step) % team_count] = True
    for vertex in range(half):
        if vertex % 2 == 0:
            wins[vertex][vertex + half] = True
        else:
            wins[vertex + half][vertex] = True
    return wins


def closed_answer(team_count):
    if team_count < 3:
        return 0
    if team_count % 2 == 1:
        return team_count * (team_count - 1) * (team_count + 1) // 24
    return team_count * (team_count - 2) * (team_count + 2) // 24


BRUTE_TABLE = {team_count: brute_answer(team_count) for team_count in range(7)}


def answer(team_count):
    if team_count in BRUTE_TABLE:
        return BRUTE_TABLE[team_count]
    return closed_answer(team_count)


def oracle(text):
    values = [int(token) for token in text.split()]
    if not values:
        return ""
    case_count = values[0]
    answers = []
    for index in range(case_count):
        value = values[index + 1] if index + 1 < len(values) else 0
        answers.append(str(answer(value)))
    return "".join(line + "\n" for line in answers)


def case_text(counts):
    return str(len(counts)) + "\n" + "".join(str(value) + "\n" for value in counts)


assert oracle("3\n3\n4\n5\n") == "1\n2\n5\n"
assert [answer(value) for value in range(10)] == [0, 0, 0, 1, 2, 5, 8, 14, 20, 30]
assert answer(1000000) == 41666666666500000
assert answer(999999) == 41666541666750000
assert answer(999998) == 41666416667000000
assert closed_answer(8) == 20
for team_count in range(7):
    assert BRUTE_TABLE[team_count] == closed_answer(team_count)
for team_count in range(3, 41):
    assert count_cycles(carousel(team_count)) == answer(team_count)

suite = Suite("TRIPPL", oracle, ROOT, level=2,
              max_input_bytes=800007, max_output_bytes=1800000)
suite.sample("""3
3
4
5
""")
suite.add_many("02_tiny", [
    case_text([]),
    case_text([0, 1, 2]),
    case_text([2, 2, 2]),
    case_text([3, 2, 1]),
    case_text([3, 0, 3]),
    case_text([1, 1, 1, 1]),
    case_text([0] * 5),
])
suite.add_many("03_boundary", [
    case_text([17]),
    case_text(list(range(18))),
    case_text([4, 5, 6, 7, 8, 9, 10]),
    case_text([1, 1000000]),
    case_text([1000000, 999999]),
    case_text([999998, 999997]),
    case_text([0] * 100000),
    case_text([3] * 100000),
    case_text([1000000] * 1000),
])
ascending = list(range(1, 201))
descending = list(range(200, 0, -1))
duplicates = [7] * 50 + [8] * 50 + [9] * 50 + [10] * 50
alternating = [1 if index % 2 == 0 else 1000000 for index in range(200)]
clustered = [3] * 100 + [1000000] * 100
powers = [1 << shift for shift in range(20)]
triangular = [value * (value + 1) // 2 for value in range(1, 200)
              if value * (value + 1) // 2 <= 1000000]
evens = list(range(2, 402, 2))
odds = list(range(1, 401, 2))
suite.add_many("04_structured", [
    case_text(ascending),
    case_text(descending),
    case_text([1000000] * 200),
    case_text(duplicates),
    case_text(alternating),
    case_text(clustered),
    case_text(powers),
    case_text(triangular),
    case_text(evens),
    case_text(odds),
])
parity_trap = list(range(8, 31, 2))
even_run = list(range(8, 2001, 2))
suite.add_many("05_adversarial", [
    case_text(parity_trap),
    case_text(even_run),
    case_text([1000000, 999998, 999996, 999994]),
    case_text([8, 999999, 10, 1000000, 12, 999998]),
    case_text([3, 4, 5, 6, 7, 8, 9, 10]),
])


def random_block(rng, count):
    counts = []
    for index in range(count):
        mode = index % 4
        if mode == 0:
            counts.append(rng.randint(0, 1000000))
        elif mode == 1:
            counts.append(rng.randint(0, 20))
        elif mode == 2:
            counts.append(rng.randrange(0, 1000001, 2))
        else:
            counts.append(rng.randrange(1, 1000001, 2))
    return case_text(counts)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    for value in range(17):
        yield "single_" + str(value), case_text([value])
    for first in range(8):
        for second in range(8):
            yield "pair_" + str(first) + "_" + str(second), case_text([first, second])
    yield "ascending", case_text(list(range(17)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases_max_teams", case_text([1000000] * 100000))
suite.add("09_max_output", "max_cases_near_max_teams", case_text([999999] * 100000))
suite.add_many("10_format", [
    "3\r\n3\r\n4\r\n5\r\n",
    "3\n3 4 5\n",
    "3\n 3\n4\n5 \n",
    "3\n\n3\n\n4\n\n5\n\n",
    "3\t3\t4\t5\n",
    "3\n3\n4\n6",
    "3\r\n3 4 5\r\n",
    "  3  \n  3  4  5  \n",
])
suite.add_many("11_state", [
    case_text([7] * 1000),
    case_text([8] * 1000),
    case_text([7, 8] * 500),
    case_text([3, 4, 5, 6, 7, 8, 9, 10] * 125),
    case_text([1000000, 0] * 500),
    case_text([999999, 1000000, 1] * 333),
])
suite.add_many("12_numeric", [
    case_text([1000000]),
    case_text([999999]),
    case_text([999998]),
    case_text([999983]),
    case_text([524288]),
    case_text([65536]),
    case_text([1000000, 500000]),
    case_text([999999, 500001, 1]),
    case_text([999998, 500000, 2]),
    case_text([3, 1000000, 4, 999999]),
])
suite.add_many("13_long_run", [
    case_text([777777] * 100000),
    case_text([500000] * 100000),
    case_text([314159, 271828] * 50000),
])
suite.add_many("14_extreme", [
    case_text([1000000, 999999] * 50000),
    case_text([1000000, 0] * 50000),
    case_text([999999, 999998, 999997] * 33333 + [1000000]),
])
suite.add_many("15_envelope", [
    "3\n000003\n0004\n0000005\n",
    "3\r\n0003\r\n04\r\n5\r\n",
    "3\t\n3\t4\t5\t\n",
    "4\n3\n4\n5\n6",
    "2\n0001000000\n000000000003\n",
    "4\n+3\n+4\n+5\n+6\n",
    "  2  \n  000000  \n  1000000  \n",
    "1\n\n0000008\n\n",
])
suite.add_many("16_recursion", [
    case_text(list(range(100000, 0, -1))),
    case_text(list(range(1, 100001))),
])
suite.add_many("17_memory", [
    case_text([1000000] * 50000 + [999999] * 50000),
    case_text([999999] * 50000 + [0] * 50000),
])
suite.add_many("18_precision", [
    case_text([524287, 786431, 786432, 999997]),
    case_text([3, 5, 7, 9, 11, 13, 15, 17]),
    case_text([1000000 - shift for shift in range(16)]),
])
suite.add_many("19_collision", [
    case_text([999983] * 500 + [999979] * 500),
    case_text([104729] * 1000 + [104723] * 1000),
])
suite.add_many("20_heuristic_trap", [
    case_text([6, 8, 10, 12, 14, 16, 18, 20, 22, 24]),
    case_text([5, 7, 9, 11, 13, 15, 17, 19, 21, 23]),
    case_text([2, 3, 4] * 1000),
])


def trace_example():
    for team_count in [3, 4, 5, 6]:
        degree_sum = team_count * (team_count - 1) // 2
        base = degree_sum // team_count
        extra = degree_sum % team_count
        transitive = extra * choose_two(base + 1)
        transitive += (team_count - extra) * choose_two(base)
        print("%d teams degrees %dx%d %dx%d transitive %d balanced %d" % (
            team_count, base + 1, extra, base, team_count - extra,
            transitive, choose_three(team_count) - transitive))


if "--trace" in sys.argv:
    trace_example()
else:
    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
