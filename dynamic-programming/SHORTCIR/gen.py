#!/usr/bin/env python3
from __future__ import annotations

import itertools
import math
import random
import re
import sys
from decimal import Decimal, getcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

getcontext().prec = 80

TOKEN_RE = re.compile(r"[a-z]+|\(|\)")

SAMPLE_INPUT = """3
(a and b) or c
a 0.3
b 0.4
c 0.5
(a or b) and (not d or c)
a 0.5
b 0.3
c 0.8
d 0.25
ab or bc or cd
ab 0.3
bc 0.1
cd 0.2
"""

SAMPLE_OUTPUT = """1.650000
2.280000
2.260000
"""


def parse_expression(expr: str):
    tokens = TOKEN_RE.findall(expr)
    pos = 0
    seen_vars = []
    seen_set = set()

    def parse_or():
        nonlocal pos
        node = parse_and()
        children = [node]
        while pos < len(tokens) and tokens[pos] == "or":
            pos += 1
            children.append(parse_and())
        return ("or", children) if len(children) > 1 else children[0]

    def parse_and():
        nonlocal pos
        node = parse_not()
        children = [node]
        while pos < len(tokens) and tokens[pos] == "and":
            pos += 1
            children.append(parse_not())
        return ("and", children) if len(children) > 1 else children[0]

    def parse_not():
        nonlocal pos
        neg = False
        while pos < len(tokens) and tokens[pos] == "not":
            pos += 1
            neg = not neg
        if tokens[pos] == "(":
            pos += 1
            inner = parse_or()
            assert tokens[pos] == ")"
            pos += 1
        else:
            name = tokens[pos]
            pos += 1
            if name not in seen_set:
                seen_set.add(name)
                seen_vars.append(name)
            inner = ("var", name, False)
        return push_not(inner, neg) if neg else inner

    def push_not(node, neg: bool):
        if not neg:
            return node
        kind = node[0]
        if kind == "var":
            return ("var", node[1], not node[2])
        flipped = "or" if kind == "and" else "and"
        return (flipped, [push_not(ch, True) for ch in node[1]])

    tree = parse_or()
    assert pos == len(tokens), f"leftover tokens at {pos}: {tokens[pos:pos+5]}"
    return tree, seen_vars


def parse_expression_iter(expr: str):
    tokens = TOKEN_RE.findall(expr)
    seen_vars = []
    seen_set = set()
    ops = []
    rpn = []
    prec = {"or": 1, "and": 2, "not": 3}
    for tok in tokens:
        if tok == "(":
            ops.append(tok)
        elif tok == ")":
            while ops and ops[-1] != "(":
                rpn.append(("op", ops.pop()))
            ops.pop()
        elif tok == "not":
            ops.append(tok)
        elif tok in ("and", "or"):
            p = prec[tok]
            while ops and ops[-1] != "(" and prec[ops[-1]] >= p:
                rpn.append(("op", ops.pop()))
            ops.append(tok)
        else:
            if tok not in seen_set:
                seen_set.add(tok)
                seen_vars.append(tok)
            rpn.append(("var", tok))
    while ops:
        rpn.append(("op", ops.pop()))

    stack = []
    for kind, val in rpn:
        if kind == "var":
            stack.append(("var", val, False))
        elif val == "not":
            child = stack.pop()
            stack.append(("not", child))
        else:
            right = stack.pop()
            left = stack.pop()
            stack.append((val, left, right))

    root_raw = stack[0]
    root_kind = None
    clauses = []

    work = [(root_raw, False)]
    def collect_flat(node, neg, target_op):
        out = []
        st = [(node, neg)]
        while st:
            cur, cneg = st.pop()
            k = cur[0]
            if k == "not":
                st.append((cur[1], not cneg))
            elif k == "var":
                out.append(("var", cur[1], cur[2] ^ cneg))
            else:
                eff = ("or" if k == "and" else "and") if cneg else k
                if eff == target_op:
                    st.append((cur[2], cneg))
                    st.append((cur[1], cneg))
                else:
                    out.append((eff, cur, cneg))
        return out

    cur, cneg = root_raw, False
    while cur[0] == "not":
        cur = cur[1]
        cneg = not cneg
    if cur[0] == "var":
        return "var", [[(cur[1], cur[2] ^ cneg)]], seen_vars

    root_kind = ("or" if cur[0] == "and" else "and") if cneg else cur[0]
    inner_kind = "and" if root_kind == "or" else "or"
    top_items = collect_flat(cur, cneg, root_kind)
    for item in top_items:
        if item[0] == "var":
            clauses.append([(item[1], item[2])])
        else:
            sub = collect_flat(item[1], item[2], inner_kind)
            lits = []
            for lit in sub:
                assert lit[0] == "var"
                lits.append((lit[1], lit[2]))
            clauses.append(lits)
    return root_kind, clauses, seen_vars


