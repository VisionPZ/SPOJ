#!/usr/bin/env python3
"""Generate the level-2 hard-case suite and oracle outputs for FERT21_1."""
from __future__ import annotations

import itertools
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

LETTERS = list(string.ascii_uppercase)
ORACLE_CACHE: dict[str, str] = {}
MAX_INPUT_BYTES = 400_000
MAX_OUTPUT_BYTES = 4_723_920


def eval_expression(expr: str) -> str:
    cached = ORACLE_CACHE.get(expr)
    if cached is not None:
        return cached
    pos = 0
    length = len(expr)

    def parse_expr() -> list[str]:
        nonlocal pos
        terms = parse_product()
        while pos < length and expr[pos] == "+":
            pos += 1
            terms.extend(parse_product())
        return terms

    def parse_product() -> list[str]:
        nonlocal pos
        acc = parse_factor()
        while pos < length and expr[pos] == "*":
            pos += 1
            rhs = parse_factor()
            acc = [a + b for a in acc for b in rhs]
        return acc

    def parse_factor() -> list[str]:
        nonlocal pos
        if expr[pos] == "(":
            pos += 1
            inner = parse_expr()
            pos += 1
            return inner
        ch = expr[pos]
        pos += 1
        return [ch]

    terms = parse_expr()
    assert pos == length, f"unparsed tail in {expr!r} at {pos}"
    formatted = []
    for raw in terms:
        seen = set(raw)
        assert len(seen) == len(raw), f"duplicate letter in term {raw!r} of {expr!r}"
        formatted.append("".join(sorted(raw)))
    formatted.sort(key=lambda s: (-len(s), s))
    result = "+".join("*".join(term) for term in formatted)
    ORACLE_CACHE[expr] = result
    return result


