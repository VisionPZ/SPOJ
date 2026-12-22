#!/usr/bin/env python3
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

STATEMENT_RE = re.compile(r'printf\(\s*"([^"]*)"\s*,(.*)\)\s*;', re.DOTALL)
TOKEN_RE = re.compile(r'%([dcfs%])')
ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "0": "\0"}


def parse_args_ast(raw_args):
    args = []
    idx = 0
    length = len(raw_args)
    while idx < length:
        while idx < length and raw_args[idx] in " ,\t\r":
            idx += 1
        if idx >= length:
            break
        ch = raw_args[idx]
        if ch == "'":
            idx += 1
            if idx < length and raw_args[idx] == "\\" and idx + 1 < length:
                nxt = raw_args[idx + 1]
                args.append(ESCAPES.get(nxt, nxt))
                idx += 2
            elif idx < length:
                args.append(raw_args[idx])
                idx += 1
            while idx < length and raw_args[idx] != "'":
                idx += 1
            if idx < length:
                idx += 1
        elif ch == '"':
            idx += 1
            buf = []
            while idx < length and raw_args[idx] != '"':
                if raw_args[idx] == "\\" and idx + 1 < length:
                    nxt = raw_args[idx + 1]
                    buf.append(ESCAPES.get(nxt, nxt))
                    idx += 2
                else:
                    buf.append(raw_args[idx])
                    idx += 1
            args.append("".join(buf))
            if idx < length:
                idx += 1
        else:
            start = idx
            while idx < length and raw_args[idx] not in ",);\t\r ":
                idx += 1
            args.append(raw_args[start:idx])
    return args


def oracle(text):
    lines = [line.strip("\r") for line in text.splitlines() if line.strip(" \t\r")]
    test_count = int(lines[0].strip())
    out_lines = []
    for case_idx in range(1, test_count + 1):
        match = STATEMENT_RE.search(lines[case_idx])
        assert match is not None, f"unmatched line {case_idx}: {lines[case_idx]!r}"
        fmt_str = match.group(1)
        raw_args = match.group(2)
        parsed_args = parse_args_ast(raw_args)
        specs = TOKEN_RE.findall(fmt_str)
        values = []
        arg_idx = 0
        for spec in specs:
            if spec == "%":
                continue
            raw = parsed_args[arg_idx]
            arg_idx += 1
            if spec == "d":
                values.append(int(raw, 10))
            elif spec == "f":
                values.append(float(raw))
            elif spec == "c":
                values.append(raw)
            elif spec == "s":
                values.append(raw)
        out_lines.append(fmt_str % tuple(values))
    return "\n".join(out_lines) + "\n"


def make_statement(fmt_str, args):
    return f'printf("{fmt_str}",{",".join(args)});'


def format_case(statements):
    return f"{len(statements)}\n" + "\n".join(statements) + "\n"


def random_word(rng, min_len, max_len):
    alphabet = "abcdefghijklmnopqrstuvwxyz "
    size = rng.randint(min_len, max_len)
    return "".join(rng.choice(alphabet) for _ in range(size))


def random_arg_and_spec(rng, allow_tricky=True):
    kind = rng.choice(["d", "c", "f", "s"])
    if kind == "d":
        bucket = rng.randint(0, 4)
        if bucket == 0:
            val = rng.randint(-100, 100)
        elif bucket == 1:
            val = rng.randint(-2147483648, 2147483647)
        elif bucket == 2:
            val = 0
        elif bucket == 3 and allow_tricky:
            val = rng.choice([-2147483648, 2147483647, -1, 1])
            return "%d", f"+{val}" if val > 0 and rng.random() < 0.3 else str(val)
        else:
            val = rng.randint(0, 999999)
        return "%d", str(val)
    if kind == "c":
        chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        if allow_tricky:
            chars += ",%();\" "
        ch = rng.choice(chars)
        return "%c", f"'{ch}'"
    if kind == "f":
        bucket = rng.randint(0, 4)
        if bucket == 0:
            return "%f", f"{rng.randint(-1000, 1000)}.{rng.randint(0, 9999999)}"
        if bucket == 1:
            return "%f", str(rng.randint(-5000, 5000))
        if bucket == 2:
            return "%f", f"{rng.uniform(-1e5, 1e5):.10f}"
        if bucket == 3:
            return "%f", f"{rng.uniform(-1.0, 1.0):.12f}"
        return "%f", f"{rng.randint(0, 99)}.{rng.randint(0, 9)}"
    s_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    if allow_tricky:
        s_chars += ",%'(); "
    if rng.random() < 0.1:
        return "%s", '""'
    length = rng.randint(1, 20)
    if allow_tricky and rng.random() < 0.15:
        payload = rng.choice(["%d", "%f", "%s", "%c", "%d%f", "a,b", "x)y;z"])
    else:
        payload = "".join(rng.choice(s_chars) for _ in range(length))
    return "%s", f'"{payload}"'