def solve_cnf_dnf_decimal(root_kind: str, clauses, probs_dec):
    if root_kind == "var":
        return Decimal(1)
    is_dnf = root_kind == "or"
    clause_stats = []
    for lits in clauses:
        if is_dnf:
            qs = [Decimal(1) - probs_dec[v] if neg else probs_dec[v] for v, neg in lits]
            qs.sort()
            exp_cost = Decimal(0)
            t_prob = Decimal(1)
            for q in qs:
                exp_cost += t_prob
                t_prob *= q
            clause_stats.append((exp_cost / t_prob, exp_cost, t_prob))
        else:
            rs = [probs_dec[v] if neg else Decimal(1) - probs_dec[v] for v, neg in lits]
            rs.sort()
            exp_cost = Decimal(0)
            f_prob = Decimal(1)
            for r in rs:
                exp_cost += f_prob
                f_prob *= r
            clause_stats.append((exp_cost / f_prob, exp_cost, f_prob))
    clause_stats.sort(key=lambda item: item[0])
    total = Decimal(0)
    rem = Decimal(1)
    for _, exp_cost, sc_prob in clause_stats:
        total += rem * exp_cost
        rem *= Decimal(1) - sc_prob
    return total


def brute_force_order_expected(root_kind: str, clauses, probs_float):
    if root_kind == "var":
        return 1.0
    is_dnf = root_kind == "or"
    v2c = {}
    q_map = {}
    c_len = []
    for ci, lits in enumerate(clauses):
        c_len.append(len(lits))
        for v, neg in lits:
            v2c[v] = ci
            pv = probs_float[v]
            lit_true = (1.0 - pv) if neg else pv
            q_map[v] = lit_true if is_dnf else (1.0 - lit_true)
    all_vars = list(v2c.keys())
    m = len(clauses)
    best = float("inf")
    for order in itertools.permutations(all_vars):
        done_sc = [0.0] * m
        alive = [1.0] * m
        seen = [0] * m
        prod_sc = [1.0] * m
        exp = 0.0
        for v in order:
            ci = v2c[v]
            p_not_stopped = 1.0
            for cj in range(m):
                if cj != ci:
                    p_not_stopped *= 1.0 - done_sc[cj]
            exp += alive[ci] * p_not_stopped
            qv = q_map[v]
            alive[ci] *= qv
            prod_sc[ci] *= qv
            seen[ci] += 1
            if seen[ci] == c_len[ci]:
                done_sc[ci] = prod_sc[ci]
        if exp < best:
            best = exp
    return best


def oracle(text: str) -> str:
    raw_lines = [line.strip() for line in text.splitlines() if line.strip()]
    idx = 0
    t = int(raw_lines[idx])
    idx += 1
    out = []
    for _ in range(t):
        expr = raw_lines[idx]
        idx += 1
        root_kind, clauses, seen_vars = parse_expression_iter(expr)
        probs = {}
        for _ in range(len(seen_vars)):
            parts = raw_lines[idx].split()
            idx += 1
            probs[parts[0]] = Decimal(parts[1])
        ans = solve_cnf_dnf_decimal(root_kind, clauses, probs)
        out.append(f"{float(ans):.6f}")
    return "\n".join(out) + "\n"


def format_case(expr: str, vars_probs, sep="\n", kv_sep=" ", shuffle_rng=None) -> str:
    items = list(vars_probs)
    if shuffle_rng is not None:
        shuffle_rng.shuffle(items)
    lines = [expr] + [f"{name}{kv_sep}{prob}" for name, prob in items]
    return sep.join(lines)


