#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_CASES = 1000
MAX_EXPR_LEN = 255
MAX_INPUT_BYTES = len("1000\n") + MAX_CASES * (MAX_EXPR_LEN + 1)
MAX_OUTPUT_BYTES = MAX_CASES * (2 * 127 + MAX_EXPR_LEN + 1)
OPS = "+-*/%"
LOW_OPS = "+-"
HIGH_OPS = "*/%"

SAMPLE_INPUT = """6
42
1+2*3
1%6*2
2/0
(1+((61%(3+6))*7))
(((((1)))))"""

SAMPLE_EXPECTED = """(42)
(1+(2*3))
((1%6)*2)
(2/0)
(1+((61%(3+6))*7))
(1)
"""


def parse_ast(expr):
    n = len(expr)
    pos = 0

    def parse_expr():
        nonlocal pos
        node = parse_term()
        while pos < n and expr[pos] in LOW_OPS:
            op = expr[pos]
            pos += 1
            right = parse_term()
            node = (op, node, right)
        return node

    def parse_term():
        nonlocal pos
        node = parse_factor()
        while pos < n and expr[pos] in HIGH_OPS:
            op = expr[pos]
            pos += 1
            right = parse_factor()
            node = (op, node, right)
        return node

    def parse_factor():
        nonlocal pos
        if expr[pos] == "(":
            pos += 1
            node = parse_expr()
            assert pos < n and expr[pos] == ")", f"missing ')' in {expr}"
            pos += 1
            return node
        start = pos
        while pos < n and expr[pos].isdigit():
            pos += 1
        assert pos > start, f"expected number at {pos} in {expr}"
        return expr[start:pos]

    root = parse_expr()
    assert pos == n, f"trailing chars at {pos} in {expr}"
    return root


def format_ast(node, is_root=True):
    if isinstance(node, str):
        return f"({node})" if is_root else node
    op, left, right = node
    return f"({format_ast(left, False)}{op}{format_ast(right, False)})"


def oracle_expr(expr):
    return format_ast(parse_ast(expr), True)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    assert len(tokens) == case_count + 1, f"expected {case_count} exprs, got {len(tokens) - 1}"
    return "\n".join(oracle_expr(tok) for tok in tokens[1:]) + "\n"


def check_certificate(expr, result):
    assert result.startswith("(") and result.endswith(")"), (expr, result)
    stripped_in = expr.replace("(", "").replace(")", "")
    stripped_out = result.replace("(", "").replace(")", "")
    assert stripped_in == stripped_out, (expr, result)
    ast_in = parse_ast(expr)
    ast_out = parse_ast(result)
    assert ast_in == ast_out, (expr, result, ast_in, ast_out)
    assert format_ast(ast_out, True) == result, (expr, result)
    if isinstance(ast_out, str):
        assert result == f"({ast_out})"
        return
    depth = 0
    for idx, ch in enumerate(result):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            assert depth >= 0
        elif ch in OPS:
            left_ch = result[idx - 1]
            right_ch = result[idx + 1]
            assert left_ch.isdigit() or left_ch == ")"
            assert right_ch.isdigit() or right_ch == "("
    assert depth == 0


def verify_oracle():
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    for line in SAMPLE_INPUT.splitlines()[1:]:
        check_certificate(line, oracle_expr(line))
    assert oracle_expr("0") == "(0)"
    assert oracle_expr("((1+2))") == "(1+2)"
    assert oracle_expr("1-2-3") == "((1-2)-3)"
    assert oracle_expr("1-(2-3)") == "(1-(2-3))"
    assert oracle_expr("10/2/5") == "((10/2)/5)"
    assert oracle_expr("10/(2/5)") == "(10/(2/5))"
    assert oracle_expr("1+2*3+4") == "((1+(2*3))+4)"
    assert oracle_expr("007+000") == "(007+000)"


def pack(exprs):
    assert 1 <= len(exprs) <= MAX_CASES
    for expr in exprs:
        assert 1 <= len(expr) <= MAX_EXPR_LEN
    return f"{len(exprs)}\n" + "\n".join(exprs) + "\n"


def make_chain(digits, ops):
    parts = [digits[0]]
    for idx, op in enumerate(ops):
        parts.append(op)
        parts.append(digits[idx + 1])
    return "".join(parts)


def make_redundant_wrap(expr, total_limit=MAX_EXPR_LEN):
    extra = (total_limit - len(expr)) // 2
    return ("(" * extra) + expr + (")" * extra)


def make_right_nested(count, op, digit_fn):
    expr = digit_fn(count - 1)
    for idx in range(count - 2, -1, -1):
        expr = f"{digit_fn(idx)}{op}({expr})"
    return expr


