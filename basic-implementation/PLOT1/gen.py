#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_rpn_ast(line):
    stack = []
    for tok in line.split():
        if tok == "x":
            stack.append(("x",))
        elif tok in ("+", "-", "*", "/", "^"):
            right = stack.pop()
            left = stack.pop()
            stack.append((tok, left, right))
        else:
            stack.append(("c", float(tok)))
    return stack[-1]


def diff_eval_rpn(tokens, x_val):
    stack = []
    for tok in tokens:
        if tok == "x":
            stack.append((x_val, 1.0))
        elif tok == "+":
            rv, rd = stack.pop()
            lv, ld = stack.pop()
            stack.append((lv + rv, ld + rd))
        elif tok == "-":
            rv, rd = stack.pop()
            lv, ld = stack.pop()
            stack.append((lv - rv, ld - rd))
        elif tok == "*":
            rv, rd = stack.pop()
            lv, ld = stack.pop()
            stack.append((lv * rv, ld * rv + lv * rd))
        elif tok == "/":
            rv, rd = stack.pop()
            lv, ld = stack.pop()
            try:
                qval = lv / rv
            except ZeroDivisionError:
                qval = math.copysign(math.inf, lv) if lv != 0.0 else math.nan
            denom = rv * rv
            num = ld * rv - lv * rd
            try:
                qder = num / denom
            except ZeroDivisionError:
                qder = math.copysign(math.inf, num) if num != 0.0 else math.nan
            stack.append((qval, qder))
        elif tok == "^":
            rv, rd = stack.pop()
            lv, ld = stack.pop()
            stack.append(safe_pow_pair(lv, ld, rv, rd))
        else:
            stack.append((float(tok), 0.0))
    return stack[-1]


def safe_pow(base, exp):
    try:
        return math.pow(base, exp)
    except ValueError:
        return math.nan
    except OverflowError:
        return math.inf


def safe_pow_pair(lv, ld, rv, rd):
    if rd == 0.0:
        if rv == 0.0:
            return (1.0, 0.0)
        if rv == 1.0:
            return (lv, ld)
        powered = safe_pow(lv, rv)
        if lv == 0.0:
            if rv > 1.0 or ld == 0.0:
                return (powered, 0.0)
            return (powered, rv * safe_pow(lv, rv - 1.0) * ld)
        return (powered, rv * safe_pow(lv, rv - 1.0) * ld)
    powered = safe_pow(lv, rv)
    if lv > 0.0:
        return (powered, powered * (rd * math.log(lv) + rv * ld / lv))
    return (powered, 0.0)


def eval_symbolic_pair(node, x_val):
    order = []
    work = [node]
    while work:
        cur = work.pop()
        order.append(cur)
        if cur[0] not in ("c", "x"):
            work.append(cur[1])
            work.append(cur[2])
    vals = {}
    ders = {}
    for cur in reversed(order):
        key = id(cur)
        op = cur[0]
        if op == "c":
            vals[key] = cur[1]
            ders[key] = 0.0
        elif op == "x":
            vals[key] = x_val
            ders[key] = 1.0
        else:
            lk = id(cur[1])
            rk = id(cur[2])
            lv, ld = vals[lk], ders[lk]
            rv, rd = vals[rk], ders[rk]
            if op == "+":
                vals[key] = lv + rv
                ders[key] = ld + rd
            elif op == "-":
                vals[key] = lv - rv
                ders[key] = ld - rd
            elif op == "*":
                vals[key] = lv * rv
                ders[key] = ld * rv + lv * rd
            elif op == "/":
                try:
                    vals[key] = lv / rv
                except ZeroDivisionError:
                    vals[key] = math.copysign(math.inf, lv) if lv != 0.0 else math.nan
                denom = rv * rv
                num = ld * rv - lv * rd
                try:
                    ders[key] = num / denom
                except ZeroDivisionError:
                    ders[key] = math.copysign(math.inf, num) if num != 0.0 else math.nan
            elif op == "^":
                pv, pd = safe_pow_pair(lv, ld, rv, rd)
                vals[key] = pv
                ders[key] = pd
    rk = id(node)
    return vals[rk], ders[rk]


