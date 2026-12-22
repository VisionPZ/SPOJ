#!/usr/bin/env python3
from fractions import Fraction
import pathlib
import random
import sys

sys.set_int_max_str_digits(200000)
ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

ALPHABET = "acgt"
MAX_INPUT_TARGET = 120000
MAX_OUTPUT_TARGET = 350000

SAMPLE_INPUT = """case 1
c=_g_a/_cg_g/*
cg=_a_ct_a++
g=_a_a/_ct*
ct=_a_a*
a=2/2
case 2
t=_ct_ta*_ta*
ta=_c_a_a**
c=_ct_a+
ct=_a_a+_a_a*+
a=2/4
case 3
c=_t_cg_cg//
t=_g_g+_cg_g**
cg=_g_ct/
ct=_g_g/
g=6/71
case 4
g=_tt_tt_gt+*
t=_gt_tt*_tt/
gt=_tt_tt+_a_a*/
a=_tt_tt_tt/*
tt=2/62
case 5
c=_cc_t*
ca=_a_a/_a/
a=_cc_cc_t*+
cc=_t_t_t/*
t=76/13
"""

SAMPLE_EXPECTED = """case 1 Y
a 1 1
c 3 1
cg 3 1
ct 1 1
g 1 1
case 2 Y
a 1 2
c 7 4
ct 5 4
t 245 1024
ta 7 16
case 3 Y
c 432 357911
cg 6 71
ct 1 1
g 6 71
t 432 357911
case 4 Y
a 1 31
g 1923 961
gt 62 1
t 62 1
tt 1 31
case 5 Y
a 6764 169
c 5776 169
ca 169 6764
cc 76 13
t 76 13
"""


def eval_case(case_id, equations):
    values = {}
    for var_name, expr in reversed(equations):
        if not expr.startswith("_"):
            num_text, den_text = expr.split("/")
            values[var_name] = Fraction(int(num_text), int(den_text))
        else:
            stack = []
            pos = 0
            expr_len = len(expr)
            while pos < expr_len:
                ch = expr[pos]
                if ch == "_":
                    pos += 1
                    start = pos
                    while pos < expr_len and expr[pos] not in "_+*/":
                        pos += 1
                    stack.append(values[expr[start:pos]])
                else:
                    rhs = stack.pop()
                    lhs = stack.pop()
                    if ch == "+":
                        stack.append(lhs + rhs)
                    elif ch == "*":
                        stack.append(lhs * rhs)
                    else:
                        stack.append(lhs / rhs)
                    pos += 1
            values[var_name] = stack[0]
    lines = [f"case {case_id} Y"]
    for var_name in sorted(values):
        frac = values[var_name]
        lines.append(f"{var_name} {frac.numerator} {frac.denominator}")
    return lines


def oracle(text):
    out_lines = []
    current_id = None
    equations = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("case") and (len(line) == 4 or line[4] in " \t"):
            if current_id is not None:
                out_lines.extend(eval_case(current_id, equations))
            parts = line.split()
            current_id = parts[1]
            equations = []
        else:
            lhs, rhs = line.split("=", 1)
            equations.append((lhs.strip(), rhs.strip()))
    if current_id is not None:
        out_lines.extend(eval_case(current_id, equations))
    return "\n".join(out_lines) + "\n"


def index_to_name(idx):
    chars = []
    cur = idx
    while True:
        chars.append(ALPHABET[cur % 4])
        cur = cur // 4 - 1
        if cur < 0:
            break
    chars.reverse()
    return "".join(chars)


def rand_digits(rng, count):
    return "".join(rng.choice("123456789") for _ in range(count))


def format_case(case_id, equations):
    return f"case {case_id}\n" + "\n".join(equations)


def build_expr(rng, available, op_count):
    if op_count == 0:
        return "_" + rng.choice(available)
    left_ops = rng.randint(0, op_count - 1)
    right_ops = op_count - 1 - left_ops
    return (
        build_expr(rng, available, left_ops)
        + build_expr(rng, available, right_ops)
        + rng.choice("+*/")
    )


