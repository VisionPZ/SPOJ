#!/usr/bin/env python3
from __future__ import annotations

from fractions import Fraction
import sys
from pathlib import Path

sys.setrecursionlimit(200000)

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def _eval_line(line: str) -> Fraction | None:
    n = len(line)
    pos = 0

    def skip_ws() -> None:
        nonlocal pos
        while pos < n and line[pos] <= " ":
            pos += 1

    def read_token(stop_parens: bool) -> str:
        nonlocal pos
        start = pos
        while pos < n and line[pos] > " ":
            ch = line[pos]
            if ch == "(" or (stop_parens and ch == ")"):
                break
            pos += 1
        return line[start:pos]

    def parse_expr() -> Fraction:
        nonlocal pos
        skip_ws()
        if line[pos] == "(":
            pos += 1
            skip_ws()
            prob = Fraction(read_token(False))
            left = parse_expr()
            right = parse_expr()
            skip_ws()
            assert line[pos] == ")"
            pos += 1
            return prob * (left + right) + (Fraction(1) - prob) * (left - right)
        return Fraction(read_token(True))

    skip_ws()
    if pos >= n:
        return None
    if line[pos] == "(":
        saved = pos
        pos += 1
        skip_ws()
        if pos < n and line[pos] == ")":
            return False
        pos = saved
    return parse_expr()


def _format_fraction(value: Fraction) -> str:
    text = f"{float(value):.2f}"
    return "0.00" if text == "-0.00" else text


def oracle(text: str) -> str:
    out_lines = []
    for raw_line in text.splitlines():
        res = _eval_line(raw_line)
        if res is False:
            break
        if res is None:
            continue
        out_lines.append(_format_fraction(res))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


assert oracle("7\n(.5 3 9)\n()\n") == "7.00\n3.00\n"
assert oracle("(.6 -1 5)\n(.4 -4 -20)\n(.8 12 -20)\n()\n") == "0.00\n0.00\n0.00\n"
assert oracle("(.5(0 1 2)(1 3 4))\n( .25  -007  10 )\n()\n") == "-1.00\n-12.00\n"
assert oracle("0\n-0\n(0 3 9)\n(1 3 9)\n()\n") == "0.00\n0.00\n-6.00\n12.00\n"


def _fmt_prob(rng) -> str:
    mode = rng.randrange(5)
    if mode == 0:
        return rng.choice(["0", "1", ".5", "0.5", "0.25", "0.75", "0.2", "0.4", "0.6", "0.8"])
    if mode == 1:
        val = rng.randint(0, 100)
        return f".{val:02d}" if val < 100 else "1"
    if mode == 2:
        val = rng.randint(0, 100)
        return f"0.{val:02d}" if val < 100 else "1.0"
    if mode == 3:
        return rng.choice(["0.", "1.", ".0", ".00", "0.00", "1.00", "00.50"])
    val = rng.randint(1, 999)
    return f"0.{val:03d}"


def _make_expr(rng, depth: int, lo: int, hi: int, tight: bool = False) -> str:
    if depth <= 0 or (depth < 3 and rng.random() < 0.35):
        return str(rng.randint(lo, hi))
    p = _fmt_prob(rng)
    e1 = _make_expr(rng, depth - 1, lo, hi, tight)
    e2 = _make_expr(rng, depth - 1, lo, hi, tight)
    if tight:
        return f"({p} {e1}{e2})" if e1.startswith("(") or e2.startswith("(") else f"({p} {e1} {e2})"
    return f"({p} {e1} {e2})"


def _chain_right(depth: int, p: str, leaf: int, step: int) -> str:
    return f"({p} {step} " * depth + str(leaf) + ")" * depth


def _chain_left(depth: int, p: str, leaf: int, step: int) -> str:
    return ("(" * depth + str(leaf) + "".join(f" {step})" for _ in range(depth))).replace("(", f"({p} ")