def round_half_away(val):
    if val >= 0.0:
        base = math.floor(val)
        return int(base) + 1 if val - base >= 0.5 else int(base)
    mag = -val
    base = math.floor(mag)
    return -(int(base) + 1) if mag - base >= 0.5 else -int(base)


def render_plot(line):
    ast = parse_rpn_ast(line)
    grid = [["." for _ in range(21)] for _ in range(21)]
    for x_int in range(21):
        val, der = eval_symbolic_pair(ast, float(x_int))
        if -0.5 < val < 20.5:
            y_int = round_half_away(val)
            grid[20 - y_int][x_int] = "*"
        if -0.5 < der < 20.5:
            dy_int = round_half_away(der)
            grid[20 - dy_int][x_int] = "+"
    return "".join("".join(row) + "\n" for row in grid)


def oracle(text):
    raw_lines = text.splitlines()
    if not raw_lines:
        return ""
    pos = 0
    while pos < len(raw_lines) and not raw_lines[pos].strip():
        pos += 1
    if pos >= len(raw_lines):
        return ""
    count = int(raw_lines[pos].strip().split()[0])
    pos += 1
    parts = []
    emitted = 0
    while emitted < count and pos < len(raw_lines):
        line = raw_lines[pos].strip()
        pos += 1
        if not line:
            continue
        parts.append(render_plot(line))
        emitted += 1
    return "".join(parts)


def make_case(funcs):
    return f"{len(funcs)}\n" + "\n".join(funcs) + "\n"


def random_func(rng):
    kind = rng.randint(0, 7)
    if kind == 0:
        a = round(rng.uniform(-3.0, 3.0), 2)
        b = round(rng.uniform(-10.0, 25.0), 2)
        return f"{a} x * {b} +"
    if kind == 1:
        a = round(rng.uniform(-0.2, 0.2), 3)
        c = rng.randint(0, 20)
        d = round(rng.uniform(-5.0, 22.0), 2)
        return f"x {c} - 2 ^ {a} * {d} +"
    if kind == 2:
        c = rng.randint(2, 20)
        a = round(rng.uniform(1.0, 120.0), 2)
        d = round(rng.uniform(-5.0, 15.0), 2)
        return f"{a} x {c} + / {d} +"
    if kind == 3:
        base = round(rng.uniform(0.75, 1.25), 2)
        amp = round(rng.uniform(0.5, 18.0), 2)
        return f"{base} x ^ {amp} *"
    if kind == 4:
        c = rng.randint(5, 15)
        scale = rng.randint(10, 200)
        shift = rng.randint(0, 20)
        return f"x {c} - 3 ^ {scale} / {shift} +"
    if kind == 5:
        shift = round(rng.uniform(1.0, 10.0), 2)
        exp = round(rng.uniform(0.2, 0.9), 2)
        amp = round(rng.uniform(0.5, 8.0), 2)
        return f"x {shift} + {exp} ^ {amp} *"
    if kind == 6:
        a = rng.randint(1, 5)
        b = rng.randint(1, 5)
        c = rng.randint(1, 20)
        return f"x {a} * {c} + x {b} + / 2 *"
    terms = rng.randint(2, 5)
    expr = "x"
    for _ in range(terms):
        op = rng.choice(["+", "-", "*"])
        val = round(rng.uniform(0.1, 2.0), 2)
        if op == "*":
            expr = f"{expr} {val} *"
        else:
            expr = f"{expr} {val} {op}"
    return expr


