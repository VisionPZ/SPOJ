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

SAMPLE = """1
ITA URU 2 0
ITA IRE 1 0
ITA ARG 3 4
YUG ARG 2 3
GER CZE 1 0
ENG GER 3 4
ITA ENG 2 1
CAM COL 2 1
ENG CAM 3 2
ENG BEL 1 0
GER ARG 1 0
CZE CRC 4 1
NET GER 1 2
BRZ ARG 0 1
SPA YUG 1 2
ROM IRE 4 5
"""

NAMES = [f"{letter}{letter}{letter}" for letter in "ABCDEFGHIJKLMNOP"]


def build(rule, names=NAMES):
    matches = []
    order = list(names)
    semi_losers = []
    for round_index in range(4):
        following = []
        for index in range(0, len(order), 2):
            first = order[index]
            second = order[index + 1]
            first_goals, second_goals = rule(first, second)
            assert first_goals != second_goals
            matches.append((first, second, first_goals, second_goals))
            if first_goals > second_goals:
                following.append(first)
                loser = second
            else:
                following.append(second)
                loser = first
            if round_index == 2:
                semi_losers.append(loser)
        order = following
    first, second = semi_losers
    first_goals, second_goals = rule(first, second)
    assert first_goals != second_goals
    matches.append((first, second, first_goals, second_goals))
    return matches


def document(cases, rng, shuffle=True):
    lines = [str(len(cases))]
    for matches in cases:
        entries = [f"{first} {second} {first_goals} {second_goals}"
                   for first, second, first_goals, second_goals in matches]
        if shuffle:
            rng.shuffle(entries)
        lines.extend(entries)
    return "\n".join(lines) + "\n"


def doc(cases, seed, shuffle=True):
    return document(cases, random.Random(seed), shuffle)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    output = []
    for _ in range(case_count):
        wins = {}
        order = []
        for _ in range(16):
            first = tokens[position]
            second = tokens[position + 1]
            first_goals = int(tokens[position + 2])
            second_goals = int(tokens[position + 3])
            position += 4
            winner = first if first_goals > second_goals else second
            if winner not in wins:
                wins[winner] = 0
                order.append(winner)
            wins[winner] += 1
        champions = [team for team in order if wins[team] == 4]
        assert len(champions) == 1, champions
        output.append(champions[0])
    return "\n".join(output) + "\n"


assert oracle(SAMPLE) == "GER\n"


def chalk(first_goals, second_goals):
    return build(lambda first, second: (first_goals, second_goals))


PLAIN = chalk(1, 0)
UPSET = chalk(0, 1)
MAX_WIDTH = chalk(10, 9)

MAX_INPUT = doc([MAX_WIDTH] * 100, 1)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = doc([PLAIN] * 100, 2)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)


def trap():
    matches = chalk(1, 0)
    champion = matches[14][0]
    runner_up = matches[14][1]
    matches[14] = (champion, runner_up, 1, 0)
    third = matches[15][0]
    fourth = matches[15][1]
    matches[15] = (third, fourth, 10, 9)
    boosted = 0
    for index in range(14):
        first, second, first_goals, second_goals = matches[index]
        winner = first if first_goals > second_goals else second
        if winner == runner_up:
            if first_goals > second_goals:
                matches[index] = (first, second, 10, 9)
            else:
                matches[index] = (first, second, 9, 10)
            boosted += 1
    assert boosted == 3
    return matches


def random_names(rng):
    names = set()
    while len(names) < 16:
        names.add("".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
                         for _ in range(3)))
    return sorted(names)


def random_matches(rng):
    names = random_names(rng)

    def rule(first, second):
        low = rng.randint(0, 9)
        high = rng.randint(low + 1, 10)
        return (high, low) if rng.random() < 0.5 else (low, high)

    return build(rule, names)


def exhaustive_blocks():
    base = chalk(1, 0)
    cases = []
    for first_goals in range(0, 11):
        for second_goals in range(0, 11):
            if first_goals == second_goals:
                continue
            matches = list(base)
            first, second = matches[14][0], matches[14][1]
            matches[14] = (first, second, first_goals, second_goals)
            cases.append(matches)
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", doc(cases[index:index + 10],
                                  100 + index)


def spaced(text):
    return "".join("  " + line.replace(" ", "   ") + "  \n"
                   for line in text.splitlines())


def blank_lines(text):
    return text.replace("\n", "\n\n")


def trailing(text):
    return "".join(line + " \t\n" for line in text.splitlines())


def tabbed(text):
    return text.replace(" ", "\t")


def zero_padded(text):
    lines = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 4:
            lines.append(f"{parts[0]} {parts[1]} 0{parts[2]} 0{parts[3]}")
        else:
            lines.append(line)
    return "\n".join(lines) + "\n"


suite = Suite("SBETS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    doc([PLAIN], 3),
    doc([UPSET], 4),
    doc([PLAIN, UPSET], 5),
])

suite.add_many("03_boundary", [
    doc([MAX_WIDTH], 6),
    doc([chalk(0, 10)], 7),
    doc([chalk(10, 0)], 8),
])

suite.add_many("04_structured", [
    doc([PLAIN], 9, shuffle=False),
    doc([list(reversed(PLAIN))], 10, shuffle=False),
    doc([chalk(5, 4)], 11),
])

suite.add_many("05_adversarial", [
    doc([trap()], 12),
    doc([chalk(10, 9), PLAIN], 13),
    doc([UPSET, MAX_WIDTH], 14),
])

suite.random_cases(lambda rng, count: document(
    [random_matches(rng) for _ in range(count)], rng), seeds=32, per_seed=2)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "hundred_max_width", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_plain", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)

format_base = doc([PLAIN], 15)
suite.add_many("10_format", [
    spaced(format_base),
    blank_lines(format_base),
    trailing(format_base),
])

suite.add_many("11_state", [
    doc([PLAIN, PLAIN], 16),
    doc([PLAIN, UPSET], 17),
])

suite.add_many("12_numeric", [
    doc([MAX_WIDTH], 18),
    doc([chalk(0, 10)], 19),
    doc([chalk(10, 0)], 20),
])

suite.add("13_long_run", "hundred_shuffled_max_width",
          doc([MAX_WIDTH] * 100, 21))

extreme_names = [f"{letter}{letter}{letter}" for letter in "ZYXWVUTSRQPONMLK"]
suite.add("14_extreme", "combined_maxima",
          doc([build(lambda first, second: (10, 9), extreme_names)] * 100, 22))

suite.add("15_envelope", "no_final_newline", doc([PLAIN], 23).rstrip("\n"),
          raw=True)
suite.add("15_envelope", "crlf", doc([PLAIN], 24).replace("\n", "\r\n"),
          raw=True)
suite.add("15_envelope", "tabs", tabbed(doc([PLAIN], 25)))
suite.add("15_envelope", "leading_zeros", zero_padded(doc([PLAIN], 26)))

suite.skip("16_recursion", "the solution scans sixteen flat matches, no recursion")
suite.skip("17_memory", "the state is sixteen three-letter names and a win counter")
suite.skip("18_precision", "goal counts are small integers, there is no rounding")
suite.skip("19_collision", "team lookup is a linear scan over sixteen names, no hashing")

suite.add("20_heuristic_trap", "highest_scoring_match_winner", doc([trap()], 27))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
