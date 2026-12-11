#!/usr/bin/env python3
import itertools
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n2\nlxh\nhhb\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        cases.append(tokens[position:position + count])
        position += count
    return cases


def minimax(coins):
    original = tuple(coins)

    @lru_cache(maxsize=None)
    def play(state):
        if len(state) == 1:
            return state[0]
        lxh_to_move = (len(original) - len(state)) % 2 == 0
        outcomes = []
        for index in range(len(state) - 1):
            merged = 'H' if state[index] == state[index + 1] else 'L'
            outcomes.append(play(state[:index] + (merged,) + state[index + 2:]))
        if lxh_to_move:
            return 'L' if 'L' in outcomes else 'H'
        return 'H' if 'H' in outcomes else 'L'

    result = play(tuple(coins))
    play.cache_clear()
    return result


def oracle(text):
    lines = []
    for case in parse(text):
        bits = ['L' if name[0] == 'l' else 'H' for name in case]
        if len(case) <= 9:
            winner = minimax(bits)
        else:
            winner = 'L' if bits.count('L') % 2 else 'H'
        lines.append('lxh' if winner == 'L' else 'hhb')
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "lxh\n"

for length in range(1, 10):
    for characters in itertools.product('LH', repeat=length):
        parity = 'L' if characters.count('L') % 2 else 'H'
        assert minimax(characters) == parity, characters


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(case)}\n" + "".join(("lxh" if coin == 'L' else "hhb") + "\n" for coin in case)
        for case in cases)


generator = random.Random(20261210)
MAX_CASES = [[generator.choice('LH') for _ in range(100000)] for _ in range(2)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([['L'] * 99997])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([['L']]),
    document([['H']]),
    document([['L', 'L']]),
    document([['H', 'L']]),
])
suite.add_many("03_boundary", [
    document([['L'] * 100000]),
    document([['H'] * 100000]),
    document([['L'] * 99999]),
])
suite.add_many("04_structured", [
    document([['L', 'H'] * 50000]),
    document([['L'] * 50000 + ['H'] * 50000]),
    document([['H'] * 50000 + ['L'] * 50000]),
])
suite.add_many("05_adversarial", [
    document([['L'] * 99999 + ['H']]),
    document([['H'] + ['L'] * 99999]),
])


def random_block(rng, count):
    cases = []
    for _ in range(3):
        length = rng.randint(1, 40)
        cases.append([rng.choice('LH') for _ in range(length)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 7):
        for characters in itertools.product('LH', repeat=length):
            cases.append(list(characters))
    for index in range(0, len(cases), 20):
        yield f"g{index:03d}", document(cases[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_lxh", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n lxh \n hhb \n",
    "1\r\n2\r\nlxh\r\nhhb\r\n",
])
suite.add_many("11_state", [
    document([['L'], ['L']]),
    document([['L'], ['H'], ['L']]),
])
suite.add("12_numeric", "single_coins", document([['L'], ['H'], ['H']]))
suite.add("13_long_run", "long_alternation", document([['H', 'L'] * 50000]))
suite.add("14_extreme", "combined_maxima", document([['H'] * 99999 + ['L']]))
suite.add("15_envelope", "no_final_newline", "1\n2\nlxh\nhhb", raw=True)
suite.add("15_envelope", "tabs", "1\t2\tlxh\thhb\n")
suite.skip("16_recursion", "the parity pass is iterative")
suite.skip("17_memory", "one parity bit of state")
suite.skip("18_precision", "the only arithmetic is one parity bit, which is exact")
suite.skip("19_collision", "no hashing is used anywhere in this parity pass")
suite.skip("20_heuristic_trap", "the merge is an xor, so no strategy can change the result")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
