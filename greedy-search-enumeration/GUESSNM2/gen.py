#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

OPS = ("+", "-", "*")
LETTERS = "abcdefghijklmnopqrstuvwxyz"
MAX_INPUT_BYTES = 560000
MAX_OUTPUT_BYTES = 280000


def parse_ast(expr):
    idx = 0

    def parse():
        nonlocal idx
        ch = expr[idx]
        if ch == "(":
            idx += 1
            left = parse()
            op = expr[idx]
            idx += 1
            right = parse()
            idx += 1
            return (op, left, right)
        idx += 1
        return ch

    tree = parse()
    assert idx == len(expr)
    return tree


def collect_letters(node, out):
    if isinstance(node, str):
        out.append(node)
        return
    collect_letters(node[1], out)
    collect_letters(node[2], out)


def eval_ast(node, env):
    if isinstance(node, str):
        return env[node]
    op, left, right = node
    lv = eval_ast(left, env)
    rv = eval_ast(right, env)
    if op == "+":
        return lv + rv
    if op == "-":
        return lv - rv
    return lv * rv


def compile_eval_fn(expr):
    tree = parse_ast(expr)
    names = []
    collect_letters(tree, names)
    assert len(names) == len(set(names))
    param_list = ",".join(names)
    return names, eval(f"lambda {param_list}: {expr}")


def oracle_case_fast(values, target, expr):
    names, fn = compile_eval_fn(expr)
    assert len(names) == len(values)
    for perm in set(itertools.permutations(values)):
        if fn(*perm) == target:
            return True
    return False


def oracle_case_ast(values, target, expr):
    tree = parse_ast(expr)
    names = []
    collect_letters(tree, names)
    assert len(names) == len(values)
    for perm in itertools.permutations(values):
        env = dict(zip(names, perm))
        if eval_ast(tree, env) == target:
            return True
    return False


def oracle(text):
    tokens = text.split()
    pos = 0
    lines = []
    total = len(tokens)
    while pos < total:
        n = int(tokens[pos])
        pos += 1
        if n == 0:
            break
        values = [int(tokens[pos + i]) for i in range(n)]
        pos += n
        target = int(tokens[pos])
        pos += 1
        expr = tokens[pos]
        pos += 1
        assert 1 <= n <= 5
        assert all(0 <= v <= 50 for v in values)
        assert 0 <= target <= 1000
        lines.append("YES" if oracle_case_fast(values, target, expr) else "NO")
    return "\n".join(lines) + ("\n" if lines else "")


def format_cases(cases):
    chunks = []
    for values, target, expr in cases:
        nums = " ".join(str(v) for v in values)
        chunks.append(f"{len(values)} {nums} {target}\n{expr}\n")
    chunks.append("0 0\n")
    return "".join(chunks)


def build_tree(names, rng, shape="random"):
    if len(names) == 1:
        return names[0]
    if shape == "left":
        split = len(names) - 1
    elif shape == "right":
        split = 1
    elif shape == "balanced":
        split = len(names) // 2
    else:
        split = rng.randint(1, len(names) - 1)
    op = rng.choice(OPS)
    left = build_tree(names[:split], rng, shape)
    right = build_tree(names[split:], rng, shape)
    return f"({left}{op}{right})"


def all_shapes(names):
    if len(names) == 1:
        return [names[0]]
    out = []
    for split in range(1, len(names)):
        for left in all_shapes(names[:split]):
            for right in all_shapes(names[split:]):
                out.append(f"({left}+{right})")
    return out


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        n = rng.randint(1, 5)
        if rng.random() < 0.25:
            pool = [rng.randint(0, 12) for _ in range(max(1, n - rng.randint(1, 2)))]
            values = [rng.choice(pool) for _ in range(n)]
        else:
            values = [rng.randint(0, 50) for _ in range(n)]
        names = list(LETTERS[:n])
        if rng.random() < 0.3:
            names = rng.sample(list(LETTERS), n)
        shape = rng.choice(("random", "left", "right", "balanced"))
        expr = build_tree(names, rng, shape)
        if rng.random() < 0.55:
            _, fn = compile_eval_fn(expr)
            perm = list(values)
            rng.shuffle(perm)
            val = fn(*perm)
            if 0 <= val <= 1000:
                target = val
            else:
                target = rng.randint(0, 1000)
        else:
            target = rng.randint(0, 1000)
        cases.append((values, target, expr))
    return format_cases(cases)