def pack(cases, sep="\n", trailing="\n") -> str:
    return f"{len(cases)}{sep}" + sep.join(cases) + trailing


def make_names(count: int, length: int = 5, prefix: str = "") -> list[str]:
    reserved = {"and", "or", "not"}
    names = []
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    num = 0
    while len(names) < count:
        x = num
        num += 1
        chars = []
        body_len = length - len(prefix)
        for _ in range(body_len):
            chars.append(alphabet[x % 26])
            x //= 26
        name = prefix + "".join(reversed(chars))
        if name not in reserved:
            names.append(name)
    return names


def build_normal_expr(clause_sizes, names, is_dnf: bool, neg_flags=None, compact=False, rng=None):
    outer = " or " if is_dnf else " and "
    inner = " and " if is_dnf else " or "
    if compact:
        outer = "or" if is_dnf else "and"
        inner = "and" if is_dnf else "or"
    idx = 0
    clauses = []
    for sz in clause_sizes:
        lits = []
        for _ in range(sz):
            name = names[idx]
            neg = neg_flags[idx] if neg_flags is not None else False
            idx += 1
            if neg:
                lits.append(f"(not {name})" if compact else f"not {name}")
            else:
                lits.append(f"({name})" if compact else name)
        clause = inner.join(lits)
        if len(clause_sizes) > 1 and sz > 1:
            clause = f"({clause})"
        clauses.append(clause)
    return outer.join(clauses)


def pad_parens_to(expr: str, target_len: int) -> str:
    rem = target_len - len(expr)
    if rem <= 1:
        return expr
    pairs = rem // 2
    return ("(" * pairs) + expr + (")" * pairs)


def fmt_prob(val: float, digits: int = 6) -> str:
    s = f"{val:.{digits}f}"
    if float(s) <= 0.0:
        return "0." + "0" * (digits - 1) + "1"
    if float(s) >= 1.0:
        return "0." + "9" * digits
    return s


def make_random_case(rng: random.Random, max_vars: int = 12, min_vars: int = 1):
    n = rng.randint(min_vars, max_vars)
    is_dnf = rng.randint(0, 1) == 1
    sizes = []
    rem = n
    while rem > 0:
        sz = rng.randint(1, min(rem, max(1, rng.randint(1, rem))))
        sizes.append(sz)
        rem -= sz
    names = make_names(n, length=rng.randint(1, 5))
    if rng.random() < 0.2:
        names = [f"x{''}" for _ in range(0)]
        names = make_names(n, length=3)
    rng.shuffle(names)
    negs = [rng.random() < 0.4 for _ in range(n)]
    compact = rng.random() < 0.15
    expr = build_normal_expr(sizes, names, is_dnf, negs, compact=compact)
    if rng.random() < 0.25:
        expr = "(" + expr + ")"
    vps = []
    for name in names:
        mode = rng.randint(0, 3)
        if mode == 0:
            p = rng.uniform(0.01, 0.99)
            vps.append((name, fmt_prob(p, 6)))
        elif mode == 1:
            p = rng.uniform(0.0001, 0.02)
            vps.append((name, fmt_prob(p, 6)))
        elif mode == 2:
            p = rng.uniform(0.98, 0.9999)
            vps.append((name, fmt_prob(p, 6)))
        else:
            p = rng.choice([0.1, 0.2, 0.25, 0.3, 0.5, 0.7, 0.75, 0.8, 0.9])
            vps.append((name, str(p)))
    return format_case(expr, vps, shuffle_rng=rng)


