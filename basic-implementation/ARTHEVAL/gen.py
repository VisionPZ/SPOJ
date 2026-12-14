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

LIMIT = 1000000000
SAMPLE = "1*2+1\n"


def combine(left, operator, right, check):
    if operator is None:
        result = right
    elif operator == '+':
        result = left + right
    elif operator == '-':
        result = left - right
    else:
        result = left * right
    if check and operator is not None and abs(result) > LIMIT:
        raise ValueError(f"intermediate {result} over the statement limit")
    return result


def evaluate(expression, check=False):
    frames = [[0, None]]
    for token in expression:
        if token == '(':
            frames.append([0, None])
        elif token == ')':
            value, _ = frames.pop()
            frame = frames[-1]
            frame[0] = combine(frame[0], frame[1], value, check)
            frame[1] = None
        elif token in '+-*':
            frames[-1][1] = token
        elif '0' <= token <= '9':
            frame = frames[-1]
            frame[0] = combine(frame[0], frame[1], int(token), check)
            frame[1] = None
        elif token in ' \t\r\n':
            continue
        else:
            raise ValueError(f"unexpected token {token!r}")
    assert len(frames) == 1
    return frames[0][0]


def oracle(text):
    return f"{evaluate(text.strip(), check=True)}\n"


PRODUCT = "5" + "*5" * 8 + "*2" * 9

HAND = {
    "1*2+1": 3,
    "1+1*2": 4,
    "(5*6)-(4+(1))": 25,
    "9-2-3": 4,
    "1+2*3-4*5": 25,
    "1-(2-3)": 2,
    PRODUCT: 1000000000,
    f"(2-2)-({PRODUCT})": -1000000000,
    "2*2*2*2*2*2*2*2*2": 512,
}
for expression, expected in HAND.items():
    assert evaluate(expression) == expected, expression

assert oracle(SAMPLE) == "3\n"


def document(expression):
    return expression + "\n"


USED = {"1*2+1\n", "1+1*2\n", "(5*6)-(4+(1))\n"}


def add(cls, label, text, raw=False, expected=None):
    body = text if raw else (text if text.endswith("\n") else text + "\n")
    if body in USED:
        return False
    USED.add(body)
    suite.add(cls, label, text, raw=raw, expected=expected)
    return True


def claim(expression):
    body = document(expression)
    if body in USED:
        return False
    USED.add(body)
    return True


def random_text(rng, depth):
    if depth <= 0 or rng.random() < 0.35:
        return str(rng.randint(1, 9))
    left = random_text(rng, depth - 1)
    right = random_text(rng, depth - 1)
    text = left + rng.choice('+-*') + right
    if rng.random() < 0.5:
        text = '(' + text + ')'
    return text


def random_expression(rng):
    for _ in range(200):
        text = random_text(rng, 3)
        try:
            evaluate(text, check=True)
        except ValueError:
            continue
        if claim(text):
            return text
    raise RuntimeError("no legal random expression")


MAX_INPUT = document("1" + "+(1-1)" * 174762)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(f"(2-2)-({PRODUCT})")
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ARTHEVAL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
add("01_sample", "example_two", "1+1*2\n")
add("01_sample", "example_three", "(5*6)-(4+(1))\n")

add("02_tiny", "single_five", document("5"))
add("02_tiny", "single_one", document("1"))
add("02_tiny", "parenthesized_digit", document("(7)"))
add("02_tiny", "small_sum", document("1+2"))
add("02_tiny", "small_product", document("2*3"))
add("02_tiny", "zero_result", document("1-1"))
add("02_tiny", "nested_digit", document("((((1))))"))
add("02_tiny", "product_nine", document("9*9"))

add("03_boundary", "exact_billion", document(PRODUCT))
add("03_boundary", "minus_billion_plus_one", document(f"1-({PRODUCT})"))
add("03_boundary", "nine_power_nine", document("(9*9*9*9*9*9*9*9*9)"))
add("03_boundary", "nine_power_nine_times_two", document("(9*9*9*9*9*9*9*9*9)*2"))
add("03_boundary", "negated_nine_power", document("1-(9*9*9*9*9*9*9*9*9)"))
add("03_boundary", "ten_parens", document("((((((((((1))))))))))"))

