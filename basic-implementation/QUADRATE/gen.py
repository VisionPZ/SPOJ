#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\nx*x-2*x+1=0\n2*x*x+5*x-3=0\n"


def parse(equation):
    compact = "".join(ch for ch in equation if ch not in " \t\r")
    left = compact.split("=")[0]
    values = [0, 0, 0]
    for term in re.findall(r"[+-]?[^+-]+", left):
        sign = -1 if term.startswith("-") else 1
        body = term.lstrip("+-")
        power = body.count("x")
        digits = "".join(ch for ch in body if ch.isdigit())
        value = int(digits) if digits else 1
        values[power] += sign * value
    return values[2], values[1], values[0]


def oracle(text):
    lines = text.splitlines()
    count = int(lines[0])
    answers = []
    position = 1
    for _ in range(count):
        a, b, c = parse(lines[position])
        position += 1
        discriminant = b * b - 4 * a * c
        if discriminant == 0:
            answers.append("Equal roots.")
        elif discriminant < 0:
            answers.append("Imaginary roots.")
        else:
            answers.append("Distinct real roots.")
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "Equal roots.\nDistinct real roots.\n"


def render(a, b, c, spaced=False, omit_one=True, zero_terms=False):
    terms = []
    for value, factor in ((a, "x*x"), (b, "x"), (c, "")):
        if value == 0:
            if zero_terms and factor:
                terms.append((False, "0*" + factor))
            continue
        magnitude = abs(value)
        if factor:
            body = factor if (magnitude == 1 and omit_one) else f"{magnitude}*{factor}"
        else:
            body = str(magnitude)
        terms.append((value < 0, body))
    pieces = []
    for index, (negative, body) in enumerate(terms):
        if index == 0:
            pieces.append(("-" if negative else "") + body)
        else:
            pieces.append((" - " if negative else " + ") + body if spaced
                          else ("-" if negative else "+") + body)
    return "".join(pieces) + (" = 0" if spaced else "=0")


def document(equations):
    return f"{len(equations)}\n" + "\n".join(equations) + "\n"


def random_equation(rng):
    a = rng.randint(1, 999)
    b = rng.randint(-10000, 10000)
    c = rng.randint(-10000, 10000)
    style = rng.randrange(4)
    return render(a, b, c, spaced=(style == 2), omit_one=(style != 1),
                  zero_terms=(style == 3))


MAX_LINE = render(999, -10000, -10000, spaced=True)
MAX_INPUT = document([MAX_LINE] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["x*x-1=0"] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "Distinct real roots.\n" * 10

suite = Suite("QUADRATE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["x*x=0"]),
    document(["x*x+1=0"]),
    document(["x*x-1=0"]),
    document(["x*x+x=0"]),
])
suite.add_many("03_boundary", [
    document([render(999, 10000, 10000)]),
    document([render(999, -10000, 10000)]),
    document([render(999, 10000, -10000)]),
    document([render(999, -10000, -10000)]),
    document(["x*x+2*x+1=0", "x*x+2*x+2=0", "x*x+2*x=0"]),
    document([render(999, 1, 10000)]),
])
suite.add_many("04_structured", [
    document(["x*x-2*x+1=0", "x*x-4*x+4=0", "x*x-6*x+9=0"]),
    document(["x*x+1=0", "x*x+2=0", "x*x+3=0"]),
    document(["x*x-1=0", "x*x-2=0", "x*x-3=0"]),
    document(["2*x*x+4*x+2=0", "2*x*x+4*x+1=0", "2*x*x+4*x+3=0"]),
    document(["x*x+1=0", "x*x-1=0"] * 3),
])
suite.add_many("05_adversarial", [
    document(["x*x=0", "x*x-1=0"]),
    document(["x*x+0*x+0=0", "x*x+0*x+1=0", "x*x+0*x-1=0"]),
    document(["x*x+2*x-1=0", "x*x-2*x-1=0"]),
    document(["x*x-10000*x=0", "x*x+10000*x=0"]),
    document([render(999, 0, 0), render(999, 0, 1), render(999, 0, -1)]),
])

suite.random_cases(lambda rng, count: document(
    [random_equation(rng) for _ in range(rng.randint(1, 10))]),
    seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = [render(a, b, c) for a in range(1, 4) for b in range(-2, 3)
             for c in range(-2, 3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_distinct", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n x*x - 1 = 0 \n",
    "1\r\nx*x+1=0\r\n",
    "2\nx * x + 2 * x + 1 = 0\n2 * x * x - 3 * x + 1 = 0\n",
    "1\nx*x\t-\t1\t=\t0\n",
])
suite.add_many("11_state", [
    document(["x*x-1=0", "x*x+1=0", "x*x-1=0"]),
    document(["x*x+1=0", "x*x-1=0", "x*x+1=0"]),
])
suite.add_many("12_numeric", [
    document(["x*x+200*x+10000=0", "x*x+200*x+10001=0", "x*x+200*x+9999=0"]),
    document([render(999, 10000, 10000), render(999, -10000, 10000)]),
    document([render(999, 9999, 10000)]),
    document(["x*x-10000*x+10000=0", "x*x+10000*x+10000=0"]),
])
suite.add("13_long_run", "same_extreme_line",
          document([render(998, 10000, 10000, spaced=True)] * 10))
suite.add("14_extreme", "combined_maxima", document([
    render(999, 10000, 10000),
    render(999, -10000, 10000),
    render(999, 10000, -10000),
    render(999, -10000, -10000),
    render(998, -9999, 9999),
    render(997, 9999, -9999),
    render(1, 10000, 10000),
    render(1, -10000, -10000),
    render(500, 10000, -10000),
    render(500, -10000, 10000),
]))
suite.add("15_envelope", "no_final_newline", "1\nx*x-1=0", raw=True)
suite.add("15_envelope", "tabs",
          "2\n\tx*x\t-\t2*x\t+\t1\t=\t0\nx*x+1=0\n")
suite.add("15_envelope", "crlf", "2\r\nx*x-1=0\r\nx*x+1=0\r\n")
suite.add("15_envelope", "leading_zeros",
          "2\n0001*x*x+0002*x+0001=0\n00999*x*x-00000*x-00001=0\n")
suite.add("15_envelope", "trailing_spaces", "1\nx*x - 1 = 0   \n")
suite.skip("16_recursion", "the parser is a flat scan over one line, with no recursion")
suite.skip("17_memory", "at most ten short lines are held, a few hundred bytes total")
suite.skip("18_precision", "the discriminant is exact integer arithmetic, no floating point")
suite.skip("19_collision", "no hashing or associative container is used anywhere")
suite.skip("20_heuristic_trap", "the discriminant comparison is exact, so no heuristic exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
