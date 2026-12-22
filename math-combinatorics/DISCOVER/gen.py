#!/usr/bin/env python3
"""Level-2 hard-case suite generator for SPOJ DISCOVER."""
import math
import random
import re
import sys
from pathlib import Path

import mpmath as mp

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

mp.mp.dps = 30
PI = mp.pi
E = mp.e


def fmt_ans(val):
    v = float(val)
    if abs(v) < 0.5e-6:
        v = 0.0
    s = f"{v:.6f}"
    if s == "-0.000000":
        s = "0.000000"
    return s


def near_half_ulp(val):
    scaled = abs(mp.mpf(val)) * mp.mpf(10**6)
    frac = scaled - mp.floor(scaled)
    return abs(frac - mp.mpf("0.5")) < mp.mpf("1e-7")


def eval_expr_mp(expr, x):
    """Independent Python evaluator using mpmath (for safe oracle checks)."""
    s = expr.replace("^", "**")
    s = re.sub(r"\bln\(", "mp_log(", s)
    s = re.sub(r"\basin\(", "mp_asin(", s)
    s = re.sub(r"\bacos\(", "mp_acos(", s)
    s = re.sub(r"\batan\(", "mp_atan(", s)
    s = re.sub(r"\bsin\(", "mp_sin(", s)
    s = re.sub(r"\bcos\(", "mp_cos(", s)
    s = re.sub(r"\btan\(", "mp_tan(", s)
    s = re.sub(r"\bcot\(", "mp_cot(", s)
    s = re.sub(r"\bsec\(", "mp_sec(", s)
    s = re.sub(r"\bcsc\(", "mp_csc(", s)
    ns = {
        "x": x,
        "e": mp.e,
        "mp_log": mp.log,
        "mp_sin": mp.sin,
        "mp_cos": mp.cos,
        "mp_tan": mp.tan,
        "mp_cot": mp.cot,
        "mp_sec": mp.sec,
        "mp_csc": mp.csc,
        "mp_asin": mp.asin,
        "mp_acos": mp.acos,
        "mp_atan": mp.atan,
    }
    return eval(s, {"__builtins__": {}}, ns)


def parse_bound_mp(tok):
    if tok == "INF":
        return mp.inf
    if tok == "-INF":
        return -mp.inf
    return mp.mpf(tok)


def oracle_case(expr, sa, sb):
    a = parse_bound_mp(sa)
    b = parse_bound_mp(sb)
    if a == b:
        return mp.mpf(0)
    sgn = mp.mpf(1)
    if a > b:
        a, b = b, a
        sgn = mp.mpf(-1)
    fn = lambda x: eval_expr_mp(expr, x)
    if a == -mp.inf and b == mp.inf:
        return sgn * mp.quad(fn, [-mp.inf, 0, mp.inf])
    if a == -mp.inf:
        return sgn * mp.quad(fn, [-mp.inf, b])
    if b == mp.inf:
        return sgn * mp.quad(fn, [a, mp.inf])
    return sgn * mp.quad(fn, [a, b])


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    out = []
    idx = 1
    for tc in range(1, t + 1):
        expr = tokens[idx]
        sa = tokens[idx + 1]
        sb = tokens[idx + 2]
        idx += 3
        val = oracle_case(expr, sa, sb)
        out.append(f"Case {tc}: {fmt_ans(val)}")
    return "\n".join(out) + "\n"


def pack_explicit(cases):
    """cases: list of (expr, sa, sb, exact_mpf)"""
    lines = [str(len(cases))]
    out = []
    for i, (expr, sa, sb, val) in enumerate(cases, 1):
        assert len(expr) <= 40, f"expr too long ({len(expr)}): {expr}"
        lines.append(expr)
        lines.append(f"{sa} {sb}")
        out.append(f"Case {i}: {fmt_ans(val)}")
    return "\n".join(lines) + "\n", "\n".join(out) + "\n"