def main() -> None:
    suite = Suite(
        "CARL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=250_000,
        max_output_bytes=100_000,
    )

    suite.sample("7\n(.5 3 9)\n()\n")

    suite.add("02_tiny", "zero_and_neg_zero", "0\n-0\n+0\n()\n")
    suite.add("02_tiny", "single_pos_and_neg", "1\n-1\n42\n-42\n()\n")
    suite.add("02_tiny", "single_expr_probs", "(0 0 0)\n(1 0 0)\n(.5 0 0)\n(0 5 3)\n(1 5 3)\n()\n")
    suite.add("02_tiny", "immediate_terminator", "()\n", raw=True)

    suite.add("03_boundary", "prob_endpoints", "(0 10 -7)\n(1 10 -7)\n(0.0 -10 7)\n(1.0 -10 7)\n(0. 3 4)\n(1. 3 4)\n(.0 3 4)\n()\n")
    suite.add("03_boundary", "large_ints", "1000000000\n-1000000000\n(0 1000000000 -1000000000)\n(1 1000000000 1000000000)\n(.5 -1000000000 1000000000)\n()\n")
    suite.add("03_boundary", "nested_endpoints", "(0 (1 5 6) (0 7 8))\n(1 (0 5 6) (1 7 8))\n(.5 (0 -5 -6) (1 -7 -8))\n()\n")
    suite.add("03_boundary", "trailing_after_term", "7\n(.5 3 9)\n()\n999\n(1 1 1)\n", raw=True)

    suite.add("04_structured", "balanced_depth4", "\n".join([
        "(.5 (.5 (.5 (.5 1 2) (.5 3 4)) (.5 (.5 5 6) (.5 7 8))) (.5 (.5 (.5 9 10) (.5 11 12)) (.5 (.5 13 14) (.5 15 16))))",
        "(0.25 (0.75 10 -4) (0.5 20 -30))",
        "(0.75 (0.25 -10 4) (0.0 20 30))",
        "()",
    ]) + "\n")
    suite.add("04_structured", "alternating_probs", "\n".join(
        f"(0.{(i * 7) % 100:02d} {i if i % 2 == 0 else -i} {(i * 3) % 50 - 25})"
        for i in range(1, 61)
    ) + "\n()\n")
    suite.add("04_structured", "all_equal_nested", "\n".join([
        _chain_right(20, "0.5", 7, 7),
        _chain_left(20, "0.5", 7, 7),
        _chain_right(20, "1", 0, 1),
        _chain_right(20, "0", 0, 1),
        "()",
    ]) + "\n")

    suite.add("05_adversarial", "tight_no_spaces", "\n".join([
        "(.5(0 1 2)(1 3 4))",
        "(.25(.75(1 2 3)(0 4 5))(.5(1 -2 -3)(0 -4 -5)))",
        "(1(1(1 1 2)3)4)",
        "(0(0(0 1 2)3)4)",
        "(.5(0(1 10 -20)(0 30 -40))(1(.5 -5 15)(.5 25 -35)))",
        "()",
    ]) + "\n")
    suite.add("05_adversarial", "deep_flip_signs", "\n".join([
        _chain_right(40, "0", 1, 1),
        _chain_right(41, "0", 1, 1),
        _chain_right(30, "0.25", 16, 4),
        _chain_left(30, "0.75", 16, 4),
        "()",
    ]) + "\n")
    suite.add("05_adversarial", "many_small_parens", "\n".join([
        _chain_left(100, "0.5", 1, 2),
        _chain_right(100, "0.5", 1, 2),
        _chain_left(100, "0", 5, 3),
        _chain_right(100, "1", 5, 3),
        "()",
    ]) + "\n")

    def make_random_block(rng, count: int) -> str:
        lines = []
        while len(lines) < count:
            if len(lines) % 7 == 0:
                expr = str(rng.randint(-100000, 100000))
            else:
                depth = rng.randint(1, 4)
                lo, hi = (-1000, 1000) if len(lines) % 3 else (-100, 100)
                expr = _make_expr(rng, depth, lo, hi, tight=(len(lines) % 5 == 0))
            val = _eval_line(expr)
            if (val * 200) % 1 == 0 and (val * 100) % 1 != 0:
                continue
            lines.append(expr)
        lines.append("()")
        return "\n".join(lines) + "\n"

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        probs = ["0", ".5", "1"]
        vals = [-2, 0, 2]
        for p in probs:
            lines = []
            for x in vals:
                for y in vals:
                    lines.append(f"({p} {x} {y})")
            lines.append("()")
            items.append((f"all_p_{p.replace('.', 'd')}", "\n".join(lines) + "\n"))
        nested = []
        for p1 in probs:
            for p2 in probs:
                nested.append(f"({p1} ({p2} -1 2) 3)")
                nested.append(f"({p1} -1 ({p2} 2 -3))")
        nested.append("()")
        items.append(("nested_all_pairs", "\n".join(nested) + "\n"))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_lines = []
    size = 0
    idx = 0
    while size < 248_000:
        line = f"(0.{(idx * 37) % 100:02d} {idx % 997 - 498} {(idx * 13) % 997 - 498})"
        max_in_lines.append(line)
        size += len(line) + 1
        idx += 1
    max_in_lines.append("()")
    suite.add("08_max_input", "bulk_lines_250kb", "\n".join(max_in_lines) + "\n")

    max_out_lines = []
    out_size = 0
    idx = 0
    while out_size < 102_000:
        val = (idx * 7919) % 200000 - 100000
        line = f"({0 if idx % 2 == 0 else 1} {val} {val // 3})"
        expected_len = len(_format_fraction(_eval_line(line))) + 1
        max_out_lines.append(line)
        out_size += expected_len
        idx += 1
    max_out_lines.append("()")
    suite.add("09_max_output", "many_outputs_102kb", "\n".join(max_out_lines) + "\n")

    suite.add("10_format", "extra_spaces_tabs_blanks", "\n".join([
        "   7   ",
        "",
        "\t( .5\t\t3   9 )\t",
        "   ",
        "  (  .25   ( 0  -1   -2 )   ( 1   3   4 )  )  ",
        "",
        "   ( )   ",
    ]) + "\n")
    suite.add("10_format", "crlf_mixed", "7\r\n(.5 3 9)\r\n\r\n(.6 -1 5)\r\n()\r\n", raw=True)

    suite.add("11_state", "repeated_identical", "\n".join(["(.25 8 12)"] * 50 + ["()"]) + "\n")
    suite.add("11_state", "mixed_depth_reset", "\n".join([
        _chain_right(25, "0.5", 10, 20),
        "7",
        _chain_left(25, "0", 1, 2),
        "-3",
        "(.5 3 9)",
        "0",
        "()",
    ]) + "\n")

    suite.add("12_numeric", "cancel_to_zero", "\n".join([
        "(.6 -1 5)",
        "(.4 -4 -20)",
        "(.8 12 -20)",
        "(.4 -1 -5)",
        "(.6 -2 10)",
        "(.5 0 0)",
        "(.5 -1000000000 0)",
        "(0 1000000000 1000000000)",
        "(1 -1000000000 1000000000)",
        "()",
    ]) + "\n")
    suite.add("12_numeric", "huge_values", "\n".join([
        "123456789012",
        "-123456789012",
        "(0.5 123456789012 999999999999)",
        "(0.75 1000000000 4000000000)",
        "(0.25 -1000000000 -4000000000)",
        "()",
    ]) + "\n")

    suite.add("13_long_run", "repeated_nested_20k", "\n".join(
        [f"(0.{(i * 19) % 100:02d} (0.5 {i % 500} {-i % 500}) ({(i % 2)} {i % 300} 10))" for i in range(6000)] + ["()"]
    ) + "\n")

    suite.add("14_extreme", "combined_max_depth_and_values", "\n".join([
        _chain_right(2000, "0.5", 1000000000, -1000000000),
        _chain_left(2000, "0.5", -1000000000, 1000000000),
        _chain_right(2000, "1", 0, 1),
        _chain_right(2000, "0", 0, 1),
        _chain_left(2000, "0", 1, 2),
        "()",
    ]) + "\n")

    suite.add("15_envelope", "no_trailing_nl_crlf_leading_zeros",
              "007\r\n-007\r\n(00.50\t0003\t-0009)\r\n(0.  01  02)\r\n(1.  01  02)\r\n(.0  01  02)\r\n(1e-5 0 100)\r\n ( ) ",
              raw=True)
    suite.add("15_envelope", "leading_zeros_scientific_and_eof",
              "\n".join([
                  "000000",
                  "-00000",
                  "(0.000000001 0 1000000000)",
                  "(1e-4 5 1000)",
                  "(0.5000000 00003 00009)",
                  "()",
              ]),
              raw=True)

    suite.add("16_recursion", "deep_right_20k", _chain_right(20000, "0.5", 1, 1) + "\n()\n")
    suite.add("16_recursion", "deep_left_20k", _chain_left(20000, "0.5", 1, 1) + "\n()\n")

    suite.add("17_memory", "deep_stack_30k", _chain_right(30000, "0.5", 42, 42) + "\n()\n")

    suite.add("18_precision", "rounding_and_tiny_probs", "\n".join([
        "(0.501 0 1)",
        "(0.502 0 1)",
        "(0.503 0 1)",
        "(0.499 0 1)",
        "(0.498 0 1)",
        "(0.497 0 1)",
        "(0.50249 0 1)",
        "(0.50251 0 1)",
        "(0.50249 0 -1)",
        "(0.50251 0 -1)",
        "(0.50749 0 1)",
        "(0.50751 0 1)",
        "(0.50749 0 -1)",
        "(0.50751 0 -1)",
        "(0.51249 0 1)",
        "(0.51251 0 1)",
        "(0.500001 0 1000)",
        "(0.499999 0 1000)",
        "(0.6 -1 5)",
        "(0.3 -2 -5)",
        "(0.1 4 5)",
        "(0.9 -4 5)",
        "(0.3333333333 0 3)",
        "(0.6666666667 0 3)",
        "(0.0001 0 10000)",
        "(0.9999 0 10000)",
        "()",
    ]) + "\n")

    suite.skip(
        "19_collision",
        "Carl expression evaluation uses only two flat stacks and no hash table or associative container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Expected value of a Carl expression is uniquely determined by linearity with no greedy or heuristic choice.",
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
