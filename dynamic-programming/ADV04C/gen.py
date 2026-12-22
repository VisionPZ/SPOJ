#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

import numpy as np
from scipy.special import lambertw

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

E_BASE = math.e
MAX_PRIZE = 10 ** 6
MAX_BRIEFCASES = 16
MAX_SITUATIONS = 100
MAX_INPUT_BYTES = 13235
MAX_OUTPUT_BYTES = 2000

SAMPLE_INPUT = """4
10 20 30 40
4
2 10 20
2 20 30
2 40 10
4 20 30 10 40
"""

SAMPLE_OUTPUT = """14.59 12.66
24.59 22.66
23.76 17.99
22.40 17.08
"""

LEVEL_CACHE = {}


def level_tables(prize_count):
    if prize_count in LEVEL_CACHE:
        return LEVEL_CACHE[prize_count]
    state_count = 1 << prize_count
    masks = np.arange(state_count, dtype=np.int64)
    popcount = np.zeros(state_count, dtype=np.int64)
    for bit in range(prize_count):
        popcount += (masks >> bit) & 1
    lowest_bit = masks & (-masks)
    lowest_index = np.zeros(state_count, dtype=np.int64)
    highest_index = np.zeros(state_count, dtype=np.int64)
    nonzero = masks > 0
    lowest_index[nonzero] = np.log2(lowest_bit[nonzero]).astype(np.int64)
    highest_index[nonzero] = np.floor(np.log2(masks[nonzero])).astype(np.int64)
    by_level = [masks[popcount == size] for size in range(prize_count + 1)]
    LEVEL_CACHE[prize_count] = (by_level, lowest_index, highest_index)
    return LEVEL_CACHE[prize_count]


def solve_values(values):
    prizes = np.sort(np.asarray(values, dtype=np.float64))
    prize_count = prizes.size
    if prize_count == 1:
        return float(prizes[0]), float(prizes[0])
    state_count = 1 << prize_count
    case_value = np.zeros(state_count)
    for index in range(prize_count):
        case_value[1 << index] = prizes[index]
    by_level, lowest_index, highest_index = level_tables(prize_count)
    scale = E_BASE - 1.0
    for size in range(2, prize_count + 1):
        masks = by_level[size]
        parent_sum = np.zeros(masks.size)
        for bit in range(prize_count):
            bit_mask = 1 << bit
            selected = (masks & bit_mask) != 0
            if selected.any():
                parent_sum[selected] += case_value[masks[selected] ^ bit_mask]
        continuation = parent_sum / size
        low = prizes[lowest_index[masks]]
        high = prizes[highest_index[masks]]
        span = high - low
        answer = low.copy()
        spread = span > 0
        if spread.any():
            beta = (high[spread] - continuation[spread]) / span[spread]
            position = lambertw(np.exp(beta)).real - beta
            chance = (np.exp(position) - 1.0) / scale
            offer = low[spread] + position * span[spread]
            answer[spread] = offer * chance + (1.0 - chance) * continuation[spread]
        case_value[masks] = answer
    full = state_count - 1
    continuation = 0.0
    for bit in range(prize_count):
        continuation += case_value[full ^ (1 << bit)]
    continuation /= prize_count
    low = prizes[0]
    high = prizes[-1]
    if high == low:
        return float(case_value[full]), float(low)
    span = high - low
    beta = (high - continuation) / span
    position = float(lambertw(np.exp(beta)).real - beta)
    return float(case_value[full]), float(low + position * span)