def random_statement(rng, max_chars=495):
    parts = []
    args = []
    count = rng.randint(1, 14)
    for idx in range(count):
        if rng.random() < 0.65:
            parts.append(random_word(rng, 1, 8))
        spec, arg = random_arg_and_spec(rng)
        parts.append(spec)
        args.append(arg)
        cand = make_statement("".join(parts), args)
        if len(cand) >= max_chars:
            parts.pop()
            args.pop()
            if parts and not any(tok in "".join(parts) for tok in ("%d", "%c", "%f", "%s")):
                parts = [spec]
                args = [arg]
            break
    if not args:
        spec, arg = random_arg_and_spec(rng)
        parts = [spec]
        args = [arg]
    if rng.random() < 0.5:
        tail = random_word(rng, 1, 6)
        cand = make_statement("".join(parts) + tail, args)
        if len(cand) < 500:
            parts.append(tail)
    stmt = make_statement("".join(parts), args)
    assert len(stmt) < 500
    return stmt


def build_max_input_statements(count):
    stmts = []
    for idx in range(count):
        mode = idx % 4
        if mode == 0:
            payload_len = 480
            letters = "abcdefghijklmnopqrstuvwxyz"
            start = idx % 26
            body = "".join(letters[(start + k) % 26] for k in range(payload_len))
            stmt = make_statement("%s", [f'"{body}"'])
        elif mode == 1:
            n_specs = 121
            fmt = "%f" * n_specs
            args = [str(idx % 10)] * n_specs
            stmt = make_statement(fmt, args)
        elif mode == 2:
            n_specs = 120
            fmt = "%d" * n_specs
            args = [str((idx + k) % 10) for k in range(n_specs)]
            stmt = make_statement(fmt, args)
        else:
            prefix = "a" * (120 + (idx % 10))
            body = "b" * (340 - (idx % 10))
            stmt = make_statement(f"{prefix} %s %d", [f'"{body}"', str(idx)])
        assert len(stmt) < 500, f"len={len(stmt)}"
        stmts.append(stmt)
    return stmts


def build_max_output_statements(count):
    stmts = []
    for idx in range(count):
        n_specs = 122
        fmt = "%f" * n_specs
        first = str(idx % 10)
        args = [first] + ["0"] * (n_specs - 1)
        stmt = make_statement(fmt, args)
        if len(stmt) >= 500:
            n_specs = 121
            fmt = "%f" * n_specs
            args = [first] + ["0"] * (n_specs - 1)
            stmt = make_statement(fmt, args)
        assert len(stmt) < 500
        stmts.append(stmt)
    return stmts


def build_extreme_statements(count):
    stmts = []
    for idx in range(count):
        if idx % 2 == 0:
            n_specs = 122
            fmt = "%f" * n_specs
            val = f"{(idx % 9) + 1}"
            args = [val if k % 2 == 0 else "0" for k in range(n_specs)]
            stmt = make_statement(fmt, args)
            if len(stmt) >= 500:
                n_specs = 121
                fmt = "%f" * n_specs
                args = [val if k % 2 == 0 else "0" for k in range(n_specs)]
                stmt = make_statement(fmt, args)
        else:
            fmt = "x %d %c %f %s y " + "%f" * 90
            args = [
                str(-2147483648 if idx % 4 == 1 else 2147483647),
                "','",
                "-1.2345678",
                '"%d,%f"',
            ] + ["0"] * 90
            stmt = make_statement(fmt, args)
        assert len(stmt) < 500, len(stmt)
        stmts.append(stmt)
    return stmts


def verify_oracle_constants():
    sample_in = (
        "2\n"
        'printf("%c %d%f",\'L\',123,4.5);\n'
        'printf("hello %f world %d nice %f computer %c is easy %s",2.34123245231,100,1.41414141,\'S\',"problem");\n'
    )
    sample_out = (
        "L 1234.500000\n"
        "hello 2.341232 world 100 nice 1.414141 computer S is easy problem\n"
    )
    assert oracle(sample_in) == sample_out
    assert oracle('1\nprintf("%s",",%d)");\n') == ",%d)\n"
    assert oracle("1\nprintf(\"%c%d\",',',-42);\n") == ",-42\n"
    assert oracle("1\nprintf(\"%f\",-0.0);\n") == "-0.000000\n"


