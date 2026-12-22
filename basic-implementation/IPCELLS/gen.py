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

CODE = "IPCELLS"
OPERATORS = {"+", "-", "*", "/"}
PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2}
INT32_MAX = 2 ** 31 - 1
INT32_MIN = -2 ** 31
MAX_CASES = 200
MAX_CELLS = 500
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SAMPLE = (
    "2\n\n"
    "3\nA47 = 5 + ZZ22\nZZ22 = 3\nA9 = 13 + A47 * ZZ22\n\n"
    "2\nA1 = 4 / 7 + 4 / 7\nB2 = 3 * 3 / 7\n"
)
SAMPLE_OUTPUT = "A47 = 8\nA9 = 37\nZZ22 = 3\nA1 = 0\nB2 = 1\n"


def classify(token):
    if token in OPERATORS:
        return "operator"
    body = token[1:] if token.startswith("-") else token
    if body.isdigit():
        return "number"
    return "cell"


def value_of(token, values):
    if classify(token) == "number":
        return int(token)
    return values[token]


def apply_operator(operands, operator):
    right = operands.pop()
    left = operands.pop()
    if operator == "+":
        operands.append(left + right)
    elif operator == "-":
        operands.append(left - right)
    elif operator == "*":
        operands.append(left * right)
    else:
        operands.append(left // right)


def evaluate_tokens(tokens, values):
    operands = []
    operators = []
    for token in tokens:
        if token in PRECEDENCE:
            while operators and PRECEDENCE[operators[-1]] >= PRECEDENCE[token]:
                apply_operator(operands, operators.pop())
            operators.append(token)
        else:
            operands.append(value_of(token, values))
    while operators:
        apply_operator(operands, operators.pop())
    return operands[0]


def evaluate_case(expressions):
    dependency_count = {}
    users = {}
    for name, tokens in expressions.items():
        references = {token for token in tokens if classify(token) == "cell"}
        dependency_count[name] = len(references)
        for reference in references:
            users.setdefault(reference, []).append(name)
    ready = [name for name, count in dependency_count.items() if count == 0]
    values = {}
    while ready:
        name = ready.pop()
        values[name] = evaluate_tokens(expressions[name], values)
        for user in users.get(name, []):
            dependency_count[user] -= 1
            if dependency_count[user] == 0:
                ready.append(user)
    return values


def oracle(text):
    lines = text.splitlines()
    cursor = 0

    def next_line():
        nonlocal cursor
        while cursor < len(lines):
            line = lines[cursor]
            cursor += 1
            if line.strip():
                return line
        return ""

    case_count = int(next_line())
    output_lines = []
    for _ in range(case_count):
        cell_count = int(next_line())
        expressions = {}
        for _ in range(cell_count):
            parts = next_line().split()
            expressions[parts[0]] = parts[2:]
        values = evaluate_case(expressions)
        for name in sorted(expressions):
            output_lines.append(f"{name} = {values[name]}")
    return "\n".join(output_lines) + ("\n" if output_lines else "")


class LegalityProblem(Exception):
    def __init__(self, position):
        super().__init__(position)
        self.position = position


def scan_legality(tokens, values):
    operands = []
    operators = []

    def apply():
        operator, position = operators.pop()
        right = operands.pop()
        left = operands.pop()
        if operator == "+":
            outcome = left + right
        elif operator == "-":
            outcome = left - right
        elif operator == "*":
            outcome = left * right
        else:
            if left < 0:
                raise LegalityProblem(position)
            outcome = left // right
        if outcome < INT32_MIN or outcome > INT32_MAX:
            raise LegalityProblem(position)
        operands.append(outcome)

    for index, token in enumerate(tokens):
        if token in PRECEDENCE:
            while operators and PRECEDENCE[operators[-1][0]] >= PRECEDENCE[token]:
                apply()
            operators.append((token, index))
        else:
            operands.append(value_of(token, values))
    while operators:
        apply()
    return operands[0]


def repair_expression(tokens, values):
    tokens = list(tokens)
    for _ in range(len(tokens) + 1):
        try:
            scan_legality(tokens, values)
            return tokens
        except LegalityProblem as problem:
            tokens[problem.position] = "+"
    return ["0"]


def random_cell_name(rng, index):
    letter_count = rng.randint(1, 4)
    letters = "".join(rng.choice(ALPHABET) for _ in range(letter_count))
    return f"{letters}{index + 1}"


def random_operand(rng, cells):
    if cells and rng.random() < 0.55:
        return rng.choice(cells)[0]
    return str(rng.randint(0, 99))


def random_case(rng, cell_count, max_operand_pairs=4):
    cells = []
    values = {}
    for index in range(cell_count):
        name = random_cell_name(rng, index)
        tokens = [random_operand(rng, cells)]
        for _ in range(rng.randint(0, max_operand_pairs)):
            operator = rng.choice("+-*/")
            tokens.append(operator)
            if operator == "/":
                tokens.append(str(rng.randint(1, 9)))
            else:
                tokens.append(random_operand(rng, cells))
        tokens = repair_expression(tokens, values)
        values[name] = evaluate_tokens(tokens, values)
        cells.append((name, " ".join(tokens)))
    return cells


def chain_cells(prefix, count, start_value, step=7):
    cells = []
    for index in range(count):
        name = f"{prefix}{index + 1}"
        if index == 0:
            cells.append((name, str(start_value)))
        else:
            cells.append((name, f"{prefix}{index} + {index % step}"))
    return cells


def case_block(cells):
    return f"{len(cells)}\n" + "".join(
        f"{name} = {expression}\n" for name, expression in cells)


def input_text(cases):
    return f"{len(cases)}\n" + "".join("\n" + case_block(cells) for cells in cases)


def random_block(rng, per_seed):
    case_count = rng.randint(1, 4)
    sizes = [per_seed // case_count] * case_count
    for index in range(per_seed - sum(sizes)):
        sizes[index] += 1
    return input_text([random_case(rng, size) for size in sizes])


def exhaustive_inputs():
    operator_names = {"+": "plus", "-": "minus", "*": "times", "/": "div"}
    for left in range(4):
        for right in range(4):
            for operator in "+-*/":
                if operator == "/" and right == 0:
                    continue
                label = f"two_{left}_{right}_{operator_names[operator]}"
                yield label, input_text([[("E1", f"{left} {operator} {right}")]])


def build_max_input():
    rng = random.Random(7717)
    return input_text([random_case(rng, MAX_CELLS, max_operand_pairs=3)
                       for _ in range(MAX_CASES)])


def build_max_output():
    cases = []
    for _ in range(MAX_CASES):
        cells = []
        previous_name = ""
        for index in range(MAX_CELLS):
            name = f"CELLX{index + 1}"
            if index == 0:
                expression = "2147483647"
            else:
                expression = f"{previous_name} - {index % 3}"
            cells.append((name, expression))
            previous_name = name
        cases.append(cells)
    return input_text(cases)


def build_long_run():
    return input_text([chain_cells("R", MAX_CELLS, 1, step=5)
                       for _ in range(MAX_CASES)])


def build_extreme():
    cases = []
    for case_index in range(MAX_CASES):
        cells = []
        previous_name = ""
        for index in range(MAX_CELLS):
            letters = "".join(ALPHABET[(index + offset) % 26]
                              for offset in range(4 + case_index % 3))
            name = f"{letters}{index + 1}"
            if index == 0:
                expression = "1999999999"
            elif index % 4 == 0:
                expression = f"{previous_name} - {index % 3}"
            elif index % 4 == 1:
                expression = f"{previous_name} + {index % 11}"
            elif index % 4 == 2:
                expression = f"{previous_name} * 1"
            else:
                expression = f"{previous_name} / 1"
            cells.append((name, expression))
            previous_name = name
        cases.append(cells)
    return input_text(cases)


def build_memory_case():
    cells = []
    for index in range(MAX_CELLS):
        name = f"Z{index + 1}"
        references = [f"Z{earlier + 1} * 0" for earlier in range(max(0, index - 100), index)]
        expression = " + ".join(references + [str(index % 10)])
        cells.append((name, expression))
    return input_text([cells])


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=len(build_max_input().encode("utf-8")),
                  max_output_bytes=len(oracle(build_max_output()).encode("utf-8")))

    assert oracle(SAMPLE) == SAMPLE_OUTPUT
    assert oracle("1\n\n1\nA1 = 2 + 3 * 4\n") == "A1 = 14\n"
    assert oracle("1\n\n2\nA1 = 10\nB1 = A1 / 3 - 1\n") == "A1 = 10\nB1 = 2\n"
    assert oracle("1\n\n1\nA1 = 0 - 7 / 2\n") == "A1 = -3\n"

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        input_text([[("A1", "5")]]),
        input_text([[("A1", "0")]]),
        input_text([[("A1", "0 / 1")]]),
        input_text([[("A1", "5"), ("A2", "A1 + 0")]]),
        input_text([[("A1", "1")], [("A1", "2")]]),
    ])

    suite.add_many("03_boundary", [
        input_text([[("A1", str(INT32_MAX))]]),
        input_text([[("A1", str(INT32_MAX)), ("B1", "A1 / 1")]]),
        input_text([[("A1", str(INT32_MAX)), ("B1", "A1 / A1")]]),
        input_text([[("A1", "0"), ("B1", "A1 / 1")]]),
        input_text([[("A1", "46340"), ("B1", "A1 * A1")]]),
        input_text([[("A1", str(INT32_MAX)), ("B1", "0 - A1"), ("C1", "B1 - 1")]]),
    ])

    suite.add_many("04_structured", [
        input_text([chain_cells("S", 50, 3)]),
        input_text([list(reversed(chain_cells("T", 50, 3)))]),
        input_text([[("A1", "7"), ("A2", "A1 + 0"), ("A3", "A1 + 0"), ("A4", "A2 + A3")]]),
        input_text([[("A1", "1"), ("B1", "A1 * 2"), ("C1", "B1 * 3"), ("D1", "C1 * 4")]]),
        input_text([[("A1", "9"), ("A2", "8"), ("A3", "7"), ("A4", "6"), ("A5", "5")]]),
    ])

    star_cells = [("HUB1", "3")] + [(f"LEAF{index + 1}", "HUB1 + 1") for index in range(499)]
    wide_reference = [("BASE1", "2")] + [(f"WIDE{index + 1}", "BASE1 + 1") for index in range(498)]
    wide_reference.append(("TOTAL1", " + ".join(f"WIDE{index + 1}" for index in range(498))))
    factor_tokens = ["100"] + ["* 2 / 2"] * 200
    suite.add_many("05_adversarial", [
        input_text([chain_cells("D", MAX_CELLS, 1)]),
        input_text([list(reversed(chain_cells("D", MAX_CELLS, 1)))]),
        input_text([star_cells]),
        input_text([wide_reference]),
        input_text([[("F1", " ".join(factor_tokens))]]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "full", build_max_input())
    suite.add("09_max_output", "full", build_max_output())

    suite.add_many("10_format", [
        "1\n1\nA1 = 5\n",
        "\n\n1\n\n\n1\n\nA1 = 5\n\n\n",
        "1\r\n\r\n1\r\nA1 = 5 + 2\r\n",
        "1\r\n\r\n2\r\nA1 = 5\r\nB1 = 1 + A1\r\n",
        "1\n\n1\nA1\t=\t5\t+\t2\n",
        "  1  \n\n  1  \n  A1 = 5 + 2  \n",
        input_text([[("A1", "5")], [("A1", "5")]]),
    ])

    suite.add_many("11_state", [
        input_text([[("A1", "1"), ("B1", "A1 + 1")], [("A1", "10"), ("B1", "A1 + 1")]]),
        input_text([[("A1", "5"), ("B1", "A1 * 2")], [("B1", "7"), ("A1", "B1 - 3")]]),
        input_text([[("A1", "1")], [("A1", "1")], [("A1", "1")]]),
    ])

    suite.add_many("12_numeric", [
        input_text([[("A1", str(INT32_MAX)), ("B1", "A1 + 0"), ("C1", "A1 - 1")]]),
        input_text([[("A1", str(INT32_MAX)), ("B1", "0 - A1"), ("C1", "B1 - 2")]]),
        input_text([[("A1", "1000000000"), ("B1", "A1 + A1"), ("C1", "A1 * 2")]]),
        input_text([[("A1", "0 - 1000000000"), ("B1", "A1 - A1 - 1")]]),
        input_text([[("A1", str(INT32_MAX)), ("B1", "A1 / A1"), ("C1", "0 / A1")]]),
    ])

    suite.add("13_long_run", "max_repeats", build_long_run())
    suite.add("14_extreme", "combined", build_extreme())

    suite.add("15_envelope", "no_trailing_newline",
              "1\n\n1\nA1 = 5 + 2", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "1\n\n1\nA1 = 0007 + 0003\n", raw=True)
    suite.add("15_envelope", "tabs",
              "1\n\n1\nB1\t=\t7\t*\t3\n", raw=True)
    suite.add("15_envelope", "crlf",
              "1\r\n\r\n1\r\nB1 = 7 * 3\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces",
              "1\n\n1\nA1 = 5 + 2   \n", raw=True)
    suite.add("15_envelope", "blank_separators",
              "\n\n\n1\n\n\n\n1\n\n\nA1 = 5 + 2\n\n\n", raw=True)
    suite.add("15_envelope", "huge_token",
              "1\n\n1\n" + "A" * 1000 + "1 = 5 + 2\n", raw=True)

    suite.add("16_recursion", "deep_chain", input_text([chain_cells("G", MAX_CELLS, 2, step=3)]))
    suite.add("17_memory", "wide_expressions", build_memory_case())
    suite.add("19_collision", "clustered_names",
              input_text([[("AAAA" + str(index + 1), str(index % 9))
                           for index in range(MAX_CELLS)]]))
    suite.add("19_collision", "shared_prefixes",
              input_text([[("AB" * 4 + str(index + 1), "1")
                           for index in range(MAX_CELLS)]]))

    suite.skip("18_precision",
               "the statement works with integers only; there is no floating point")
    suite.skip("20_heuristic_trap",
               "expression evaluation is exact; there is no heuristic or greedy choice")

    report = suite.write()
    print(f"{report['case_count']} cases across "
          f"{len(set(case['class'] for case in report['cases']))} classes")


if __name__ == "__main__":
    main()