def verify_oracle():
    checks = [
        ([2, 3, 4], 14, "((a+b)*c)", True),
        ([4, 3], 11, "(a-b)", False),
        ([2], 2, "a", True),
        ([2], 3, "a", False),
        ([1, 5, 2, 6], 16, "((a-b)*(c-d))", True),
        ([1, 2, 3, 4, 5], 1000, "((((a*b)*c)*d)*e)", False),
        ([50, 50, 50, 50, 50], 0, "((a-b)*((c+d)+e))", True),
        ([0, 7, 13, 19, 29], 29, "((((a*b)*c)*d)+e)", True),
    ]
    for values, target, expr, expected in checks:
        got_fast = oracle_case_fast(values, target, expr)
        got_ast = oracle_case_ast(values, target, expr)
        assert got_fast == expected, (values, target, expr, got_fast, expected)
        assert got_ast == expected, (values, target, expr, got_ast, expected)
    sample_out = oracle("3 2 3 4 14\n((a+b)*c)\n2 4 3 11\n(a-b)\n1 2 2\na\n0 0\n")
    assert sample_out == "YES\nNO\nYES\n"


def make_oracle_verified_max_input():
    templates = [
        ([49, 47, 43, 41, 37], 997, "((((a-b)-c)-d)-e)"),
        ([48, 44, 39, 31, 23], 991, "(a-(b-(c-(d-e))))"),
        ([50, 45, 36, 29, 17], 887, "(((a*b)-(c*d))-e)"),
        ([46, 42, 35, 27, 19], 773, "((a-(b*c))+(d-e))"),
        ([49, 46, 41, 34, 21], 953, "(((a+b)*(c-d))-e)"),
        ([43, 38, 31, 24, 15], 641, "(a-((b+c)*(d-e)))"),
    ]
    cache = {}
    parts = []
    expected = []
    size = 0
    idx = 0
    while size < MAX_INPUT_BYTES - 16:
        values, target, expr = templates[idx % len(templates)]
        v0 = values[0] - (idx % 5)
        v1 = values[1] - ((idx // 5) % 5)
        cur = (v0, v1, values[2], values[3], values[4])
        key = (cur, target, expr)
        ans = cache.get(key)
        if ans is None:
            ans = oracle_case_fast(list(cur), target, expr)
            cache[key] = ans
        line = f"5 {v0} {v1} {values[2]} {values[3]} {values[4]} {target}\n{expr}\n"
        parts.append(line)
        expected.append("YES" if ans else "NO")
        size += len(line)
        idx += 1
    parts.append("0 0\n")
    return "".join(parts), "\n".join(expected) + "\n"


def make_oracle_verified_max_output():
    count = MAX_OUTPUT_BYTES // 4 + 200
    body = ("1 0 0\na\n" * count) + "0 0\n"
    expected = "YES\n" * count
    return body, expected


def main():
    verify_oracle()
    suite = Suite(
        "GUESSNM2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3 2 3 4 14\n((a+b)*c)\n2 4 3 11\n(a-b)\n1 2 2\na\n0 0\n")

    suite.add("02_tiny", "n1_match_zero", format_cases([([0], 0, "a")]))
    suite.add("02_tiny", "n1_match_max", format_cases([([50], 50, "z")]))
    suite.add("02_tiny", "n1_miss_high", format_cases([([50], 51, "q")]))
    suite.add("02_tiny", "n1_miss_low", format_cases([([1], 0, "m")]))
    suite.add("02_tiny", "n2_all_ops", format_cases([
        ([3, 7], 10, "(a+b)"),
        ([3, 7], 4, "(a-b)"),
        ([3, 7], 21, "(a*b)"),
        ([3, 7], 11, "(a+b)"),
        ([3, 7], 5, "(a-b)"),
        ([3, 7], 20, "(a*b)"),
    ]))
    suite.add("02_tiny", "n2_zero_mul", format_cases([
        ([0, 50], 0, "(a*b)"),
        ([0, 50], 50, "(a*b)"),
        ([0, 50], 50, "(a-b)"),
        ([0, 50], 50, "(a+b)"),
    ]))

    suite.add("03_boundary", "target_zero", format_cases([
        ([0, 0, 0, 0, 0], 0, "((((a+b)-c)*d)+e)"),
        ([1, 2, 3, 4, 5], 0, "((a-b)*(c-(d-e)))"),
        ([50, 50, 50, 50, 50], 0, "((((a*b)*c)*d)-e)"),
        ([10, 20, 30, 40, 50], 0, "(((a+b)-c)*(d-e))"),
    ]))
    suite.add("03_boundary", "target_1000", format_cases([
        ([20, 50], 1000, "(a*b)"),
        ([20, 49], 1000, "(a*b)"),
        ([10, 10, 10], 1000, "((a*b)*c)"),
        ([2, 2, 2, 5, 25], 1000, "((((a*b)*c)*d)*e)"),
        ([1, 2, 3, 4, 50], 1000, "((((a+b)+c)*d)*e)"),
        ([20, 25, 2, 1, 0], 1000, "((((a*b)*c)-d)+e)"),
    ]))
    suite.add("03_boundary", "off_by_one", format_cases([
        ([19, 50], 999, "(a*b)"),
        ([20, 50], 999, "(a*b)"),
        ([20, 50], 1000, "(a*b)"),
        ([50, 49, 1], 999, "((a-b)*c)"),
        ([50, 49, 1], 1, "((a-b)*c)"),
        ([50, 49, 1], 2, "((a-b)*c)"),
    ]))
    suite.add("03_boundary", "all_zeros", format_cases([
        ([0], 0, "a"),
        ([0, 0], 0, "(a+b)"),
        ([0, 0], 1, "(a+b)"),
        ([0, 0, 0], 0, "((a-b)*c)"),
        ([0, 0, 0, 0], 0, "((a*b)+(c*d))"),
        ([0, 0, 0, 0, 0], 0, "((((a*b)*c)*d)*e)"),
    ]))
    suite.add("03_boundary", "all_fifties", format_cases([
        ([50], 50, "a"),
        ([50, 50], 100, "(a+b)"),
        ([50, 50], 0, "(a-b)"),
        ([50, 50, 50], 50, "((a-b)+c)"),
        ([50, 50, 50, 50], 0, "((a-b)*(c+d))"),
        ([50, 50, 50, 50, 50], 50, "((((a-b)+c)-d)+e)"),
        ([50, 50, 50, 50, 50], 1000, "((((a*b)*c)*d)*e)"),
    ]))

    suite.add("04_structured", "duplicates", format_cases([
        ([5, 5, 5, 5, 5], 25, "((a*b)+(c-(d-e)))"),
        ([2, 2, 3, 3, 7], 36, "(((a+b)*(c+d))-e)"),
        ([4, 4, 4, 9, 9], 0, "(((a-b)*(c-d))*e)"),
        ([1, 1, 1, 1, 50], 200, "((((a+b)+c)+d)*e)"),
        ([10, 10, 10, 10, 5], 500, "(((a*b)-(c*d))+e)"),
    ]))
    suite.add("04_structured", "sorted_and_reversed", format_cases([
        ([1, 2, 3, 4, 5], 15, "((((a+b)+c)+d)+e)"),
        ([5, 4, 3, 2, 1], 15, "((((a+b)+c)+d)+e)"),
        ([1, 2, 3, 4, 5], 120, "((((a*b)*c)*d)*e)"),
        ([5, 4, 3, 2, 1], 120, "((((a*b)*c)*d)*e)"),
        ([1, 2, 3, 4, 5], 9, "((((a-b)-c)-d)-e)"),
        ([5, 4, 3, 2, 1], 9, "((((a-b)-c)-d)-e)"),
    ]))
    suite.add("04_structured", "odd_letters", format_cases([
        ([2, 3, 4, 5, 6], 100, "((((z+q)*x)-m)+b)"),
        ([7, 11, 13, 17, 19], 20, "((p-(w-k))+(v-d))"),
        ([3, 6, 9, 12, 15], 300, "(((r*s)-(t*u))+y)"),
        ([8, 16], 8, "(z-a)"),
        ([42], 42, "x"),
    ]))
    suite.add("04_structured", "alternating_ops", format_cases([
        ([1, 3, 5, 7, 9], 4, "((((a-b)+c)-d)+e)"),
        ([2, 4, 6, 8, 10], 50, "((((a*b)-c)*d)+e)"),
        ([2, 4, 6, 8, 10], 20, "((((a+b)-c)*d)-e)"),
        ([0, 50, 0, 50, 0], 0, "((((a-b)*c)-d)*e)"),
    ]))
    suite.add("04_structured", "comm_leaf_pairs", format_cases([
        ([3, 7, 11, 13, 17], 437, "((a+b)*((c+d)+e))"),
        ([2, 5, 8, 11, 14], 714, "((a*b)+((c*d)*e))"),
        ([1, 4, 9, 16, 25], 266, "(((a+b)*(c*d))-e)"),
        ([2, 3, 5, 7, 11], 999, "(((a*b)*(c+d))+e)"),
    ]))

    suite.add("05_adversarial", "all_no_distinct_n5", format_cases([
        ([49, 47, 43, 41, 37], 997, "((((a-b)-c)-d)-e)"),
        ([48, 44, 39, 31, 23], 991, "(a-(b-(c-(d-e))))"),
        ([50, 45, 36, 29, 17], 887, "(((a*b)-(c*d))-e)"),
        ([46, 42, 35, 27, 19], 773, "((a-(b*c))+(d-e))"),
        ([49, 46, 41, 34, 21], 953, "(((a+b)*(c-d))-e)"),
        ([43, 38, 31, 24, 15], 641, "(a-((b+c)*(d-e)))"),
    ]))
    suite.add("05_adversarial", "last_perm_hit", format_cases([
        ([1, 2, 3, 4, 5], 12, "((((a-b)*c)-d)-e)"),
        ([1, 2, 3, 4, 5], 14, "((a*b)-(c-(d*e)))"),
        ([2, 3, 5, 7, 11], 88, "((((a-b)*c)-d)+e)"),
        ([1, 4, 6, 9, 13], 1, "((((a-b)-c)-d)-e)"),
        ([1, 2, 4, 8, 16], 3, "((((a-b)-c)-d)-e)"),
    ]))
    suite.add("05_adversarial", "negative_intermediates", format_cases([
        ([1, 5, 2, 8], 24, "((a-b)*(c-d))"),
        ([1, 10, 2, 12], 90, "((a-b)*(c-d))"),
        ([0, 50, 0, 20], 1000, "((a-b)*(c-d))"),
        ([0, 50, 0, 20, 1], 1000, "(((a-b)*(c-d))*e)"),
        ([0, 49, 2, 50, 1], 999, "(((a-b)*(c-d))-e)"),
        ([1, 30, 2, 30, 29], 812, "(((a-b)*(c-d))+e)"),
    ]))
    suite.add("05_adversarial", "cancellation_from_huge", format_cases([
        ([50, 50, 49, 50, 50], 100, "(((a*b)-(c*d))+e)"),
        ([40, 40, 39, 41, 1], 2, "(((a*b)-(c*d))+e)"),
        ([37, 41, 38, 40, 3], 0, "(((a*b)-(c*d))+e)"),
        ([45, 44, 43, 46, 2], 0, "(((a*b)-(c*d))+e)"),
        ([50, 49, 48, 50, 50], 0, "(((a*b)-(c*d))-e)"),
    ]))

    suite.random_cases(random_block, seeds=32, per_seed=40)

    n2_all = []
    for op in OPS:
        for v1 in (0, 1, 2, 5):
            for v2 in (v1, 2, 5):
                if v2 < v1:
                    continue
                for target in (0, 1, 3, 4, 7, 10, 25):
                    n2_all.append(([v1, v2], target, f"(a{op}b)"))
    suite.add("07_exhaustive", "n2_grid", format_cases(n2_all))

    n3_all = []
    for op1 in OPS:
        for op2 in OPS:
            for target in (0, 1, 2, 5, 7, 11, 14, 24, 30):
                n3_all.append(([2, 3, 5], target, f"((a{op1}b){op2}c)"))
                n3_all.append(([2, 3, 5], target, f"(a{op1}(b{op2}c))"))
    suite.add("07_exhaustive", "n3_all_ops", format_cases(n3_all))

    n4_shapes = all_shapes(["a", "b", "c", "d"])
    assert len(n4_shapes) == 5
    suite.add("07_exhaustive", "n4_catalan_shapes", format_cases([
        ([1, 3, 4, 6], t, expr.replace("+", op))
        for expr in n4_shapes
        for op in OPS
        for t in (0, 2, 10, 14, 24)
    ]))

    n5_shapes = all_shapes(["a", "b", "c", "d", "e"])
    assert len(n5_shapes) == 14
    suite.add("07_exhaustive", "n5_catalan_shapes", format_cases([
        ([1, 2, 3, 5, 7], 18, expr) for expr in n5_shapes
    ] + [
        ([1, 2, 3, 5, 7], 5, expr.replace("+", "-")) for expr in n5_shapes
    ] + [
        ([1, 2, 3, 5, 7], 210, expr.replace("+", "*")) for expr in n5_shapes
    ]))

    max_in_body, max_in_exp = make_oracle_verified_max_input()
    suite.add("08_max_input", "stress_n5", max_in_body, expected=max_in_exp, raw=True)

    max_out_body, max_out_exp = make_oracle_verified_max_output()
    suite.add("09_max_output", "flush_yes", max_out_body, expected=max_out_exp, raw=True)

    suite.add("10_format", "blank_lines",
              "\n\n3 2 3 4 14\n\n((a+b)*c)\n\n\n2 4 3 11\n(a-b)\n\n1 2 2\na\n\n0 0\n\n",
              raw=True)
    suite.add("10_format", "extra_spaces",
              "  3   2    3  4   14  \n   ((a+b)*c)   \n 2  4 3   11\n  (a-b) \n0   0  \n",
              raw=True)
    suite.add("10_format", "single_line_stream",
              "3 2 3 4 14 ((a+b)*c) 2 4 3 11 (a-b) 1 2 2 a 0 0\n",
              raw=True)

    state_cases = []
    for rep in range(120):
        state_cases.extend([
            ([2, 3, 4, 5, 6], 42, "((((a+b)*c)-d)+e)"),
            ([7], 8, "a"),
            ([49, 47, 43, 41, 37], 997, "((((a-b)-c)-d)-e)"),
            ([10, 4], 6, "(a-b)"),
            ([1, 5, 2, 8], 24, "((a-b)*(c-d))"),
            ([2, 3, 5], 100, "((a+b)*c)"),
            ([50], 50, "q"),
        ])
    suite.add("11_state", "alternating_reset", format_cases(state_cases))

    suite.add("12_numeric", "max_product_50p5", format_cases([
        ([50, 50, 50, 50, 50], 0, "((((a*b)*c)*d)*e)"),
        ([50, 50, 50, 50, 50], 1000, "((((a*b)*c)*d)*e)"),
        ([50, 50, 50, 50, 0], 0, "((((a*b)*c)*d)*e)"),
        ([50, 50, 50, 50, 0], 1, "((((a*b)*c)*d)*e)"),
    ]))
    suite.add("12_numeric", "huge_diff_cancel", format_cases([
        ([50, 50, 50, 50, 50], 0, "((a*(b*c))-(d*e))"),
        ([50, 50, 50, 50, 1], 0, "((a*b)-((c*d)*e))"),
        ([50, 50, 25, 10, 10], 0, "((a*b)-((c*d)*e))"),
        ([50, 50, 25, 10, 9], 250, "((a*b)-((c*d)*e))"),
        ([50, 50, 25, 10, 9], 251, "((a*b)-((c*d)*e))"),
    ]))
    suite.add("12_numeric", "negative_6m", format_cases([
        ([0, 50, 50, 50, 50], 0, "(a-(((b*c)*d)*e))"),
        ([0, 50, 50, 50, 50], 1000, "(a-(((b*c)*d)*e))"),
        ([1, 50, 50, 50, 50], 1, "((((a*b)*c)*d)*e)"),
        ([50, 50, 50, 50, 50], 50, "((a*b)-((c*d)-e))"),
        ([50, 50, 50, 50, 50], 100, "((a*b)-((c*d)-e))"),
    ]))

    long_cases = []
    for k in range(3000):
        a = 45 + (k % 6)
        b = 38 + ((k // 6) % 6)
        c = 30 + ((k // 36) % 6)
        d = 21 + ((k // 216) % 6)
        e = 11 + (k % 9)
        t = 800 + (k % 201)
        expr = "((((a-b)-c)-d)-e)" if k % 2 == 0 else "(((a*b)-(c*d))-e)"
        long_cases.append(([a, b, c, d, e], t, expr))
    suite.add("13_long_run", "repeated_n5_hard", format_cases(long_cases))

    extreme_cases = [
        ([50, 49, 48, 47, 46], 1000, "((((a-b)*c)+d)-e)"),
        ([50, 49, 48, 47, 46], 0, "((((a-b)*c)+d)-e)"),
        ([50, 49, 48, 47, 46], 999, "(((a*b)-(c*d))-e)"),
        ([50, 50, 50, 2, 1], 1000, "((a*b)-((c*d)+e))"),
        ([0, 50, 0, 50, 50], 1000, "(((a-b)*(c-d))-e)"),
        ([0, 50, 0, 20, 0], 1000, "(((a-b)*(c-d))+e)"),
        ([50, 49, 25, 49, 50], 0, "((a*b)-((c+d)*e))"),
        ([50, 49, 24, 25, 50], 0, "((a*b)-((c+d)*e))"),
    ] * 250
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_cases))

    suite.add("15_envelope", "crlf_tabs_leading_zeros",
              "03\t02\t03\t04\t014\t  \r\n  ((a+b)*c)\t\r\n02\t04\t03\t011\r\n(a-b) \r\n01\t02\t02\r\na\r\n00\t00  \r\n",
              raw=True)
    suite.add("15_envelope", "no_trailing_newline",
              "3 2 3 4 14\n((a+b)*c)\n2 4 3 11\n(a-b)\n0 0",
              raw=True)
    suite.add("15_envelope", "leading_trailing_ws",
              "\t \r\n  5\t00\t05\t10\t15\t20\t0500 \t\r\n\t((((a+b)+c)+d)*e) \r\n0 0\r\n",
              raw=True)

    suite.add("16_recursion", "left_skew_depth4", format_cases([
        ([1, 2, 4, 8, 16], 11, "((((a-b)-c)-d)-e)"),
        ([1, 2, 4, 8, 16], 21, "((((a-b)-c)-d)-e)"),
        ([2, 3, 5, 7, 11], 19, "((((a-b)+c)-d)+e)"),
        ([2, 3, 5, 7, 11], 100, "((((a*b)-c)*d)-e)"),
        ([3, 4, 6, 9, 12], 54, "((((a+b)*c)-d)-e)"),
    ]))
    suite.add("16_recursion", "right_skew_depth4", format_cases([
        ([1, 2, 4, 8, 16], 11, "(a-(b-(c-(d-e))))"),
        ([1, 2, 4, 8, 16], 21, "(a-(b-(c-(d-e))))"),
        ([2, 3, 5, 7, 11], 19, "(a-(b+(c-(d+e))))"),
        ([2, 3, 5, 7, 11], 100, "(a*(b-(c*(d-e))))"),
        ([3, 4, 6, 9, 12], 54, "(a+(b*(c-(d-e))))"),
    ]))

    suite.skip(
        "17_memory",
        "The statement fixes n <= 5 and expression length <= 17, so no test case can require a large solver allocation.",
    )
    suite.skip(
        "18_precision",
        "All inputs and operators (+, -, *) are exact integers with no division, roots, or floating-point rounding.",
    )
    suite.skip(
        "19_collision",
        "Each expression has at most 5 distinct lowercase letters, so no hash table or collision-prone key lookup is needed.",
    )

    suite.add("20_heuristic_trap", "double_negative_product", format_cases([
        ([1, 2, 10, 11], 90, "((a-b)*(c-d))"),
        ([1, 3, 7, 12], 72, "((a-b)*(c-d))"),
        ([2, 5, 8, 15], 30, "((a-b)*(c-d))"),
        ([0, 4, 9, 20], 99, "((a-b)*(c-d))"),
    ]))
    suite.add("20_heuristic_trap", "middle_factor_needed", format_cases([
        ([2, 5, 10], 70, "((a+b)*c)"),
        ([3, 4, 9], 52, "((a+b)*c)"),
        ([2, 7, 11, 13], 253, "(((a+b)+c)*d)"),
        ([3, 5, 8, 12], 208, "(((a+b)+c)*d)"),
    ]))
    suite.add("20_heuristic_trap", "non_greedy_cancel", format_cases([
        ([2, 3, 5, 7, 11], 1, "(((a*b)-(c*d))+e)"),
        ([4, 6, 9, 13, 17], 0, "(((a*b)-(c*d))-e)"),
        ([5, 8, 11, 14, 19], 2, "(((a*b)-(c*d))+e)"),
        ([10, 13, 16, 19, 23], 3, "(((a*b)-(c*d))+e)"),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