def main():
    verify_oracle_constants()
    root = Path(__file__).resolve().parent
    suite = Suite(
        "PRINTF",
        oracle,
        root,
        level=2,
        max_input_bytes=500_000,
        max_output_bytes=900_000,
    )

    suite.sample(
        "2\n"
        'printf("%c %d%f",\'L\',123,4.5);\n'
        'printf("hello %f world %d nice %f computer %c is easy %s",2.34123245231,100,1.41414141,\'S\',"problem");\n'
    )

    suite.add("02_tiny", "single_c", format_case([make_statement("%c", ["'a'"])]))
    suite.add("02_tiny", "single_d_zero", format_case([make_statement("%d", ["0"])]))
    suite.add("02_tiny", "single_f_zero", format_case([make_statement("%f", ["0"])]))
    suite.add("02_tiny", "single_s_empty", format_case([make_statement("%s", ['""'])]))

    exact_499 = make_statement("%s", [f'"{"z" * 483}"'])
    assert len(exact_499) == 499
    suite.add("03_boundary", "line_499", format_case([exact_499]))
    suite.add(
        "03_boundary",
        "int_limits",
        format_case([
            make_statement("%d %d %d", ["-2147483648", "0", "2147483647"]),
            make_statement("%d", ["-1"]),
            make_statement("%d", ["1"]),
        ]),
    )
    suite.add(
        "03_boundary",
        "char_specials",
        format_case([
            make_statement("%c", ["' '"]),
            make_statement("%c", ["','"]),
            make_statement("%c", ["'%'"]),
            make_statement("%c", ["')'"]),
            make_statement("%c", ["';'"]),
            make_statement("%c", ["'\"'"]),
        ]),
    )
    suite.add(
        "03_boundary",
        "float_edges",
        format_case([
            make_statement("%f %f %f", ["0.0", "1e-6", "1e12"]),
            make_statement("%f %f", ["-1e12", "999999999.999999"]),
            make_statement("%f %f", [".5", "5."]),
        ]),
    )

    suite.add(
        "04_structured",
        "all_int",
        format_case([make_statement(" ".join(["%d"] * 20), [str(k - 10) for k in range(20)])]),
    )
    suite.add(
        "04_structured",
        "all_char",
        format_case([make_statement("".join(["%c"] * 26), [f"'{chr(97 + k)}'" for k in range(26)])]),
    )
    suite.add(
        "04_structured",
        "all_float",
        format_case([make_statement(" ".join(["%f"] * 15), [f"{k}.25" for k in range(15)])]),
    )
    suite.add(
        "04_structured",
        "alternating_spaces",
        format_case([
            make_statement("   %d   %c   %f   %s   ", ["7", "'X'", "3.5", '"mid"']),
            make_statement("%s%f%c%d", ['"head"', "1.2", "'Z'", "-99"]),
        ]),
    )

    suite.add(
        "05_adversarial",
        "specifiers_in_string",
        format_case([
            make_statement("%s %d %s", ['"%d%f%c%s"', "42", '"hello %s world"']),
            make_statement("a %s b %c c", ['"one,two,three);x"', "','"]),
        ]),
    )
    suite.add(
        "05_adversarial",
        "delimiters_in_args",
        format_case([
            make_statement("%c%s%c%d", ["','", '",);(\'"', "')'", "123"]),
            make_statement("%s%c%s", ['"a, b, c"', "';'", '"%d,%f"']),
        ]),
    )
    suite.add(
        "05_adversarial",
        "dense_chars",
        format_case([make_statement("%c" * 81, ["'a'" if k % 2 == 0 else "','" for k in range(81)])]),
    )
    suite.add(
        "05_adversarial",
        "dense_ints",
        format_case([make_statement("%d" * 121, [str(k % 10) for k in range(121)])]),
    )

    def make_random_block(rng, per_seed):
        stmts = [random_statement(rng) for _ in range(per_seed)]
        return format_case(stmts)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        specs = [("d", "5"), ("c", "'k'"), ("f", "2.5"), ("s", '"hi"')]
        items = []
        for s1, a1 in specs:
            for s2, a2 in specs:
                label = f"pair_{s1}_{s2}"
                stmt = make_statement(f"%{s1}%{s2}", [a1, a2])
                items.append((label, format_case([stmt])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_stmts = build_max_input_statements(1050)
    suite.add("08_max_input", "mixed_max", format_case(max_in_stmts))

    max_out_stmts = build_max_output_statements(1000)
    suite.add("09_max_output", "float_expand", format_case(max_out_stmts))

    suite.add(
        "10_format",
        "crlf_and_blanks",
        "2\r\n\r\n"
        + make_statement("%d %s", ["12", '"abc"'])
        + "\r\n   \r\n"
        + make_statement("%c %f", ["'Q'", "1.5"])
        + "\r\n",
        expected="12 abc\nQ 1.500000\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "leading_trailing_spaces_line",
        "  2  \n  "
        + make_statement("%d %c", ["9", "'m'"])
        + "   \n  "
        + make_statement("%f %s", ["2.25", '"ok"'])
        + "  \n",
        expected="9 m\n2.250000 ok\n",
        raw=True,
    )

    block = [
        make_statement("%d %c %f %s", ["-2147483648", "','", "-3.1415926", '"%d%s"']),
        make_statement("%s", ['""']),
        make_statement("%d", ["0"]),
    ]
    suite.add("11_state", "repeated_mixed", format_case(block * 20))
    suite.add(
        "11_state",
        "sign_and_token_reset",
        format_case([
            make_statement("%d", ["-999999"]),
            make_statement("%d", ["1"]),
            make_statement("%f", ["-123456.789"]),
            make_statement("%f", ["0"]),
            make_statement("%d", ["0"]),
        ] * 10),
    )

    suite.add(
        "12_numeric",
        "int_signs_and_zeros",
        format_case([
            make_statement("%d %d %d", ["-0", "+0", "000"]),
            make_statement("%d %d %d", ["007", "+42", "-007"]),
            make_statement("%d %d", ["-2147483648", "2147483647"]),
        ]),
    )
    suite.add(
        "12_numeric",
        "wide_decimal_int",
        format_case([
            make_statement("%d %d", ["99999999999999999999", "-99999999999999999999"]),
            make_statement("%d", ["+00000000012345"]),
        ]),
    )

    long_stmts = build_extreme_statements(1000)
    suite.add("13_long_run", "repeated_heavy_float", format_case(long_stmts))

    extreme_stmts = build_extreme_statements(1020)
    suite.add("14_extreme", "combined_max", format_case(extreme_stmts))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n"
        + make_statement("%c %d", ["'A'", "1"])
        + "\n"
        + make_statement("%f %s", ["3.5", '"end"']),
        expected="A 1\n3.500000 end\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_no_eof_nl",
        "1\r\n" + make_statement("%d %f", ["+7", "+4.25"]) + "  \t",
        expected="7 4.250000\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_and_tabs",
        "2\t\n\t"
        + make_statement("%d %s", ["007", '"tab\ttest"'])
        + "\n\n"
        + make_statement("%c %f", ["'z'", "00.5"])
        + "\n",
        expected="7 tab\ttest\nz 0.500000\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Statement defines flat printf calls with no nesting or recursive structure; solution is strictly iterative.",
    )

    mem_stmts = build_max_input_statements(1000)
    suite.add("17_memory", "multi_buffer_stream", format_case(mem_stmts))

    suite.add(
        "18_precision",
        "rounding_boundaries",
        format_case([
            make_statement("%f %f %f", ["0.0000004", "0.0000005", "0.0000006"]),
            make_statement("%f %f %f", ["2.34123245231", "1.41414141", "9.9999999"]),
            make_statement("%f %f %f", ["-9.9999999", "0.1234564", "0.1234566"]),
            make_statement("%f %f %f", ["123456789.1234567", "-0.0", "0.0"]),
        ]),
    )
    suite.add(
        "18_precision",
        "scientific_and_tiny",
        format_case([
            make_statement("%f %f %f", ["1e-6", "1e-7", "1e-8"]),
            make_statement("%f %f %f", ["1.5e-3", "2.5e2", "-3.75e-5"]),
            make_statement("%f %f", ["1e10", "1e-10"]),
        ]),
    )

    suite.skip(
        "19_collision",
        "Statement parses sequential positional format specifiers with no keys, maps, or hash containers involved.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Statement requires exact deterministic parsing and formatting with no optimization or greedy heuristic choice.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['max_input_bytes']}B/{report['max_input_target']}B, "
        f"out={report['max_output_bytes']}B/{report['max_output_target']}B"
    )


if __name__ == "__main__":
    main()