def self_check():
    got_sample = oracle(SAMPLE_INPUT)
    assert got_sample == SAMPLE_OUTPUT, f"sample mismatch:\n{got_sample!r}\nvs\n{SAMPLE_OUTPUT!r}"
    for expr, vps in [
        ("(a and b) or c", {"a": 0.3, "b": 0.4, "c": 0.5}),
        ("(a or b) and (not d or c)", {"a": 0.5, "b": 0.3, "c": 0.8, "d": 0.25}),
        ("ab or bc or cd", {"ab": 0.3, "bc": 0.1, "cd": 0.2}),
    ]:
        rk, cl, _ = parse_expression_iter(expr)
        dec_ans = float(solve_cnf_dnf_decimal(rk, cl, {k: Decimal(str(v)) for k, v in vps.items()}))
        bf_ans = brute_force_order_expected(rk, cl, vps)
        assert abs(dec_ans - bf_ans) < 1e-12, f"bf mismatch on {expr}: {dec_ans} vs {bf_ans}"
    rng = random.Random(12345)
    for _ in range(40):
        n = rng.randint(1, 6)
        is_dnf = rng.randint(0, 1) == 1
        sizes = []
        rem = n
        while rem > 0:
            sz = rng.randint(1, min(3, rem))
            sizes.append(sz)
            rem -= sz
        names = make_names(n, length=2)
        negs = [rng.randint(0, 1) == 1 for _ in range(n)]
        expr = build_normal_expr(sizes, names, is_dnf, negs)
        vps = {name: round(rng.uniform(0.05, 0.95), 4) for name in names}
        rk, cl, _ = parse_expression_iter(expr)
        dec_ans = float(solve_cnf_dnf_decimal(rk, cl, {k: Decimal(str(v)) for k, v in vps.items()}))
        bf_ans = brute_force_order_expected(rk, cl, vps)
        assert abs(dec_ans - bf_ans) < 1e-12, f"rand bf mismatch on {expr}: {dec_ans} vs {bf_ans}"
    assert oracle("1\na\na 0.42\n") == "1.000000\n"
    assert oracle("1\nnot a\na 0.42\n") == "1.000000\n"


