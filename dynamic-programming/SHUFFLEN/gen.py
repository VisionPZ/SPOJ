#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "SHUFFLEN"
MAX_SONGS = 75
MAX_DRAWS = 30

SAMPLE = """11
1 0 1 0 1
20 0 26 1 3
10 11 21 0 0
64 0 0 1 23
48 0 0 0 0
42 18 29 6 13
29 19 25 0 0
32 0 0 8 27
75 0 1 0 1
75 0 1 0 0
75 0 0 0 1
"""

SAMPLE_OUTPUT = """Case 1: 1.3333333
Case 2: 3.1143655
Case 3: 1.0000000
Case 4: 39.6303478
Case 5: IMPOSSIBLE
Case 6: 7.1950023
Case 7: 4.7682679
Case 8: 8.1514607
Case 9: 660.4533446
Case 10: 1320.4066892
Case 11: 1320.4066892
"""

_session_cache = {}
_solve_cache = {}


def session_rows(song_count):
    if song_count in _session_cache:
        return _session_cache[song_count]
    rows = [None] * (song_count + 1)
    for rest in range(1, song_count + 1):
        dp = [[0.0] * (rest + 1) for _ in range(song_count + 1)]
        dp[0][0] = 1.0
        for played in range(song_count):
            old_base = song_count - rest - played
            for drawn_new in range(0, min(played, rest) + 1):
                probability = dp[played][drawn_new]
                if probability == 0.0:
                    continue
                new_remain = rest - drawn_new
                old_remain = old_base + drawn_new
                total_weight = new_remain + 2 * old_remain
                if total_weight == 0:
                    continue
                if new_remain > 0:
                    dp[played + 1][drawn_new + 1] += probability * new_remain / total_weight
                if old_remain > 0:
                    dp[played + 1][drawn_new] += probability * 2 * old_remain / total_weight
        rows[rest] = dp
    _session_cache[song_count] = rows
    return rows


def solve(song_count, morning_low, morning_high, night_low, night_high):
    key = (song_count, morning_low, morning_high, night_low, night_high)
    if key in _solve_cache:
        return _solve_cache[key]
    if morning_high == 0 and night_high == 0:
        _solve_cache[key] = None
        return None
    rows = session_rows(song_count)
    expected = [0.0] * (song_count + 1)
    heard = [0.0] * (song_count + 1)
    morning_span = morning_high - morning_low + 1
    night_span = night_high - night_low + 1
    for rest in range(1, song_count + 1):
        row = rows[rest]
        morning_self = 0.0
        for draws in range(morning_low, morning_high + 1):
            morning_self += row[min(draws, song_count)][0]
        morning_self /= morning_span
        night_self = 0.0
        for draws in range(night_low, night_high + 1):
            night_self += row[min(draws, song_count)][0]
        night_self /= night_span
        progress = 0.0
        night_sum = 0.0
        for drawn_new in range(1, rest + 1):
            morning_prob = 0.0
            for draws in range(morning_low, morning_high + 1):
                morning_prob += row[min(draws, song_count)][drawn_new]
            morning_prob /= morning_span
            night_prob = 0.0
            for draws in range(night_low, night_high + 1):
                night_prob += row[min(draws, song_count)][drawn_new]
            night_prob /= night_span
            progress += morning_prob * heard[rest - drawn_new]
            night_sum += night_prob * expected[rest - drawn_new]
        expected[rest] = (1.0 + progress + morning_self * night_sum) / (
            1.0 - morning_self * night_self)
        heard[rest] = night_sum + night_self * expected[rest]
    _solve_cache[key] = expected[song_count]
    return expected[song_count]


def exact_session(song_count, rest, low, high):
    counts = [Fraction(0)] * (rest + 1)
    for draws in range(low, high + 1):
        played_cap = min(draws, song_count)
        dp = [[Fraction(0)] * (rest + 1) for _ in range(played_cap + 1)]
        dp[0][0] = Fraction(1)
        for played in range(played_cap):
            old_base = song_count - rest - played
            for drawn_new in range(0, min(played, rest) + 1):
                probability = dp[played][drawn_new]
                if probability == 0:
                    continue
                new_remain = rest - drawn_new
                old_remain = old_base + drawn_new
                total_weight = new_remain + 2 * old_remain
                if total_weight == 0:
                    continue
                if new_remain > 0:
                    dp[played + 1][drawn_new + 1] += probability * Fraction(
                        new_remain, total_weight)
                if old_remain > 0:
                    dp[played + 1][drawn_new] += probability * Fraction(
                        2 * old_remain, total_weight)
        for drawn_new in range(rest + 1):
            counts[drawn_new] += dp[played_cap][drawn_new]
    span = high - low + 1
    return [count / span for count in counts]


