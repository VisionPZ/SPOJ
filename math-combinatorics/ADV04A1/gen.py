#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "ADV04A1"
SAMPLE = "1\n5\nBBWWB\nBWBB\nBB\nWWW\nWB\n"
MAX_INPUT_BYTES = 20020103
MAX_OUTPUT_BYTES = 100


def tower_value(text):
    length = len(text)
    leading_run = 1
    while leading_run < length and text[leading_run] == text[0]:
        leading_run += 1
    if leading_run == length:
        return (length if text[0] == "B" else -length), 0
    if text[0] == "B":
        numerator = 1
        exponent = 1
        for index in range(leading_run + 1, length):
            numerator = (numerator << 1) + (1 if text[index] == "B" else -1)
            exponent += 1
        numerator += (leading_run - 1) << exponent
        return numerator, exponent
    numerator = -1
    exponent = 1
    for index in range(leading_run + 1, length):
        numerator = (numerator << 1) - (1 if text[index] == "W" else -1)
        exponent += 1
    numerator -= (leading_run - 1) << exponent
    return numerator, exponent


def total_value(towers):
    total_numerator = 0
    total_exponent = 0
    for tower in towers:
        numerator, exponent = tower_value(tower)
        if exponent > total_exponent:
            total_numerator <<= exponent - total_exponent
            total_exponent = exponent
        else:
            numerator <<= total_exponent - exponent
        total_numerator += numerator
    return total_numerator


def winner(towers):
    return "Win" if total_value(towers) > 0 else "Loss"


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        tower_count = int(tokens[cursor])
        cursor += 1
        towers = tokens[cursor:cursor + tower_count]
        cursor += tower_count
        answers.append(winner(towers))
    return "\n".join(answers) + "\n"


def reference_value(text):
    length = len(text)
    leading_run = 1
    while leading_run < length and text[leading_run] == text[0]:
        leading_run += 1
    if leading_run == length:
        return Fraction(length if text[0] == "B" else -length)
    value = Fraction(0)
    if text[0] == "B":
        value += leading_run - 1
        value += Fraction(1, 2)
        for index in range(leading_run + 1, length):
            exponent = index - leading_run + 1
            value += Fraction(1 if text[index] == "B" else -1, 2 ** exponent)
    else:
        value -= leading_run - 1
        value -= Fraction(1, 2)
        for index in range(leading_run + 1, length):
            exponent = index - leading_run + 1
            value -= Fraction(1 if text[index] == "W" else -1, 2 ** exponent)
    return value


