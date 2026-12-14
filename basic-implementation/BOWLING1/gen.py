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

SAMPLE = ("3\n"
          "10 10 10 10 10 10 10 10 10 10 10 10\n"
          "3 5 1 5 7 1 10 1 6 10 6 2 1 2 0 5 8 1\n"
          "9 1 5 0 3 0 8 1 6 4 7 2 7 1 6 3 10 4 4\n")
SAMPLE_OUT = "300\n89\n101\n"


def game_rolls(tokens, pos):
    rolls = []
    for _ in range(9):
        rolls.append(tokens[pos])
        pos += 1
        if rolls[-1] != 10:
            rolls.append(tokens[pos])
            pos += 1
    rolls.append(tokens[pos])
    pos += 1
    if rolls[-1] == 10:
        rolls.append(tokens[pos])
        pos += 1
        rolls.append(tokens[pos])
        pos += 1
    else:
        rolls.append(tokens[pos])
        pos += 1
        if rolls[-2] + rolls[-1] == 10:
            rolls.append(tokens[pos])
            pos += 1
    return rolls, pos


def score_frames(rolls):
    total = 0
    index = 0
    for _ in range(9):
        if rolls[index] == 10:
            total += 10 + rolls[index + 1] + rolls[index + 2]
            index += 1
        elif rolls[index] + rolls[index + 1] == 10:
            total += 10 + rolls[index + 2]
            index += 2
        else:
            total += rolls[index] + rolls[index + 1]
            index += 2
    return total + sum(rolls[index:])


def score_bonus(rolls):
    total = sum(rolls)
    index = 0
    for _ in range(9):
        if rolls[index] == 10:
            total += rolls[index + 1] + rolls[index + 2]
            index += 1
        elif rolls[index] + rolls[index + 1] == 10:
            total += rolls[index + 2]
            index += 2
        else:
            index += 2
    return total


def valid_game(rolls):
    pos = 0
    try:
        for _ in range(9):
            first = rolls[pos]
            pos += 1
            if not 0 <= first <= 10:
                return False
            if first != 10:
                second = rolls[pos]
                pos += 1
                if not 0 <= second <= 10 - first:
                    return False
        first = rolls[pos]
        pos += 1
        if not 0 <= first <= 10:
            return False
        if first == 10:
            bonus1 = rolls[pos]
            pos += 1
            if not 0 <= bonus1 <= 10:
                return False
            if bonus1 == 10:
                bonus2 = rolls[pos]
                pos += 1
                if not 0 <= bonus2 <= 10:
                    return False
            else:
                bonus2 = rolls[pos]
                pos += 1
                if not 0 <= bonus2 <= 10 - bonus1:
                    return False
        else:
            second = rolls[pos]
            pos += 1
            if not 0 <= second <= 10 - first:
                return False
            if first + second == 10:
                bonus = rolls[pos]
                pos += 1
                if not 0 <= bonus <= 10:
                    return False
    except IndexError:
        return False
    return pos == len(rolls)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    pos = 0
    count = tokens[pos]
    pos += 1
    answers = []
    for _ in range(count):
        rolls, pos = game_rolls(tokens, pos)
        answers.append(str(score_frames(rolls)))
    return "\n".join(answers) + "\n"


def document(games):
    for game in games:
        assert valid_game(game), game
        assert score_frames(game) == score_bonus(game), game
    return f"{len(games)}\n" + "".join(
        " ".join(map(str, game)) + "\n" for game in games)


def random_game(rng):
    style = rng.randrange(4)
    rolls = []
    for _ in range(9):
        if style == 0:
            first = rng.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        elif style == 1:
            first = rng.choice([10, 10, 0, 1, 2])
        elif style == 2:
            first = rng.randint(0, 9)
        else:
            first = rng.randint(0, 10)
        rolls.append(first)
        if first != 10:
            rolls.append(rng.randint(0, 10 - first))
    first = rng.randint(0, 10)
    rolls.append(first)
    if first == 10:
        bonus1 = rng.randint(0, 10)
        rolls.append(bonus1)
        if bonus1 == 10:
            rolls.append(rng.randint(0, 10))
        else:
            rolls.append(rng.randint(0, 10 - bonus1))
    else:
        second = rng.randint(0, 10 - first)
        rolls.append(second)
        if first + second == 10:
            rolls.append(rng.randint(0, 10))
    return rolls


assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle(document([[0] * 20])) == "0\n"
assert oracle(document([[10] * 12])) == "300\n"
assert oracle(document([[5, 5] * 10 + [5]])) == "150\n"