def exact_solve(song_count, morning_low, morning_high, night_low, night_high):
    if morning_high == 0 and night_high == 0:
        return None
    morning = [None] * (song_count + 1)
    night = [None] * (song_count + 1)
    night[0] = [Fraction(1)]
    for rest in range(1, song_count + 1):
        morning[rest] = exact_session(song_count, rest, morning_low, morning_high)
        night[rest] = exact_session(song_count, rest, night_low, night_high)
    expected = [Fraction(0)] * (song_count + 1)
    for rest in range(1, song_count + 1):
        row = [Fraction(0)] * (rest + 1)
        for drawn_morning in range(rest + 1):
            after_morning = rest - drawn_morning
            morning_prob = morning[rest][drawn_morning]
            if morning_prob == 0:
                continue
            for drawn_night in range(after_morning + 1):
                after_night = after_morning - drawn_night
                row[after_night] += morning_prob * night[after_morning][drawn_night]
        known = Fraction(0)
        for earlier in range(rest):
            known += row[earlier] * expected[earlier]
        expected[rest] = (1 + known) / (1 - row[rest])
    return expected[song_count]


def format_value(value):
    scaled = value * 1e7
    rounded = int(scaled + 0.5)
    return f"{rounded // 10000000}.{rounded % 10000000:07d}"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    cursor = 0
    count = int(tokens[cursor])
    cursor += 1
    lines = []
    for index in range(count):
        song_count = int(tokens[cursor])
        morning_low = int(tokens[cursor + 1])
        morning_high = int(tokens[cursor + 2])
        night_low = int(tokens[cursor + 3])
        night_high = int(tokens[cursor + 4])
        cursor += 5
        value = solve(song_count, morning_low, morning_high, night_low, night_high)
        if value is None:
            lines.append(f"Case {index + 1}: IMPOSSIBLE")
        else:
            lines.append(f"Case {index + 1}: {format_value(value)}")
    return "\n".join(lines) + "\n"


def block(cases):
    return str(len(cases)) + "\n" + "".join(
        f"{song} {p1} {q1} {p2} {q2}\n" for song, p1, q1, p2, q2 in cases)


def repeated_block(tuples, count):
    return block([tuples[index % len(tuples)] for index in range(count)])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        song = rng.randint(1, MAX_SONGS)
        morning_low = rng.randint(0, MAX_DRAWS)
        morning_high = rng.randint(morning_low, MAX_DRAWS)
        night_low = rng.randint(0, MAX_DRAWS)
        night_high = rng.randint(night_low, MAX_DRAWS)
        cases.append((song, morning_low, morning_high, night_low, night_high))
    return block(cases)


def exhaustive_blocks():
    cases = []
    for song in range(1, 4):
        for morning_low in range(3):
            for morning_high in range(morning_low, 3):
                for night_low in range(3):
                    for night_high in range(night_low, 3):
                        cases.append((song, morning_low, morning_high,
                                      night_low, night_high))
    for start in range(0, len(cases), 27):
        yield f"c{start:03d}", block(cases[start:start + 27])