def make_left_nested(count, op, digit_fn):
    expr = digit_fn(0)
    for idx in range(1, count):
        expr = f"({expr}){op}{digit_fn(idx)}"
    return expr


def make_random_expr(rng, max_len):
    if max_len <= 1:
        return str(rng.randint(0, 9))
    target_ops = rng.randint(0, min(20, (max_len - 1) // 2))
    digits = []
    ops = []
    for idx in range(target_ops + 1):
        if rng.random() < 0.15:
            digits.append("0")
        elif rng.random() < 0.35:
            dlen = rng.randint(1, 3)
            if rng.random() < 0.25:
                digits.append("0" * rng.randint(1, 2) + str(rng.randint(0, 9)))
            else:
                digits.append("".join(str(rng.randint(0, 9)) for _ in range(dlen)))
        else:
            digits.append(str(rng.randint(0, 9)))
        if idx < target_ops:
            ops.append(rng.choice(OPS))
    def build_tokens(lo, hi):
        if lo == hi:
            s = digits[lo]
            if rng.random() < 0.25 and len(s) + 2 <= max_len:
                return f"({s})"
            return s
        mid = rng.randint(lo, hi - 1)
        left = build_tokens(lo, mid)
        right = build_tokens(mid + 1, hi)
        combined = f"{left}{ops[mid]}{right}"
        if rng.random() < 0.30:
            return f"({combined})"
        return combined

    for _ in range(8):
        candidate = build_tokens(0, target_ops)
        if rng.random() < 0.20 and len(candidate) + 4 <= max_len:
            wrap = rng.randint(1, min(6, (max_len - len(candidate)) // 2))
            candidate = ("(" * wrap) + candidate + (")" * wrap)
        if 1 <= len(candidate) <= max_len:
            return candidate
    flat = make_chain([str(rng.randint(0, 9)) for _ in range(min(40, (max_len + 1) // 2))],
                      [rng.choice(OPS) for _ in range(min(39, (max_len - 1) // 2))])
    return flat[:max_len] if flat[-1].isdigit() else flat[:max_len - 1]


def make_random_block(rng, count):
    exprs = []
    mode = rng.randint(0, 3)
    for _ in range(count):
        if mode == 0:
            max_len = rng.randint(1, 35)
        elif mode == 1:
            max_len = rng.randint(1, 120)
        elif mode == 2:
            max_len = rng.randint(1, MAX_EXPR_LEN)
        else:
            choice = rng.random()
            if choice < 0.3:
                max_len = rng.randint(1, 15)
            elif choice < 0.7:
                max_len = rng.randint(16, 150)
            else:
                max_len = MAX_EXPR_LEN
        exprs.append(make_random_expr(rng, max_len))
    return pack(exprs)


def make_exhaustive_cases():
    exprs_two_ops = []
    for op1 in OPS:
        for op2 in OPS:
            exprs_two_ops.append(f"1{op1}2{op2}3")
            exprs_two_ops.append(f"(1{op1}2){op2}3")
            exprs_two_ops.append(f"1{op1}(2{op2}3)")
            exprs_two_ops.append(f"((1{op1}2){op2}3)")
    yield "two_ops_all", pack(exprs_two_ops)

    subset_ops = "+-*/%"
    exprs_three = []
    for op1 in "+-*":
        for op2 in "+/*":
            for op3 in "-%*":
                exprs_three.append(f"1{op1}2{op2}3{op3}4")
    yield "three_ops_grid", pack(exprs_three)

    exprs_wrap = []
    for depth in range(0, 60):
        exprs_wrap.append(("(" * depth) + "7" + (")" * depth))
        exprs_wrap.append(("(" * depth) + "1+2" + (")" * depth))
    yield "wrap_depths_0_59", pack(exprs_wrap)


def main():
    verify_oracle()
    suite = Suite(
        "BRACKETS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_digits_and_ops", pack([
        "0", "1", "9", "42", "000", "(0)", "(42)", "((7))",
        "1+2", "1-2", "1*2", "1/2", "1%2", "0/0", "0%0",
        "(1+2)", "(1)+(2)", "((1))+((2))",
    ]))
    suite.add("02_tiny", "one_zero", pack(["0"]))
    suite.add("02_tiny", "one_paren_zero", pack(["(0)"]))

    boundary_exprs = [
        "9" * 255,
        "0" * 255,
        make_redundant_wrap("1", 255),
        make_redundant_wrap("9", 253),
        make_redundant_wrap("1+2", 255),
        make_chain(["1"] * 128, ["+"] * 127),
        make_chain(["1"] * 127, ["+"] * 126),
        "1" + ("+1" * 126),
        "2/0",
        "0/0",
        "0%0",
        "999/000",
        "(" * 127 + "5" + ")" * 127,
        "(" * 126 + "123" + ")" * 126,
    ]
    suite.add("03_boundary", "edge_lengths", pack(boundary_exprs))
    suite.add("03_boundary", "max_n_minimal_exprs", pack([str(i % 10) for i in range(MAX_CASES)]))
    suite.add("03_boundary", "min_n_max_digits", pack(["1" + "0" * 254]))
    suite.add("03_boundary", "min_n_max_ops", pack([make_chain([str(i % 10) for i in range(128)], [OPS[i % 5] for i in range(127)])]))

    structured_exprs = []
    for op in OPS:
        structured_exprs.append(make_chain([str(i % 10) for i in range(128)], [op] * 127))
    structured_exprs.append(make_chain([str(i % 10) for i in range(128)], ["+" if i % 2 == 0 else "*" for i in range(127)]))
    structured_exprs.append(make_chain([str(i % 10) for i in range(128)], ["*" if i % 2 == 0 else "+" for i in range(127)]))
    structured_exprs.append(make_chain([str(i % 10) for i in range(128)], [HIGH_OPS[i % 3] for i in range(127)]))
    structured_exprs.append(make_chain([str(i % 10) for i in range(128)], [LOW_OPS[i % 2] for i in range(127)]))
    structured_exprs.append(make_right_nested(64, "-", lambda i: str(i % 10)))
    structured_exprs.append(make_right_nested(64, "/", lambda i: str((i % 9) + 1)))
    structured_exprs.append(make_right_nested(64, "%", lambda i: str((i % 9) + 1)))
    structured_exprs.append(make_left_nested(64, "+", lambda i: str(i % 10)))
    structured_exprs.append(make_left_nested(64, "*", lambda i: str(i % 10)))
    already_full = oracle_expr("1+2*3-4/5%6+7*8-9")
    structured_exprs.append(already_full)
    structured_exprs.append(make_redundant_wrap(already_full, 255))
    suite.add("04_structured", "chains_and_alternating", pack(structured_exprs))

    adversarial_exprs = [
        make_chain(["9"] * 128, ["+"] * 127),
        make_chain(["1"] * 128, ["-"] * 127),
        make_chain(["2"] * 128, ["/"] * 127),
        make_chain(["3"] * 128, ["%"] * 127),
        make_right_nested(64, "+", lambda i: str(i % 10)),
        make_right_nested(64, "*", lambda i: str(i % 10)),
        make_redundant_wrap("1+2*3/4%5-6", 255),
        "((1+2)*3)+((4/2)%3)",
        "(((((1+2)))))*((((3-4))))",
        "100-10-5-2-1-0",
        "100/2/2/5/1",
        "100%7*3/2%5",
        "0" * 120 + "+" + "0" * 120,
        "1" + ("*(2+3)" * 40),
        "(1+2)" + ("*(3+4)" * 41),
        "((1+((2+((3+((4+5))))))))",
    ]
    suite.add("05_adversarial", "worst_shapes", pack(adversarial_exprs))

    suite.random_cases(make_random_block, seeds=36, per_seed=80)

    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_exprs = []
    for idx in range(MAX_CASES):
        kind = idx % 4
        if kind == 0:
            max_in_exprs.append(str((idx % 9) + 1) * 255)
        elif kind == 1:
            max_in_exprs.append(make_redundant_wrap(f"{idx % 10}+{idx % 7}*{idx % 5}", 255))
        elif kind == 2:
            max_in_exprs.append(make_chain([str((idx + j) % 10) for j in range(128)], [OPS[(idx + j) % 5] for j in range(127)]))
        else:
            d = str(idx % 10)
            max_in_exprs.append("(" * 127 + d + ")" * 127)
    suite.add("08_max_input", "mixed_255_x1000", pack(max_in_exprs))

    max_out_exprs = []
    for idx in range(MAX_CASES):
        digits = [str((idx * 7 + j * 3) % 10) for j in range(128)]
        ops = [OPS[(idx + j * 2) % 5] for j in range(127)]
        max_out_exprs.append(make_chain(digits, ops))
    suite.add("09_max_output", "max_expand_x1000", pack(max_out_exprs))

    format_text = "  4  \n\n  42  \n\n1+2*3\n\n   (((((9)))))   \n\n1%6*2  \n"
    suite.add("10_format", "blank_lines_spaces", format_text, raw=True,
              expected=oracle(format_text))

    state_exprs = []
    for idx in range(MAX_CASES):
        kind = idx % 5
        if kind == 0:
            state_exprs.append("(" * 127 + str(idx % 10) + ")" * 127)
        elif kind == 1:
            state_exprs.append(str(idx % 10))
        elif kind == 2:
            state_exprs.append(make_chain([str((idx + j) % 10) for j in range(128)], [OPS[j % 5] for j in range(127)]))
        elif kind == 3:
            state_exprs.append(f"{idx % 10}/0")
        else:
            state_exprs.append(str(idx) * 255 if len(str(idx)) == 1 else ("9" * 255))
    suite.add("11_state", "alternating_max_min", pack(state_exprs))

    numeric_exprs = [
        "9" * 255,
        "1" + "8" * 100 + "+" + "9" * 100,
        "0" * 50 + "1" + "+" + "0" * 50 + "0",
        "18446744073709551616+18446744073709551615",
        "9223372036854775808-9223372036854775807",
        "123456789012345678901234567890/0",
        "000000000000000000000000000000%0",
        "007*008/009%010",
        "1" + "0" * 250 + "/1",
    ]
    suite.add("12_numeric", "huge_and_divzero", pack(numeric_exprs))

    rng_long = random.Random(20261313)
    long_exprs = [make_random_expr(rng_long, MAX_EXPR_LEN) for _ in range(MAX_CASES)]
    suite.add("13_long_run", "random_max_x1000", pack(long_exprs))

    extreme_exprs = []
    for idx in range(MAX_CASES):
        kind = idx % 6
        if kind == 0:
            extreme_exprs.append(make_chain([str((idx + j) % 10) for j in range(128)], ["-" if j % 2 == 0 else "/" for j in range(127)]))
        elif kind == 1:
            extreme_exprs.append(make_right_nested(64, "%", lambda j: str((idx + j) % 10)))
        elif kind == 2:
            extreme_exprs.append("(" * 127 + str(idx % 10) + ")" * 127)
        elif kind == 3:
            extreme_exprs.append("9" * 127 + "%" + "0" * 127)
        elif kind == 4:
            extreme_exprs.append(make_redundant_wrap("1+2*3-4/5%6", 255))
        else:
            extreme_exprs.append("1" + ("+2*3" * 63))
    suite.add("14_extreme", "combined_maxima", pack(extreme_exprs))

    crlf_body = "0006\r\n0042\t\r\n1+2*3 \r\n1%6*2\r\n2/0\r\n(1+((61%(3+6))*7))\r\n(((((001)))))"
    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        crlf_body,
        raw=True,
        expected="(0042)\n(1+(2*3))\n((1%6)*2)\n(2/0)\n(1+((61%(3+6))*7))\n(001)\n",
    )

    recursion_exprs = [
        "(" * 127 + "1" + ")" * 127,
        make_chain(["1"] * 128, ["+"] * 127),
        make_right_nested(64, "+", lambda i: str(i % 10)),
        make_left_nested(64, "*", lambda i: str(i % 10)),
        make_right_nested(64, "-", lambda i: str(i % 10)),
        "(" * 100 + "1+2*3" + ")" * 100,
    ]
    suite.add("16_recursion", "deepest_legal_nesting", pack(recursion_exprs))

    mem_exprs = []
    for idx in range(MAX_CASES):
        digits = [str((idx + j * 5) % 10) for j in range(128)]
        ops = [OPS[(idx * 3 + j) % 5] for j in range(127)]
        mem_exprs.append(make_chain(digits, ops))
    suite.add("17_memory", "multi_flush_output", pack(mem_exprs))

    suite.skip(
        "18_precision",
        "Statement forbids evaluation and specifies pure syntactic parenthesization without floating point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Statement performs deterministic expression parsing with no hash tables, sets, or key deduplication.",
    )

    trap_exprs = [
        "1-2-3",
        "1-(2-3)",
        "10/2/5",
        "10/(2/5)",
        "10%6*2",
        "10%(6*2)",
        "1+2*3+4",
        "(1+2)*(3+4)",
        "1*2+3*4-5/6%7",
        "((1+2))",
        "(((((1)))))",
        "((1+2)*3)",
        "1+((2*3))+4",
        "2*3/4%5*6",
        "9-8+7-6+5-4+3-2+1",
        "((1))+((2))",
    ]
    suite.add("20_heuristic_trap", "precedence_and_assoc_traps", pack(trap_exprs))

    report = suite.write()
    for case in suite.cases:
        in_tokens = case["text"].split()
        out_lines = case["expected"].splitlines()
        assert len(out_lines) == int(in_tokens[0])
        for expr_in, expr_out in zip(in_tokens[1:], out_lines):
            check_certificate(expr_in, expr_out)
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