def make_random_item(rng):
    kind = rng.randrange(12)
    c1 = rng.randint(1, 5)
    c2 = rng.randint(1, 5)
    c3 = rng.randint(1, 4)
    if kind == 0:
        expr = f"{c1}*x^{c2}+{c3}*x-{rng.randint(0, 5)}"
        a = round(rng.uniform(-3.0, 2.0), 4)
        b = round(a + rng.uniform(0.2, 4.0), 4)
        sa, sb = str(a), str(b)
    elif kind == 1:
        expr = f"sin({c1}*x)+cos({c2}*x)"
        a = round(rng.uniform(-5.0, 5.0), 4)
        b = round(a + rng.uniform(0.3, 6.0), 4)
        sa, sb = str(a), str(b)
    elif kind == 2:
        expr = f"e^(-{c1}*x^2)*cos({c2}*x)"
        sa, sb = "-INF", "INF"
        val = mp.sqrt(PI / c1) * mp.exp(-mp.mpf(c2 * c2) / (4 * c1))
        return expr, sa, sb, val
    elif kind == 3:
        expr = f"e^(-{c1}*x)*sin({c2}*x)"
        sa, sb = "0", "INF"
        val = mp.mpf(c2) / (c1 * c1 + c2 * c2)
        return expr, sa, sb, val
    elif kind == 4:
        expr = f"{c1}/({c2}+x^2)"
        sa, sb = "-INF", "INF"
        val = mp.mpf(c1) * PI / mp.sqrt(c2)
        return expr, sa, sb, val
    elif kind == 5:
        expr = f"ln(1+{c1}*x^2)/({c2}+x^2)"
        a = round(rng.uniform(0.0, 3.0), 4)
        b = round(a + rng.uniform(0.5, 5.0), 4)
        sa, sb = str(a), str(b)
    elif kind == 6:
        expr = f"e^(-{c1}*x)"
        a = round(rng.uniform(0.0, 5.0), 4)
        sa, sb = str(a), "INF"
        val = mp.exp(-c1 * mp.mpf(a)) / c1
        return expr, sa, sb, val
    elif kind == 7:
        expr = f"({c1}+sin({c2}*x))*e^(-x/{c3})"
        sa, sb = "0", "INF"
        val = mp.mpf(c1 * c3) + mp.mpf(c2) / (mp.mpf(1) / (c3 * c3) + c2 * c2)
        return expr, sa, sb, val
    elif kind == 8:
        expr = f"atan({c1}*x)/({c2}+x^2)"
        a = round(rng.uniform(0.0, 2.0), 4)
        b = round(a + rng.uniform(0.5, 5.0), 4)
        sa, sb = str(a), str(b)
    elif kind == 9:
        expr = f"1/({c1}*x+{c2})^2"
        a = round(rng.uniform(0.0, 5.0), 4)
        sa, sb = str(a), "INF"
        val = mp.mpf(1) / (c1 * (c1 * mp.mpf(a) + c2))
        return expr, sa, sb, val
    elif kind == 10:
        expr = f"sin({c1}*x)/x"
        sa, sb = "0", "INF"
        return expr, sa, sb, PI / 2
    else:
        expr = f"x^({c1}/2)*e^(-{c2}*x)"
        sa, sb = "0", "INF"
        val = mp.gamma(mp.mpf(c1) / 2 + 1) / (mp.mpf(c2) ** (mp.mpf(c1) / 2 + 1))
        return expr, sa, sb, val

    # Compute finite numeric oracle using scipy-free mpmath (fast)
    val = oracle_case(expr, sa, sb)
    if abs(val) > 9999 or near_half_ulp(val):
        return make_random_item(rng)
    return expr, sa, sb, val


def make_random_block(rng, per_seed=8):
    items = []
    seen = set()
    while len(items) < per_seed:
        it = make_random_item(rng)
        key = (it[0], it[1], it[2])
        if key in seen or abs(it[3]) > 9999 or near_half_ulp(it[3]):
            continue
        seen.add(key)
        items.append(it)
    return pack_explicit(items)