MAXIMAL_GAME = [0, 0] * 9 + [10, 10, 10]
MAX_INPUT = document([MAXIMAL_GAME] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[10] * 12] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "300\n" * 1000
assert len(MAX_INPUT.encode("ascii")) == 45005

for trial in range(400):
    rng = random.Random(9100 + trial)
    game = random_game(rng)
    assert valid_game(game), game
    assert score_frames(game) == score_bonus(game), game

suite = Suite("BOWLING1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0, 1] * 10]),
    document([[10] + [0] * 18]),
    document([[5, 5] + [0] * 18]),
    document([[0, 0] * 9 + [10, 0, 0]]),
    document([[0, 0] * 9 + [5, 5, 5]]),
])
suite.add_many("03_boundary", [
    document([[10] * 12]),
    document([[0] * 20]),
    document([[10] * 10 + [9, 1]]),
    document([[9, 1] * 10 + [10]]),
    document([[0] * 18 + [0, 10, 10]]),
    document([[1] * 20]),
])
suite.add_many("04_structured", [
    document([[5, 5] * 10 + [5]]),
    document([[10, 3, 4] * 5]),
    document([[9, 0, 8, 1, 7, 2, 6, 3, 5, 4,
               4, 5, 3, 6, 2, 7, 1, 8, 9, 1, 10]]),
    document([[7, 2] * 10]),
    document([[8, 2] * 10 + [8]]),
])
suite.add_many("05_adversarial", [
    document([[10, 1, 0] + [0] * 16]),
    document([[5, 5, 1] + [0] * 17]),
    document([[0, 0] * 9 + [0, 10, 0]]),
    document([[0, 0] * 3 + [10] + [0, 0] * 6]),
    document([[10, 10, 0, 0] + [0] * 14]),
])

suite.random_cases(lambda rng, count: document(
    [random_game(rng) for _ in range(count)]), seeds=32, per_seed=20)


def final_frames():
    frames = []
    for first in range(10):
        for second in range(10 - first):
            frames.append([first, second])
    for first in range(10):
        for bonus in range(11):
            frames.append([first, 10 - first, bonus])
    for bonus1 in range(10):
        for bonus2 in range(10 - bonus1):
            frames.append([10, bonus1, bonus2])
    for bonus2 in range(11):
        frames.append([10, 10, bonus2])
    return frames


def exhaustive_blocks():
    prefix = [3, 4] * 9
    frames = final_frames()
    for start in range(0, len(frames), 8):
        yield f"f{start:03d}", document(
            [prefix + frame for frame in frames[start:start + 8]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_games", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_strikes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 10 10 10 10 10 10 10 10 10 10 10 10 \n"
    " 3 5 1 5 7 1 10 1 6 10 6 2 1 2 0 5 8 1 \n"
    " 9 1 5 0 3 0 8 1 6 4 7 2 7 1 6 3 10 4 4 \n",
    "2\r\n10 10 10 10 10 10 10 10 10 10 10 10\r\n"
    "0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0\r\n",
    "1\n10\t10\t10\t10\t10\t10\t10\t10\t10\t10\t10\t10\n",
])
suite.add_many("11_state", [
    document([[10] * 12, [0] * 20, [10] * 12, [0] * 20]),
    document([[10] * 12, [0] * 20]),
])
suite.add_many("12_numeric", [
    document([[10] * 12, [9, 1] * 10 + [10], [0] * 20, [10] * 10 + [9, 1]]),
    document([[10] * 6 + [0] * 8]),
])
suite.add("13_long_run", "thousand_spares", document([[5, 5] * 10 + [5]] * 1000))
suite.add("14_extreme", "max_games_with_strike",
          document([MAXIMAL_GAME] * 999 + [[10] * 12]))
suite.add("15_envelope", "no_final_newline",
          "1\n" + " ".join(["10"] * 12), raw=True)
suite.add("15_envelope", "tabs_and_spaces",
          "1\n 10\t10  10 10\t10 10 10 10 10 10 10 10\n")
suite.skip("16_recursion", "a game is a flat sequence of at most 21 rolls, with no recursion or chain")
suite.skip("17_memory", "the state is one 21-slot array and a score, far below the 1536MB limit")
suite.skip("18_precision", "every value is a small integer and a game scores at most 300, so nothing rounds")
suite.skip("19_collision", "scoring uses plain array indexing, with no hash, map or keyed container")
suite.add_many("20_heuristic_trap", [
    document([[10, 10, 10] + [0] * 14]),
    document([[5, 5, 10] + [0] * 16]),
    document([[5, 5] * 10 + [5], [10] * 12]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