def make_long_func(terms, seed):
    parts = ["x"]
    for i in range(terms):
        if i % 4 == 0:
            parts.append(f"{(i + seed) % 7 + 1} 10 / +")
        elif i % 4 == 1:
            parts.append(f"{(i + seed) % 5 + 1} 20 / -")
        elif i % 4 == 2:
            parts.append("1.001 *")
        else:
            parts.append("0.999 /")
    return " ".join(parts)


def verify_oracle():
    assert diff_eval_rpn(["x", "1", "-"], 1.0) == (0.0, 1.0)
    assert diff_eval_rpn(["x", "2", "^"], 3.0) == (9.0, 6.0)
    v, d = diff_eval_rpn(["2", "x", "^"], 3.0)
    assert abs(v - 8.0) < 1e-12 and abs(d - 8.0 * math.log(2.0)) < 1e-12
    assert round_half_away(-0.5) == -1
    assert round_half_away(-0.4) == 0
    assert round_half_away(0.4) == 0
    assert round_half_away(0.5) == 1
    assert round_half_away(0.49999999999999994) == 0
    sample_in = "1\nx 1 -\n"
    expected_rows = [
        ".....................",
        "....................*",
        "...................*.",
        "..................*..",
        ".................*...",
        "................*....",
        "...............*.....",
        "..............*......",
        ".............*.......",
        "............*........",
        "...........*.........",
        "..........*..........",
        ".........*...........",
        "........*............",
        ".......*.............",
        "......*..............",
        ".....*...............",
        "....*................",
        "...*.................",
        "+++++++++++++++++++++",
        ".*...................",
    ]
    assert oracle(sample_in) == "\n".join(expected_rows) + "\n"