def build_random_block(rng, item_count):
    blocks = []
    remaining = item_count
    case_id = 1
    while remaining > 0:
        var_count = min(remaining, rng.randint(3, 8))
        remaining -= var_count
        names = [index_to_name(i) for i in range(var_count)]
        rng.shuffle(names)
        base_count = max(1, min(2, var_count))
        eqs = []
        for idx in range(base_count):
            d_num = rng.choice([1, 2, 5, 9, 10, 18, 30])
            d_den = rng.choice([1, 2, 5, 9, 10, 18, 30])
            eqs.append(f"{names[idx]}={rand_digits(rng, d_num)}/{rand_digits(rng, d_den)}")
        for idx in range(base_count, var_count):
            op_count = rng.randint(1, 3)
            eqs.append(f"{names[idx]}={build_expr(rng, names[:idx], op_count)}")
        eqs.reverse()
        blocks.append(format_case(case_id, eqs))
        case_id += 1
    return "\n".join(blocks)


def make_1000_cases(seed, min_vars, max_vars, max_digits, extra_name_prefix=""):
    rng = random.Random(seed)
    blocks = []
    for case_id in range(1, 1001):
        var_count = rng.randint(min_vars, max_vars)
        names = [extra_name_prefix + index_to_name(i) for i in range(var_count)]
        base_count = min(2, var_count)
        eqs = []
        for idx in range(base_count):
            dn = rng.randint(1, max_digits)
            dd = rng.randint(1, max_digits)
            eqs.append(f"{names[idx]}={rand_digits(rng, dn)}/{rand_digits(rng, dd)}")
        for idx in range(base_count, var_count):
            op_count = rng.randint(1, 2)
            eqs.append(f"{names[idx]}={build_expr(rng, names[:idx], op_count)}")
        eqs.reverse()
        blocks.append(format_case(case_id, eqs))
    return "\n".join(blocks)


