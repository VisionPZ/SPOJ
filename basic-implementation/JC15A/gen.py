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

SAMPLES = [
    "2 10 2 1 L\n",
    "2 10 2 1 R\n",
    "2 10 2 3 L\n",
    "10 2 2 3 L\n",
    "50 50 12 34 R\n",
]


def travel(cp, tp, cbs, ws, wd):
    wind = -ws if wd == "L" else ws
    dx = tp - cp
    if dx == 0:
        return 0.0
    speed = wind + cbs if dx > 0 else cbs - wind
    if speed <= 0:
        return None
    return abs(dx) / speed


def brute(cp, tp, cbs, ws, wd):
    if cp == tp:
        return 0.0
    wind = -ws if wd == "L" else ws
    best = None
    for direction in (-1, 1):
        velocity = wind + direction * cbs
        if velocity == 0:
            continue
        seconds = (tp - cp) / velocity
        if seconds >= 0 and (best is None or seconds < best):
            best = seconds
    return best


for cp in range(0, 101, 10):
    for tp in range(0, 101, 10):
        for cbs in range(0, 101, 10):
            for ws in range(0, 101, 10):
                for wd in ("L", "R"):
                    assert travel(cp, tp, cbs, ws, wd) == brute(cp, tp, cbs, ws, wd)


def line(cp, tp, cbs, ws, wd):
    return f"{cp} {tp} {cbs} {ws} {wd}\n"


def oracle(text):
    tokens = text.split()
    cp, tp, cbs, ws = (int(token) for token in tokens[:4])
    value = travel(cp, tp, cbs, ws, tokens[4])
    return "Impossible\n" if value is None else f"{value:.6f}\n"


CASES = []
SEEN = set()


def case(cls, label, text, seed="", raw=False):
    if text in SEEN:
        raise SystemExit(f"duplicate input for {cls}_{label}")
    SEEN.add(text)
    CASES.append((cls, label, text, seed, raw))


for index, sample in enumerate(SAMPLES):
    case("01_sample", "sample" if index == 0 else f"sample{index}", sample)

case("02_tiny", "same_point", line(50, 50, 0, 0, "L"))
case("02_tiny", "zero_speed", line(0, 5, 0, 0, "L"))
case("02_tiny", "wind_only", line(0, 5, 0, 3, "R"))
case("02_tiny", "wind_only_left", line(5, 0, 0, 3, "L"))
case("02_tiny", "ball_only", line(0, 5, 2, 0, "L"))
case("02_tiny", "same_point_fast", line(50, 50, 100, 100, "R"))
case("02_tiny", "same_point_max", line(100, 100, 0, 100, "L"))
case("02_tiny", "wind_against", line(0, 5, 0, 3, "L"))

case("03_boundary", "max_distance_right", line(0, 100, 100, 100, "R"))
case("03_boundary", "max_distance_left", line(100, 0, 100, 100, "L"))
case("03_boundary", "wind_only_max", line(0, 100, 0, 100, "R"))
case("03_boundary", "wind_only_max_left", line(100, 0, 0, 100, "L"))
case("03_boundary", "cancel_right", line(0, 100, 100, 100, "L"))
case("03_boundary", "cancel_left", line(100, 0, 100, 100, "R"))
case("03_boundary", "ball_max_nowind", line(0, 100, 100, 0, "R"))
case("03_boundary", "one_short", line(0, 99, 100, 0, "R"))
case("03_boundary", "one_short_left", line(1, 100, 99, 0, "L"))
case("03_boundary", "almost_cancel", line(0, 100, 99, 1, "L"))
case("03_boundary", "almost_cancel_left", line(100, 0, 99, 1, "R"))
case("03_boundary", "short_one", line(0, 3, 2, 0, "R"))

case("04_structured", "balanced_cancel", line(0, 100, 50, 50, "L"))
case("04_structured", "balanced_wind", line(0, 100, 50, 50, "R"))
case("04_structured", "balanced_wind_left", line(100, 0, 50, 50, "L"))
case("04_structured", "balanced_cancel_left", line(100, 0, 50, 50, "R"))
case("04_structured", "just_above", line(0, 100, 51, 50, "L"))
case("04_structured", "just_above_left", line(100, 0, 51, 50, "R"))
case("04_structured", "just_below", line(0, 100, 49, 50, "R"))
case("04_structured", "just_below_left", line(100, 0, 49, 50, "L"))
case("04_structured", "cancel_mid", line(25, 75, 1, 1, "L"))
case("04_structured", "cancel_mid_left", line(75, 25, 1, 1, "R"))
case("04_structured", "tiny_right", line(25, 75, 1, 1, "R"))
case("04_structured", "tiny_left", line(75, 25, 1, 1, "L"))

case("05_adversarial", "wind_dominant", line(0, 100, 1, 100, "R"))
case("05_adversarial", "wind_dominant_left", line(100, 0, 1, 100, "L"))
case("05_adversarial", "ball_dominant", line(0, 100, 100, 99, "L"))
case("05_adversarial", "ball_dominant_left", line(100, 0, 100, 99, "R"))
case("05_adversarial", "blocked_right", line(50, 0, 99, 100, "R"))
case("05_adversarial", "blocked_left", line(50, 100, 99, 100, "L"))
case("05_adversarial", "slightly_against", line(0, 100, 100, 1, "L"))
case("05_adversarial", "slightly_against_left", line(100, 0, 100, 1, "R"))
case("05_adversarial", "unit_speed", line(0, 1, 2, 0, "R"))
case("05_adversarial", "exact_cancel", line(0, 1, 2, 2, "L"))

