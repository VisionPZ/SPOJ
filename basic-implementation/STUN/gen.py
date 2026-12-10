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

MAX_GOAL = 650000
MAX_ROUNDS = 1000
MAX_ARRIVAL = 239
ROUND_SECONDS = 240
STUN_SECONDS = 7
STUN_REWARD = 300
POISON_REWARD = 1800


def oracle_case(goal, rounds, initial, round_times):
    experience = list(initial)
    winner = None
    for index, value in enumerate(experience):
        if value >= goal:
            winner = (index + 1, 0)
            break
    if winner is not None:
        return winner, experience
    for round_number, times in enumerate(round_times[:rounds], start=1):
        chosen = []
        other = []
        for team in range(3):
            lower = team * 2
            higher = team * 2 + 1
            if times[lower] <= times[higher]:
                chosen.append(lower)
                other.append(higher)
            else:
                chosen.append(higher)
                other.append(lower)
        groups = [chosen, other]
        schedules = []
        for group in groups:
            start = max(times[player] for player in group)
            stun_count = (ROUND_SECONDS - start) // STUN_SECONDS
            leftover = ROUND_SECONDS - start - STUN_SECONDS * stun_count
            schedules.append((start, stun_count, leftover))
        for second in range(1, ROUND_SECONDS + 1):
            crossed = []
            for group_index, group in enumerate(groups):
                start, stun_count, leftover = schedules[group_index]
                reward = 0
                if start < second <= start + STUN_SECONDS * stun_count and \
                        (second - start) % STUN_SECONDS == 0:
                    reward = STUN_REWARD
                elif second == ROUND_SECONDS and leftover >= 2:
                    reward = POISON_REWARD
                if reward:
                    for player in group:
                        experience[player] += reward
            for index, value in enumerate(experience):
                if value >= goal:
                    crossed.append(index)
            if crossed:
                winner = (min(crossed) + 1, round_number)
                break
        if winner is not None:
            break
    return winner, experience


def oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    lines = []
    while position + 1 < len(tokens):
        goal = tokens[position]
        rounds = tokens[position + 1]
        position += 2
        if goal == 0 and rounds == 0:
            break
        initial = tokens[position:position + 6]
        position += 6
        round_times = []
        for _ in range(rounds):
            round_times.append(tokens[position:position + 6])
            position += 6
        winner, experience = oracle_case(goal, rounds, initial, round_times)
        if winner is None:
            lines.append("-1 " + " ".join(str(value) for value in experience))
        else:
            lines.append(f"{winner[0]} {winner[1]}")
    return "\n".join(lines) + "\n" if lines else ""


def rendered(cases):
    pieces = []
    for goal, rounds, initial, round_times in cases:
        pieces.append(f"{goal} {rounds}\n")
        pieces.append(" ".join(str(value) for value in initial) + "\n")
        for times in round_times:
            pieces.append(" ".join(str(value) for value in times) + "\n")
    pieces.append("0 0\n")
    return "".join(pieces)


