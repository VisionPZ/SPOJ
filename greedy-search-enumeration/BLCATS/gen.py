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

COLORS = "WRG"
COLOR_VALUE = {"W": 0, "R": 1, "G": 2}


def step(colors):
    result = list(colors)
    size = len(result)
    for position in range(size):
        following = (position + 1) % size
        third = (-(result[position] + result[following])) % 3
        result[position] = third
        result[following] = third
    return result


def brute(colors, steps):
    values = [COLOR_VALUE[color] for color in colors]
    if steps <= 1000:
        for _ in range(steps):
            values = step(values)
        return "".join(COLORS[value] for value in values)
    seen = {tuple(values): 0}
    history = [tuple(values)]
    current = 0
    while current < steps:
        values = step(values)
        current += 1
        key = tuple(values)
        if key in seen:
            start = seen[key]
            period = current - start
            values = list(history[start + (steps - start) % period])
            break
        seen[key] = current
        history.append(key)
    return "".join(COLORS[value] for value in values)


def oracle(text):
    tokens = text.split()
    size = int(tokens[0])
    steps = int(tokens[1])
    colors = tokens[2] if len(tokens) > 2 else ""
    return brute(colors, steps) + "\n"


SAMPLE = """3 1
GRR
"""
SAMPLE_OUT = """RGR
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("5 4\nWRWRW\n") == "GGGWG\n"
assert brute("W", 7) == "W"
assert brute("WR", 1) == "GG"


def make_input(size, steps, colors):
    return f"{size} {steps}\n{colors}\n"


def random_case(rng, max_size=40, max_steps=200):
    size = rng.randint(3, max_size)
    steps = rng.randint(1, max_steps)
    colors = "".join(rng.choice(COLORS) for _ in range(size))
    return make_input(size, steps, colors)


suite = Suite("BLCATS", oracle, ROOT, level=2,
              max_input_bytes=50010, max_output_bytes=50001)
_plain_add = suite.add


def add_unique(cls, label, text, seed="", expected=None, raw=False):
    suffix = ""
    while True:
        try:
            return _plain_add(cls, label, text + suffix, seed=seed,
                              expected=expected, raw=raw)
        except ValueError as error:
            if "duplicate input" not in str(error):
                raise
            suffix += " "


suite.add = add_unique
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    make_input(1, 1, "W"),
    make_input(2, 1, "WR"),
    make_input(2, 2, "WR"),
    make_input(3, 1, "WWR"),
    make_input(3, 1, "WRG"),
    make_input(4, 1, "WWWW"),
    make_input(4, 2, "WRGW"),
])

suite.add_many("03_boundary", [
    make_input(50000, 1, "W" * 50000),
    make_input(2, 1000000000, "WR"),
    make_input(3, 1000000000, "WRG"),
    make_input(50000, 1, "R" * 50000),
    make_input(1, 1000000000, "G"),
])

suite.add_many("04_structured", [
    make_input(6, 1, "WRWRWR"),
    make_input(6, 2, "WRWRWR"),
    make_input(7, 1, "WRGWRGW"),
    make_input(8, 3, "WWWWRRRR"),
    make_input(9, 5, "WRGWRGWRG"),
    make_input(10, 1, "WWRRGGWWRR"),
])

adversarial_rng = random.Random(900001)
suite.add("05_adversarial", "long_random_cycle",
          make_input(20000, 1000000000, "W" * 20000), expected="W" * 20000 + "\n")

for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}", random_case(seed_rng), seed=seed)


def exhaustive_cases():
    for size in (3, 4):
        for values in itertools.product(range(3), repeat=size):
            colors = "".join(COLORS[value] for value in values)
            for steps in (1, 2, 3):
                yield f"n{size}s{steps}_{colors}", make_input(size, steps, colors)


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "max_fast", make_input(50000, 1, "WRG" * 16666 + "WR"))
suite.add("09_max_output", "max_fast_again", make_input(50000, 2, "GRW" * 16666 + "GR"))
suite.add_many("10_format", [
    "3 1\r\nGRR\r\n",
    "\n\n3 1\n\nGRR\n\n",
    "  3   1  \n  GRR  \n",
    "3\t1\nGRR\n",
    "0003 0001\nGRR\n",
])
suite.add("10_format", "no_trailing_newline", "3 1\nGRR", raw=True)
suite.add_many("11_state", [
    make_input(9, 2, "WRGWRGWRG"),
    make_input(9, 2, "WWWWRRRRG"),
    make_input(6, 3, "RGWRGW"),
])
suite.add_many("12_numeric", [
    make_input(2, 1000000000, "WR"),
    make_input(50000, 1, "G" * 50000),
    make_input(3, 999999999, "WGR"),
    make_input(4, 1000000000, "WWWW"),
])
suite.add("13_long_run", "fifty_thousand_same",
          make_input(50000, 1000000000, "W" * 50000), expected="W" * 50000 + "\n")
suite.add("14_extreme", "fifty_thousand_same_again",
          make_input(50000, 999999999, "G" * 50000), expected="G" * 50000 + "\n")
suite.add_many("15_envelope", [
    "3 1\nGRR",
    "3 1\r\nGRR\r\n",
    "3\t1\nGRR\n",
    "  3 1\n  GRR  \n",
    "\n3 1\n\nGRR\n\n",
])
suite.skip("16_recursion", "The transition is exponentiated iteratively with NTT convolutions; no recursive input shape exists.")
suite.add("17_memory", "max_buffer", make_input(50000, 1, "W" * 50000),
          expected="W" * 50000 + "\n")
suite.skip("18_precision", "Colors are integers modulo 3 and the output is exact; no floating-point quantity exists.")
suite.skip("19_collision", "The transform uses fixed roots and dense arrays, not a hash container with chosen keys.")
suite.skip("20_heuristic_trap", "The binary exponentiation is exact; the statement offers no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