EXHAUSTIVE_INDEX = 0
for cp in range(3):
    for tp in range(3):
        for cbs in range(2):
            for ws in range(2):
                for wd in ("L", "R"):
                    case("07_exhaustive", f"e{EXHAUSTIVE_INDEX:03d}", line(cp, tp, cbs, ws, wd))
                    EXHAUSTIVE_INDEX += 1

case("08_max_input", "all_max", line(100, 100, 100, 100, "R"))
case("09_max_output", "impossible_text", line(0, 100, 0, 0, "L"))
case("09_max_output", "hundred_text", line(0, 100, 1, 0, "R"))

case("10_format", "spaces", "  2   10  2  1  L\n")
case("10_format", "tabs", "2\t10\t2\t1\tR\n")
case("10_format", "leading_zeros", "002 010 002 001 L\n")
case("10_format", "crlf", "2 10 2 1 L\r\n")
case("10_format", "trailing_spaces", "2 10 2 1 L   \n")
case("10_format", "leading_spaces", "   2 10 2 1 R\n")

case("11_state", "plain", "3 10 2 1 L\n")
case("11_state", "trailing", "3 10 2 1 L \n")
case("11_state", "spaced", "10  2  2  3  L\n")
case("11_state", "tabbed", "50\t50\t12\t34\tR\n")

case("12_numeric", "tie_128", line(0, 1, 100, 28, "R"))
case("12_numeric", "tie_128_three", line(0, 3, 100, 28, "R"))
case("12_numeric", "hundredth", line(0, 1, 100, 0, "R"))
case("12_numeric", "third", line(0, 1, 3, 0, "R"))
case("12_numeric", "two_thirds", line(0, 2, 3, 0, "R"))
case("12_numeric", "max_third", line(0, 100, 3, 0, "R"))
case("12_numeric", "seventh", line(0, 100, 7, 0, "R"))
case("12_numeric", "exact_one", line(0, 100, 99, 1, "R"))
case("12_numeric", "almost_one", line(0, 99, 99, 1, "L"))
case("12_numeric", "left_exact", line(100, 0, 99, 1, "L"))
case("12_numeric", "left_almost", line(100, 1, 99, 1, "R"))

case("13_long_run", "max_spaced", "100    100    100    100    R\n")

case("14_extreme", "max_combined", line(0, 99, 100, 100, "R"))
case("14_extreme", "max_combined_left", line(100, 1, 100, 100, "L"))
case("14_extreme", "max_wind_only", line(0, 99, 0, 100, "R"))
case("14_extreme", "max_same", line(100, 100, 100, 100, "L"))
case("14_extreme", "zero_same", line(0, 0, 100, 100, "R"))

case("15_envelope", "no_final_newline", "2 10 2 1 L", raw=True)
case("15_envelope", "tabs", "2\t10\t2\t1\tL\n")
case("15_envelope", "crlf", "2 10 2 1 R\r\n")
case("15_envelope", "leading_zeros", "02 010 02 01 R\n")
case("15_envelope", "trailing_spaces", "10 2 2 3 L  \n")
case("15_envelope", "leading_spaces", "  50 50 12 34 R\n")

case("18_precision", "eighth", line(0, 1, 8, 0, "R"))
case("18_precision", "sixteenth", line(0, 1, 16, 0, "R"))
case("18_precision", "tie_64", line(0, 1, 64, 0, "R"))
case("18_precision", "tie_128_a", line(0, 1, 128, 0, "R"))
case("18_precision", "tie_128_b", line(0, 5, 128, 0, "R"))
case("18_precision", "tie_160", line(0, 1, 160, 0, "R"))
case("18_precision", "tie_200", line(0, 1, 200, 0, "R"))
case("18_precision", "sixth", line(0, 1, 6, 0, "R"))
case("18_precision", "seven_sixths", line(0, 7, 6, 0, "R"))
case("18_precision", "hundred_sixths", line(0, 100, 6, 0, "R"))
case("18_precision", "hundred_twelfths", line(0, 100, 12, 0, "R"))

case("20_heuristic_trap", "same_zero", line(50, 50, 0, 0, "R"))
case("20_heuristic_trap", "drift", line(0, 10, 0, 5, "R"))
case("20_heuristic_trap", "drift_away", line(90, 100, 0, 5, "L"))
case("20_heuristic_trap", "still_cancel", line(10, 20, 5, 5, "L"))
case("20_heuristic_trap", "slow_wind", line(0, 100, 1, 1, "R"))
case("20_heuristic_trap", "slow_wind_left", line(100, 0, 1, 1, "L"))

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    for part in range(2):
        while True:
            cp = generator.randint(0, 100)
            tp = generator.randint(0, 100)
            cbs = generator.randint(0, 100)
            ws = generator.randint(0, 100)
            wd = generator.choice(("L", "R"))
            text = line(cp, tp, cbs, ws, wd)
            if text not in SEEN:
                break
        case("06_random", f"s{seed:02d}_{part}", text, seed=seed)

MAX_INPUT = max(len(text.encode("utf-8")) for _, _, text, _, _ in CASES)
MAX_OUTPUT = max(len(oracle(text).encode("utf-8")) for _, _, text, _, _ in CASES)

suite = Suite("JC15A", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT, max_output_bytes=MAX_OUTPUT)
for cls, label, text, seed, raw in CASES:
    suite.add(cls, label, text, seed=seed, raw=raw)

suite.skip("16_recursion", "the answer is one closed-form division with no recursion or chain")
suite.skip("17_memory", "the whole state is four integers and one character")
suite.skip("19_collision", "no hashing, map or keyed lookup is used anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