def main():
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    assert oracle("case 1\na=6/9\n") == "case 1 Y\na 2 3\n"
    assert oracle("case 7\nc=_a_t/\nt=2/3\na=4/5\n") == "case 7 Y\na 4 5\nc 6 5\nt 2 3\n"

    suite = Suite(
        "TFRACAL2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "one_var_one", format_case(1, ["a=1/1"]))
    suite.add("02_tiny", "one_var_reduce", format_case(1, ["a=2/4"]))
    suite.add("02_tiny", "two_var_add", format_case(1, ["c=_a_a+", "a=1/2"]))
    suite.add("02_tiny", "two_var_mul", format_case(1, ["c=_a_a*", "a=2/3"]))
    suite.add("02_tiny", "two_var_div", format_case(1, ["c=_a_a/", "a=7/9"]))

    limb_edges = [
        ("min_digits", "1/1", "9/9"),
        ("single_asym", "1/9", "9/1"),
        ("case_1000", "2/3", "5/7"),
        ("limb_1_edge", str(10**9 - 1) + "/" + str(10**9 + 1), str(10**9) + "/" + str(10**9 - 1)),
        ("limb_2_edge", str(10**18 - 1) + "/" + str(10**18 + 1), str(10**18) + "/" + str(10**18 - 1)),
        ("kara_31", "9" * 279 + "/" + "7" * 279, "8" * 279 + "/" + "5" * 279),
        ("kara_32", "9" * 288 + "/" + "7" * 288, "8" * 288 + "/" + "5" * 288),
        ("kara_33", "9" * 297 + "/" + "7" * 297, "8" * 297 + "/" + "5" * 297),
        ("kara_coprime_31", "9" * 278 + "1/" + "7" * 278 + "3", "8" * 278 + "3/" + "5" * 278 + "7"),
        ("kara_coprime_32", "9" * 287 + "1/" + "7" * 287 + "3", "8" * 287 + "3/" + "5" * 287 + "7"),
        ("kara_coprime_33", "9" * 296 + "1/" + "7" * 296 + "3", "8" * 296 + "3/" + "5" * 296 + "7"),
    ]
    for label, frac_a, frac_t in limb_edges:
        cid = 1000 if label == "case_1000" else 1
        suite.add("03_boundary", label, format_case(cid, [
            "g=_a_t+",
            "cg=_a_t*",
            "c=_a_t/",
            f"a={frac_a}",
            f"t={frac_t}",
        ]))

    prefix_names = ["a" * k for k in range(1, 21)]
    prefix_eqs = [f"{prefix_names[0]}=3/5"]
    for idx in range(1, len(prefix_names)):
        op = "+*/"[idx % 3]
        prefix_eqs.append(f"{prefix_names[idx]}=_{prefix_names[idx - 1]}_{prefix_names[0]}{op}")
    prefix_eqs.reverse()
    suite.add("04_structured", "prefix_chain", format_case(1, prefix_eqs))

    suite.add("04_structured", "all_equal_ones", format_case(1, [
        "t=_g_c/",
        "g=_c_a*",
        "c=_a_a/",
        "a=5/5",
    ]))
    suite.add("04_structured", "all_add", format_case(1, [
        "t=_g_g+",
        "g=_c_c+",
        "c=_a_a+",
        "a=1/64",
    ]))
    suite.add("04_structured", "all_mul", format_case(1, [
        "t=_g_g*",
        "g=_c_c*",
        "c=_a_a*",
        "a=3/5",
    ]))
    suite.add("04_structured", "all_div", format_case(1, [
        "t=_g_c/",
        "g=_c_a/",
        "c=_a_a/",
        "a=11/13",
    ]))
    suite.add("04_structured", "reverse_lex_order", format_case(1, [
        "a=_c_g+",
        "c=_g_t*",
        "g=_t_tt/",
        "t=_tt_ttt*",
        "tt=_ttt_tttt+",
        "ttt=11/17",
        "tttt=13/19",
    ]))

    sq_names = [index_to_name(i) for i in range(9)]
    sq_eqs = [f"{sq_names[0]}=" + "9" * 2 + "/" + "7" * 2]
    for idx in range(1, len(sq_names)):
        sq_eqs.append(f"{sq_names[idx]}=_{sq_names[idx - 1]}_{sq_names[idx - 1]}*")
    sq_eqs.reverse()
    suite.add("05_adversarial", "repeated_squaring", format_case(1, sq_eqs))

    fib = [1, 1]
    for _ in range(420):
        fib.append(fib[-1] + fib[-2])
    suite.add("05_adversarial", "fibonacci_gcd", format_case(1, [
        "cg=_a_t+",
        "c=_a_t*",
        "g=_a_t/",
        f"a={fib[400]}/{fib[399]}",
        f"t={fib[399]}/{fib[398]}",
    ]))

    rng_adv = random.Random(20260501)
    common = int(rand_digits(rng_adv, 1000))
    suite.add("05_adversarial", "huge_common_gcd", format_case(1, [
        "cg=_a_t+",
        "c=_a_t*",
        "g=_a_t/",
        f"a={common * int(rand_digits(rng_adv, 400))}/{common * int(rand_digits(rng_adv, 399))}",
        f"t={common * int(rand_digits(rng_adv, 398))}/{common * int(rand_digits(rng_adv, 401))}",
    ]))

    suite.add("05_adversarial", "unbalanced_mul_div", format_case(1, [
        "cg=_a_t+",
        "c=_a_t*",
        "g=_a_t/",
        f"a={rand_digits(rng_adv, 1200)}/{rand_digits(rng_adv, 17)}",
        f"t={rand_digits(rng_adv, 19)}/{rand_digits(rng_adv, 1190)}",
    ]))

    base_val = 10**180 + 7
    suite.add("05_adversarial", "lehmer_near_equal", format_case(1, [
        "cg=_a_t+",
        "c=_a_t*",
        "g=_a_t/",
        f"a={base_val + 123456789123456789}/{base_val}",
        f"t={base_val * 1000000001 + 1}/{base_val + 1}",
    ]))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        ops = ["+", "*", "/"]
        for first_op in ops:
            for second_op in ops:
                label = f"op_{'amd'[ops.index(first_op)]}{'amd'[ops.index(second_op)]}"
                yield (
                    label,
                    format_case(1, [
                        f"g=_a_c_t{first_op}{second_op}",
                        "a=2/3",
                        "c=3/5",
                        "t=5/7",
                    ]),
                )
        for first_op in ops:
            for second_op in ops:
                label = f"alt_{'amd'[ops.index(first_op)]}{'amd'[ops.index(second_op)]}"
                yield (
                    label,
                    format_case(1, [
                        f"g=_a_c{first_op}_t{second_op}",
                        "a=4/9",
                        "c=6/11",
                        "t=2/7",
                    ]),
                )

    suite.exhaustive_cases(make_exhaustive)

    max_in_text = make_1000_cases(20260802, 7, 9, 14, extra_name_prefix="cg")
    suite.add("08_max_input", "thousand_cases_max_in", max_in_text)

    rng_out = random.Random(20260901)
    out_cases = []
    for cid in range(1, 21):
        big_a = rand_digits(rng_out, 1500)
        big_b = rand_digits(rng_out, 1500)
        big_c = rand_digits(rng_out, 1500)
        big_d = rand_digits(rng_out, 1500)
        out_cases.append(format_case(cid, [
            "g=_a_t+",
            "cg=_a_t*",
            "c=_a_t/",
            f"a={big_a}/{big_b}",
            f"t={big_c}/{big_d}",
        ]))
    suite.add("09_max_output", "wide_big_fractions", "\n".join(out_cases))

    format_text = (
        "\n\n   case   1   \n\n"
        "  c=_a_t+  \n"
        "\tt=_a_a*\t\n"
        "a=4/6\n\n"
        "case\t2\n"
        "g=_a_a/\n"
        "a=9/3\n\n"
    )
    suite.add("10_format", "blanks_spaces_tabs", format_text)

    mixed_blocks = []
    for cid in range(1, 9):
        if cid % 2 == 1:
            mixed_blocks.append(format_case(cid, [
                "aa=_a_a+",
                "a=3/7",
            ]))
        else:
            mixed_blocks.append(format_case(cid, [
                "ttt=_tt_t*",
                "tt=_t_t/",
                "t=11/13",
            ]))
    suite.add("11_state", "alternating_var_sets", "\n".join(mixed_blocks))

    numeric_edges = [
        ("pow32_pow64", str(2**32 - 1) + "/" + str(2**32), str(2**64 - 1) + "/" + str(2**64)),
        ("pow63", str(2**63 - 1) + "/" + str(2**63), str(2**63 + 1) + "/" + str(2**63 - 1)),
        ("pow128_10e100", str(2**128 - 1) + "/" + str(10**100 + 1), str(10**100 - 1) + "/" + str(2**128 + 1)),
        ("powers_2_3_5_7", str(2**120 * 3**80) + "/" + str(5**50 * 7**40), str(5**50 * 7**40) + "/" + str(2**120 * 3**80)),
    ]
    for label, fa, ft in numeric_edges:
        suite.add("12_numeric", label, format_case(1, [
            "c=_a_t+",
            "g=_a_t*",
            "cg=_a_t/",
            f"a={fa}",
            f"t={ft}",
        ]))

    suite.add("13_long_run", "thousand_cases_mixed", make_1000_cases(20261301, 4, 8, 12))

    rng_ext = random.Random(20261401)
    ext_cases = []
    for cid in range(1, 1001):
        prefix = "acgt" * 3
        names = [prefix + index_to_name(i) for i in range(6)]
        eqs = [
            f"{names[5]}=_{names[4]}_{names[3]}+_{names[2]}_{names[1]}*/",
            f"{names[4]}=_{names[3]}_{names[2]}*_{names[1]}_{names[0]}+/",
            f"{names[3]}=_{names[2]}_{names[1]}+_{names[0]}*",
            f"{names[2]}=_{names[1]}_{names[0]}*",
            f"{names[1]}={rand_digits(rng_ext, 18)}/{rand_digits(rng_ext, 18)}",
            f"{names[0]}={rand_digits(rng_ext, 18)}/{rand_digits(rng_ext, 18)}",
        ]
        ext_cases.append(format_case(cid, eqs))
    suite.add("14_extreme", "thousand_combined_max", "\n".join(ext_cases))

    env_text = (
        "case 1\r\n"
        "  c=_a_t+\r\n"
        "\r\n"
        "t=0004/0006  \r\n"
        "a=0010/0005\r\n"
        "   \t  \r\n"
        "case 2\r\n"
        "g=_a_a/\r\n"
        "a=0009/0003"
    )
    suite.add("15_envelope", "crlf_no_eof_nl_zeros", env_text, raw=True)

    deep_ops = 400
    deep_rpn = "_a" * (deep_ops + 1) + "+" * deep_ops
    chain_len = 200
    chain_names = [index_to_name(i) for i in range(chain_len)]
    chain_eqs = [f"{chain_names[0]}=1/2"]
    for idx in range(1, chain_len):
        chain_eqs.append(f"{chain_names[idx]}=_{chain_names[idx - 1]}_{chain_names[0]}+")
    chain_eqs.reverse()
    suite.add("16_recursion", "deep_rpn_and_chain", format_case(1, [
        f"tttttttttttttttt={deep_rpn}",
        "a=1/7",
    ]) + "\n" + format_case(2, chain_eqs))

    rng_mem = random.Random(20261701)
    mem_names = [("acgt" * 10) + index_to_name(i) for i in range(150)]
    mem_eqs = []
    for idx in range(50):
        mem_eqs.append(f"{mem_names[idx]}={rand_digits(rng_mem, 40)}/{rand_digits(rng_mem, 40)}")
    for idx in range(50, 150):
        mem_eqs.append(f"{mem_names[idx]}=_{mem_names[idx - 50]}_{mem_names[idx - 1]}+")
    mem_eqs.reverse()
    suite.add("17_memory", "wide_var_table_big_fracs", format_case(1, mem_eqs))

    suite.add("18_precision", "exact_rational_cancel", format_case(1, [
        "cg=_a_c+_t+",
        "ct=_g_tt*",
        "c=_a_a+_a+",
        "g=1/1000000000000000000000000000001",
        "tt=1000000000000000000000000000001/1",
        "a=1/3",
        "t=1/3",
    ]))

    common_prefix = "a" * 100
    col_names = [common_prefix + index_to_name(i) for i in range(120)]
    col_eqs = [f"{col_names[0]}=2/3"]
    for idx in range(1, 120):
        col_eqs.append(f"{col_names[idx]}=_{col_names[idx - 1]}_{col_names[0]}*")
    col_eqs.reverse()
    suite.add("19_collision", "long_shared_prefix_vars", format_case(1, col_eqs))

    big_p = str(10**30 + 1)
    big_q = str(10**30 + 2)
    suite.add("20_heuristic_trap", "rpn_order_and_cancel", format_case(1, [
        "cg=_a_c_t//",
        "ct=_a_c/_t/",
        "gt=_c_t*",
        f"a={big_p}/{big_q}",
        f"c={big_q}/{big_p}",
        "t=3/7",
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B, "
        f"seeds={report['random_seed_count']}"
    )


if __name__ == "__main__":
    main()