def main():
    assert oracle(SAMPLE) == SAMPLE_OUTPUT
    for song in range(1, 6):
        for morning_low in range(3):
            for morning_high in range(morning_low, 4):
                for night_low in range(3):
                    for night_high in range(night_low, 4):
                        exact = exact_solve(song, morning_low, morning_high,
                                            night_low, night_high)
                        fast = solve(song, morning_low, morning_high,
                                     night_low, night_high)
                        if exact is None:
                            assert fast is None
                        else:
                            assert abs(float(exact) - fast) < 1e-9, (
                                song, morning_low, morning_high, night_low,
                                night_high, exact, fast)

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=150000, max_output_bytes=230000)
    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        "1\n1 0 0 0 0\n",
        "1\n1 0 1 0 0\n",
        "1\n1 0 0 0 1\n",
        "2\n1 0 0 0 0\n1 1 1 1 1\n",
        "1\n1 0 30 0 30\n",
    ])

    suite.add_many("03_boundary", [
        "1\n1 30 30 30 30\n",
        "1\n75 30 30 30 30\n",
        "1\n75 0 0 0 0\n",
        "1\n75 0 0 0 1\n",
        "1\n75 0 1 0 0\n",
        "1\n75 0 30 0 30\n",
        "2\n1 0 1 0 1\n75 30 30 30 30\n",
    ])

    suite.add_many("04_structured", [
        "3\n1 0 0 0 0\n2 0 0 0 0\n3 0 0 0 0\n",
        "2\n10 5 5 5 5\n20 5 5 5 5\n",
        "3\n10 0 30 30 30\n10 30 30 0 30\n10 15 15 15 15\n",
        "4\n10 0 1 0 1\n10 0 0 1 1\n10 0 1 0 1\n10 0 0 1 1\n",
        "5\n5 1 1 1 1\n5 1 1 1 1\n6 5 5 5 5\n6 5 5 5 5\n7 30 30 30 30\n",
    ])

    suite.add_many("05_adversarial", [
        repeated_block([(75, 0, 1, 0, 1)], 200),
        repeated_block([(75, 0, 0, 0, 1)], 50),
        repeated_block([(75, 0, 1, 0, 0)], 100),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(exhaustive_blocks)

    suite.add("08_max_input", "full_cases",
              repeated_block([(10, 30, 30, 30, 30), (10, 0, 30, 0, 30),
                              (10, 5, 30, 5, 30), (10, 30, 30, 0, 30),
                              (10, 0, 30, 30, 30)], 10053))
    suite.add("09_max_output", "long_answers",
              repeated_block([(75, 0, 1, 0, 0)], 10053))

    suite.add_many("10_format", [
        " 2 \n 1 0 1 0 1 \n 20 0 26 1 3 \n",
        "2\n1\t0\t1\t0\t1\n20\t0\t26\t1\t3\n",
        "2\r\n1 0 1 0 1\r\n20 0 26 1 3\r\n",
        "\n2\n\n1 0 1 0 1\n\n20 0 26 1 3\n\n",
        "4\n1 0 1 0 1\n1 0 1 0 1\n20 0 26 1 3\n20 0 26 1 3\n",
    ])

    suite.add_many("11_state", [
        "2\n75 0 1 0 1\n75 0 1 0 1\n",
        "4\n20 0 1 0 1\n40 0 1 0 1\n20 0 1 0 1\n40 0 1 0 1\n",
        repeated_block([(30, 0, 2, 0, 2)], 60),
    ])

    suite.add_many("12_numeric", [
        "3\n75 30 30 30 30\n75 0 0 0 0\n1 0 30 0 30\n",
        "2\n75 0 30 0 30\n75 30 30 0 0\n",
        "2\n75 0 1 0 0\n75 0 0 0 1\n",
        "1\n75 0 0 0 2\n",
    ])

    suite.add("13_long_run", "slow_shape_repeated",
              repeated_block([(75, 0, 1, 0, 1), (75, 0, 1, 0, 0),
                              (75, 0, 0, 1, 1), (75, 0, 1, 1, 1)], 3000))

    suite.add("14_extreme", "combined_maxima",
              repeated_block([(75, 0, 30, 0, 30), (75, 30, 30, 30, 30),
                              (75, 0, 1, 0, 1), (75, 15, 30, 10, 25),
                              (75, 0, 30, 1, 30)], 10053))

    suite.add("15_envelope", "no_trailing_newline",
              "2\n1 0 1 0 1\n20 0 26 1 3", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "2\n01 00 01 00 01\n020 00 026 01 03\n")
    suite.add("15_envelope", "tabs_and_spaces",
              "2\n 1\t0\t1\t0\t1 \n 20\t0 26\t1 3 \n")
    suite.add("15_envelope", "crlf",
              "3\r\n1 0 1 0 1\r\n20 0 26 1 3\r\n75 0 1 0 1\r\n")
    suite.add("15_envelope", "blank_separators",
              "\n\n2\n\n1 0 1 0 1\n\n\n20 0 26 1 3\n\n")

    suite.add_many("18_precision", [
        "3\n75 0 1 0 1\n75 0 1 0 0\n75 0 0 0 1\n",
        "4\n20 3 7 4 9\n35 10 20 5 15\n50 0 25 0 25\n65 20 30 20 30\n",
        "2\n74 0 2 0 2\n75 0 2 0 2\n",
        "1\n75 7 23 11 19\n",
    ])

    suite.skip("16_recursion",
               "the solution iterates over rest counts 1..N; there is no recursive call")
    suite.skip("17_memory",
               "the DP keeps two O(N) float rows and a 31-row session table; N=75 needs under a megabyte")
    suite.skip("19_collision",
               "the solution indexes flat float arrays by arithmetic positions; no hash container is used")
    suite.skip("20_heuristic_trap",
               "the expectation is computed exactly by a linear recurrence; there is no heuristic choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with "
          f"{report['random_seed_count']} seeds, "
          f"in {report['max_input_bytes']}B out {report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