def make_full_case(expr_len_target: int, n_vars: int, is_dnf: bool, clause_size: int,
                   prob_fn, neg_fn=None, pad_mode: str = "parens", rng=None) -> str:
    names = make_names(n_vars, length=5)
    sizes = []
    rem = n_vars
    while rem > 0:
        sz = min(clause_size, rem)
        sizes.append(sz)
        rem -= sz
    negs = [neg_fn(i) if neg_fn else False for i in range(n_vars)]
    expr = build_normal_expr(sizes, names, is_dnf, negs)
    if len(expr) < expr_len_target:
        if pad_mode == "parens":
            expr = pad_parens_to(expr, expr_len_target)
        else:
            extra = expr_len_target - len(expr)
            expr = (" " * (extra // 2)) + expr + (" " * (extra - extra // 2))
    assert len(expr) <= 30000, f"expr too long: {len(expr)}"
    vps = [(name, prob_fn(i)) for i, name in enumerate(names)]
    return format_case(expr, vps, shuffle_rng=rng)


def main():
    self_check()
    suite = Suite(
        "SHORTCIR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=2250000,
        max_output_bytes=600,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_var", pack([format_case("a", [("a", "0.5")])]))
    suite.add("02_tiny", "single_neg", pack([format_case("not a", [("a", "0.3")])]))
    suite.add("02_tiny", "double_paren", pack([format_case("((a))", [("a", "0.7")])]))
    suite.add("02_tiny", "double_not", pack([format_case("not not a", [("a", "0.2")])]))
    suite.add("02_tiny", "pair_and", pack([format_case("a and b", [("a", "0.2"), ("b", "0.8")])]))
    suite.add("02_tiny", "pair_or", pack([format_case("a or b", [("a", "0.2"), ("b", "0.8")])]))
    suite.add("02_tiny", "pair_neg_and", pack([format_case("not a and not b", [("a", "0.2"), ("b", "0.8")])]))
    suite.add("02_tiny", "pair_neg_or", pack([format_case("not a or not b", [("a", "0.2"), ("b", "0.8")])]))

    names_1k = make_names(1000, length=5)
    suite.add(
        "03_boundary",
        "one_case_and_1000",
        pack([format_case(" and ".join(names_1k), [(v, fmt_prob(0.001 + 0.00099 * i, 6)) for i, v in enumerate(names_1k)])]),
    )
    suite.add(
        "03_boundary",
        "one_case_or_1000",
        pack([format_case(" or ".join(names_1k), [(v, fmt_prob(0.001 + 0.00099 * i, 6)) for i, v in enumerate(names_1k)])]),
    )
    suite.add(
        "03_boundary",
        "dnf_500x2",
        pack([format_case(
            build_normal_expr([2] * 500, names_1k, True),
            [(v, fmt_prob(0.05 + 0.0009 * i, 6)) for i, v in enumerate(names_1k)],
        )]),
    )
    suite.add(
        "03_boundary",
        "cnf_500x2",
        pack([format_case(
            build_normal_expr([2] * 500, names_1k, False),
            [(v, fmt_prob(0.05 + 0.0009 * i, 6)) for i, v in enumerate(names_1k)],
        )]),
    )
    suite.add(
        "03_boundary",
        "t50_single_vars",
        pack([format_case("z", [("z", fmt_prob(0.01 * (i + 1), 6))]) for i in range(50)]),
    )
    suite.add(
        "03_boundary",
        "len1_and_len5_names",
        pack([format_case(
            "(a and zzzzz) or (b and yyyyy) or (c and not xxxxx)",
            [("a", "0.1"), ("zzzzz", "0.9"), ("b", "0.5"), ("yyyyy", "0.4"), ("c", "0.8"), ("xxxxx", "0.2")],
        )]),
    )

    rng_s = random.Random(20260401)
    suite.add(
        "04_structured",
        "sorted_asc_desc_equal",
        pack([
            format_case(build_normal_expr([10] * 10, names_1k[:100], True),
                        [(names_1k[i], fmt_prob(0.01 + 0.009 * i, 6)) for i in range(100)]),
            format_case(build_normal_expr([10] * 10, names_1k[:100], False),
                        [(names_1k[i], fmt_prob(0.99 - 0.009 * i, 6)) for i in range(100)]),
            format_case(build_normal_expr([5] * 20, names_1k[:100], True),
                        [(names_1k[i], "0.5") for i in range(100)]),
            format_case(build_normal_expr([5] * 20, names_1k[:100], False),
                        [(names_1k[i], "0.25" if i % 2 == 0 else "0.75") for i in range(100)]),
        ]),
    )
    kw_names = ["andy", "band", "order", "knot", "ornot", "sand", "candy", "north", "for", "noty", "andor", "land"]
    suite.add(
        "04_structured",
        "keyword_substrings",
        pack([format_case(
            build_normal_expr([3, 3, 3, 3], kw_names, True, [i % 2 == 1 for i in range(12)]),
            [(name, fmt_prob(0.08 * (i + 1), 6)) for i, name in enumerate(kw_names)],
            shuffle_rng=rng_s,
        )]),
    )
    suite.add(
        "04_structured",
        "clustered_probs",
        pack([format_case(
            build_normal_expr([4] * 25, names_1k[:100], True),
            [(names_1k[i], "0.01" if i < 50 else "0.99") for i in range(100)],
        )]),
    )
    suite.add(
        "04_structured",
        "equal_ratio_clauses",
        pack([format_case(
            "(a and b) or (c and d) or e",
            [("a", "0.5"), ("b", "0.5"), ("c", "0.5"), ("d", "0.5"), ("e", "0.5")],
        )]),
    )

    suite.add(
        "05_adversarial",
        "underflow_clauses_dnf",
        pack([
            format_case(
                build_normal_expr([100] * 10, names_1k, True),
                [(names_1k[i], "0.001" if i < 500 else "0.002") for i in range(1000)],
            ),
            format_case(
                build_normal_expr([50] * 20, names_1k, True),
                [(names_1k[i], fmt_prob(0.005 + 0.0001 * (i % 50), 6)) for i in range(1000)],
            ),
            format_case(
                build_normal_expr([10] * 100, names_1k, True),
                [(names_1k[i], "0.01") for i in range(1000)],
            ),
        ]),
    )
    suite.add(
        "05_adversarial",
        "underflow_clauses_cnf",
        pack([
            format_case(
                build_normal_expr([100] * 10, names_1k, False),
                [(names_1k[i], "0.999" if i < 500 else "0.998") for i in range(1000)],
            ),
            format_case(
                build_normal_expr([50] * 20, names_1k, False),
                [(names_1k[i], fmt_prob(0.995 - 0.0001 * (i % 50), 6)) for i in range(1000)],
            ),
        ]),
    )
    suite.add(
        "05_adversarial",
        "no_space_parens_shuffled",
        pack([
            format_case(
                build_normal_expr([5] * 20, names_1k[:100], True, [i % 3 == 0 for i in range(100)], compact=True),
                [(names_1k[i], fmt_prob(0.01 + 0.009 * i, 6)) for i in range(100)],
                shuffle_rng=random.Random(77),
            ),
            format_case(
                build_normal_expr([5] * 20, names_1k[:100], False, [i % 3 == 1 for i in range(100)], compact=True),
                [(names_1k[i], fmt_prob(0.99 - 0.009 * i, 6)) for i in range(100)],
                shuffle_rng=random.Random(78),
            ),
        ]),
    )
    suite.add(
        "05_adversarial",
        "reverse_var_order",
        pack([format_case(
            build_normal_expr([4] * 250, names_1k, True, [i % 2 == 1 for i in range(1000)]),
            [(names_1k[i], fmt_prob(0.001 + 0.00099 * i, 6)) for i in range(999, -1, -1)],
        )]),
    )

    def make_random_block(rng: random.Random, count: int) -> str:
        cases = [make_random_case(rng, max_vars=20, min_vars=1) for _ in range(count)]
        return pack(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=50)

    def make_exhaustive():
        probs2 = [("a", "0.2"), ("b", "0.7")]
        for op in ("and", "or"):
            for mask in range(4):
                la = "not a" if (mask & 1) else "a"
                lb = "not b" if (mask & 2) else "b"
                yield (f"v2_{op}_m{mask}", pack([format_case(f"{la} {op} {lb}", probs2)]))
        probs3 = [("a", "0.2"), ("b", "0.5"), ("c", "0.8")]
        for is_dnf in (True, False):
            kind = "dnf" if is_dnf else "cnf"
            outer = " or " if is_dnf else " and "
            inner = " and " if is_dnf else " or "
            for mask in range(8):
                la = "not a" if (mask & 1) else "a"
                lb = "not b" if (mask & 2) else "b"
                lc = "not c" if (mask & 4) else "c"
                expr = f"({la}{inner}{lb}){outer}{lc}"
                yield (f"v3_{kind}_m{mask}", pack([format_case(expr, probs3)]))

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20260801)
    max_in_cases = []
    for ci in range(50):
        is_dnf = (ci % 2 == 0)
        csz = 1 if ci % 5 == 0 else (10 if ci % 3 == 0 else 4)
        case_text = make_full_case(
            30000,
            1000,
            is_dnf,
            csz,
            lambda i, c=ci: fmt_prob(0.01 + 0.98 * ((i * 37 + c * 17) % 997) / 997.0, 6),
            neg_fn=lambda i, c=ci: ((i + c) % 3 == 0),
            pad_mode="parens",
            rng=rng_max,
        )
        max_in_cases.append(case_text)
    suite.add("08_max_input", "t50_len30000_n1000", pack(max_in_cases))

    max_out_cases = []
    for ci in range(50):
        if ci % 2 == 0:
            expr = " and ".join(names_1k)
            vps = [(v, "0.999999999999") for v in names_1k]
        else:
            expr = " or ".join(names_1k)
            vps = [(v, "0.000000000001") for v in names_1k]
        max_out_cases.append(format_case(expr, vps))
    suite.add("09_max_output", "t50_ans1000", pack(max_out_cases))

    suite.add(
        "10_format",
        "blanks_spaces_tabs",
        "\n\n3  \n\n  ( a   and   b )   or   c  \n\na\t0.3\n\nb   0.4\nc\t\t0.5\n\n"
        "  (a or b) and (not d or c)\n a 0.5 \n b 0.3\nc 0.8\nd 0.25\n\n"
        "ab   or\tbc\tor\tcd\nab\t0.3\nbc\t0.1\ncd\t0.2\n\n",
        raw=True,
        expected=SAMPLE_OUTPUT,
    )
    suite.add(
        "10_format",
        "crlf_sample",
        SAMPLE_INPUT.replace("\n", "\r\n"),
        raw=True,
        expected=SAMPLE_OUTPUT,
    )

    state_cases = []
    for i in range(10):
        if i % 2 == 0:
            state_cases.append(format_case(
                "(a and b) or (c and d)",
                [("a", "0.2"), ("b", "0.3"), ("c", "0.7"), ("d", "0.8")],
            ))
        else:
            state_cases.append(format_case(
                "(e or f) and (not g or h)",
                [("e", "0.6"), ("f", "0.1"), ("g", "0.9"), ("h", "0.4")],
            ))
    suite.add("11_state", "alternating_repeat", pack(state_cases))
    suite.add(
        "11_state",
        "reuse_same_names_diff_probs",
        pack([
            format_case("a and b and c", [("a", "0.1"), ("b", "0.5"), ("c", "0.9")]),
            format_case("a and b and c", [("a", "0.9"), ("b", "0.5"), ("c", "0.1")]),
            format_case("a or b or c", [("a", "0.1"), ("b", "0.5"), ("c", "0.9")]),
            format_case("a or b or c", [("a", "0.9"), ("b", "0.5"), ("c", "0.1")]),
            format_case("not a and b", [("a", "0.1"), ("b", "0.2")]),
            format_case("a and not b", [("a", "0.1"), ("b", "0.2")]),
        ]),
    )

    suite.add(
        "12_numeric",
        "extreme_probs",
        pack([
            format_case("a and b and c", [("a", "0.000000000001"), ("b", "0.5"), ("c", "0.999999999999")]),
            format_case("a or b or c", [("a", "0.000000000001"), ("b", "0.5"), ("c", "0.999999999999")]),
            format_case(
                build_normal_expr([200] * 5, names_1k, True),
                [(names_1k[i], "0.0001" if i < 600 else "0.001") for i in range(1000)],
            ),
            format_case(
                build_normal_expr([5] * 20, names_1k[:100], True),
                [(names_1k[i], "0.999999999") for i in range(100)],
            ),
            format_case(
                build_normal_expr([10] * 10, names_1k[:100], False),
                [(names_1k[i], "0.000000001") for i in range(100)],
            ),
        ]),
    )
    suite.add(
        "12_numeric",
        "tiny_exp_underflow_dnf",
        pack([format_case(
            build_normal_expr([500, 500], names_1k, True),
            [(names_1k[i], "0.001" if i < 500 else "0.002") for i in range(1000)],
        )]),
    )

    rng_lr = random.Random(20261301)
    long_run_cases = []
    for ci in range(50):
        is_dnf = ci % 2 == 0
        csz = [1, 2, 3, 5, 10, 20, 50, 100][ci % 8]
        long_run_cases.append(make_full_case(
            29950,
            1000,
            is_dnf,
            csz,
            lambda i, c=ci: fmt_prob(0.05 + 0.9 * rng_lr.random(), 6),
            neg_fn=lambda i: rng_lr.random() < 0.5,
            pad_mode="parens",
            rng=rng_lr,
        ))
    suite.add("13_long_run", "t50_mixed_n1000", pack(long_run_cases))

    extreme_cases = []
    for ci in range(50):
        is_dnf = ci % 2 == 0
        case_text = make_full_case(
            30000,
            1000,
            is_dnf,
            1000,
            lambda i, c=ci: ("0.999999999999" if is_dnf else "0.000000000001"),
            neg_fn=lambda i: False,
            pad_mode="parens",
            rng=random.Random(20261400 + ci),
        )
        extreme_cases.append(case_text)
    suite.add("14_extreme", "t50_len30000_n1000_maxout", pack(extreme_cases))

    env_text = (
        "\r\n\t003  \r\n"
        "\r\n\t( a and b )\tor\tc\t\r\n"
        "a\t00.3000000000\r\n"
        "b   0.4000000\r\n"
        "c\t0.5\r\n\r\n"
        "(a or b) and (not d or c)\r\n"
        "a 5.0e-1\r\n"
        "b 3.0E-1\r\n"
        "c 0.800000000\r\n"
        "d 0.25\r\n"
        "ab or bc or cd\r\n"
        "ab 0.3\r\n"
        "bc 0.1\r\n"
        "cd 0.2"
    )
    suite.add("15_envelope", "eof_crlf_tabs_leading_zeros", env_text, raw=True, expected=SAMPLE_OUTPUT)

    deep_parens = pad_parens_to("a", 29999)
    deep_chain = pad_parens_to(" and ".join(names_1k), 29998)
    deep_nots = ("not " * 4999) + "a"
    suite.add(
        "16_recursion",
        "deep_parens_and_nots",
        pack([
            format_case(deep_parens, [("a", "0.4")]),
            format_case(deep_chain, [(v, "0.99") for v in names_1k]),
            format_case(deep_nots, [("a", "0.3")]),
        ]),
    )

    mem_cases = []
    for ci in range(50):
        expr = " and ".join(f"(not {v})" for v in names_1k)
        expr = pad_parens_to(expr, 30000)
        mem_cases.append(format_case(expr, [(v, fmt_prob(0.1 + 0.8 * ((i + ci) % 100) / 100.0, 6)) for i, v in enumerate(names_1k)]))
    suite.add("17_memory", "t50_max_tokens", pack(mem_cases))

    suite.add(
        "18_precision",
        "near_ties_and_scales",
        pack([
            format_case(
                "(a and b) or (c and d) or (e and f)",
                [("a", "0.500001"), ("b", "0.500000"), ("c", "0.500000"), ("d", "0.500001"), ("e", "0.500000"), ("f", "0.500000")],
            ),
            format_case(
                "(a and b and c and d) or (e and f)",
                [("a", "0.999999"), ("b", "0.999999"), ("c", "0.999999"), ("d", "0.999999"), ("e", "0.9999999"), ("f", "0.9999999")],
            ),
            format_case(
                build_normal_expr([10] * 10, names_1k[:100], True),
                [(names_1k[i], "0.000001" if i % 2 == 0 else "0.999999") for i in range(100)],
            ),
            format_case(
                build_normal_expr([10] * 10, names_1k[:100], False),
                [(names_1k[i], "0.000001" if i % 2 == 0 else "0.999999") for i in range(100)],
            ),
            format_case(
                "a and b and c and d and e",
                [("a", "0.9999999999"), ("b", "0.9999999999"), ("c", "0.9999999999"), ("d", "0.9999999999"), ("e", "0.9999999999")],
            ),
            format_case(
                "(a and b) or (c and d)",
                [("a", "0.123456789012"), ("b", "0.987654321098"), ("c", "0.111111111111"), ("d", "0.888888888889")],
            ),
        ]),
    )

    col_names = []
    for p1 in "abcdefghij":
        for p2 in "abcdefghij":
            for p3 in "abcdefghij":
                col_names.append(p1 + p2 + p3 + "zz")
    suite.add(
        "19_collision",
        "clustered_5char_keys",
        pack([
            format_case(
                build_normal_expr([5] * 200, col_names, True),
                [(col_names[i], fmt_prob(0.01 + 0.0009 * i, 6)) for i in range(999, -1, -1)],
            ),
            format_case(
                build_normal_expr([5] * 200, col_names, False),
                [(col_names[i], fmt_prob(0.99 - 0.0009 * i, 6)) for i in range(1000)],
            ),
        ]),
    )

    suite.add(
        "20_heuristic_trap",
        "cost_vs_prob_vs_size",
        pack([
            format_case(
                "(a and b and c) or d",
                [("a", "0.9"), ("b", "0.9"), ("c", "0.9"), ("d", "0.2")],
            ),
            format_case(
                "(a and b) or (c and d and e)",
                [("a", "0.5"), ("b", "0.01"), ("c", "0.99"), ("d", "0.99"), ("e", "0.99")],
            ),
            format_case(
                "(a and b) or (c and d and e and f)",
                [("a", "0.8"), ("b", "0.8"), ("c", "0.9"), ("d", "0.9"), ("e", "0.9"), ("f", "0.9")],
            ),
            format_case(
                "(a or b or c) and d",
                [("a", "0.1"), ("b", "0.1"), ("c", "0.1"), ("d", "0.8")],
            ),
            format_case(
                "(not a and b) or (not c and d)",
                [("a", "0.99"), ("b", "0.99"), ("c", "0.01"), ("d", "0.01")],
            ),
            format_case(
                "(a or b) and (c or d)",
                [("a", "0.9"), ("b", "0.05"), ("c", "0.1"), ("d", "0.05")],
            ),
        ]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, {report['unique_inputs']} unique, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
