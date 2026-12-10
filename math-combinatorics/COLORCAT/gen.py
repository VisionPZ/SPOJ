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

COLOR_CODE = {"W": 0, "R": 1, "G": 2}
COLOR_LETTER = "WRG"
PAIR_COLOR = [0] * 9
for left in range(3):
    for right in range(3):
        PAIR_COLOR[left * 3 + right] = (3 - (left + right) % 3) % 3


def apply_steps(colors, steps):
    values = [COLOR_CODE[symbol] for symbol in colors]
    count = len(values)
    for _ in range(steps):
        carried = values[0]
        for index in range(count - 1):
            new_color = PAIR_COLOR[carried * 3 + values[index + 1]]
            values[index] = new_color
            carried = new_color
        closing = PAIR_COLOR[carried * 3 + values[0]]
        values[count - 1] = closing
        values[0] = closing
    return "".join(COLOR_LETTER[value] for value in values)


def oracle(text):
    tokens = text.split()
    cat_count = int(tokens[0])
    step_count = int(tokens[1])
    colors = "".join(tokens[2:])[:cat_count]
    return apply_steps(colors, step_count) + "\n"


def case_text(cat_count, step_count, colors):
    return f"{cat_count} {step_count}\n{colors}\n"


def random_colors(rng, cat_count):
    return "".join(rng.choice("WRG") for _ in range(cat_count))


def fixed_pattern(cat_count):
    return "WRW" + "GRW" * (cat_count // 3 - 1)


assert oracle("3 1\nGRR\n") == "RGR\n"
assert oracle("5 4\nWRWRW\n") == "GGGWG\n"
assert oracle("1 30000\nG\n") == "G\n"
assert oracle("2 1\nWR\n") == "GG\n"
assert oracle("4 2\nRGRG\n") == "GRRG\n"
assert apply_steps("WRWGRW", 1) == "WRWGRW"
assert apply_steps("WGW", 1) == "WGW"


def exhaustive_small():
    for value in range(81):
        digits = []
        current = value
        for _ in range(4):
            digits.append("WRG"[current % 3])
            current //= 3
        yield f"n4k1_{value:02d}", case_text(4, 1, "".join(digits))
    for value in range(9):
        digits = []
        current = value
        for _ in range(2):
            digits.append("WRG"[current % 3])
            current //= 3
        yield f"n2k3_{value}", case_text(2, 3, "".join(digits))


def random_block(rng, per_seed):
    cat_count = rng.randint(8, min(60, per_seed))
    step_count = rng.randint(1, 80)
    return case_text(cat_count, step_count, random_colors(rng, cat_count))


suite = Suite("COLORCAT", oracle, ROOT, level=2,
              max_input_bytes=20013, max_output_bytes=20001)
suite.sample("3 1\nGRR\n")
suite.add("01_sample", "sample2", "5 4\nWRWRW\n")

suite.add_many("02_tiny", [
    "1 1\nW\n",
    "1 30000\nR\n",
    "1 29999\nG\n",
    "2 1\nWR\n",
    "2 1\nRG\n",
    "2 2\nWG\n",
    "3 1\nWWW\n",
    "3 2\nWRG\n",
])

suite.add_many("03_boundary", [
    case_text(20000, 1, "WRG" * 6666 + "WR"),
    case_text(20000, 2, "G" * 10000 + "R" * 10000),
    case_text(19999, 1, "RG" * 9999 + "R"),
    case_text(3, 30000, "WRG"),
    case_text(4, 29999, "WRGW"),
    case_text(2, 30000, "GR"),
    case_text(5, 29999, "WRGWR"),
])

suite.add_many("04_structured", [
    case_text(1000, 100, "W" * 1000),
    case_text(1000, 99, "RW" * 500),
    case_text(999, 100, "R" * 500 + "W" * 499),
    case_text(600, 60, "WRG" * 200),
    case_text(800, 50, "W" * 400 + "R" * 400),
    case_text(1000, 1, "W" * 250 + "R" * 250 + "G" * 250 + "W" * 250),
    case_text(1200, 7, "W" * 600 + "R" + "W" * 599),
])

held = fixed_pattern(19998)
suite.add("05_adversarial", "fixed_max", case_text(19998, 30000, held), expected=held + "\n")
rng_adversarial = random.Random(20261203)
suite.add("05_adversarial", "random_max", case_text(20000, 3000, random_colors(rng_adversarial, 20000)))

suite.random_cases(random_block, seeds=32, per_seed=60)

suite.exhaustive_cases(exhaustive_small)

suite.add("08_max_input", "all_white", case_text(20000, 30000, "W" * 20000), expected="W" * 20000 + "\n")
suite.add("09_max_output", "all_green", case_text(20000, 30000, "G" * 20000), expected="G" * 20000 + "\n")

suite.add_many("10_format", [
    "4 3\r\nWRGW\r\n",
    "4 3\nWRGW",
    "5 2 \nWRGWR\n\n",
])

suite.add_many("11_state", [
    case_text(300, 5, "WRG" * 100),
    case_text(300, 6, "WRG" * 100),
    case_text(300, 7, "WRG" * 100),
    case_text(301, 5, "WRG" * 100 + "W"),
    case_text(300, 5, "GRW" * 100),
    case_text(240, 8, "WWRRGG" * 40),
])

suite.add_many("12_numeric", [
    case_text(20000, 3, "WRG" * 6666 + "WR"),
    case_text(19999, 2, "G" * 10000 + "R" * 9999),
    case_text(5, 30000, "WRGWR"),
    case_text(7, 29999, "WRGWRGW"),
    case_text(20000, 4, "RG" * 10000),
])

long_rng = random.Random(880001)
suite.add("13_long_run", "random_walk",
          case_text(20000, 29999, random_colors(long_rng, 20000)))
extreme_rng = random.Random(880002)
suite.add("14_extreme", "random_full",
          case_text(20000, 30000, random_colors(extreme_rng, 20000)))
suite.add("15_envelope", "no_newline", "00003 00001\nGRR", raw=True)
suite.add("15_envelope", "tabs", "3\t1\nG\tR\tR\n", raw=True)
suite.add("15_envelope", "crlf", "3 1\r\nGRR\r\n", raw=True)
suite.add("17_memory", "wide_state",
          case_text(20000, 1, "WGR" * 6666 + "WG"))
suite.skip("16_recursion", "The statement updates a flat ring of cats; the solution uses an explicit array loop and no recursion.")
suite.skip("18_precision", "The statement maps colors to integers modulo three; it has no floating-point values.")
suite.skip("19_collision", "The statement supplies no hash keys or table size an adversary can choose.")
suite.skip("20_heuristic_trap", "The statement's pair rule is deterministic; no greedy or approximate choice exists to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
