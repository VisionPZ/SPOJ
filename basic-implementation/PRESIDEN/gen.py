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

SAMPLE = """2
2 3
2 1
1 2
2 1
3 5
1 2 3
1 2 3
2 1 3
2 3 1
3 2 1
"""


def ranking(prefs, c):
    votes = [0] * (c + 1)
    for pref in prefs:
        votes[pref[0]] += 1
    return votes


def valid(c, v, prefs):
    if v < 1 or v % 2 == 0:
        return False
    ordered = sorted(ranking(prefs, c)[1:], reverse=True)
    if c >= 3 and ordered[1] == ordered[2]:
        return False
    return True


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    cases = tokens[position]
    position += 1
    lines = []
    for _ in range(cases):
        c = tokens[position]
        v = tokens[position + 1]
        position += 2
        prefs = []
        for _ in range(v):
            prefs.append(tokens[position:position + c])
            position += c
        votes = ranking(prefs, c)
        order = sorted(range(1, c + 1), key=lambda cand: (-votes[cand], cand))
        if votes[order[0]] * 2 > v:
            lines.append(f"{order[0]} 1")
            continue
        contenders = (order[0], order[1])
        tally = {contenders[0]: 0, contenders[1]: 0}
        for pref in prefs:
            for cand in pref:
                if cand in tally:
                    tally[cand] += 1
                    break
        first, second = contenders
        winner = first if tally[first] > tally[second] else second
        lines.append(f"{winner} 2")
    return "\n".join(lines) + "\n"