def main():
    suite = Suite(
        "DISCOVER",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=3500,
        max_output_bytes=1000,
    )

    def add_exp(cls, label, cases):
        inp, exp = pack_explicit(cases)
        suite.add(cls, label, inp, expected=exp)

    # 01_sample (verbatim statement sample)
    sample_in = "3\nx\n1 2\nsin(x)^2/(sin(x)+cos(x))\n0 1.5707963268\ne^(-x)\n0 INF\n"
    sample_out = "Case 1: 1.500000\nCase 2: 0.623225\nCase 3: 1.000000\n"
    suite.add("01_sample", "sample", sample_in, expected=sample_out)

    # 02_tiny (degenerate, zero-width, constants)
    add_exp("02_tiny", "degenerate", [
        ("0", "0", "0", mp.mpf(0)),
        ("1", "5", "5", mp.mpf(0)),
        ("x", "3", "3", mp.mpf(0)),
        ("e^(-x)", "INF", "INF", mp.mpf(0)),
        ("e^(-x)", "-INF", "-INF", mp.mpf(0)),
        ("1", "0", "1", mp.mpf(1)),
        ("-100", "0", "1", mp.mpf(-100)),
        ("100", "-1", "1", mp.mpf(200)),
    ])
    add_exp("02_tiny", "constants_neg", [
        ("-1", "-5", "5", mp.mpf(-10)),
        ("42", "1.5", "2.5", mp.mpf(42)),
        ("0", "-INF", "INF", mp.mpf(0)),
    ])

    # 03_boundary (reversed bounds, all trig/inverse trig, endpoint values)
    p2 = str(mp.nstr(PI / 2, 16))
    p4 = str(mp.nstr(PI / 4, 16))
    add_exp("03_boundary", "bounds_and_funcs", [
        ("x", "5", "2", mp.mpf("-10.5")),
        ("e^(-x)", "INF", "0", mp.mpf(-1)),
        ("sin(x)/x", "INF", "-INF", -PI),
        ("sec(x)^2", "0", p4, mp.mpf(1)),
        ("csc(x)^2", p4, p2, mp.mpf(1)),
        ("cot(x)", p4, p2, mp.log(mp.sqrt(2))),
        ("tan(x)", "0", p4, mp.log(mp.sqrt(2))),
        ("asin(x)", "-1", "1", mp.mpf(0)),
        ("acos(x)", "-1", "1", PI),
        ("atan(x)", "0", "1", PI / 4 - mp.log(2) / 2),
        ("e^x", "-INF", "0", mp.mpf(1)),
        ("e^(x)", "-INF", "2", mp.exp(2)),
    ])

    # 04_structured (symmetries, odd/even, precedence, negative bases)
    mp_pi = str(mp.nstr(PI, 16))
    m_pi = str(mp.nstr(-PI, 16))
    add_exp("04_structured", "sym_prec", [
        ("(-x)^2", "-2", "2", mp.mpf(16) / 3),
        ("-x^2", "0", "3", mp.mpf(-9)),
        ("--x", "1", "3", mp.mpf(4)),
        ("-e^-x", "0", "INF", mp.mpf(-1)),
        ("x^(1/3)", "-1", "8", mp.mpf(45) / 4),
        ("(-x)^(1/3)", "0", "8", mp.mpf(-12)),
        ("(x-1)^(1/5)", "0", "2", mp.mpf(0)),
        ("sin(x)^(1/3)", "-1", "1", mp.mpf(0)),
        ("sin(x)^101", m_pi, mp_pi, mp.mpf(0)),
        ("x^99", "-1", "1", mp.mpf(0)),
        ("2^(-x)", "0", "INF", 1 / mp.log(2)),
        ("x^100", "0", "1", mp.mpf(1) / 101),
        ("x^(-100)", "1", "INF", mp.mpf(1) / 99),
    ])

    # 05_adversarial (oscillatory improper, singular, slow tail, shifted peak)
    add_exp("05_adversarial", "improper_hard", [
        ("sin(x)/x", "0", "INF", PI / 2),
        ("cos(x)/x^(1/2)", "0", "INF", mp.sqrt(PI / 2)),
        ("sin(x)/x^(1/2)", "0", "INF", mp.sqrt(PI / 2)),
        ("sin(x^2)", "0", "INF", mp.sqrt(PI / 8)),
        ("cos(x^2)", "0", "INF", mp.sqrt(PI / 8)),
        ("sin(10*x^2)", "0", "INF", mp.sqrt(PI / 80)),
        ("sin(x/10)/x", "0", "INF", PI / 2),
        ("sin(100*x)/x", "0", "INF", PI / 2),
        ("sin(x)^2/x^2", "0", "INF", PI / 2),
        ("sin(x)^4/x^2", "0", "INF", PI / 4),
        ("sin(10*x)^2/x^2", "0", "INF", 5 * PI),
        ("(1-cos(x))/x^2", "0", "INF", PI / 2),
        ("sin(x)^3/x", "0", "INF", PI / 4),
        ("sin(x)/(x^(3/2))", "0", "INF", mp.sqrt(2 * PI)),
        ("sin(x)/(x^(1/3))", "0", "INF", mp.gamma(mp.mpf(2) / 3) * mp.sin(PI / 3)),
        ("sin(x)/(1+x)", "0", "INF", mp.quadosc(lambda x: mp.sin(x) / (1 + x), [0, mp.inf], period=2 * PI)),
        ("sin(x)/ln(x+2)", "0", "INF", mp.quadosc(lambda x: mp.sin(x) / mp.log(x + 2), [0, mp.inf], period=2 * PI)),
        ("1/(x*ln(x)^2)", "2", "INF", 1 / mp.log(2)),
        ("1/(x*ln(x)^3)", "2", "INF", 1 / (2 * mp.log(2) ** 2)),
        ("1/(x^(101/100))", "1", "INF", mp.mpf(100)),
        ("1/(x^(10001/10000))", "1", "INF", mp.mpf(10000)),
    ])

    add_exp("05_adversarial", "singular_hard", [
        ("x^(-1/2)", "0", "1", mp.mpf(2)),
        ("ln(x)", "0", "1", mp.mpf(-1)),
        ("1/((1-x^2)^(1/2))", "-1", "1", PI),
        ("ln(sin(x))", "0", p2, -PI / 2 * mp.log(2)),
        ("ln(cos(x))", "0", p2, -PI / 2 * mp.log(2)),
        ("ln(tan(x))", "0", p2, mp.mpf(0)),
        ("1/((x-1)^(1/2))", "1", "2", mp.mpf(2)),
        ("1/((x-1)^(9/10))", "1", "2", mp.mpf(10)),
        ("1/((2-x)^(9/10))", "1", "2", mp.mpf(10)),
        ("1/(x*(1-x))^(1/2)", "0", "1", PI),
        ("ln(x)/(1-x^2)^(1/2)", "0", "1", -PI / 2 * mp.log(2)),
        ("x^(-99/100)", "0", "1", mp.mpf(100)),
        ("(-ln(x))^(-1/2)", "0", "1", mp.sqrt(PI)),
        ("ln(x-1)", "1", "2", mp.mpf(-1)),
        ("ln(1-x)", "0", "1", mp.mpf(-1)),
        ("e^(-x)*ln(x)", "0", "INF", -mp.euler),
        ("x^(-1/2)/(1+x)", "0", "INF", PI),
        ("asin(x)/(1-x^2)^(1/2)", "0", "1", PI ** 2 / 8),
    ])

    # 06_random (>= 32 distinct seeds)
    for seed in range(42):
        rng = random.Random(20260000 + seed * 7919)
        inp, exp = make_random_block(rng, per_seed=6)
        suite.add("06_random", f"s{seed:02d}", inp, expected=exp, seed=seed)

    # 07_exhaustive (all 6 trig/inv + basic ops combinations on [0.2, 0.8])
    ex_cases = []
    for fn, exact in [
        ("sin(x)", mp.cos(mp.mpf("0.2")) - mp.cos(mp.mpf("0.8"))),
        ("cos(x)", mp.sin(mp.mpf("0.8")) - mp.sin(mp.mpf("0.2"))),
        ("tan(x)", mp.log(mp.cos(mp.mpf("0.2")) / mp.cos(mp.mpf("0.8")))),
        ("cot(x)", mp.log(mp.sin(mp.mpf("0.8")) / mp.sin(mp.mpf("0.2")))),
        ("sec(x)", mp.log((mp.sec(mp.mpf("0.8")) + mp.tan(mp.mpf("0.8"))) / (mp.sec(mp.mpf("0.2")) + mp.tan(mp.mpf("0.2"))))),
        ("csc(x)", mp.log(mp.tan(mp.mpf("0.4")) / mp.tan(mp.mpf("0.1")))),
        ("asin(x)", oracle_case("asin(x)", "0.2", "0.8")),
        ("acos(x)", oracle_case("acos(x)", "0.2", "0.8")),
        ("atan(x)", oracle_case("atan(x)", "0.2", "0.8")),
        ("ln(x)", oracle_case("ln(x)", "0.2", "0.8")),
        ("e^x", mp.exp(mp.mpf("0.8")) - mp.exp(mp.mpf("0.2"))),
        ("x^(-2)", mp.mpf(1) / mp.mpf("0.2") - mp.mpf(1) / mp.mpf("0.8")),
    ]:
        ex_cases.append((fn, "0.2", "0.8", exact))
    add_exp("07_exhaustive", "all_elementary", ex_cases)

    # 08_max_input (50 cases, ~40-char expressions and long float bounds, >= 3150 B)
    max_in_cases = []
    for i in range(50):
        k = (i % 5) + 1
        m = (i // 5) + 1
        # Exactly 40 chars: pad with harmless (0*x) or (1*1*...)
        base = f"e^(-(x^2)/{k})*(sin(x)^2+cos(x)^2)"
        while len(base) + 4 <= 40:
            base += "+0*x"
        while len(base) + 2 <= 40:
            base = "(" + base + ")"
        assert len(base) <= 40
        a = f"-{10 + i / 100.0:.12f}"
        b = f"{10 + (i + 1) / 100.0:.12f}"
        fa, fb = mp.mpf(a), mp.mpf(b)
        val = mp.sqrt(k * PI) / 2 * (mp.erf(fb / mp.sqrt(k)) - mp.erf(fa / mp.sqrt(k)))
        max_in_cases.append((base, a, b, val))
    add_exp("08_max_input", "full50_40char", max_in_cases)

    # 09_max_output (50 cases with 4-digit results => >1000 bytes output)
    max_out_cases = []
    for i in range(50):
        c = 100
        b = f"{90 + i * 0.1:.6f}"
        max_out_cases.append((str(c), "0", b, mp.mpf(c) * mp.mpf(b)))
    add_exp("09_max_output", "full50_wide", max_out_cases)

    # 10_format (blank lines, extra spaces)
    fmt_in = "3\n\n  x  \n1   2\n\nsin(x)^2/(sin(x)+cos(x))\n0\t1.5707963268\n\ne^(-x)\n0 INF\n\n"
    suite.add("10_format", "whitespace", fmt_in, expected=sample_out, raw=True)

    # 11_state (repeated mixed cases exposing global-state leaks between fin/inf/osc/ts)
    add_exp("11_state", "mixed_state", [
        ("e^(-x)", "0", "INF", mp.mpf(1)),
        ("x^(-1/2)", "0", "1", mp.mpf(2)),
        ("sin(x)/x", "0", "INF", PI / 2),
        ("x", "1", "2", mp.mpf("1.5")),
        ("sin(x)^2/x^2", "0", "INF", PI / 2),
        ("1/((x-1)^(9/10))", "1", "2", mp.mpf(10)),
        ("e^(-x^2)", "-INF", "INF", mp.sqrt(PI)),
        ("ln(sin(x))", "0", p2, -PI / 2 * mp.log(2)),
        ("1/(x^(10001/10000))", "1", "INF", mp.mpf(10000)),
        ("e^(-100*(x-73)^2)", "0", "INF", mp.sqrt(PI) / 10),
        ("x", "5", "2", mp.mpf("-10.5")),
        ("sin(x)/x", "INF", "-INF", -PI),
    ])

    # 12_numeric (extreme values near +-10000, very tiny values, cancellation)
    add_exp("12_numeric", "extremes", [
        ("100", "0", "99.999", mp.mpf("9999.9")),
        ("-100", "-99", "0", mp.mpf(-9900)),
        ("1/(x^(10001/10000))", "1", "INF", mp.mpf(10000)),
        ("e^(-100*x)", "0", "INF", mp.mpf("0.01")),
        ("e^(-x/100)", "0", "INF", mp.mpf(100)),
        ("1/(1+x^100)", "0", "INF", (PI / 100) / mp.sin(PI / 100)),
        ("e^(-100*x^2)", "-INF", "INF", mp.sqrt(PI) / 10),
        ("x^3/(e^x-1)", "0", "INF", PI ** 4 / 15),
        ("e^(-x-e^(-x))", "-INF", "INF", mp.mpf(1)),
        ("1/(e^x+e^(-x))", "-INF", "INF", PI / 2),
        ("ln(x)/(1+x^2)", "0", "INF", mp.mpf(0)),
        ("x*e^(-x^2)", "-INF", "INF", mp.mpf(0)),
    ])

    # 13_long_run (50 tough improper/oscillatory/singular cases in one file for timing)
    tough_pool = [
        ("sin(x)/x", "0", "INF", PI / 2),
        ("cos(x)/x^(1/2)", "0", "INF", mp.sqrt(PI / 2)),
        ("sin(x^2)", "0", "INF", mp.sqrt(PI / 8)),
        ("cos(x^2)", "0", "INF", mp.sqrt(PI / 8)),
        ("sin(x)^2/x^2", "0", "INF", PI / 2),
        ("sin(x)^4/x^2", "0", "INF", PI / 4),
        ("(1-cos(x))/x^2", "0", "INF", PI / 2),
        ("1/(x*ln(x)^2)", "2", "INF", 1 / mp.log(2)),
        ("1/(x^(101/100))", "1", "INF", mp.mpf(100)),
        ("e^(-x)*sin(100*x)", "0", "INF", mp.mpf(100) / 10001),
        ("sin(100*x)", "0", mp_pi, mp.mpf(0)),
        ("1/(1+10000*x^2)", "-10", "10", mp.atan(1000) / 50),
        ("e^(-100*(x-73)^2)", "0", "INF", mp.sqrt(PI) / 10),
        ("ln(sin(x))", "0", p2, -PI / 2 * mp.log(2)),
        ("1/((x-1)^(9/10))", "1", "2", mp.mpf(10)),
        ("x^(-99/100)", "0", "1", mp.mpf(100)),
        ("(-ln(x))^(-1/2)", "0", "1", mp.sqrt(PI)),
        ("cos(x)/(1+x^2)", "-INF", "INF", PI / E),
        ("sin(x)^2/(1+x^2)", "-INF", "INF", PI * (1 - mp.exp(-2)) / 2),
        ("sin(x/10)/x", "0", "INF", PI / 2),
        ("sin(100*x)/x", "0", "INF", PI / 2),
        ("e^(-x/50)*sin(x)", "0", "INF", 1 / (1 + mp.mpf(1) / 2500)),
        ("sin(x)^3/x", "0", "INF", PI / 4),
        ("sin(x)/(x^(3/2))", "0", "INF", mp.sqrt(2 * PI)),
        ("1/(x^2+x+1)", "-INF", "INF", 2 * PI / mp.sqrt(3)),
    ]
    add_exp("13_long_run", "fifty_hard", (tough_pool * 2)[:50])

    # 14_extreme (combined maxima: 50 cases, ~40-char, infinite/singular/high-freq, wide output)
    ext_cases = []
    for i in range(50):
        k = (i % 5) + 1
        expr = f"100*e^(-(x-{k})^2)*cos(x)^2"
        while len(expr) + 4 <= 40:
            expr += "+0*x"
        a = f"-{100 - (i % 10):.8f}"
        b = f"{100 - (i % 10):.8f}"
        val = 50 * mp.sqrt(PI) * (1 + mp.exp(-1) * mp.cos(2 * k))
        ext_cases.append((expr, a, b, val))
    add_exp("14_extreme", "combined50", ext_cases)

    # 15_envelope (CRLF, tabs, trailing spaces, no final newline)
    env_in = "3\r\nx  \r\n1\t2  \r\nsin(x)^2/(sin(x)+cos(x))\r\n0 1.5707963268\r\ne^(-x)\r\n0 INF"
    suite.add("15_envelope", "crlf_no_eof_nl", env_in, expected=sample_out, raw=True)

    # 16_recursion (deeply nested parentheses and composite functions <= 40 chars)
    add_exp("16_recursion", "deep_nesting", [
        ("((((((((((x))))))))))", "0", "2", mp.mpf(2)),
        ("sin(cos(atan(e^(-x^2))))", "0", "1", oracle_case("sin(cos(atan(e^(-x^2))))", "0", "1")),
        ("ln(1+e^(-sin(cos(x))^2))", "0", p2, oracle_case("ln(1+e^(-sin(cos(x))^2))", "0", p2)),
        ("-(-(-(-(-(-(x))))))", "0", "3", mp.mpf("4.5")),
        ("e^(e^(-e^(-x^2)))", "0", "1", oracle_case("e^(e^(-e^(-x^2)))", "0", "1")),
        ("atan(sin(cos(ln(1+x))))", "0", "2", oracle_case("atan(sin(cos(ln(1+x))))", "0", "2")),
    ])

    # 17_memory (50 cases with heavy adaptive subdivision stress)
    mem_cases = [
        ("e^(-100*(x-0.5)^2)", "-100", "100", mp.sqrt(PI) / 10),
        ("1/(1+10000*(x-50)^2)", "-INF", "INF", PI / 100),
        ("cos(100*x)^2", "0", "10", mp.mpf(5) + mp.sin(2000) / 400),
        ("sin(100*x)*cos(99*x)", "0", mp_pi, mp.mpf(1) + mp.mpf(1) / 199),
        ("sin(101*x)", "0", mp_pi, mp.mpf(2) / 101),
    ] * 10
    add_exp("17_memory", "heavy_heap", mem_cases)

    # 18_precision (near-zero -0.000000 avoidance, cancellation, removable singularities)
    add_exp("18_precision", "rounding_cancel", [
        ("1/10000000", "0", "1", mp.mpf("1e-7")),
        ("-1/10000000", "0", "1", mp.mpf("-1e-7")),
        ("sin(x)", m_pi, mp_pi, mp.mpf(0)),
        ("sin(100*x)", "0", mp_pi, mp.mpf(0)),
        ("sin(x)/x", "-1", "1", 2 * mp.si(1)),
        ("(1-cos(x))/x^2", "-1", "1", mp.quad(lambda x: (1 - mp.cos(x)) / x ** 2, [-1, 0, 1])),
        ("e^(sin(x))", "0", str(mp.nstr(2 * PI, 16)), mp.quad(lambda x: mp.exp(mp.sin(x)), [0, 2 * PI])),
        ("1/(1+x^4)", "-INF", "INF", PI / mp.sqrt(2)),
        ("1/(1+x^6)", "-INF", "INF", 2 * PI / 3),
        ("ln(1+x^2)/(1+x^2)", "0", "INF", PI * mp.log(2)),
        ("ln(1+x)/x^2", "1", "INF", 2 * mp.log(2)),
        ("atan(x)/(1+x^2)", "0", "INF", PI ** 2 / 8),
        ("1/x-1/(x+1)", "1", "INF", mp.log(2)),
        ("e^(-x^2-2*x)", "-INF", "INF", mp.sqrt(PI) * E),
        ("cos(2*x)/(1+x^2)", "-INF", "INF", PI / (E ** 2)),
        ("e^(-x^2)*cos(2*x)", "-INF", "INF", mp.sqrt(PI) / E),
    ])

    # 19_collision (no keys/hashes/lookup structures in statement)
    suite.skip(
        "19_collision",
        "DISCOVER evaluates one definite integral per case with no keys, hashes, or lookup tables.",
    )

    # 20_heuristic_trap (narrow off-center peaks, low/high freq, non-alternating osc tails)
    add_exp("20_heuristic_trap", "traps", [
        ("e^(-100*(x-73)^2)", "0", "INF", mp.sqrt(PI) / 10),
        ("1/(1+10000*(x-50)^2)", "-INF", "INF", PI / 100),
        ("e^(-(x-50)^2)", "-INF", "INF", mp.sqrt(PI)),
        ("sin(x-5)/(x-5)", "-INF", "INF", PI),
        ("sin(x)/(1+(x-50)^2)", "-INF", "INF", PI * mp.sin(50) / E),
        ("sin(x)^2/x^2", "1", "INF", mp.quad(lambda x: mp.sin(x) ** 2 / x ** 2, [1, 10]) + mp.quadosc(lambda x: mp.sin(x) ** 2 / x ** 2 - mp.mpf("0.5") / x ** 2, [10, mp.inf], period=PI) + mp.mpf("0.05")),
        ("sin(x/10)/x", "0", "INF", PI / 2),
        ("sin(100*x)/x", "0", "INF", PI / 2),
        ("sin(x)^4/x^2", "0", "INF", PI / 4),
        ("1/((x-1)^(9/10))", "1", "2", mp.mpf(10)),
        ("1/(x^(10001/10000))", "1", "INF", mp.mpf(10000)),
        ("1/(x*ln(x)^2)", "2", "INF", 1 / mp.log(2)),
    ])

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases ({report['unique_inputs']} unique), "
        f"max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}, "
        f"seeds={report['random_seed_count']}"
    )


if __name__ == "__main__":
    main()
