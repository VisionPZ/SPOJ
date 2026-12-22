#!/usr/bin/env python3
from fractions import Fraction
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def fmt_frac_in(whole, num, den):
    n_s = str(num)
    d_s = str(den)
    bar = max(len(n_s), len(d_s))
    n_pad = (bar - len(n_s) + 1) // 2
    d_pad = (bar - len(d_s) + 1) // 2
    w_s = "" if whole == 0 else str(whole)
    l1 = " " * (len(w_s) + n_pad) + n_s + " " * (bar - n_pad - len(n_s))
    l2 = w_s + "-" * bar
    l3 = " " * (len(w_s) + d_pad) + d_s + " " * (bar - d_pad - len(d_s))
    return l1, l2, l3


def fmt_expr(tokens):
    has_frac = any(isinstance(tok, tuple) for tok in tokens)
    if not has_frac:
        return " ".join(tokens)
    p1, p2, p3 = [], [], []
    for tok in tokens:
        if isinstance(tok, tuple):
            l1, l2, l3 = fmt_frac_in(*tok)
            p1.append(l1)
            p2.append(l2)
            p3.append(l3)
        else:
            sp = " " * len(tok)
            p1.append(sp)
            p2.append(tok)
            p3.append(sp)
    return "\n".join([" ".join(p1), " ".join(p2), " ".join(p3)])


def make_case(exprs, blank_between="\n", leading_blank="", trailing="", crlf=False):
    text = str(len(exprs)) + "\n" + leading_blank + ("\n" + blank_between).join(exprs) + trailing
    if crlf:
        text = text.replace("\n", "\r\n")
    return text


def parse_tok(n_line, e_line, d_line, lo, hi):
    seg = e_line[lo:hi]
    if "-" not in seg:
        return Fraction(seg)
    dash = seg.index("-")
    w = int(seg[:dash]) if dash > 0 else 0
    b_lo = lo + dash
    b_hi = hi
    ns = "".join(ch for ch in n_line[b_lo:b_hi] if ch.isdigit())
    ds = "".join(ch for ch in d_line[b_lo:b_hi] if ch.isdigit())
    return Fraction(w) + Fraction(int(ns) if ns else 0, int(ds))


def eval_group(lines):
    if len(lines) == 1:
        n_line, e_line, d_line = "", lines[0], ""
    else:
        n_line, e_line, d_line = lines[0], lines[1], lines[2]
    spans = []
    i = 0
    m = len(e_line)
    while i < m:
        while i < m and e_line[i] in " \t":
            i += 1
        if i >= m:
            break
        s0 = i
        while i < m and e_line[i] not in " \t":
            i += 1
        spans.append((s0, i))
    total = Fraction(0)
    term = parse_tok(n_line, e_line, d_line, spans[0][0], spans[0][1])
    sign = 1
    idx = 1
    while idx + 1 < len(spans):
        op = e_line[spans[idx][0]]
        val = parse_tok(n_line, e_line, d_line, spans[idx + 1][0], spans[idx + 1][1])
        if op == "x":
            term *= val
        elif op == ":":
            term /= val
        else:
            total += sign * term
            term = val
            sign = 1 if op == "+" else -1
        idx += 2
    return total + sign * term


def format_result(val):
    neg = val < 0
    av = -val if neg else val
    whole = av.numerator // av.denominator
    rem = av.numerator % av.denominator
    den = av.denominator
    sign = "-" if neg else ""
    if rem == 0:
        return f"{sign}{whole} [S-D] {sign}{whole}"
    dr = den
    c2 = c5 = 0
    while dr % 2 == 0:
        dr //= 2
        c2 += 1
    while dr % 5 == 0:
        dr //= 5
        c5 += 1
    pre = max(c2, c5)
    r = rem
    non_rep = []
    for _ in range(pre):
        r *= 10
        d, r = divmod(r, den)
        non_rep.append(str(d))
    rep = []
    if r != 0:
        start_r = r
        while True:
            r *= 10
            d, r = divmod(r, den)
            rep.append(str(d))
            if r == start_r:
                break
    pfx = sign + ("" if whole == 0 else str(whole))
    n_s = str(rem)
    d_s = str(den)
    bar = max(len(n_s), len(d_s))
    n_pad = (bar - len(n_s) + 1) // 2
    d_pad = (bar - len(d_s) + 1) // 2
    d_pfx = f"{sign}{whole}.{''.join(non_rep)}"
    rep_s = "".join(rep)
    l1 = " " * (len(pfx) + n_pad) + n_s
    if rep_s:
        gap = len(pfx) + bar + 7 + len(d_pfx) - (len(pfx) + n_pad + len(n_s))
        l1 += " " * gap + "_" * len(rep_s)
    l2 = f"{pfx}{'-' * bar} [S-D] {d_pfx}{rep_s}"
    l3 = " " * (len(pfx) + d_pad) + d_s
    return "\n".join([l1, l2, l3])