def exact_value(values):
    import mpmath as mp

    mp.mp.dps = 50
    from functools import lru_cache

    prizes = tuple(sorted(values))

    @lru_cache(None)
    def value(state):
        if len(state) == 1:
            return mp.mpf(state[0])
        continuation = sum(value(state[:i] + state[i + 1:])
                           for i in range(len(state))) / len(state)
        low, high = state[0], state[-1]
        if high == low:
            return mp.mpf(low)
        span = mp.mpf(high - low)
        beta = (high - continuation) / span
        position = mp.lambertw(mp.e ** beta).real - beta
        offer = low + position * span
        chance = (mp.e ** position - 1) / (mp.e - 1)
        return offer * chance + (1 - chance) * continuation

    return value(prizes)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    cursor = 0
    briefcase_count = int(tokens[cursor])
    cursor += 1 + briefcase_count
    situation_count = int(tokens[cursor])
    cursor += 1
    lines = []
    for _ in range(situation_count):
        prize_count = int(tokens[cursor])
        cursor += 1
        values = [int(token) for token in tokens[cursor:cursor + prize_count]]
        cursor += prize_count
        expected, deal = solve_values(values)
        lines.append(f"{expected:.2f} {deal:.2f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
for probe in ([10, 20], [1, MAX_PRIZE], [10, 20, 30, 40], [5, 5, 9, 100]):
    fast_expected, _ = solve_values(probe)
    assert abs(fast_expected - float(exact_value(probe))) < 1e-9


def build_input(situations, briefcases=None):
    if briefcases is None:
        briefcases = list(range(1, MAX_BRIEFCASES + 1))
    lines = [str(len(briefcases)),
             " ".join(str(value) for value in briefcases),
             str(len(situations))]
    for situation in situations:
        lines.append(str(len(situation)) + " " +
                     " ".join(str(value) for value in situation))
    return "\n".join(lines) + "\n"


def max_situations(seed, mode):
    rng = random.Random(seed)
    situations = []
    for _ in range(MAX_SITUATIONS):
        if mode == "wide":
            values = rng.sample(range(1, MAX_PRIZE + 1), MAX_BRIEFCASES)
        elif mode == "large":
            values = rng.sample(range(MAX_PRIZE // 2, MAX_PRIZE + 1), MAX_BRIEFCASES)
        elif mode == "extreme":
            values = [1, MAX_PRIZE] + rng.sample(range(2, MAX_PRIZE), 14)
        else:
            values = [MAX_PRIZE] * 6 + rng.sample(range(100000, 999999), 10)
        situations.append(values)
    return build_input(situations)


def random_block(rng, count):
    situations = []
    for _ in range(count):
        prize_count = rng.randint(2, 8)
        ceiling = rng.choice([10, 1000, MAX_PRIZE])
        situations.append([rng.randint(1, ceiling) for _ in range(prize_count)])
    return build_input(situations)


def exhaustive_pairs():
    for first in range(1, 6):
        for second in range(first, 6):
            yield (f"p{first}{second}",
                   build_input([[first, second], [second, first]]))


suite = Suite("ADV04C", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.add("01_sample", "sample", SAMPLE_INPUT, expected=SAMPLE_OUTPUT)
suite.add_many("02_tiny", [
    build_input([[5, 5]], [5, 5]),
    build_input([[1, MAX_PRIZE]], [1, MAX_PRIZE]),
    build_input([[2, 1], [1, 2]], [1, 2]),
    build_input([[3, 1, 2]]),
])
suite.add_many("03_boundary", [
    build_input([list(range(1, MAX_BRIEFCASES + 1))]),
    build_input([[1, MAX_PRIZE]]),
    build_input([[MAX_PRIZE - 1, MAX_PRIZE]]),
    build_input([[1, 2, 3]]),
    build_input([list(range(MAX_BRIEFCASES, 0, -1))]),
])
suite.add_many("04_structured", [
    build_input([list(range(100, 116))]),
    build_input([list(range(115, 99, -1))]),
    build_input([[123] * 16]),
    build_input([[123] * 8 + [124] * 8]),
    build_input([[100, 200] * 8]),
    build_input([[100, 101, 102, 103, 500, 501, 502, 503,
                  900, 901, 902, 903, 998, 999, 1000, 1001]]),
])
suite.add_many("05_adversarial", [
    build_input([[1 << bit for bit in range(16)]]),
    build_input([[1] + [MAX_PRIZE - index for index in range(15)]]),
    build_input([[62500 * index for index in range(1, 17)]]),
    build_input([[index * index + 1 for index in range(1, 17)]]),
    build_input([[MAX_PRIZE] + [MAX_PRIZE // (index + 1) for index in range(15)]]),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_pairs)
suite.add("08_max_input", "mixed", max_situations(808, "mixed"))
suite.add("09_max_output", "large", max_situations(909, "large"))
suite.add("10_format", "blank_lines", "2\n1 2\n2\n2 1 2\n\n2 2 1\n", raw=True)
suite.add("10_format", "spaces", "  2   1 2  1   2 1 2  ", raw=True)
suite.add("10_format", "crlf", "2\r\n3 4\r\n1\r\n2 3 4\r\n", raw=True)
suite.add("10_format", "repeated", "2\n5 6\n3\n2 5 6\n2 5 6\n2 6 5\n", raw=True)
suite.add("10_format", "separators", "\n\n\n2\n7 8\n1\n2 7 8\n\n\n", raw=True)
suite.add_many("11_state", [
    build_input([[7, 11]] * 50),
    build_input([[7, 11]] * 10 + [[3, 5]] * 10),
    build_input([[(index % 97) + 1, (index % 89) + 1] for index in range(50)]),
])
suite.add_many("12_numeric", [
    build_input([[MAX_PRIZE] * 16]),
    build_input([[1] * 16]),
    build_input([[999999, MAX_PRIZE]] * 2),
    build_input([list(range(999984, 1000000))]),
])
suite.add("13_long_run", "wide", max_situations(1313, "wide"))
suite.add("14_extreme", "extreme", max_situations(1414, "extreme"))
suite.add("15_envelope", "no_newline", build_input([[2, 1]])[:-1], raw=True)
suite.add("15_envelope", "tabs", build_input([[3, 4]]).replace(" ", "\t"), raw=True)
suite.add("15_envelope", "crlf", build_input([[5, 6]]).replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "leading_zeros",
          "16\n000001 000002 000003 000004 000005 000006 000007 000008 "
          "000009 000010 000011 000012 000013 000014 000015 000016\n"
          "1\n2 000001 000002\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "2\n1 2\n1\n2 1 2   \n", raw=True)
suite.add("15_envelope", "blank_only", "\n\n2\n\n9 10\n\n1\n\n2\n9 10\n\n", raw=True)
suite.skip("16_recursion",
           "The solution walks subsets iteratively and the statement defines no recursive input shape.")
suite.add("17_memory", "large", max_situations(1717, "large"))
suite.add_many("18_precision", [
    build_input([[999999, MAX_PRIZE], [999998, MAX_PRIZE]]),
    build_input([list(range(999985, 1000001))]),
    build_input([[1, 2], [1, 3], [2, 3], [1, 2, 3]]),
])
suite.skip("19_collision",
           "The solution indexes subsets by an integer bitmask, and the statement has no hash keys.")
suite.add_many("20_heuristic_trap", [
    build_input([[1, MAX_PRIZE], [1, MAX_PRIZE - 1]]),
    build_input([[1, 2, MAX_PRIZE]]),
    build_input([[1] * 8 + [MAX_PRIZE] * 8]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