def oracle(text: str) -> str:
    lines = [line.strip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    non_empty = [line for line in lines if line]
    if not non_empty:
        return ""
    case_count = int(non_empty[0])
    assert len(non_empty) >= case_count + 1, f"expected {case_count} exprs, got {len(non_empty) - 1}"
    out_lines = [eval_expression(non_empty[idx + 1]) for idx in range(case_count)]
    return "\n".join(out_lines) + "\n"


def pack_cases(exprs: list[str]) -> str:
    return f"{len(exprs)}\n" + "\n".join(exprs) + "\n"


def make_partition_product(alphabet: list[str], groups: list[int]) -> str:
    idx = 0
    parts = []
    for size in groups:
        chunk = alphabet[idx : idx + size]
        idx += size
        if len(chunk) == 1:
            parts.append(chunk[0])
        else:
            parts.append("(" + "+".join(chunk) + ")")
    expr = "*".join(parts)
    assert len(expr) <= 80
    return expr


def make_random_expr(rng: random.Random, letter_pool: list[str], max_terms_budget: int = 256) -> str:
    def build(letters: list[str], budget: int, depth: int) -> tuple[str, int]:
        if len(letters) == 1:
            return letters[0], 1
        split = rng.randint(1, len(letters) - 1)
        left_letters = letters[:split]
        right_letters = letters[split:]
        left_expr, left_terms = build(left_letters, max(1, budget), depth + 1)
        rem_budget = max(1, budget // max(1, left_terms))
        right_expr, right_terms = build(right_letters, rem_budget, depth + 1)
        prefer_mul = (left_terms * right_terms <= budget) and (rng.random() < 0.45)
        if prefer_mul:
            if "+" in left_expr and depth % 2 == 0 or ("+" in left_expr and not (left_expr.startswith("(") and left_expr.endswith(")"))):
                l_wrap = f"({left_expr})" if need_parens(left_expr, "*") else left_expr
            else:
                l_wrap = left_expr
            r_wrap = f"({right_expr})" if need_parens(right_expr, "*") else right_expr
            cand = f"{l_wrap}*{r_wrap}"
            if len(cand) <= 79:
                return cand, left_terms * right_terms
        cand = f"{left_expr}+{right_expr}"
        if len(cand) <= 79:
            return cand, left_terms + right_terms
        return left_expr, left_terms

    def need_parens(sub: str, parent_op: str) -> bool:
        if parent_op != "+":
            lvl = 0
            for ch in sub:
                if ch == "(":
                    lvl += 1
                elif ch == ")":
                    lvl -= 1
                elif ch == "+" and lvl == 0:
                    return True
        return False

    count = rng.randint(1, len(letter_pool))
    chosen = letter_pool[:count]
    rng.shuffle(chosen)
    expr, _ = build(chosen, max_terms_budget, 0)
    if rng.random() < 0.25 and len(expr) + 2 <= 79:
        expr = f"({expr})"
    return expr


def make_random_block(rng: random.Random, per_seed: int) -> str:
    exprs = []
    for _ in range(per_seed):
        pool = LETTERS[:]
        budget = rng.choice([8, 24, 64, 180, 512])
        exprs.append(make_random_expr(rng, pool, budget))
    return pack_cases(exprs)


def make_exhaustive_cases() -> list[tuple[str, str]]:
    letters3 = ["A", "B", "C"]
    groups: dict[str, list[str]] = {
        "op_pp": [],
        "op_pm": [],
        "op_mp": [],
        "op_mm": [],
    }
    for perm in itertools.permutations(letters3):
        a, b, c = perm
        for op1 in ("+", "*"):
            for op2 in ("+", "*"):
                key = f"op_{'p' if op1 == '+' else 'm'}{'p' if op2 == '+' else 'm'}"
                groups[key].append(f"({a}{op1}{b}){op2}{c}")
                groups[key].append(f"{a}{op1}({b}{op2}{c})")
    return [(label, pack_cases(exprs)) for label, exprs in groups.items()]


def pad_parens(expr: str, target_len: int) -> str:
    while len(expr) + 2 <= target_len:
        expr = f"({expr})"
    return expr


def build_max_input_case() -> str:
    rng = random.Random(20261222)
    exprs = []
    base_patterns = [
        lambda a: "*".join(a),
        lambda a: "+".join(a),
        lambda a: f"({'+'.join(a[:13])})*({''.join(a[13])})",
    ]
    for idx in range(5000):
        alpha = LETTERS[:]
        if idx % 3 == 0:
            rng.shuffle(alpha)
            expr = pad_parens("+".join(alpha), 79)
        elif idx % 3 == 1:
            rng.shuffle(alpha)
            expr = pad_parens("*".join(alpha), 79)
        else:
            rng.shuffle(alpha)
            left = "+".join(alpha[:13])
            right = "*".join(alpha[13:])
            expr = pad_parens(f"({left})+{right}", 79)
        assert len(expr) == 79
        exprs.append(expr)
    return pack_cases(exprs)


def build_max_output_case(count: int, seed: int) -> str:
    rng = random.Random(seed)
    exprs = []
    groups = [3, 3, 3, 3, 3, 3, 3, 3, 2]
    for _ in range(count):
        alpha = LETTERS[:]
        rng.shuffle(alpha)
        exprs.append(make_partition_product(alpha, groups))
    return pack_cases(exprs)


def build_nested_chain(letters: list[str], target_len: int) -> str:
    expr = letters[0]
    for idx in range(1, len(letters)):
        op = "+" if idx % 2 == 1 else "*"
        cand = f"({expr}){op}{letters[idx]}"
        if len(cand) > target_len:
            break
        expr = cand
    return pad_parens(expr, target_len)


def format_trace() -> str:
    sample_exprs = ["C*(A+B)", "(A+B+D*E)*C"]
    lines = []
    for expr in sample_exprs:
        result = eval_expression(expr)
        terms = result.split("+")
        lines.append(f"{expr} -> {len(terms)} terms: {result}")
    return "\n".join(lines)


def build_suite() -> Suite:
    suite = Suite(
        "FERT21_1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\nC*(A+B)\n(A+B+D*E)*C\n")

    suite.add("02_tiny", "single_a", pack_cases(["A"]))
    suite.add("02_tiny", "single_z", pack_cases(["Z"]))
    suite.add("02_tiny", "paren_a", pack_cases(["(((A)))"]))
    suite.add("02_tiny", "pair_ops", pack_cases(["A+B", "B+A", "A*B", "B*A", "(A)+(B)", "(A)*(B)"]))

    suite.add("03_boundary", "all26_mul", pack_cases(["*".join(LETTERS), "*".join(reversed(LETTERS))]))
    suite.add("03_boundary", "all26_add", pack_cases(["+".join(LETTERS), "+".join(reversed(LETTERS))]))
    suite.add("03_boundary", "len79_max", pack_cases([
        pad_parens(make_partition_product(LETTERS, [3, 3, 3, 3, 3, 3, 3, 3, 2]), 79),
        pad_parens("*".join(reversed(LETTERS)), 79),
        pad_parens("+".join(reversed(LETTERS)), 79),
    ]))
    suite.add("03_boundary", "two13", pack_cases([make_partition_product(LETTERS, [2] * 13)]))
    suite.add("03_boundary", "three8_two1", pack_cases([make_partition_product(LETTERS, [3] * 8 + [2])]))

    suite.add("04_structured", "sorted_terms", pack_cases([
        "A+B+C+D+E+F",
        "A*B+C*D+E*F",
        "A*B*C+D*E+F",
    ]))
    suite.add("04_structured", "reverse_terms", pack_cases([
        "F+E+D+C+B+A",
        "F*E+D*C+B*A",
        "F+E*D+C*B*A",
    ]))
    suite.add("04_structured", "alternating", pack_cases([
        "A+B*C+D*E+F*G+H*I+J*K+L*M+N*O+P*Q+R*S+T*U+V*W+X*Y+Z",
        "A*B+C*D+E*F+G*H+I*J+K*L+M*N+O*P+Q*R+S*T+U*V+W*X+Y*Z",
    ]))
    suite.add("04_structured", "left_right_nest", pack_cases([
        build_nested_chain(LETTERS[:18], 79),
        "A*(B+C*(D+E*(F+G*(H+I*(J+K)))))",
        "((((((A+B)*C)+D)*E)+F)*G)+H",
    ]))
    suite.add("04_structured", "tie_break", pack_cases([
        "C*D+B*E+A*F",
        "A*C*D+A*B*Z+A*B*Y",
        "Z+Y+A*Z+A*B+A*B*C",
        "(M+N)*(A+B)+(C+D)*(E+F)",
    ]))

    suite.add("05_adversarial", "rev_three8_two1", pack_cases([
        make_partition_product(list(reversed(LETTERS)), [3] * 8 + [2]),
    ]))
    suite.add("05_adversarial", "three6_two4", pack_cases([
        make_partition_product(LETTERS, [3] * 6 + [2] * 4),
    ]))
    suite.add("05_adversarial", "rev_two13", pack_cases([
        make_partition_product(list(reversed(LETTERS)), [2] * 13),
    ]))
    suite.add("05_adversarial", "sum_of_products", pack_cases([
        "+".join(f"({LETTERS[i]}+{LETTERS[i+1]})*({LETTERS[i+2]}+{LETTERS[i+3]})" for i in range(0, 20, 4)),
    ]))
    suite.add("05_adversarial", "five_groups", pack_cases([
        make_partition_product(LETTERS, [5, 5, 5, 5, 6]),
        make_partition_product(list(reversed(LETTERS)), [4, 4, 4, 4, 4, 6]),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=50)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "t5000_len79", build_max_input_case())
    suite.add("09_max_output", "t20_max_terms", build_max_output_case(20, 20260909))

    suite.add("10_format", "blank_lines", "3\n\nC*(A+B)\n\n(A+B+D*E)*C\n\nZ\n")
    suite.add("10_format", "leading_blank", "\n\n2\n\n(B+A)*C\n\nD+E*F\n")
    suite.add("10_format", "spaced_counts", "   2   \nC*(A+B)\n(A+B+D*E)*C\n")

    suite.add("11_state", "mixed_reset", pack_cases([
        make_partition_product(LETTERS, [3] * 8 + [2]),
        "A",
        "+".join(LETTERS),
        "*".join(LETTERS),
        make_partition_product(list(reversed(LETTERS)), [3] * 6 + [2] * 4),
        "Z*(Y+X)",
        "((A+B)*C)+D",
    ] * 3))
    suite.add("11_state", "tiny_after_huge", pack_cases([
        make_partition_product(LETTERS, [2] * 13),
        "M",
        "B+A",
        make_partition_product(list(reversed(LETTERS)), [3] * 8 + [2]),
        "C*(A+B)",
    ]))

    suite.add("12_numeric", "key_bit_bounds", pack_cases([
        "A",
        "Z",
        "A*Z",
        "*".join(LETTERS),
        "*".join(reversed(LETTERS)),
        "+".join(LETTERS),
        "+".join(reversed(LETTERS)),
    ]))
    suite.add("12_numeric", "one_case", "1\n(Z+A)*(Y+B)\n")
    suite.add("12_numeric", "t1000_single", pack_cases([LETTERS[i % 26] for i in range(1000)]))

    suite.add("13_long_run", "t16_heavy_mix", pack_cases([
        make_partition_product(LETTERS[i:] + LETTERS[:i], [3] * 8 + [2] if i % 2 == 0 else [3] * 6 + [2] * 4)
        for i in range(16)
    ]))

    suite.add("14_extreme", "all_extremes", pack_cases([
        pad_parens(make_partition_product(list(reversed(LETTERS)), [3] * 8 + [2]), 79),
        pad_parens(make_partition_product(LETTERS, [3] * 6 + [2] * 4), 79),
        pad_parens(make_partition_product(LETTERS, [2] * 13), 79),
        pad_parens("*".join(reversed(LETTERS)), 79),
        pad_parens("+".join(reversed(LETTERS)), 79),
        "(" * 39 + "A" + ")" * 39,
        build_nested_chain(list(reversed(LETTERS)), 79),
    ]))

    crlf_in = "2\r\nC*(A+B)\r\n(A+B+D*E)*C\r\n"
    suite.add("15_envelope", "crlf", crlf_in, expected=oracle(crlf_in), raw=True)
    eof_in = "2\nC*(A+B)\n(A+B+D*E)*C"
    suite.add("15_envelope", "no_eof_nl", eof_in, expected=oracle(eof_in), raw=True)
    lead_zero_in = "003\n\tA+B\t\n  (C+D)*E  \n\r\nZ\n"
    suite.add("15_envelope", "leading_zeros_tabs", lead_zero_in, expected=oracle(lead_zero_in), raw=True)
    trailing_in = "2   \r\n  Z*(B+A)   \r\n\t\r\n  (E*D+B+A)*C\t \r\n"
    suite.add("15_envelope", "trailing_spaces", trailing_in, expected=oracle(trailing_in), raw=True)

    suite.add("16_recursion", "deep_single", pack_cases([
        "(" * 39 + "A" + ")" * 39,
        "(" * 38 + "A+B" + ")" * 38,
    ]))
    suite.add("16_recursion", "deep_mixed", pack_cases([
        build_nested_chain(LETTERS, 79),
        "(" * 10 + build_nested_chain(list(reversed(LETTERS[:15])), 59) + ")" * 10,
    ]))

    suite.add("17_memory", "t16_max_pool", build_max_output_case(16, 20261717))

    suite.skip(
        "18_precision",
        "The statement defines exact symbolic expansion of uppercase letters with + and * and has no floating-point or rounding arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Each uppercase letter appears at most once per expression, so every expanded term is unique and no hash table or collision-prone lookup is needed.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The statement specifies a unique exact expanded sum and deterministic sort order with no optimization objective or greedy choice.",
    )
    return suite


def main() -> None:
    if len(sys.argv) >= 2 and sys.argv[1] == "--trace":
        print(format_trace())
        return
    report = build_suite().write()
    print(
        f"wrote {report['case_count']} cases ({report['unique_inputs']} unique), "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
