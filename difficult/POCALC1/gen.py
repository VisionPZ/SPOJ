#!/usr/bin/env python3
from __future__ import annotations

import decimal
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while str(ROOT) != "/" and not (ROOT / "skills" / "spoj" / "tools").is_dir():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

decimal.getcontext().prec = 220
decimal.getcontext().Emax = 1000
decimal.getcontext().Emin = -1000
decimal.getcontext().rounding = decimal.ROUND_HALF_UP

TEN_NEG_100 = decimal.Decimal("1e-100")
OVERFLOW_THRESH = decimal.Decimal("9.99995e99")
ZERO = decimal.Decimal(0)
QUANT_CACHE = {k: decimal.Decimal(1).scaleb(-k) for k in range(0, 10)}
TOKEN_RE = re.compile(r"\[([^\]]+)\]")
SAMPLE_INPUT = """12
[3] [+] [4] [x] [5] [=]
[1] [:] [6] [=]
[4] [.] [8] [-] [x] [+] [-] [+] [x] [-] [.] [=]
[4] [.] [8] [-] [x] [+] [-] [+] [x] [.] [=]
[+] [+] [+] [+] [+] [+] [1] [=] [=] [=]
[9] [8] [C] [-] [7] [6] [5] [4] [3] [2] [1] [0] [1] [2] [3] [4] [=]
[1] [=] [2] [=] [3] [=]
[5] [:] [9] [8] [7] [8] [9] [8] [9] [8] [7] [8] [8] [:] [4] [5] [6] [7] [8] [9] [=]
[-] [9] [9] [9] [9] [9] [9] [9] [9] [-] [-] [-] [-] [8] [8] [8] [8] [8] [8] [=]
[2] [.] [3] [.] [4] [.] [5] [=]
[0] [0] [0] [0] [0] [=]
[.] [:] [.] [=]
"""
SAMPLE_OUTPUT = "\n".join([
    "       35.",
    " 0.1666667",
    "       4.8",
    "        0.",
    "        1.",
    "-76543210.",
    "        3.",
    "  1.108-13",
    "-1.0089 08",
    "     2.345",
    "        0.",
    "    Error.",
]) + "\n"


def normalize_val(val: decimal.Decimal) -> tuple[bool, decimal.Decimal]:
    if val == 0:
        return True, ZERO
    aval = abs(val)
    if aval <= TEN_NEG_100:
        return True, ZERO
    if aval >= OVERFLOW_THRESH:
        return False, ZERO
    return True, val


def format_sci(val: decimal.Decimal) -> str:
    neg = val < 0
    aval = abs(val)
    exp = aval.adjusted()
    mant = aval.scaleb(-exp).quantize(QUANT_CACHE[4], rounding=decimal.ROUND_HALF_UP)
    if mant >= 10:
        mant = decimal.Decimal(1)
        exp += 1
    if exp >= 100:
        return "Error.".rjust(10)
    if exp <= -100:
        return "0.".rjust(10)
    mstr = format(mant, "f")
    if "." not in mstr:
        mstr += "."
    else:
        intp, fracp = mstr.split(".")
        fracp = fracp.rstrip("0")
        mstr = f"{intp}.{fracp}"
    sign = "-" if neg else ""
    esign = "-" if exp < 0 else " "
    estr = f"{abs(exp):02d}"
    return f"{sign}{mstr}{esign}{estr}".rjust(10)


def format_val(val: decimal.Decimal, err: bool) -> str:
    if err:
        return "Error.".rjust(10)
    ok, val = normalize_val(val)
    if not ok:
        return "Error.".rjust(10)
    if val == 0:
        return "0.".rjust(10)
    neg = val < 0
    aval = abs(val)
    exp = aval.adjusted()
    if exp >= 8:
        return format_sci(val)
    if exp >= 0:
        frac_places = 7 - exp
        rounded = aval.quantize(QUANT_CACHE[frac_places], rounding=decimal.ROUND_HALF_UP)
        if rounded >= decimal.Decimal("1e8"):
            return format_sci(val)
        rstr = format(rounded, "f")
        if "." not in rstr:
            rstr += "."
        else:
            intp, fracp = rstr.split(".")
            fracp = fracp.rstrip("0")
            rstr = f"{intp}.{fracp}"
        return (("-" if neg else "") + rstr).rjust(10)
    rounded = aval.quantize(QUANT_CACHE[7], rounding=decimal.ROUND_HALF_UP)
    if rounded == 0:
        return format_sci(val)
    rstr = format(rounded, "f")
    if "." not in rstr:
        rstr += "."
    else:
        intp, fracp = rstr.split(".")
        fracp = fracp.rstrip("0")
        rstr = f"{intp}.{fracp}"
    return (("-" if neg else "") + rstr).rjust(10)