def simulate(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    cases = tokens[position]
    position += 1
    lines = []
    for _ in range(cases):
        c = tokens[position]
        v = tokens[position + 1]
        position += 2
        prefs = []
        for _ in range(v):
            prefs.append(tokens[position:position + c])
            position += c
        alive = list(range(1, c + 1))
        round_number = 1
        while True:
            tally = {cand: 0 for cand in alive}
            for pref in prefs:
                for cand in pref:
                    if cand in tally:
                        tally[cand] += 1
                        break
            ranked = sorted(alive, key=lambda cand: (-tally[cand], cand))
            if round_number == 1 and tally[ranked[0]] * 2 > v:
                winner = ranked[0]
                break
            if round_number == 2:
                winner = ranked[0]
                break
            alive = ranked[:2]
            round_number = 2
        lines.append(f"{winner} {round_number}")
    return "\n".join(lines) + "\n"


def document(cases):
    text = f"{len(cases)}\n"
    for c, v, prefs in cases:
        text += f"{c} {v}\n"
        for pref in prefs:
            text += " ".join(map(str, pref)) + "\n"
    return text


def random_profile(rng, max_c=8, max_v=9):
    while True:
        c = rng.randint(1, max_c)
        v = rng.choice([odd for odd in range(1, max_v + 1) if odd % 2 == 1])
        prefs = [rng.sample(range(1, c + 1), c) for _ in range(v)]
        if valid(c, v, prefs):
            return (c, v, prefs)


assert oracle(SAMPLE) == "2 1\n2 2\n"
assert simulate(SAMPLE) == oracle(SAMPLE)

for trial in range(200):
    checker = random.Random(4700 + trial)
    block = document([random_profile(checker) for _ in range(5)])
    assert simulate(block) == oracle(block), block

generator = random.Random(20261214)


def max_profile():
    while True:
        prefs = [generator.sample(range(1, 101), 100) for _ in range(99)]
        if valid(100, 99, prefs):
            return (100, 99, prefs)


MAX_INPUT = document([max_profile() for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)


def flip_profile():
    prefs = [[1] + generator.sample(range(2, 101), 99) for _ in range(2)]
    prefs += [[100] + generator.sample(range(1, 100), 99) for _ in range(2)]
    prefs += [[2, 100, 1] + generator.sample(range(3, 100), 97)]
    return (100, 5, prefs)


MAX_OUTPUT_CASES = [flip_profile() for _ in range(100)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "100 2\n" * 100

suite = Suite("PRESIDEN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, [[1]])]),
    document([(2, 1, [[2, 1]])]),
    document([(3, 1, [[3, 1, 2]])]),
    document([(1, 99, [[1]] * 99)]),
])
suite.add_many("03_boundary", [
    document([(100, 1, [list(range(100, 0, -1))])]),
    document([(2, 99, [[1, 2]] * 50 + [[2, 1]] * 49)]),
    document([(2, 99, [[2, 1]] * 50 + [[1, 2]] * 49)]),
    document([(100, 99, [list(range(1, 101))] * 99)]),
])
suite.add_many("04_structured", [
    document([(10, 11, [list(range(1, 11))] * 11)]),
    document([(10, 11, [list(range(10, 0, -1))] * 11)]),
    document([(10, 11, [list(range(shift % 10 + 1, 11)) + list(range(1, shift % 10 + 1))
                      for shift in range(11)])]),
    document([(6, 9, [[index % 6 + 1] + [cand for cand in range(1, 7) if cand != index % 6 + 1]
                     for index in range(9)])]),
])
suite.add_many("05_adversarial", [
    document([(3, 5, [[1, 2, 3], [1, 2, 3], [2, 1, 3], [2, 1, 3], [3, 2, 1]])]),
    document([(3, 7, [[1, 2, 3]] * 3 + [[2, 3, 1]] * 3 + [[3, 2, 1]])]),
    document([(4, 9, [[1, 2, 3, 4]] * 4 + [[2, 1, 3, 4]] * 3 + [[3, 2, 1, 4]] + [[4, 2, 1, 3]])]),
])

suite.random_cases(lambda rng, count: document(
    [random_profile(rng) for _ in range(count)]), seeds=32, per_seed=10)


def exhaustive_blocks():
    cases = [(1, 1, [[1]])]
    cases += [(2, 1, [pref]) for pref in itertools.permutations([1, 2])]
    for combo in itertools.product(itertools.permutations([1, 2]), repeat=3):
        profile = (2, 3, [list(pref) for pref in combo])
        if valid(*profile):
            cases.append(profile)
    for combo in itertools.product(itertools.permutations([1, 2, 3]), repeat=3):
        profile = (3, 3, [list(pref) for pref in combo])
        if valid(*profile):
            cases.append(profile)
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  1 \n 1  2  3 \n",
    "1\r\n3 1\r\n1 2 3\r\n",
    "1\n3\t1\n1\t2\t3\n",
])
suite.add_many("11_state", [
    document([(3, 5, [[1, 2, 3], [1, 2, 3], [2, 1, 3], [2, 1, 3], [3, 2, 1]]),
               (3, 5, [[1, 2, 3], [1, 2, 3], [2, 1, 3], [2, 1, 3], [3, 2, 1]])]),
    document([(2, 3, [[1, 2], [2, 1], [1, 2]]), (2, 3, [[2, 1], [1, 2], [2, 1]])]),
])
suite.add("12_numeric", "largest_values", document([(100, 99, [list(range(100, 0, -1))] * 99)]))
suite.add("13_long_run", "hundred_two_candidate_cases",
          document([(2, 99, [[1, 2]] * 50 + [[2, 1]] * 49)] * 100))
suite.add("14_extreme", "combined_maxima",
          document([(100, 99, [list(range(1, 101)) if index % 2 == 0
                               else list(range(100, 0, -1))] * 99) for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n3 1\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    "1\n03 01\n01 02 03\n",
    "1\n3 1\n1 2 3   \n",
    "1\r\n2 1\r\n2 1\r\n",
])
suite.skip("16_recursion", "no recursion anywhere: two linear passes over the preference lists")
suite.skip("17_memory", "the solution stores at most 100 x 100 integers, far below 1536 MB")
suite.skip("18_precision", "only exact integer vote counts are used, so rounding cannot occur")
suite.skip("19_collision", "no hashing or keyed lookup is used, only direct array indexing")
suite.add("20_heuristic_trap", "round_one_leader_loses",
          document([(5, 9, [[1, 2, 3, 4, 5]] * 4 + [[2, 1, 3, 4, 5]] * 3 +
                    [[3, 2, 1, 4, 5]] + [[4, 2, 1, 3, 5]])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