add("04_structured", "ascending_sum", document("1+2+3+4+5+6+7+8+9"))
add("04_structured", "descending_difference", document("9-8-7-6-5-4-3-2-1"))
add("04_structured", "all_equal_product", document("2*2*2*2*2*2*2*2*2"))
add("04_structured", "all_equal_one", document("1*1*1*1*1*1*1*1*1*1"))
add("04_structured", "alternating", document("1+2-3+4-5+6-7+8-9"))
add("04_structured", "parenthesized_pairs", document("((1+2)+(3+4))"))

add("05_adversarial", "precedence_trap", document("1+2*3"))
add("05_adversarial", "subtract_then_multiply", document("8-2*3"))
add("05_adversarial", "left_associative_minus", document("1-2-3"))
add("05_adversarial", "padded_run", document("9" + "*1" * 1000))
add("05_adversarial", "two_products", document("2*3+4*5"))
add("05_adversarial", "parenthesized_operands", document("(1)+((2))*((3))"))

suite.random_cases(lambda rng, count: document(random_expression(rng)),
                   seeds=32, per_seed=1)


def exhaustive_blocks():
    for a in (1, 2):
        for b in (1, 2):
            for operator in '+-*':
                text = f"{a}{operator}{b}"
                if claim(text):
                    yield f"d{a}{operator}{b}", document(text)
    for a in (1, 2):
        for b in (1, 2):
            for c in (1, 2):
                for first in '+-*':
                    for second in '+-*':
                        text = f"{a}{first}{b}{second}{c}"
                        if claim(text):
                            yield f"t{a}{first}{b}{second}{c}", document(text)


suite.exhaustive_cases(exhaustive_blocks)
add("08_max_input", "one_megabyte", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
add("09_max_output", "most_negative", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
add("10_format", "no_final_newline", "1*2+1", raw=True, expected="3\n")
add("10_format", "crlf", "1+2*3\r\n", raw=True, expected="9\n")
add("10_format", "trailing_spaces", "2*2   \n", raw=True, expected="4\n")
add("10_format", "leading_spaces", "   3+4*2\n", raw=True, expected="14\n")
add("10_format", "blank_lines", "\n\n1+1\n\n", raw=True, expected="2\n")
add("11_state", "nested_minus", document("1-(2-3)"))
add("11_state", "flat_minus", document("1-2-3"))
add("11_state", "parenthesized_product", document("(2*3)"))
add("11_state", "flat_product", document("2*3"))
add("11_state", "product_pair", document("5*5"))
add("11_state", "sum_pair", document("5+5"))
add("12_numeric", "parenthesized_billion", document(f"({PRODUCT})"))
add("12_numeric", "parenthesized_power", document("(9*9*9*9*9*9*9*9*9)"))
add("12_numeric", "power_with_leading_one", document("1*9*9*9*9*9*9*9*9*9"))
add("12_numeric", "cancel_to_zero", document("9-9*9*9*9*9*9*9*9*9"))
add("13_long_run", "quarter_megabyte", document("9" + "*1" * 125000),
    expected="9\n")
DEEP = 500000
add("16_recursion", "five_hundred_thousand_parens",
    document("(" * DEEP + "9" + ")" * DEEP), expected="9\n")
add("14_extreme", "deep_and_large",
    document("(" * 20000 + "9*9*9*9*9*9*9*9*9" + ")" * 20000 + "+1-1"),
    expected="387420489\n")
add("15_envelope", "no_final_newline", "7*7", raw=True, expected="49\n")
add("15_envelope", "crlf", "8-3\r\n", raw=True, expected="5\n")
add("15_envelope", "trailing_spaces", "2*2   ", raw=True, expected="4\n")
add("15_envelope", "leading_tab", "\t1+1\n", raw=True, expected="2\n")
suite.skip("17_memory", "the largest allocation is the input string, covered by the maximum input case")
suite.skip("18_precision", "every value is an exact integer far inside the 64-bit range")
suite.skip("19_collision", "no hashing or keyed containers are used in the evaluation")
add("20_heuristic_trap", "right_associative_minus", document("2-3-4"))
add("20_heuristic_trap", "precedence_both_ways", document("2*3+4*5"))
add("20_heuristic_trap", "mixed_trap", document("9-2*3+4"))
add("20_heuristic_trap", "sum_product_difference", document("1+2*3-4"))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