def oracle(text):
    lines = [ln.rstrip("\r") for ln in text.splitlines()]
    idx = 0
    while idx < len(lines) and lines[idx].strip() == "":
        idx += 1
    if idx >= len(lines):
        return ""
    t = int(lines[idx].strip())
    idx += 1
    out_blocks = []
    for _ in range(t):
        while idx < len(lines) and lines[idx].strip() == "":
            idx += 1
        if idx >= len(lines):
            break
        grp = []
        while idx < len(lines) and lines[idx].strip() != "":
            grp.append(lines[idx])
            idx += 1
        out_blocks.append(format_result(eval_group(grp)))
    return "\n\n".join(out_blocks) + ("\n" if out_blocks else "")


def frac_decimal_len(q):
    dr = q
    c2 = c5 = 0
    while dr % 2 == 0:
        dr //= 2
        c2 += 1
    while dr % 5 == 0:
        dr //= 5
        c5 += 1
    pre = max(c2, c5)
    if dr == 1:
        return pre
    r = 10 % dr
    rep = 1
    while r != 1 and rep <= 120:
        r = (r * 10) % dr
        rep += 1
    return pre + rep


def sample_pair():
    raw_in = (
        "5\n"
        "  9          50\n"
        "2-- + 0.26 x --\n"
        " 11          15\n"
        "\n"
        "        4   9\n"
        "5.88 - -- : -\n"
        "       18   5\n"
        "\n"
        "3 - 5.125\n"
        "\n"
        "9 + 14\n"
        "\n"
        " 1       \n"
        "--- x 0.5\n"
        "100      \n"
    )
    raw_out = (
        " 113          __\n"
        "3--- [S-D] 3.684\n"
        " 165\n"
        "\n"
        " 1532           _________\n"
        "5---- [S-D] 5.75654320987\n"
        " 2025\n"
        "\n"
        "  1\n"
        "-2- [S-D] -2.125\n"
        "  8\n"
        "\n"
        "23 [S-D] 23\n"
        "\n"
        " 1\n"
        "--- [S-D] 0.005\n"
        "200\n"
    )
    return raw_in, raw_out


def rand_number(rng, small_den_pool):
    kind = rng.randint(0, 3)
    if kind == 0:
        return str(rng.randint(0, 500)), Fraction(0)
    if kind == 1:
        dp = rng.randint(1, 3)
        den = 10 ** dp
        num = rng.randint(0, 20 * den)
        s = f"{num // den}.{num % den:0{dp}d}"
        return s, Fraction(num, den)
    den = rng.choice(small_den_pool)
    if kind == 2:
        num = rng.randint(1, den * 2)
        return (0, num, den), Fraction(num, den)
    whole = rng.randint(1, 20)
    num = rng.randint(1, den - 1)
    return (whole, num, den), Fraction(whole) + Fraction(num, den)


def rand_expr(rng, small_den_pool):
    for _ in range(50):
        n = rng.randint(1, 6)
        pool = small_den_pool if n <= 2 else [2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 16, 20, 25, 30, 40, 50, 100]
        tokens = []
        ops = []
        for i in range(n):
            if i > 0:
                op = rng.choice(["+", "-", "x", ":"])
                ops.append(op)
                tokens.append(op)
            tok, _ = rand_number(rng, pool)
            if i > 0 and ops[-1] == ":":
                while (isinstance(tok, tuple) and tok[0] == 0 and tok[1] == 0) or (
                    isinstance(tok, str) and Fraction(tok) == 0
                ):
                    tok, _ = rand_number(rng, pool)
            tokens.append(tok)
        expr = fmt_expr(tokens)
        val = eval_group(expr.splitlines())
        if abs(val) > Fraction(10 ** 9):
            continue
        if abs(val) > 0 and abs(val) < Fraction(1, 10 ** 9):
            continue
        if val.denominator > 10 ** 9:
            continue
        if frac_decimal_len(val.denominator) > 95:
            continue
        return expr
    return fmt_expr([(rng.randint(0, 50), rng.randint(1, 6), 7), rng.choice(["+", "-"]), (0, rng.randint(1, 4), 5)])