def apply_op(acc: decimal.Decimal, op: str, cur: decimal.Decimal) -> tuple[bool, decimal.Decimal]:
    if op == "+":
        return normalize_val(acc + cur)
    if op == "-":
        return normalize_val(acc - cur)
    if op == "x":
        return normalize_val(acc * cur)
    if op == ":":
        if cur == 0:
            return False, ZERO
        return normalize_val(acc / cur)
    return normalize_val(cur)


def eval_line(keys: list[str]) -> str:
    acc = ZERO
    op = ""
    entering = False
    has_dot = False
    digits = 0
    buf: list[str] = []
    err = False

    def cur_value() -> decimal.Decimal:
        s = "".join(buf)
        if not s or s == ".":
            return ZERO
        if s.startswith("."):
            s = "0" + s
        if s.endswith("."):
            s = s[:-1]
        return decimal.Decimal(s)

    for k in keys:
        if k == "C":
            acc = ZERO
            op = ""
            entering = False
            has_dot = False
            digits = 0
            buf = []
            err = False
            continue
        if err:
            continue
        if "0" <= k <= "9":
            if not entering:
                entering = True
                has_dot = False
                digits = 0
                buf = []
            if digits < 8:
                if not (k == "0" and digits == 0 and not has_dot):
                    buf.append(k)
                    digits += 1
        elif k == ".":
            if not entering:
                entering = True
                has_dot = True
                digits = 0
                buf = ["."]
            elif not has_dot:
                has_dot = True
                buf.append(".")
        elif k in "+-x:":
            if entering:
                ok, acc = apply_op(acc, op, cur_value())
                if not ok:
                    err = True
                entering = False
                has_dot = False
                digits = 0
                buf = []
            op = k
        elif k == "=":
            if entering:
                ok, acc = apply_op(acc, op, cur_value())
                if not ok:
                    err = True
                entering = False
                has_dot = False
                digits = 0
                buf = []
            op = ""
    return format_val(acc, err)


def oracle(text: str) -> str:
    raw_lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    idx = 0
    while idx < len(raw_lines) and not raw_lines[idx].strip():
        idx += 1
    if idx >= len(raw_lines):
        return ""
    t = int(raw_lines[idx].strip())
    idx += 1
    out_lines: list[str] = []
    for _ in range(t):
        while idx < len(raw_lines) and "[" not in raw_lines[idx]:
            idx += 1
        if idx >= len(raw_lines):
            break
        keys = TOKEN_RE.findall(raw_lines[idx])
        idx += 1
        out_lines.append(eval_line(keys))
    return "\n".join(out_lines) + "\n"


def fmt_line(keys: list[str]) -> str:
    assert all(len(k) == 1 and k in "0123456789.+-x:=C" for k in keys), f"bad key: {keys}"
    return " ".join(f"[{k}]" for k in keys)


def pack(lines: list[str]) -> str:
    return f"{len(lines)}\n" + "\n".join(lines) + "\n"


def make_num_keys(text: str) -> list[str]:
    return list(text)


def pow10_expr(exp: int, coeff: str = "1") -> list[str]:
    assert -105 <= exp <= 105
    if exp == 0:
        return make_num_keys(coeff)
    keys = make_num_keys(coeff)
    if exp > 0:
        rem = exp
        while rem > 0:
            step = min(rem, 7)
            keys.append("x")
            keys.extend(make_num_keys("1" + "0" * step))
            rem -= step
    else:
        rem = -exp
        while rem > 0:
            step = min(rem, 7)
            keys.append(":")
            keys.extend(make_num_keys("1" + "0" * step))
            rem -= step
    return keys


