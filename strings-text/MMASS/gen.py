#!/usr/bin/env python3
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MASS = {"H": 1, "C": 12, "O": 16}
SAMPLES = [("COOH", 45), ("CH(CO2H)3", 148), ("((CH)2(OH2H)(C(H))O)3", 222)]


def parse_counts(text):
    position = 0

    def group():
        nonlocal position
        counts = Counter()
        while position < len(text) and text[position] != ")":
            symbol = text[position]
            position += 1
            if symbol == "(":
                inner = group()
                assert text[position] == ")"
                position += 1
                factor = 1
                if position < len(text) and text[position].isdigit():
                    factor = int(text[position])
                    position += 1
                for element, amount in inner.items():
                    counts[element] += amount * factor
            else:
                factor = 1
                if position < len(text) and text[position].isdigit():
                    factor = int(text[position])
                    position += 1
                counts[symbol] += factor
        return counts

    result = group()
    assert position == len(text), text
    return result


def expand(text):
    position = 0

    def group():
        nonlocal position
        parts = []
        while position < len(text) and text[position] != ")":
            symbol = text[position]
            position += 1
            if symbol == "(":
                inner = group()
                assert text[position] == ")"
                position += 1
                factor = 1
                if position < len(text) and text[position].isdigit():
                    factor = int(text[position])
                    position += 1
                parts.append(inner * factor)
            else:
                factor = 1
                if position < len(text) and text[position].isdigit():
                    factor = int(text[position])
                    position += 1
                parts.append(symbol * factor)
        return "".join(parts)

    result = group()
    assert position == len(text), text
    return result


def mass_of(formula):
    expanded = expand(formula)
    counts = parse_counts(formula)
    for element in MASS:
        assert expanded.count(element) == counts[element], formula
    return sum(MASS[atom] for atom in expanded)


def oracle(text):
    return f"{mass_of(text.strip())}\n"


for formula, expected in SAMPLES:
    assert oracle(formula) == f"{expected}\n", formula


def document(formula):
    return formula + "\n"


def random_formula(rng, budget):
    parts = []
    used = 0
    while used < budget:
        remaining = budget - used
        if rng.random() < 0.5 or remaining < 4:
            token = rng.choice("HCO")
            if rng.random() < 0.35 and remaining >= 2:
                token += str(rng.randint(2, 9))
            parts.append(token)
            used += len(token)
        else:
            inner = random_formula(rng, rng.randint(1, remaining - 3))
            token = "(" + inner + ")"
            if rng.random() < 0.5 and used + len(token) < budget:
                token += str(rng.randint(2, 9))
            parts.append(token)
            used += len(token)
    return "".join(parts)


def legal_random(rng, low=1, high=100):
    while True:
        formula = random_formula(rng, rng.randint(low, high))
        if len(formula) <= 100 and mass_of(formula) <= 10000:
            return formula


MAX_INPUT_FORMULA = "(CO2H)3" * 14 + "H2"
MAX_OUTPUT_FORMULA = "((((O5)5)5)5)"
assert len(MAX_INPUT_FORMULA) == 100
assert mass_of(MAX_OUTPUT_FORMULA) == 10000

MAX_INPUT = document(MAX_INPUT_FORMULA)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(MAX_OUTPUT_FORMULA)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MMASS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
for formula, _ in SAMPLES:
    suite.add("01_sample", f"m{len(formula)}", document(formula))
suite.add_many("02_tiny", [
    document("H"),
    document("C"),
    document("O"),
    document("H2"),
    document("O9"),
    document("C2"),
    document("(H)"),
    document("(O)2"),
])
suite.add_many("03_boundary", [
    document("H" * 99),
    document("O2"),
    document("O8"),
    document("(H)2"),
    document("(H)9"),
    document("(" * 10 + "H" + ")" * 10),
])
suite.add_many("04_structured", [
    document("H" * 100),
    document("HCO" * 33),
    document("(H)2" * 25),
    document("O9C9H9" * 12 + "HCO"),
    document("CH3O2H4" * 12),
])
suite.add_many("05_adversarial", [
    document("((H)9)9"),
    document("(" * 10 + "H" + ")2" * 10),
    document("O9" * 25),
    document("H9C9O9" * 12),
    document("(CO2H)9" * 12 + "(H)9"),
])

def random_document(rng, count):
    used = {case["text"] for case in suite.cases}
    while True:
        formula = legal_random(rng)
        text = document(formula)
        if text not in used:
            return text


suite.random_cases(random_document, seeds=32, per_seed=1)


def exhaustive_blocks():
    cases = list("HCO")
    cases += [atom + str(digit) for atom in "HCO" for digit in range(2, 10)]
    cases += ["(" + atom + ")" + str(digit)
              for atom in "HCO" for digit in range(2, 10)]
    cases += ["(" + atom + "2)" for atom in "HCO"]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document("".join(cases[index:index + 10]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_length", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "mass_10000", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " COOH \n",
    "\tCOOH\n",
    "COOH  ",
    "\n\nCOOH\n\n",
])
suite.add_many("11_state", [
    document("(CH3)(CH3)"),
    document("CH3CH3"),
    document("((H)2(H)2)2"),
    document("(CO2H)3(CO2H)3"),
])
suite.add_many("12_numeric", [
    document("C9"),
    document("(C9)9"),
    document("((C9)9)9"),
    document("((O9)9)7"),
    document("O9C9H9"),
])
suite.add_many("13_long_run", [
    document("CH" * 50),
    document("(H)" * 33),
    document("O" * 99),
])
suite.add("14_extreme", "deep_and_max_output",
          document("(" * 43 + MAX_OUTPUT_FORMULA + ")" * 43),
          expected=MAX_OUTPUT_EXPECTED)
suite.add("15_envelope", "no_final_newline", "COOH", raw=True)
suite.add("15_envelope", "crlf", "COOH\r\n")
suite.add("15_envelope", "trailing_tab", "COOH\t\n")
suite.add("15_envelope", "mixed_space", " \r\n COOH \r\n")
suite.add_many("16_recursion", [
    document("(" * 49 + "H2" + ")" * 49),
    document("(" * 25 + "COOH" + ")" * 25),
    document("((((((H))))))"),
])
suite.add("17_memory", "h2_full_length", document("H2" * 50))
suite.add_many("18_precision", [
    document("CO2H" * 25),
    document("(CO2H)2" * 14),
    document("(H)9" * 25),
])
suite.skip("19_collision", "no hashing is used; masses are summed as plain integers")
suite.add_many("20_heuristic_trap", [
    document("OH2"),
    document("(OH)2"),
    document("((H)2)3"),
    document("(H2)3"),
    document("((CH)2)3"),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