def simplest_between(low, high):
    if low is None and high is None:
        return Fraction(0)
    if low is None:
        candidate = high.numerator // high.denominator
        if Fraction(candidate) == high:
            candidate -= 1
        return Fraction(candidate)
    if high is None:
        candidate = -((-low.numerator) // low.denominator)
        if Fraction(candidate) == low:
            candidate += 1
        return Fraction(candidate)
    if low < 0 < high:
        return Fraction(0)
    scale_bits = 0
    while True:
        scale = 2 ** scale_bits
        shifted_low = low * scale
        candidate = shifted_low.numerator // shifted_low.denominator + 1
        if Fraction(candidate, scale) < high:
            return Fraction(candidate, scale)
        scale_bits += 1


def interval_value(text):
    value = Fraction(0)
    low = None
    high = None
    for color in text:
        if color == "B":
            low = value
        else:
            high = value
        value = simplest_between(low, high)
    return value


def brute_left_wins(towers):
    @lru_cache(maxsize=None)
    def player_to_move_wins(state, turn):
        mover = "B" if turn == 0 else "W"
        for tower_index, tower in enumerate(state):
            for cut in range(len(tower)):
                if tower[cut] != mover:
                    continue
                nxt = state[:tower_index] + (tower[:cut],) + state[tower_index + 1:]
                if not player_to_move_wins(nxt, 1 - turn):
                    return True
        return False

    return player_to_move_wins(tuple(towers), 0)


def all_strings(max_length):
    for length in range(1, max_length + 1):
        for mask in range(1 << length):
            yield "".join("B" if (mask >> index) & 1 else "W" for index in range(length))


def make_input(cases):
    lines = [str(len(cases))]
    for towers in cases:
        lines.append(str(len(towers)))
        lines.extend(towers)
    return "\n".join(lines) + "\n"


def random_towers(rng, count, max_length):
    return ["".join(rng.choice("BW") for _ in range(rng.randint(1, max_length)))
            for _ in range(count)]


def fixed_towers(rng, count, length):
    return ["".join(rng.choice("BW") for _ in range(length)) for _ in range(count)]


def random_block(rng, per_seed):
    cases = []
    for _ in range(rng.randint(1, 3)):
        tower_count = rng.randint(3, max(3, per_seed // 3))
        towers = random_towers(rng, tower_count, rng.choice([8, 32, 128, 500]))
        towers[0] = "".join(rng.choice("BW") for _ in range(rng.randint(4, 8)))
        cases.append(towers)
    return make_input(cases)


def exhaustive_inputs():
    batch_size = 20
    strings = list(all_strings(9))
    for start in range(0, len(strings), batch_size):
        chunk = strings[start:start + batch_size]
        yield f"single{start:04d}", make_input([[text] for text in chunk])
    small = list(all_strings(3))
    pairs = [(first, second) for first in small for second in small]
    for start in range(0, len(pairs), batch_size):
        chunk = pairs[start:start + batch_size]
        yield f"pair{start:04d}", make_input([list(pair) for pair in chunk])


assert oracle(SAMPLE) == "Win\n"
for short_tower in all_strings(10):
    exact = reference_value(short_tower)
    numerator, exponent = tower_value(short_tower)
    assert Fraction(numerator, 1 << exponent) == exact, short_tower
    assert interval_value(short_tower) == exact, short_tower
for short_tower in all_strings(6):
    assert brute_left_wins((short_tower,)) == (reference_value(short_tower) > 0), short_tower
small_strings = list(all_strings(3))
for first in small_strings:
    for second in small_strings:
        expected = reference_value(first) + reference_value(second) > 0
        assert brute_left_wins((first, second)) == expected, (first, second)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES,
              max_total_bytes=128 * 1024 * 1024)

suite.sample(SAMPLE)

suite.add("02_tiny", "single_white", "1\n1\nW\n")
suite.add("02_tiny", "mixed_pair", "1\n1\nBW\n")
suite.add("02_tiny", "reverse_pair", "1\n1\nWB\n")
suite.add("02_tiny", "two_towers", "1\n2\nB\nW\n")
suite.add("02_tiny", "two_whites", "1\n2\nW\nW\n")

suite.add("03_boundary", "min_all", "1\n1\nB\n")
suite.add("03_boundary", "max_length", "1\n1\n" + "B" * 1000 + "\n")
suite.add("03_boundary", "max_towers", make_input([["W"] * 1000]))
suite.add("03_boundary", "max_cases", "20\n" + "1\nBW\n" * 20)
suite.add("03_boundary", "off_by_one_towers", make_input([["BW"] * 999]))

suite.add("04_structured", "all_equal", make_input([["BWB"] * 64]))
suite.add("04_structured", "sorted", make_input([["B" * 8, "B" * 7 + "W", "B" * 4 + "W" * 4, "W" * 8]]))
suite.add("04_structured", "reverse_sorted", make_input([["W" * 8, "W" * 7 + "B", "W" * 4 + "B" * 4, "B" * 8]]))
suite.add("04_structured", "duplicates", make_input([["BW", "BW", "WB", "WB", "BB", "WW"] * 3]))
suite.add("04_structured", "clustered", make_input([["B" * 10 + "W" * 10, "W" * 10 + "B" * 10] * 10]))

suite.add("05_adversarial", "alternating_black_first", make_input([["BW" * 500] * 1000]))
suite.add("05_adversarial", "alternating_white_first", make_input([["WB" * 500] * 1000]))
suite.add("05_adversarial", "deep_black_then_white", "1\n1\n" + "B" + "W" * 999 + "\n")
suite.add("05_adversarial", "deep_white_then_black", "1\n1\n" + "W" + "B" * 999 + "\n")
suite.add("05_adversarial", "half_and_half", make_input([["B" * 500 + "W" * 500] * 1000]))

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_inputs)

rng = random.Random(8080)
suite.add("08_max_input", "nineteen_cases", make_input([fixed_towers(rng, 1000, 1000) for _ in range(19)]))

suite.add("09_max_output", "twenty_losses", make_input([["W"] for _ in range(20)]))

suite.add("10_format", "extra_spaces", " 1 \n 1 \n BW \n")
suite.add("10_format", "tabs", "1\n2\nBW\nWB\n".replace("\n", "\t"))
suite.add("10_format", "carriage_returns", "1\r\n2\r\nBW\r\nWB\r\n")
suite.add("10_format", "blank_lines", "\n1\n\n2\n\nBW\n\nWB\n\n")
suite.add("10_format", "trailing_blank", SAMPLE + "\n")

suite.add("11_state", "same_case_twice", make_input([["BWB"], ["BWB"]]))
suite.add("11_state", "mixed_blocks", make_input([["BWB"], ["WBW"], ["BWB"], ["WBW"]]))
suite.add("11_state", "repeat_many", make_input([["BWBW"] * 100] * 20))

suite.add("12_numeric", "all_black_max", make_input([["B" * 1000] * 1000] * 20))
suite.add("12_numeric", "all_white_max", make_input([["W" * 1000] * 1000] * 20))
suite.add("12_numeric", "exact_zero_integer", make_input([["W", "B"]]))
suite.add("12_numeric", "exact_zero_fraction", make_input([["BW", "WB"]]))
suite.add("12_numeric", "exact_zero_three_quarters", make_input([["BWB", "WBW"]]))
suite.add("12_numeric", "tiny_positive", make_input([["B" + "W" * 999, "B" + "W" * 999]]))

repeat_tower = "BW" * 125
suite.add("13_long_run", "repeated_tower", make_input([[repeat_tower] * 1000] * 20))

rng = random.Random(1414)
suite.add("14_extreme", "combined_maxima", make_input([fixed_towers(rng, 1000, 1000) for _ in range(20)]))

suite.add("15_envelope", "no_trailing_newline", "1\n1\nBW", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n1 \nBW   \n", raw=True)
suite.add("15_envelope", "tabs", "1\t1\tBW\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n1\r\nBW\r\n", raw=True)
suite.add("15_envelope", "blank_only_separators", "\n\n1\n\n1\n\nBW\n\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0001\nBW\n", raw=True)
suite.add("15_envelope", "huge_token", "1\n1\n" + "BW" * 500 + "\n", raw=True)

rng = random.Random(1717)
suite.add("17_memory", "ten_megabytes", make_input([fixed_towers(rng, 1000, 500) for _ in range(20)]))

suite.add("18_precision", "long_cancellation", make_input([["BWB"] * 500 + ["WBW"] * 500]))
suite.add("18_precision", "tiny_then_tiny", make_input([["B" + "W" * 999], ["W" + "B" * 999]]))
suite.add("18_precision", "half_ties", make_input([["BW", "BW", "WB", "WB"]] * 5))

suite.skip("16_recursion",
           "the solution scans each tower with flat loops and never recurses, so depth cannot overflow")
suite.skip("19_collision",
           "the solution indexes fixed integer arrays for B/W strings and uses no hash container")
suite.skip("20_heuristic_trap",
           "the winner follows from the exact numeric game value; no greedy or approximate choice is made")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