def make_random_line(rng: random.Random, target_len: int) -> list[str]:
    alphabet_weights = [
        ("0", 5), ("1", 6), ("2", 6), ("3", 6), ("4", 6),
        ("5", 6), ("6", 6), ("7", 6), ("8", 6), ("9", 6),
        (".", 6), ("+", 8), ("-", 8), ("x", 8), (":", 8),
        ("=", 4), ("C", 2),
    ]
    keys: list[str] = []
    weights = [w for _, w in alphabet_weights]
    chars = [c for c, _ in alphabet_weights]
    for _ in range(target_len - 1):
        keys.append(rng.choices(chars, weights=weights, k=1)[0])
    keys.append("=")
    return keys


def make_random_case(rng: random.Random, per_seed: int) -> str:
    lines: list[str] = []
    for i in range(per_seed):
        mode = i % 5
        if mode == 0:
            n = rng.randint(1, 30)
            lines.append(fmt_line(make_random_line(rng, n)))
        elif mode == 1:
            n = rng.randint(30, 120)
            lines.append(fmt_line(make_random_line(rng, n)))
        elif mode == 2:
            keys = make_num_keys(str(rng.randint(1, 99999999)))
            while len(keys) < 40:
                op = rng.choice("+-x:")
                keys.append(op)
                if rng.random() < 0.5:
                    num = f"{rng.randint(0, 999)}.{rng.randint(0, 9999)}"
                else:
                    num = str(rng.randint(0, 99999999))
                keys.extend(make_num_keys(num))
            keys.append("=")
            lines.append(fmt_line(keys[:498] + ["="]))
        elif mode == 3:
            exp = rng.choice([rng.randint(6, 98), rng.randint(-98, -7)])
            coeff = f"{rng.randint(1, 9)}.{rng.randint(0, 9999)}"
            keys = pow10_expr(exp, coeff) + ["="]
            if rng.random() < 0.35:
                keys = ["-"] + keys
            lines.append(fmt_line(keys))
        else:
            keys = [rng.choice("+-x:"), rng.choice("0123456789.")]
            while len(keys) < rng.randint(5, 80):
                keys.append(rng.choice("0123456789.+-x:="))
            keys.append("=")
            lines.append(fmt_line(keys))
    return pack(lines)


def make_div_chain_line(seed: int) -> str:
    rng = random.Random(seed)
    keys = ["9"]
    while len(keys) + 2 < 499:
        keys.append(":")
        keys.append(str(rng.randint(1, 9)))
    while len(keys) < 498:
        keys.append("=")
    keys.append("=")
    assert len(keys) == 499
    return fmt_line(keys)