SAMPLE = """10000 1
1000 12345 50000 9000 100 1
30 10 20 20 10 30
650000 1
100 200 300 400 500 600
20 10 30 20 20 30
0 0
"""
SAMPLE_OUT = """2 0
-1 9100 11300 9300 11500 11600 9600
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1 1\n1 0 0 0 0 0\n1 2 3 4 5 6\n0 0\n") == "1 0\n"
assert oracle("301 1\n0 0 0 0 0 0\n1 2 3 4 5 6\n0 0\n") == "1 1\n"
assert oracle("1800 1\n0 0 0 0 0 0\n239 239 239 239 239 239\n0 0\n") == "-1 0 0 0 0 0 0\n"
assert oracle("1800 1\n0 0 0 0 0 0\n238 238 238 238 238 238\n0 0\n") == "1 1\n"

suite = Suite("STUN", oracle, ROOT, level=2,
              max_input_bytes=125000, max_output_bytes=60000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    rendered([(1, 1, [1, 0, 0, 0, 0, 0], [[1, 2, 3, 4, 5, 6]])]),
    rendered([(301, 1, [0, 0, 0, 0, 0, 0], [[1, 2, 3, 4, 5, 6]])]),
    rendered([(1800, 1, [0, 0, 0, 0, 0, 0], [[239, 239, 239, 239, 239, 239]])]),
    rendered([(1799, 1, [0, 0, 0, 0, 0, 0], [[238, 238, 238, 238, 238, 238]])]),
    rendered([(650000, 1, [0, 0, 0, 0, 0, 0], [[1, 1, 1, 1, 1, 1]])]),
    rendered([(1, 1, [0, 1, 0, 0, 0, 0], [[1, 2, 3, 4, 5, 6]])]),
    rendered([(650000, 1, [0, 0, 0, 0, 0, 0], [[239, 1, 239, 1, 239, 1]])]),
    rendered([(1200, 1, [0, 0, 0, 0, 0, 0], [[1, 1, 1, 1, 1, 1]])]),
])

suite.add_many("03_boundary", [
    rendered([(1, 1, [1, 1, 1, 1, 1, 1], [[239] * 6])]),
    rendered([(MAX_GOAL, 1, [MAX_GOAL, 0, 0, 0, 0, 0], [[1] * 6])]),
    rendered([(MAX_GOAL, MAX_ROUNDS, [0] * 6, [[239] * 6] * MAX_ROUNDS)]),
    rendered([(MAX_GOAL, MAX_ROUNDS, [0] * 6, [[1] * 6] * MAX_ROUNDS)]),
    rendered([(MAX_GOAL, 1, [0] * 6, [[1, 239, 1, 239, 1, 239]])]),
    rendered([(MAX_GOAL, 1, [0] * 6, [[239, 1, 239, 1, 239, 2]])]),
    rendered([(1, MAX_ROUNDS, [0] * 6, [[1] * 6] * MAX_ROUNDS)]),
])

suite.add_many("04_structured", [
    rendered([(650000, 5, [0] * 6, [[10, 10, 10, 10, 10, 10]] * 5)]),
    rendered([(650000, 5, [0] * 6, [[1, 2, 3, 4, 5, 6]] * 5)]),
    rendered([(650000, 5, [0] * 6, [[6, 5, 4, 3, 2, 1]] * 5)]),
    rendered([(650000, 5, [0] * 6, [[1, 239, 2, 238, 3, 237]] * 5)]),
    rendered([(650000, 5, [0] * 6, [[239, 239, 1, 1, 239, 239]] * 5)]),
    rendered([(650000, 5, [0] * 6, [[10, 20, 30, 40, 50, 60]] * 5)]),
    rendered([(650000, 5, [0] * 6, [[60, 50, 40, 30, 20, 10]] * 5)]),
    rendered([(650000, 5, [0] * 6, [[5, 5, 5, 5, 5, 5]] * 5)]),
])

suite.add_many("05_adversarial", [
    rendered([(650000, 20, [0] * 6, [[239] * 6] * 20)]),
    rendered([(650000, 20, [0] * 6, [[1] * 6] * 20)]),
    rendered([(650000, 20, [0] * 6, [[238, 239, 238, 239, 238, 239]] * 20)]),
    rendered([(650000, 20, [0] * 6, [[1, 2, 3, 4, 5, 6]] * 20)]),
    rendered([(650000, 20, [0] * 6, [[239, 238, 237, 236, 235, 234]] * 20)]),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        goal = rng.choice([300, 600, 1200, 3000, 10000, 50000, MAX_GOAL])
        rounds = rng.randint(1, 10)
        initial = [rng.randint(0, min(goal, 20000)) for _ in range(6)]
        times = [[rng.randint(1, MAX_ARRIVAL) for _ in range(6)]
                 for _ in range(rounds)]
        cases.append((goal, rounds, initial, times))
    return rendered(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_cases():
    for goal in (300, 301, 600, 1800):
        for times in ((1, 1, 1, 1, 1, 1),
                      (1, 1, 1, 239, 239, 239),
                      (239, 239, 239, 1, 1, 1),
                      (238, 238, 238, 238, 238, 238)):
            yield (f"g{goal}_" + ''.join(str(value) for value in times),
                   rendered([(goal, 1, [0] * 6, [list(times)])]))


suite.exhaustive_cases(exhaustive_cases)

max_cases = []
for index in range(5):
    times = [[1 + (index * 7919 + row * 104729 + column * 31) % MAX_ARRIVAL
              for column in range(6)] for row in range(MAX_ROUNDS)]
    max_cases.append((MAX_GOAL, MAX_ROUNDS, [0] * 6, times))
suite.add("08_max_input", "five_thousand_rounds", rendered(max_cases))

output_cases = []
for index in range(1700):
    times = [[1 + (index * 37 + column * 53) % MAX_ARRIVAL for column in range(6)]]
    output_cases.append((MAX_GOAL, 1, [0] * 6, times))
suite.add("09_max_output", "seventeen_hundred_answers", rendered(output_cases))

suite.add_many("10_format", [
    "10000 1\r\n1000 12345 50000 9000 100 1\r\n30 10 20 20 10 30\r\n0 0\r\n",
    "10000 1\n 1000 12345 50000 9000 100 1 \n30 10 20 20 10 30\n0 0\n",
    "10000\t1\n1000\t12345\t50000\t9000\t100\t1\n30\t10\t20\t20\t10\t30\n0 0\n",
    "\n10000 1\n\n1000 12345 50000 9000 100 1\n\n30 10 20 20 10 30\n\n0 0\n\n",
])

suite.add_many("11_state", [
    rendered([(650000, 3, [0] * 6, [[10, 10, 10, 10, 10, 10]] * 3)] * 3),
    rendered([(300, 1, [0] * 6, [[1, 2, 3, 4, 5, 6]])] * 10),
    rendered([(650000, 3, [0] * 6, [[1, 2, 3, 4, 5, 6]])] * 3),
    rendered([(1800, 1, [0] * 6, [[238] * 6])] * 10),
])

suite.add_many("12_numeric", [
    rendered([(MAX_GOAL, 1, [MAX_GOAL - 1] * 6, [[1] * 6])]),
    rendered([(MAX_GOAL - 1, 1, [0] * 6, [[1] * 6])]),
    rendered([(MAX_GOAL - 1, 1, [0] * 6, [[239] * 6])]),
    rendered([(MAX_GOAL, 10, [0] * 6, [[1] * 6] * 10)]),
    rendered([(MAX_GOAL, 10, [0] * 6, [[238] * 6] * 10)]),
])

long_cases = []
for index in range(10):
    times = [[1 + (index * 31 + row * 59 + column * 17) % MAX_ARRIVAL
              for column in range(6)] for row in range(MAX_ROUNDS)]
    long_cases.append((MAX_GOAL, MAX_ROUNDS, [0] * 6, times))
suite.add("13_long_run", "ten_thousand_rounds", rendered(long_cases))

extreme_cases = []
for index in range(10):
    times = [[1] * 6] * MAX_ROUNDS
    extreme_cases.append((MAX_GOAL, MAX_ROUNDS,
                          [index * 1000] * 6, times))
suite.add("14_extreme", "max_goal_rounds_and_times",
          rendered(extreme_cases))

suite.add("15_envelope", "no_final_newline",
          "10000 1\n1000 12345 50000 9000 100 1\n30 10 20 20 10 30\n0 0", raw=True)
suite.add("15_envelope", "tabs",
          "650000\t1\n100\t200\t300\t400\t500\t600\n20\t10\t30\t20\t20\t30\n0 0\n", raw=True)
suite.add("15_envelope", "crlf",
          "650000 1\r\n100 200 300 400 500 600\r\n20 10 30 20 20 30\r\n0 0\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0650000 0001\n0100 0200 0300 0400 0500 0600\n20 10 30 20 20 30\n0000 0000\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n650000 1\n\n100 200 300 400 500 600\n\n20 10 30 20 20 30\n\n0 0\n\n", raw=True)

suite.skip("16_recursion", "Rounds are simulated with fixed six-player arrays and a short event list; the statement defines no recursive depth.")
suite.skip("17_memory", "Every array is a fixed six players or at most eighty events; the statement caps all storage at those constants.")
suite.skip("18_precision", "Every experience value, reward and second is an integer; the statement has no floating-point quantity.")
suite.skip("19_collision", "Players are indexed directly in six-element arrays; the statement has no hash container or key family.")
suite.skip("20_heuristic_trap", "The event ordering and the lowest-identifier tie rule fix every award exactly; the statement offers no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