def main():
    s_in, s_out = sample_pair()
    assert oracle(s_in) == s_out, "sample oracle mismatch"
    assert format_result(Fraction(1, 3)) == "1         _\n- [S-D] 0.3\n3"
    assert format_result(Fraction(-1, 2)) == " 1\n-- [S-D] -0.5\n 2"
    assert format_result(Fraction(0)) == "0 [S-D] 0"
    assert format_result(Fraction(1, 200)) == " 1\n--- [S-D] 0.005\n200"

    max_input_expr = fmt_expr(
        [(999999999, 999999999, 1000000000) if i % 2 == 0 else ("+" if (i // 2) % 2 == 1 else "-") for i in range(17)]
    )
    max_input_text = make_case([max_input_expr] * 999)
    max_input_bytes = len(max_input_text.encode("utf-8"))

    max_output_expr = fmt_expr([(0, 0, 1), "-", (0, 96999, 97000)])
    max_output_text = make_case([max_output_expr] * 999)
    max_output_bytes = len(oracle(max_output_text).encode("utf-8"))

    suite = Suite(
        "POCALC2",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(s_in)

    suite.add("02_tiny", "zero_and_ints", make_case([
        "0", "1", "0 + 0", "0 - 0", "5 - 5", "0 x 999999999", "0 : 999999999", "0.000", "42",
    ]))
    suite.add("02_tiny", "simple_fracs", make_case([
        fmt_expr([(0, 0, 7)]),
        fmt_expr([(0, 1, 2)]),
        fmt_expr([(0, 1, 1)]),
        fmt_expr([(0, 9, 3)]),
        fmt_expr([(1, 0, 3)]),
        fmt_expr([(0, 1, 2), "-", (0, 1, 2)]),
        fmt_expr([(0, 1, 2), "-", (0, 1, 1)]),
        fmt_expr([(0, 0, 1), "-", (0, 1, 3)]),
    ]))
    suite.add("02_tiny", "decimals", make_case([
        "0.5", "1.0", "0.125", "0 - 0.5", "2.5 x 0.4", "1 : 8", "0.25 + 0.75",
    ]))

    suite.add("03_boundary", "extremes", make_case([
        "0.000000001",
        "1000000000",
        "1000000000 - 0.000000001",
        "0.000000001 - 1000000000",
        "0 - 1000000000",
        fmt_expr([(0, 1, 1000000000)]),
        fmt_expr([(0, 999999999, 1000000000)]),
        fmt_expr([(0, 0, 1), "-", (0, 1, 1000000000)]),
        fmt_expr([(0, 1000000000, 1), ":", (0, 1000000000, 1)]),
        fmt_expr(["0.000000001", "x", "1000000000"]),
    ]))
    suite.add("03_boundary", "centering", make_case([
        fmt_expr([(0, 1, 2)]),
        fmt_expr([(0, 1, 10)]),
        fmt_expr([(0, 1, 100)]),
        fmt_expr([(0, 12, 1000)]),
        fmt_expr([(0, 1, 1000)]),
        fmt_expr([(0, 12, 10000)]),
        fmt_expr([(0, 1, 10000)]),
        fmt_expr([(0, 123, 1000000)]),
        fmt_expr([(0, 1, 1000000000)]),
        fmt_expr([(0, 9, 5), "-", (0, 2, 1)]),
    ]))
    suite.add("03_boundary", "nine_numbers", make_case([
        "1 + 2 - 3 + 4 - 5 + 6 - 7 + 8 - 9",
        "1 x 2 x 3 x 4 x 5 : 4 : 3 : 2 : 1",
        fmt_expr([(0, 1, 2), "+", (0, 1, 3), "+", (0, 1, 4), "+", (0, 1, 5), "+", (0, 1, 6), "+", (0, 1, 7), "+", (0, 1, 8), "+", (0, 1, 9), "+", (0, 1, 10)]),
    ]))

    suite.add("04_structured", "repeating_primes", make_case([
        fmt_expr([(0, 1, p)]) for p in [3, 7, 9, 11, 13, 17, 19, 23, 29, 47, 59, 61, 89, 97]
    ]))
    suite.add("04_structured", "mixed_pre_and_rep", make_case([
        fmt_expr([(0, 1, 6)]),
        fmt_expr([(0, 1, 12)]),
        fmt_expr([(0, 1, 15)]),
        fmt_expr([(0, 1, 22)]),
        fmt_expr([(0, 1, 28)]),
        fmt_expr([(0, 1, 55)]),
        fmt_expr([(0, 1, 140)]),
        fmt_expr([(3, 113, 165)]),
        fmt_expr([(0, 1, 97000)]),
        fmt_expr([(0, 96999, 97000)]),
    ]))
    suite.add("04_structured", "terminating_pow2_5", make_case([
        fmt_expr([(0, 1, 2 ** a * 5 ** b)]) for a, b in [(1, 0), (0, 1), (3, 0), (0, 3), (4, 2), (2, 4), (6, 0), (0, 6), (9, 0)]
    ]))
    suite.add("04_structured", "precedence_chains", make_case([
        "1 + 2 x 3 - 4 : 2",
        "10 - 2 x 3 + 4 : 2",
        "100 : 5 : 4 x 2",
        "1 - 2 - 3 - 4 - 5",
        "2 x 3 : 4 x 5 : 6",
        "0.5 + 0.5 x 0.5 - 0.5 : 0.5",
    ]))

    suite.add("05_adversarial", "huge_prime_cancel", make_case([
        fmt_expr([(0, 1, 999999937), "+", (0, 1, 999999929), "-", (0, 1, 999999937), "-", (0, 1, 999999929), "+", (0, 1, 97)]),
        fmt_expr([(0, 1, 999999937), "+", (0, 1, 999999929), "+", (0, 1, 999999893), "-", (0, 1, 999999937), "-", (0, 1, 999999929), "-", (0, 1, 999999893), "+", (0, 1, 7)]),
        fmt_expr([(0, 1, 999999937), "+", (0, 1, 999999929), "+", (0, 1, 999999893), "+", (0, 1, 999999883), "-", (0, 1, 999999937), "-", (0, 1, 999999929), "-", (0, 1, 999999893), "-", (0, 1, 999999883)]),
        fmt_expr([(0, 1, 999999937), "x", (0, 999999937, 1)]),
        fmt_expr([(0, 1, 999999937), "x", (0, 1, 999999929), "x", (0, 999999937, 1), "x", (0, 999999929, 1)]),
    ]))
    suite.add("05_adversarial", "unreduced_and_neg_proper", make_case([
        fmt_expr([(0, 999999998, 999999999), "-", (0, 999999999, 999999999)]),
        fmt_expr([(0, 500000000, 1000000000), "-", (0, 750000000, 1000000000)]),
        fmt_expr([(2, 50, 10), "-", (7, 1, 3)]),
        fmt_expr([(0, 0, 1), "-", (0, 1, 97)]),
        fmt_expr([(0, 0, 1), "-", (0, 96999, 97000)]),
        fmt_expr([(0, 1, 97), "x", (0, 97, 1)]),
    ]))
    suite.add("05_adversarial", "single_dash_ambiguity", make_case([
        fmt_expr([(0, 9, 5), "-", (0, 4, 5)]),
        fmt_expr([(0, 1, 2), "-", (0, 3, 4), "-", (0, 5, 6)]),
        fmt_expr([(0, 7, 3), ":", (0, 2, 5), "x", (0, 4, 9), "-", (0, 1, 2)]),
    ]))

    den_pool = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 27, 29, 30, 37, 40, 41, 44, 45, 50, 55, 60, 75, 80, 81, 89, 97, 99, 100, 125, 165, 200, 250, 333, 500, 999, 1000]

    def make_rand_block(rng, count):
        return make_case([rand_expr(rng, den_pool) for _ in range(count)])

    suite.random_cases(make_rand_block, seeds=36, per_seed=25)

    ops = ["+", "-", "x", ":"]
    for i1, op1 in enumerate(ops):
        exprs = []
        for op2 in ops:
            exprs.append(fmt_expr([(1, 2, 3), op1, (0, 3, 5), op2, "0.4"]))
        suite.add("07_exhaustive", f"op1_{i1}", make_case(exprs))

    suite.add("08_max_input", "max_999x9_mixed", max_input_text)
    suite.add("09_max_output", "max_999x_period96", max_output_text)

    suite.add("10_format", "blank_and_trailing_spaces", make_case(
        [
            "  9          50   \n2-- + 0.26 x --   \n 11          15   ",
            "3 - 5.125   ",
            "   \n".join([]) + fmt_expr([(0, 1, 3), "+", (0, 1, 6)]),
            "0.25 + 0.5",
        ],
        blank_between="\n\n",
        leading_blank="\n",
        trailing="\n\n",
    ))

    state_exprs = []
    cycle = [
        "0",
        fmt_expr([(0, 0, 1), "-", (0, 1, 97)]),
        fmt_expr([(999999, 113, 165)]),
        fmt_expr([(0, 0, 1), "-", (5, 1, 8)]),
        fmt_expr([(0, 1, 999999937), "+", (0, 1, 999999929), "-", (0, 1, 999999937), "-", (0, 1, 999999929), "+", (0, 1, 999999999)]),
        "123456789",
    ]
    for k in range(999):
        state_exprs.append(cycle[k % len(cycle)])
    suite.add("11_state", "alternating_999", make_case(state_exprs))

    suite.add("12_numeric", "int64_and_bigint_bounds", make_case([
        "999999999",
        "1000000000",
        "999999999 + 1",
        "1000000000 - 1",
        "0.99999999",
        "0.00000001",
        fmt_expr([(999999999, 999999999, 1000000000)]),
        fmt_expr([(0, 1, 999999999)]),
        fmt_expr([(0, 1, 999999937), "+", (0, 1, 999999929), "+", (0, 1, 999999893), "+", (0, 1, 999999883), "-", (0, 1, 999999937), "-", (0, 1, 999999929), "-", (0, 1, 999999893), "-", (0, 1, 999999883), "+", (0, 1, 999999999)]),
        fmt_expr([(0, 999999999, 1), "x", (0, 1, 999999999)]),
        fmt_expr([(0, 1, 1000000000), "x", (0, 1000000000, 1)]),
    ]))

    long_exprs = []
    periods = [3, 7, 11, 13, 17, 19, 23, 29, 47, 59, 61, 89, 97]
    for k in range(999):
        p = periods[k % len(periods)]
        n = (k % (p - 1)) + 1
        long_exprs.append(fmt_expr([(k % 50, n, p), "+", (0, 1, 2)]))
    suite.add("13_long_run", "repeating_999", make_case(long_exprs))

    extreme_exprs = []
    for k in range(999):
        op_s = "+" if k % 2 == 0 else "-"
        op_b = "-" if k % 2 == 0 else "+"
        extreme_exprs.append(fmt_expr([
            (0, 999999937, 999999937), op_s,
            (0, 1, 999999937), "+",
            (0, 1, 999999929), op_b,
            (0, 1, 999999937), "-",
            (0, 1, 999999929), "+",
            (0, 96998, 97000), "+",
            (0, 1, 97000), "-",
            (0, 1, 97000), "+",
            (0, 1, 97000),
        ]))
    suite.add("14_extreme", "combined_999", make_case(extreme_exprs))

    suite.add(
        "15_envelope",
        "crlf_leading_zeros_no_eof_nl",
        ("005\r\n"
         " 001   \r\n"
         "---- + 00.250\r\n"
         "0004   \r\n"
         "\r\n"
         "05 + 00.500\r\n"
         "\r\n"
         " 1\r\n"
         "--- x 0.5\r\n"
         "100\r\n"
         "\r\n"
         "00.000\r\n"
         "\r\n"
         "001 + 002"),
        raw=True,
    )

    suite.add("18_precision", "long_periods_and_cancel", make_case([
        fmt_expr([(0, 1, 97000)]),
        fmt_expr([(0, 96999, 97000)]),
        fmt_expr([(0, 1, 97 * 16)]),
        fmt_expr([(0, 1, 97 * 125)]),
        fmt_expr([(0, 1, 89 * 1000)]),
        fmt_expr([(0, 1, 999999937), "+", (0, 1, 999999929), "-", (0, 1, 999999937), "-", (0, 1, 999999929)]),
        fmt_expr([(0, 1, 1000000000), "+", (0, 1, 1000000000), "+", (0, 1, 1000000000)]),
        fmt_expr([(0, 1, 3), "+", (0, 1, 3), "+", (0, 1, 3)]),
        fmt_expr([(0, 1, 7), "x", "7"]),
        fmt_expr([(0, 1, 97), "x", "97"]),
        fmt_expr([(0, 1, 1000000000), "-", "0.000000001"]),
        "0.1 + 0.2 - 0.3",
    ]))

    suite.skip("16_recursion", "POCALC2 expressions contain strictly fewer than 10 numbers with no parentheses or recursion.")
    suite.skip("17_memory", "POCALC2 has at most 999 testcases of 9 numbers and 100 decimal digits, needing constant memory.")
    suite.skip("19_collision", "POCALC2 evaluates fixed arithmetic expressions of at most 9 numbers without hashing or keys.")
    suite.skip("20_heuristic_trap", "POCALC2 uses deterministic exact rational arithmetic with fixed precedence and no greedy choice.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, in={report['total_input_bytes']}B, out={report['total_output_bytes']}B, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