def make_extreme_line(idx: int) -> str:
    mode = idx % 6
    if mode == 0:
        keys = ["9", "9", "9", "9", "9", "9", "9", "9"]
        while len(keys) + 2 < 499:
            keys.append("x" if (len(keys) // 2) % 2 == 0 else ":")
            keys.append("9")
        keys.append("=")
    elif mode == 1:
        keys = pow10_expr(99, "9.99994")
        while len(keys) + 4 < 499:
            keys.extend(["+", "1", "-", "1"])
        keys.append("=")
    elif mode == 2:
        keys = pow10_expr(-99, "9.99999")
        while len(keys) + 2 < 499:
            keys.extend([":", "1"])
        keys.append("=")
    elif mode == 3:
        keys = ["9", ":", "7"]
        while len(keys) + 10 < 499:
            keys.extend(["x", "7", ":", "7", "x", "3", ":", "3", "+", "1"])
        keys.append("=")
    elif mode == 4:
        keys = ["1", ":", "0", "C"]
        while len(keys) + 9 < 499:
            keys.extend(["9", "9", "9", "9", "9", "9", "9", "9", "+"])
        keys.append("=")
    else:
        keys = ["1", ".", "2", "3", "4", "5", "6", "7"]
        while len(keys) + 6 < 499:
            keys.extend(["x", ".", "9", "9", "9", "9"])
        keys.append("=")
    while len(keys) < 499:
        keys.insert(-1, "0")
    keys = keys[:498] + ["="]
    assert len(keys) == 499
    return fmt_line(keys)


def build_suite() -> Suite:
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    assert eval_line(list("000000001=")) == "        1."
    assert eval_line(["1", ":", "3", "x", "3", "="]) == "        1."
    assert eval_line(pow10_expr(99, "9.99995") + ["="]) == "    Error."

    max_input_bytes = 4 + 999 * (499 * 4)
    max_output_bytes = 999 * 11
    suite = Suite(
        "POCALC1",
        oracle,
        ROOT / "math-combinatorics" / "POCALC1",
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )
    suite.skip(
        "16_recursion",
        "POCALC1 evaluates flat left-to-right keystroke sequences with no nested parentheses or recursive grammar",
    )
    suite.skip(
        "17_memory",
        "POCALC1 processes each keystroke sequence independently with constant-size calculator state and fixed decimal buffer",
    )
    suite.skip(
        "19_collision",
        "POCALC1 simulates sequential arithmetic keystrokes directly and uses no hash maps, sets, or key bucketing",
    )

    suite.sample(SAMPLE_INPUT)

    tiny_lines = [
        "[=]",
        "[0] [=]",
        "[.] [=]",
        "[C] [=]",
        "[1] [=]",
        "[-] [1] [=]",
        "[+] [=]",
        "[5] [:] [0] [=]",
        "[1] [.] [=]",
        "[.] [1] [=]",
    ]
    for i, line in enumerate(tiny_lines):
        suite.add("02_tiny", f"t{i:02d}", pack([line]))

    boundary_lines = [
        fmt_line(make_num_keys("99999999=")),
        fmt_line(make_num_keys("999999999=")),
        fmt_line(["-"] + make_num_keys("99999999=")),
        fmt_line(["-"] + make_num_keys("999999999=")),
        fmt_line(make_num_keys("99999999") + ["+", ".", "4", "="]),
        fmt_line(make_num_keys("99999999") + ["+", ".", "5", "="]),
        fmt_line(make_num_keys("9999999") + ["+", ".", "9", "6", "="]),
        fmt_line(make_num_keys(".9999999") + ["+", ".", "0", "0", "0", "0", "0", "0", "0", "6", "="]),
        fmt_line(make_num_keys("0.00000005=")),
        fmt_line(make_num_keys("0.000000049999999=")),
        fmt_line(make_num_keys("0.0000001=")),
        fmt_line(make_num_keys("0.00000001=")),
        fmt_line(make_num_keys("000000001=")),
        fmt_line(make_num_keys("0000000000.00000009=")),
        fmt_line(make_num_keys("0.000000009=")),
        fmt_line(make_num_keys("1.23456789=")),
        fmt_line(make_num_keys(".12345678=")),
        fmt_line(make_num_keys("100000009=")),
        fmt_line(pow10_expr(99, "1") + ["="]),
        fmt_line(["-"] + pow10_expr(99, "1") + ["="]),
        fmt_line(pow10_expr(99, "9.99994") + ["="]),
        fmt_line(pow10_expr(99, "9.99995") + ["="]),
        fmt_line(pow10_expr(99, "9.99995") + list(":10=")),
        fmt_line(pow10_expr(99, "9.99994") + list(":10=")),
        fmt_line(pow10_expr(100, "1") + ["="]),
        fmt_line(pow10_expr(-99, "1") + ["="]),
        fmt_line(["-"] + pow10_expr(-99, "1") + ["="]),
        fmt_line(pow10_expr(-100, "1") + ["="]),
        fmt_line(pow10_expr(-100, "9.99996") + ["="]),
        fmt_line(pow10_expr(-101, "1") + ["="]),
        fmt_line(pow10_expr(-100, "2") + ["="]),
        fmt_line(["-"] + pow10_expr(-100, "1.2345") + ["="]),
        fmt_line(pow10_expr(-100, "9.99995") + ["="]),
        fmt_line(["-"] + make_num_keys("99999999") + list("-.5=")),
    ]
    suite.add("03_boundary", "all", pack(boundary_lines))

    structured_lines = [
        fmt_line(make_num_keys("11111111+11111111=")),
        fmt_line(make_num_keys("99999999-99999999=")),
        fmt_line(["-"] + make_num_keys("0=")),
        fmt_line(["-"] + make_num_keys(".=")),
        fmt_line(make_num_keys("1:3=")),
        fmt_line(make_num_keys("2:3=")),
        fmt_line(make_num_keys("1:7=")),
        fmt_line(make_num_keys("1:9=")),
        fmt_line(make_num_keys("1:11=")),
        fmt_line(make_num_keys("1:49=")),
        fmt_line(make_num_keys("1:6=")),
        fmt_line(make_num_keys("5:6=")),
        fmt_line(list("1+2+3+4+5+6+7+8+9=")),
        fmt_line(list("9-8-7-6-5-4-3-2-1=")),
        fmt_line(list("1.0.0.0.0.0.0.0=")),
        fmt_line(list("1+2+===3+4===")),
        fmt_line(list("1C2C3C4C5C=")),
        fmt_line(list("000000000000000=")),
    ]
    suite.add("04_structured", "all", pack(structured_lines))

    adv_lines = [make_div_chain_line(1000 + i) for i in range(400)]
    suite.add("05_adversarial", "div_chains", pack(adv_lines))
    adv_err = [
        fmt_line(pow10_expr(99, "1") + ["x", "1", "0", ":", "1", "0", "="]),
        fmt_line(pow10_expr(-100, "1") + [":", "1", "0", "x", "1", "0", "="]),
        fmt_line(list("5:0=+3=")),
        fmt_line(list("5:0=C3=")),
        fmt_line(list("5:0+C3=")),
        fmt_line(list("99999999+.") + [":", ".", "="]),
        fmt_line(list("4.8+-x:+x-x+=")),
        fmt_line(list("4.8+-x:+x-x+.=")),
        fmt_line(list("4.8+-x:+x-x+0=")),
        fmt_line(list("12345678.9+1=")),
    ]
    suite.add("05_adversarial", "traps", pack(adv_err))

    suite.random_cases(make_random_case, seeds=36, per_seed=30)

    ex_lines = []
    for a in ["0", "1", "9", ".", "0.5"]:
        for b in ["0", "1", "2", "3", ".", "0.5"]:
            for op in ["+", "-", "x", ":"]:
                ex_lines.append(fmt_line(make_num_keys(a) + [op] + make_num_keys(b) + ["="]))
    suite.add("07_exhaustive", "one_op", pack(ex_lines))

    max_in_lines = [make_div_chain_line(5000 + i) for i in range(999)]
    suite.add("08_max_input", "full999x499", pack(max_in_lines))

    max_out_lines = [
        fmt_line(["-"] + make_num_keys(str(90000000 + i)) + ["="])
        for i in range(999)
    ]
    suite.add("09_max_output", "full999", pack(max_out_lines))

    format_text = (
        "   5   \n\n"
        "   [3] [+] [4] [=]   \n\n"
        "  [1] [:] [6] [=]\n"
        "\t[2]\t[.]\t[5]\t[x]\t[4]\t[=]\t\n"
        "[1] [=] [2] [=] [3] [=] [=]\n"
        "[C] [+] [7] [=]\n"
    )
    suite.add("10_format", "spacing", format_text)

    state_lines = []
    for i in range(120):
        m = i % 6
        if m == 0:
            state_lines.append("[5] [:] [0] [=]")
        elif m == 1:
            state_lines.append("[1] [=]")
        elif m == 2:
            state_lines.append(fmt_line(["-"] + pow10_expr(99, "1") + ["="]))
        elif m == 3:
            state_lines.append("[0] [=]")
        elif m == 4:
            state_lines.append(fmt_line(["9"] * 8 + ["+"] + ["1"] + ["="]))
        else:
            state_lines.append("[C] [.] [=]")
    suite.add("11_state", "mixed120", pack(state_lines))

    numeric_lines = [
        fmt_line(make_num_keys("1234567.85=")),
        fmt_line(make_num_keys("1234567.84=")),
        fmt_line(make_num_keys("1234567.96=")),
        fmt_line(make_num_keys("12345678") + ["+", ".", "5", "="]),
        fmt_line(make_num_keys("12345678") + ["+", ".", "4", "="]),
        fmt_line(make_num_keys("99999999") + list("x99999999=")),
        fmt_line(["-"] + make_num_keys("99999999") + list("x99999999=")),
        fmt_line(make_num_keys("1") + list(":99999999=")),
        fmt_line(make_num_keys("0.1+0.2=")),
        fmt_line(make_num_keys("0.1+0.2-0.3=")),
        fmt_line(pow10_expr(8, "1.00005") + ["="]),
        fmt_line(pow10_expr(8, "1.00004") + ["="]),
        fmt_line(pow10_expr(-8, "9.99995") + ["="]),
        fmt_line(pow10_expr(-8, "9.99994") + ["="]),
        fmt_line(pow10_expr(-99, "9.99995") + ["="]),
        fmt_line(pow10_expr(-99, "9.99994") + ["="]),
        fmt_line(pow10_expr(99, "9.999949") + ["="]),
        fmt_line(pow10_expr(99, "9.99995") + ["="]),
        fmt_line(pow10_expr(99, "9.99995") + list(":10=")),
        fmt_line(pow10_expr(99, "9.99994") + list(":10=")),
        fmt_line(["-"] + pow10_expr(99, "9.999949") + ["="]),
        fmt_line(["-"] + pow10_expr(99, "9.99995") + ["="]),
        fmt_line(make_num_keys("0.00000005") + [":", "1", "="]),
        fmt_line(make_num_keys("0.00000004") + [":", "1", "="]),
        fmt_line(make_num_keys("1.00005") + ["x", "1", "="]),
        fmt_line(make_num_keys("0.0000001") + [":", "2", "="]),
        fmt_line(make_num_keys("0.0000001") + list(":2.0001=")),
    ]
    suite.add("12_numeric", "extremes", pack(numeric_lines))

    long_lines = [make_div_chain_line(9000 + i) for i in range(999)]
    suite.add("13_long_run", "div999", pack(long_lines))

    extreme_lines = [make_extreme_line(i) for i in range(999)]
    suite.add("14_extreme", "mixed999", pack(extreme_lines))

    env_text = (
        "004  \r\n\r\n"
        "  [3]\t[+]\t[4]\t[x]\t[5]\t[=]\r\n"
        "\r\n"
        "[0] [0] [0] [.] [0] [0] [1] [=]   \r\n"
        "[9] [9] [9] [9] [9] [9] [9] [9] [=]\r\n"
        "[1] [:] [6] [=]"
    )
    suite.add("15_envelope", "crlf_tabs_eof", env_text, raw=True, expected=oracle(env_text))

    prec_lines = [
        fmt_line(make_num_keys("1:3x3=")),
        fmt_line(make_num_keys("1:7x7=")),
        fmt_line(make_num_keys("1:49x49=")),
        fmt_line(make_num_keys("1:97x97=")),
        fmt_line(pow10_expr(99, "1") + list("+1=")),
        fmt_line(pow10_expr(50, "1") + list("+1=")),
        fmt_line(make_num_keys("0.1+0.2+0.3+0.4-1=")),
        fmt_line(make_num_keys("0.00000005=")),
        fmt_line(make_num_keys("0.000000049999999=")),
        fmt_line(make_num_keys("0.99999995=")),
        fmt_line(make_num_keys("0.99999994=")),
        fmt_line(make_num_keys("99999999+.5=")),
        fmt_line(make_num_keys("99999999+.4999999=")),
        fmt_line(pow10_expr(99, "9.99994") + list("=+1=")),
        fmt_line(pow10_expr(99, "9.99994") + list("x1.00002=")),
        fmt_line(make_num_keys("5:98789898:456789=")),
        fmt_line(pow10_expr(99, "1") + list("+1-1=")),
        fmt_line(pow10_expr(99, "1") + list("x1.00000=")),
    ]
    suite.add("18_precision", "chains", pack(prec_lines))

    trap_lines = [
        fmt_line(list("3+4x5=")),
        fmt_line(list("1+2===")),
        fmt_line(list("4.8x-2=")),
        fmt_line(list("4.8x.=")),
        fmt_line(list("4.8-.=")),
        fmt_line(pow10_expr(99, "1") + ["x", "1", "0", ":", "1", "0", "="]),
        fmt_line(pow10_expr(-100, "1") + [":", "1", "0", "x", "1", "0", "="]),
        fmt_line(list("1:0=+5=")),
        fmt_line(list("1:0=C5=")),
        fmt_line(list("000000001=")),
        fmt_line(list(".0000001=")),
        fmt_line(list("1+2=3+4=")),
        fmt_line(list("5+=2=")),
        fmt_line(list("5x0+2=")),
    ]
    suite.add("20_heuristic_trap", "traps", pack(trap_lines))

    return suite


def main() -> None:
    suite = build_suite()
    suite.write()


if __name__ == "__main__":
    main()