def main():
    verify_oracle()
    suite = Suite(
        "PLOT1",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=200000,
        max_output_bytes=1848000,
    )

    suite.sample("1\nx 1 -\n")

    suite.add("02_tiny", "zero_cases", "0\n")
    suite.add("02_tiny", "const_zero", make_case(["0"]))
    suite.add("02_tiny", "const_five", make_case(["5"]))
    suite.add("02_tiny", "const_twenty", make_case(["20"]))
    suite.add("02_tiny", "const_neg", make_case(["-5"]))
    suite.add("02_tiny", "const_above", make_case(["21"]))
    suite.add("02_tiny", "identity", make_case(["x"]))
    suite.add("02_tiny", "neg_one", make_case(["-1"]))

    suite.add("03_boundary", "round_halves", make_case(["-0.5", "-0.4", "0.4", "0.5", "20.4", "20.5"]))
    suite.add("03_boundary", "near_edges", make_case(["-0.4999999", "20.4999999", "-0.5000001", "20.5000001"]))
    suite.add("03_boundary", "linear_edges", make_case(["20 x -", "x 0.5 -", "x 0.5 +", "0 x -"]))
    suite.add("03_boundary", "powers_zero_one", make_case(["x 0 ^", "x 1 ^", "1 x ^", "x 0 * 10 +"]))
    suite.add("03_boundary", "quad_corners", make_case(["x 2 ^", "x 20 - 2 ^", "x 10 - 2 ^ 5 /"]))
    suite.add("03_boundary", "slope_boundaries", make_case(["x 20 * 100 /", "x 20.5 * 20 /", "x -0.5 * 10 +"]))
    suite.add("03_boundary", "single_dot_in", make_case(["x 10 - 2 ^ 20 +", "x 10 - 2 ^ -1 * 20 +"]))
    suite.add("03_boundary", "all_out_of_range", make_case(["100", "-100", "x 100 +", "x 100 -"]))

    suite.add("04_structured", "all_constants", make_case([str(i) for i in range(21)]))
    suite.add("04_structured", "slopes", make_case(["-1 x * 20 +", "0 x *", "0.5 x *", "1 x *", "1.5 x *", "2 x *", "3 x *"]))
    suite.add("04_structured", "quadratics", make_case(["x 2 ^ 20 /", "x 10 - 2 ^ 5 /", "x 10 - 2 ^ -5 / 20 +", "x 5 - 2 ^ 10 / 2 +"]))
    suite.add("04_structured", "cubics", make_case(["x 10 - 3 ^ 50 / 10 +", "x 10 - 3 ^ -50 / 10 +", "x 5 - 3 ^ 200 / 8 +"]))
    suite.add("04_structured", "exponentials", make_case(["2 x ^", "1.2 x ^", "20 0.8 x ^ *", "1.1 x ^ 2 *"]))
    suite.add("04_structured", "alternating", make_case(["0", "20", "0", "20", "0", "20", "10", "10"]))

    suite.add("05_adversarial", "many_overlaps", make_case(["x 1 -", "0", "1", "x x - 2 +", "20 x - 20 x - - 1 +", "x 10 - 2 ^ 10 /"]))
    suite.add("05_adversarial", "negative_base_int_exp", make_case(["x 10 - 2 ^ 5 /", "x 10 - 3 ^ 50 / 10 +", "x 10 - 4 ^ 500 /", "x 15 - 3 ^ 100 / 12 +"]))
    suite.add("05_adversarial", "variable_exponent", make_case(["1.15 x ^", "0.9 x ^ 20 *", "1 x ^", "x 1 + 0.1 ^ 10 *"]))
    suite.add("05_adversarial", "const_expr_exp", make_case(["x 10 - x x - 2 + ^ 5 /", "x 10 - x 0 * 3 + ^ 60 / 10 +"]))
    suite.add("05_adversarial", "large_intermediates", make_case(["x 1000000000 * 1000000000 /", "x 10 9 ^ * 10 9 ^ /", "x 1 + 1000000 * 1000000 /"]))
    suite.add("05_adversarial", "rational_steep", make_case(["20 x 1 + /", "100 x 5 + /", "x 2 ^ 1 + 100 x 2 ^ 5 + / * 10 /"]))

    def make_random_block(rng, per_seed):
        count = rng.randint(15, 30)
        return make_case([random_func(rng) for _ in range(count)])

    suite.random_cases(make_random_block, seeds=36, per_seed=20)

    linear_all = [f"{a} x * {b} +" for a in (-2, -1, 0, 1, 2) for b in (0, 5, 10, 15, 20)]
    suite.add("07_exhaustive", "linear_grid_neg", make_case(linear_all[:10]))
    suite.add("07_exhaustive", "linear_grid_zero", make_case(linear_all[10:15]))
    suite.add("07_exhaustive", "linear_grid_pos", make_case(linear_all[15:]))
    suite.add("07_exhaustive", "powers_0_to_4", make_case([f"x {k} ^ {10 ** max(0, k - 1)} /" for k in range(5)]))
    suite.add("07_exhaustive", "ops_single_pair", make_case(["x 2 +", "x 2 -", "x 2 *", "x 2 /", "x 2 ^"]))

    long_funcs = [make_long_func(140, i) for i in range(195)]
    suite.add("08_max_input", "long_rpn_batch", make_case(long_funcs))

    max_out_funcs = [f"{i % 21}" if i % 3 == 0 else f"x {i % 5 - 2} + {i % 3 + 1} /" for i in range(4000)]
    suite.add("09_max_output", "many_plots", make_case(max_out_funcs))

    suite.add("10_format", "extra_spaces", "  2   \n   x   1   -   \n\n  0.5   x   *   \n")
    suite.add("10_format", "blank_lines", "3\n\n\nx 1 -\n\n\n2 x ^ 20 /\n\n5\n\n")
    suite.add("10_format", "leading_trailing_ws", "   1  \n     x 2 + 2 /     \n   ")

    state_funcs = []
    for i in range(200):
        mod = i % 6
        if mod == 0:
            state_funcs.append("1000")
        elif mod == 1:
            state_funcs.append("0")
        elif mod == 2:
            state_funcs.append("x 10 - 2 ^ 5 /")
        elif mod == 3:
            state_funcs.append("1.15 x ^")
        elif mod == 4:
            state_funcs.append("x 1 -")
        else:
            state_funcs.append(make_long_func(30, i))
    suite.add("11_state", "repeated_diverse", make_case(state_funcs))

    suite.add("12_numeric", "extreme_scale", make_case(["x 1000000000000 * 1000000000000 /", "0.000000000001 x * 1000000000000 *"]))
    suite.add("12_numeric", "long_decimals", make_case(["0.49999999999999994", "0.50000000000000006", "12.34567890123456789"]))
    suite.add("12_numeric", "dot_and_signs", make_case([".5", "-.5", "5.", "-5.", "+3", "-0.0", "0001.5000"]))
    suite.add("12_numeric", "power_extremes", make_case(["x 20 / 20 ^ 20 *", "x 10 - 0.00001 *", "x 1 + 0.01 ^ 10 *"]))

    long_run_funcs = []
    for i in range(3200):
        mod = i % 5
        if mod == 0:
            long_run_funcs.append(f"x {i % 11} - 2 ^ 10 /")
        elif mod == 1:
            long_run_funcs.append(f"{(i % 7) + 1} 3 / x *")
        elif mod == 2:
            long_run_funcs.append(f"20 {i % 5 + 1} + x 5 + /")
        elif mod == 3:
            long_run_funcs.append(f"1.{10 + (i % 10)} x ^")
        else:
            long_run_funcs.append(f"x {(i % 19) - 9} +")
    suite.add("13_long_run", "mixed_3200", make_case(long_run_funcs))

    extreme_funcs = [make_long_func(45, i) for i in range(600)]
    suite.add("14_extreme", "combined_600_long", make_case(extreme_funcs))

    crlf_text = "2\r\nx 1 -\r\n0.5 x *\r\n"
    suite.add("15_envelope", "crlf_lines", crlf_text, expected=oracle(crlf_text), raw=True)
    tab_text = "0003\t \n\tx\t0001.5000\t-\n\t-0.5\t\n\t2\tx\t^\t\n"
    suite.add("15_envelope", "tabs_leading_zeros", tab_text, expected=oracle(tab_text), raw=True)
    eof_text = "2\nx 1 -\n0.5 x * 2 +"
    suite.add("15_envelope", "no_trailing_newline", eof_text, expected=oracle(eof_text), raw=True)

    right_chain = " ".join(["x"] + ["0.01"] * 500 + ["+"] * 500)
    left_chain = " ".join(["x"] + ["0.01 +"] * 500)
    suite.add("16_recursion", "deep_right_stack", make_case([right_chain]))
    suite.add("16_recursion", "deep_left_chain", make_case([left_chain]))

    huge_line = " ".join(["x"] + ["0.001 + 1.0001 * 0.001 - 1.0001 /" for _ in range(2000)])
    suite.add("17_memory", "single_line_huge", make_case([huge_line]))

    suite.add("18_precision", "exact_halves", make_case(["-0.5", "-0.49", "-0.4", "0.4", "0.49", "0.5", "1.5", "2.5", "19.5", "20.4", "20.5"]))
    suite.add("18_precision", "float_identities", make_case(["0.1 5 *", "0.7 0.2 -", "1 3 / 3 *", "1 3 / x *", "1 6 / x *"]))
    suite.add("18_precision", "cancellation_and_roots", make_case(["x 1 + 4 ^ x 4 ^ - 1000 /", "x 2 + 0.5 ^ 5 *", "0.95 x ^ 20 *", "x 0.5 * 0.25 +"]))

    suite.skip("19_collision", "Every function is evaluated independently over x from 0 to 20 with no hashing, sorting, or key-based lookups.")
    suite.skip("20_heuristic_trap", "PLOT1 specifies an exact deterministic RPN evaluation, derivative, and rounding rule with no optimization or greedy choice.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
