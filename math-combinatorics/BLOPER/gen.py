#!/usr/bin/env python3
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

sys.setrecursionlimit(10000)
SAMPLE = "9 5\n"


def best_signs(number_limit, plus_target):
    max_below = [0] * (number_limit + 1)
    for value in range(2, number_limit + 1):
        max_below[value] = max_below[value - 1] + value

    @lru_cache(maxsize=None)
    def search(value, remaining):
        if value == 1:
            return () if remaining == 0 else None
        if remaining < 0 or remaining > max_below[value]:
            return None
        without_value = search(value - 1, remaining)
        if without_value is not None:
            return without_value + ("-",)
        with_value = search(value - 1, remaining - value)
        if with_value is not None:
            return with_value + ("+",)
        return None

    return search(number_limit, plus_target)


def oracle(text):
    tokens = text.split()
    number_limit = int(tokens[0])
    wanted_sum = int(tokens[1])
    total_sum = number_limit * (number_limit + 1) // 2
    plus_target = (wanted_sum + total_sum - 2) // 2
    if ((wanted_sum + total_sum) % 2 != 0 or plus_target < 0
            or plus_target > total_sum - 1):
        return "Impossible\n"
    signs = best_signs(number_limit, plus_target)
    if signs is None:
        return "Impossible\n"
    pieces = ["1"]
    for value in range(2, number_limit + 1):
        pieces.append(signs[value - 2])
        pieces.append(str(value))
    return "".join(pieces) + "\n"


def all_sign_strings(number_limit, wanted_sum):
    for mask in range(1 << max(0, number_limit - 1)):
        value = 1
        signs = []
        for number in range(2, number_limit + 1):
            if mask >> (number - 2) & 1:
                value += number
                signs.append("+")
            else:
                value -= number
                signs.append("-")
        if value == wanted_sum:
            yield "".join(signs)


def canonical_key(signs):
    return tuple(0 if sign == "-" else 1 for sign in reversed(signs))


def parse_signs(expression, number_limit):
    text = expression.rstrip("\n")
    assert text[0] == "1", expression
    position = 1
    signs = []
    for number in range(2, number_limit + 1):
        sign = text[position]
        assert sign in "+-", expression
        position += 1
        digits = str(number)
        assert text[position:position + len(digits)] == digits, expression
        position += len(digits)
        signs.append(sign)
    assert position == len(text), expression
    return "".join(signs)


def evaluate(signs):
    value = 1
    for number, sign in enumerate(signs, start=2):
        value += number if sign == "+" else -number
    return value


for number_limit in range(1, 10):
    total = number_limit * (number_limit + 1) // 2
    for wanted_sum in range(-total, total + 1):
        expected = oracle(f"{number_limit} {wanted_sum}\n")
        valid = list(all_sign_strings(number_limit, wanted_sum))
        if not valid:
            assert expected == "Impossible\n", (number_limit, wanted_sum, expected)
            continue
        assert expected != "Impossible\n", (number_limit, wanted_sum)
        signs = parse_signs(expected, number_limit)
        assert evaluate(signs) == wanted_sum, (number_limit, wanted_sum, expected)
        assert signs in valid, (number_limit, wanted_sum, expected)
        best = min(valid, key=canonical_key)
        assert signs == best, (number_limit, wanted_sum, expected, best)

assert parse_signs(oracle(SAMPLE), 9) and evaluate(parse_signs(oracle(SAMPLE), 9)) == 5
assert oracle("5 6\n") == "Impossible\n"

MAX_INPUT = "500 -125250\n"
MAX_OUTPUT = "500 4\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert evaluate(parse_signs(MAX_OUTPUT_EXPECTED, 500)) == 4

suite = Suite("BLOPER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

used = set()


def add(cls, label, text, raw=False):
    used.add(text)
    suite.add(cls, label, text, raw=raw)


def line(number_limit, wanted_sum):
    return f"{number_limit} {wanted_sum}\n"


suite.sample(SAMPLE)
used.add(SAMPLE)

for cls, items in (
        ("02_tiny", [
            line(1, 1), line(1, 0), line(1, -1),
            line(2, 0), line(2, 1), line(2, -1), line(2, 2),
            line(2, 3), line(2, -2), line(2, -3),
        ]),
        ("03_boundary", [
            line(500, 125249), line(500, -125249),
            line(1, 2), line(1, -2),
            line(3, 6), line(3, -4), line(3, 5),
            line(5, 16), line(5, -16),
        ]),
        ("04_structured", [
            line(500, 125248), line(500, 2), line(500, 0),
            line(7, 28), line(7, -26), line(8, 0),
        ]),
        ("05_adversarial", [
            line(500, 50000), line(500, -50000), line(499, 0),
        ]),
        ("08_max_input", [MAX_INPUT]),
        ("09_max_output", [MAX_OUTPUT]),
        ("10_format", [
            " 9 5\n", "9  5\n", "9\t5\r\n", "9 5 \n",
        ]),
        ("12_numeric", [
            line(500, 125250), line(500, -125246), line(250, 1),
        ]),
        ("13_long_run", [line(500, 123456)]),
        ("14_extreme", [line(500, -125248)]),
        ("15_envelope", ["0009 05\n"]),
        ("17_memory", [line(500, 76)]),
        ("20_heuristic_trap", [line(8, -16)]),
):
    for index, text in enumerate(items):
        add(cls, f"c{index:03d}", text)

add("15_envelope", "no_final_newline", "9 5", raw=True)
add("15_envelope", "max_without_newline", "500 -125250", raw=True)

for number_limit in range(4, 7):
    total = number_limit * (number_limit + 1) // 2
    for wanted_sum in range(-total, total + 1):
        label = f"n{number_limit:03d}_s{wanted_sum:+04d}"
        add("07_exhaustive", label, line(number_limit, wanted_sum))


def random_document(rng, count):
    while True:
        number_limit = rng.randint(1, 500)
        total = number_limit * (number_limit + 1) // 2
        mode = rng.random()
        if mode < 0.5:
            wanted_sum = rng.randint(-total, total)
        elif mode < 0.8:
            wanted_sum = 2 * rng.randint(0, total - 1) - total + 2
        else:
            wanted_sum = rng.choice([-1, 1]) * rng.randint(0, 125250)
        text = line(number_limit, wanted_sum)
        if text not in used:
            used.add(text)
            return text


suite.random_cases(random_document, seeds=32, per_seed=1)

suite.skip("11_state", "the input is a single N S line, so no state leaks between cases")
suite.skip("16_recursion", "the solution fills the reachability table with plain loops and never recurses on the input")
suite.skip("18_precision", "all arithmetic is exact integer arithmetic with no floating point")
suite.skip("19_collision", "no hash container is used; the subset sums index a table directly")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
