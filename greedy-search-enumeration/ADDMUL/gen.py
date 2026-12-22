#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def format_counts(counts):
    tokens = []
    mul_run = 0
    last = len(counts) - 1
    for idx, add_count in enumerate(counts):
        if add_count > 0:
            if mul_run > 0:
                tokens.append(f"{mul_run}M")
                mul_run = 0
            tokens.append(f"{add_count}A")
        if idx < last:
            mul_run += 1
    if mul_run > 0:
        tokens.append(f"{mul_run}M")
    return " ".join(tokens) if tokens else "empty"


def format_raw_program(program):
    if not program:
        return "empty"
    tokens = []
    cur_ch = program[0]
    run_len = 1
    for ch in program[1:]:
        if ch == cur_ch:
            run_len += 1
        else:
            tokens.append(f"{run_len}{cur_ch}")
            cur_ch = ch
            run_len = 1
    tokens.append(f"{run_len}{cur_ch}")
    return " ".join(tokens)


def bfs_solve(a, m, p, q, r, s, max_len=14):
    if p >= r and q <= s:
        return "empty"
    if q > s:
        return "impossible"
    queue = deque([(p, q, "")])
    seen = {(p, q)}
    while queue:
        lo, hi, prog = queue.popleft()
        if len(prog) >= max_len:
            continue
        for op in ("A", "M"):
            if op == "A":
                nlo, nhi = lo + a, hi + a
            else:
                nlo, nhi = lo * m, hi * m
            if nhi > s or (nhi - nlo) > (s - r):
                continue
            nprog = prog + op
            if nlo >= r:
                return format_raw_program(nprog)
            state = (nlo, nhi)
            if state not in seen:
                seen.add(state)
                queue.append((nlo, nhi, nprog))
    return "impossible"


def truncated_digits(value, base, mul_count):
    power = base ** mul_count
    digits = [value // power]
    rem = value % power
    for shift in range(mul_count - 1, -1, -1):
        step = base ** shift
        digits.append(rem // step)
        rem %= step
    return digits


def dp_best_digits(low_val, high_val, base, mul_count):
    lo_digits = truncated_digits(low_val, base, mul_count)
    hi_digits = truncated_digits(high_val, base, mul_count)
    memo = {}

    def solve(pos, tight_lo, tight_hi):
        if pos > mul_count:
            return (0, ())
        if not tight_lo:
            return (0, (0,) * (mul_count + 1 - pos))
        key = (pos, tight_lo, tight_hi)
        if key in memo:
            return memo[key]
        d_lo = lo_digits[pos]
        d_hi = hi_digits[pos] if tight_hi else (base - 1)
        best_key = None
        best_res = None
        cand_lo = solve(pos + 1, True, tight_hi and d_lo == d_hi)
        cost_lo = d_lo + cand_lo[0]
        digits_lo = (d_lo,) + cand_lo[1]
        best_key = (-cost_lo, digits_lo)
        best_res = (cost_lo, digits_lo)
        if d_lo < d_hi:
            d_up = d_lo + 1
            tail = (0,) * (mul_count - pos)
            cost_up = d_up
            digits_up = (d_up,) + tail
            key_up = (-cost_up, digits_up)
            if key_up > best_key:
                best_key = key_up
                best_res = (cost_up, digits_up)
        memo[key] = best_res
        return best_res

    return solve(0, True, True)


def is_lex_better(cand_counts, best_counts):
    shared = min(len(cand_counts), len(best_counts))
    for idx in range(shared):
        if cand_counts[idx] != best_counts[idx]:
            return cand_counts[idx] > best_counts[idx]
    return False


def oracle_case(a, m, p, q, r, s):
    if p >= r and q <= s:
        return "empty"
    if q > s:
        return "impossible"
    if m == 1:
        need = (r - p + a - 1) // a
        cap = (s - q) // a
        if need <= cap:
            return f"{need}A"
        return "impossible"
    best_len = None
    best_counts = None
    mul_count = 0
    power = 1
    while power * q <= s and (q == p or power * (q - p) <= s - r):
        low_target = 0 if r <= power * p else (r - power * p + a - 1) // a
        high_target = (s - power * q) // a
        if low_target <= high_target:
            cost, digits = dp_best_digits(low_target, high_target, m, mul_count)
            total_len = mul_count + cost
            if best_len is None or total_len < best_len or (
                total_len == best_len and is_lex_better(digits, best_counts)
            ):
                best_len = total_len
                best_counts = digits
        mul_count += 1
        power *= m
    if best_len is None:
        return "impossible"
    return format_counts(best_counts)


def oracle(text):
    nums = [int(tok) for tok in re.findall(r"\d+", text)]
    out_lines = []
    case_num = 0
    for idx in range(0, len(nums) - 5, 6):
        a, m, p, q, r, s = nums[idx : idx + 6]
        if a == 0 and m == 0 and p == 0 and q == 0 and r == 0 and s == 0:
            break
        case_num += 1
        out_lines.append(f"Case {case_num}: {oracle_case(a, m, p, q, r, s)}")
    return ("\n".join(out_lines) + "\n") if out_lines else ""


def format_block(cases):
    lines = [f"{a} {m} {p} {q} {r} {s}" for a, m, p, q, r, s in cases]
    lines.append("0 0 0 0 0 0")
    return "\n".join(lines) + "\n"


def self_check():
    assert oracle_case(1, 2, 2, 3, 10, 20) == "1A 2M"
    assert oracle_case(1, 3, 2, 3, 22, 33) == "1M 2A 1M"
    assert oracle_case(3, 2, 2, 3, 4, 5) == "impossible"
    assert oracle_case(5, 3, 2, 3, 2, 3) == "empty"
    assert oracle_case(1, 10, 1, 1, 110, 200) == "1A 2M"
    assert oracle_case(1, 10, 1, 1, 11, 106) == "1A 1M"
    assert oracle_case(1, 10, 1, 1, 11, 106) == bfs_solve(1, 10, 1, 1, 11, 106)
    assert oracle_case(1, 10, 1, 1, 110, 200) == bfs_solve(1, 10, 1, 1, 110, 200)
    assert oracle_case(1, 2, 1, 1, 2, 2) == "1A"
    assert oracle_case(1, 1, 2, 3, 5, 6) == "3A"
    assert oracle_case(10, 2, 2, 2, 4, 4) == "1M"
    cross = [
        (1, 2, 1, 1, 5, 5),
        (1, 2, 1, 1, 6, 6),
        (1, 3, 1, 2, 10, 15),
        (2, 2, 1, 2, 8, 12),
        (1, 2, 2, 3, 8, 12),
        (1, 3, 2, 3, 20, 35),
        (1, 2, 1, 3, 10, 20),
        (2, 3, 1, 1, 15, 25),
    ]
    for tup in cross:
        assert oracle_case(*tup) == bfs_solve(*tup), f"BFS mismatch on {tup}"


def build_suite():
    self_check()
    max_input_target = 350000
    max_output_target = 1000000
    suite = Suite(
        "ADDMUL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    sample_text = (
        "1 2 2 3 10 20\n"
        "1 3 2 3 22 33\n"
        "3 2 2 3 4 5\n"
        "5 3 2 3 2 3\n"
        "0 0 0 0 0 0 \n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "single_empty", format_block([(1, 1, 1, 1, 1, 1)]))
    suite.add("02_tiny", "single_impossible", format_block([(1, 1, 2, 2, 1, 1)]))
    suite.add("02_tiny", "single_one_add", format_block([(1, 1, 1, 1, 2, 2)]))
    suite.add("02_tiny", "single_one_mul", format_block([(5, 2, 1, 1, 2, 2)]))
    suite.add("02_tiny", "min_values", format_block([
        (1, 1, 1, 1, 1, 2),
        (1, 2, 1, 1, 1, 1),
        (1, 2, 1, 1, 2, 2),
        (1, 2, 1, 1, 3, 3),
        (1, 2, 1, 1, 4, 4),
        (1, 2, 1, 2, 1, 1),
        (1, 2, 1, 2, 1, 2),
        (1, 2, 1, 2, 2, 4),
        (2, 2, 1, 1, 2, 2),
        (2, 2, 1, 1, 3, 3),
        (2, 2, 1, 1, 4, 4),
    ]))
    suite.add("02_tiny", "only_terminator", "0 0 0 0 0 0\n")

    max_v = 1000000000
    suite.add("03_boundary", "extremes", format_block([
        (1, 1, 1, 1, max_v, max_v),
        (1, 1, 1, max_v, 1, max_v),
        (1, 1, max_v, max_v, max_v, max_v),
        (1, 1, max_v - 1, max_v - 1, max_v, max_v),
        (max_v, 1, 1, 1, max_v, max_v),
        (max_v, 1, 1, 2, max_v, max_v),
        (max_v, max_v, 1, 1, max_v, max_v),
        (max_v - 1, max_v, 1, 1, max_v, max_v),
        (1, max_v, 1, 1, max_v, max_v),
        (1, max_v - 1, 1, 1, max_v, max_v),
        (1, 2, 1, 1, max_v, max_v),
        (1, 2, 1, 1, max_v - 1, max_v),
        (1, 2, 1, 1, 1 << 29, 1 << 29),
        (1, 2, 1, 1, (1 << 29) - 1, (1 << 29) - 1),
        (1, 2, 1, 1, (1 << 29) + 1, (1 << 29) + 1),
        (1, 2, 1, 2, max_v - (1 << 29), max_v),
        (1, 2, 1, 2, 1, max_v - 1),
        (1, 2, max_v, max_v, max_v, max_v),
        (1, 2, max_v - 1, max_v, max_v, max_v),
        (1, 2, 2, max_v, 1, max_v),
        (1, 2, 1, max_v, 1, max_v - 1),
        (max_v, max_v, max_v, max_v, max_v, max_v),
        (max_v, 2, 1, 1, 2, 2),
        (max_v, 2, 1, 1, 1 << 29, 1 << 29),
        (max_v, 2, 1, 1, (1 << 29) - 1, (1 << 29) - 1),
    ]))

    suite.add("04_structured", "powers_of_two", format_block([
        (1, 2, 1, 1, 1 << k, 1 << k) for k in range(30)
    ] + [
        (1, 2, 1, 1, (1 << k) - 1, (1 << k) - 1) for k in range(1, 30)
    ] + [
        (1, 2, 1, 1, (1 << k) + 1, (1 << k) + 1) for k in range(1, 30)
    ]))
    suite.add("04_structured", "powers_of_three_and_ten", format_block([
        (1, 3, 1, 1, 3 ** k, 3 ** k) for k in range(1, 19)
    ] + [
        (1, 3, 1, 1, 3 ** k - 1, 3 ** k + 1) for k in range(1, 19)
    ] + [
        (1, 10, 1, 1, 10 ** k, 10 ** k) for k in range(1, 10)
    ] + [
        (1, 10, 1, 1, 10 ** k - 1, 10 ** k + 1) for k in range(1, 9)
    ]))
    suite.add("04_structured", "alternating_bits", format_block([
        (1, 2, 1, 1, 0x2AAAAAAA + shift, 0x2AAAAAAA + shift) for shift in range(0, 60, 2)
    ] + [
        (1, 2, 1, 1, 0x15555555 + shift, 0x15555555 + shift) for shift in range(0, 60, 2)
    ]))
    suite.add("04_structured", "equal_and_spread", format_block([
        (a, 1, p, p + 5, p + 5 + k * a, p + 5 + k * a + 10)
        for a in (1, 2, 3, 7, 100) for p in (1, 10) for k in (0, 1, 2, 5)
    ]))

    adv_cases = []
    for k in range(1, 29):
        base_val = 1 << k
        adv_cases.append((1, 2, 1, 1, base_val - 1, base_val + 1))
        adv_cases.append((1, 2, 1, 1, base_val - 2, base_val))
        adv_cases.append((1, 2, 1, 1, base_val + 1, base_val * 2 - 1))
    for i in range(1, 40):
        adv_cases.append((i, 2, 1, 1, 999999000 + i, 1000000000))
        adv_cases.append((1, 2, 1, 1, 999999999 - i * 3, 999999999 - i * 3))
    adv_cases.extend([
        (3, 2, 2, 3, 19, 25),
        (7, 3, 1, 2, 100, 150),
        (10, 2, 2, 2, 4, 4),
        (10, 2, 2, 2, 5, 5),
        (10, 2, 2, 2, 14, 14),
        (10, 2, 2, 2, 18, 18),
        (10, 2, 2, 2, 28, 28),
        (1, 10, 1, 1, 20, 110),
        (1, 10, 1, 1, 11, 110),
        (1, 10, 1, 1, 11, 100),
        (1, 10, 1, 1, 10, 100),
        (1, 10, 1, 1, 12, 101),
    ])
    suite.add("05_adversarial", "worst_shapes", format_block(adv_cases))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            mode = idx % 5
            if mode == 0:
                a = rng.randint(1, 10)
                m = rng.randint(1, 6)
                p = rng.randint(1, 20)
                q = p + rng.randint(0, 10)
                r = rng.randint(1, 120)
                s = r + rng.randint(0, 100)
            elif mode == 1:
                a = rng.randint(1, 1000)
                m = rng.randint(2, 10)
                p = rng.randint(1, 100)
                q = p + rng.randint(0, 50)
                r = rng.randint(p, 100000)
                s = r + rng.randint(0, 100000)
            elif mode == 2:
                a = rng.randint(1, 1000000)
                m = rng.randint(2, 30)
                p = rng.randint(1, 500)
                q = p + rng.randint(0, 100)
                r = rng.randint(1, 1000000000)
                s = rng.randint(r, 1000000000)
            elif mode == 3:
                a = rng.randint(1, 5)
                m = rng.choice([2, 2, 3, 4, 5, 10])
                p = rng.randint(1, 5)
                q = p + rng.randint(0, 2)
                r = rng.randint(1, 500000000)
                s = min(1000000000, r + rng.randint(0, 500000000))
            else:
                a = rng.randint(1, 1000000000)
                m = rng.randint(1, 1000000000)
                p = rng.randint(1, 1000000000)
                q = rng.randint(p, 1000000000)
                r = rng.randint(1, 1000000000)
                s = rng.randint(r, 1000000000)
            cases.append((a, m, p, q, r, s))
        return format_block(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        batch_one = []
        for m in (1, 2, 3):
            for a in (1, 2):
                for p in (1, 2):
                    for q in range(p, 3):
                        for r in range(1, 10):
                            for s in range(r, 10):
                                batch_one.append((a, m, p, q, r, s))
        batch_two = []
        for m in (2, 3, 4):
            for a in (1, 2, 3):
                for p in (1, 2, 3):
                    for r in range(1, 15):
                        for width in (0, 1, 2, 5):
                            batch_two.append((a, m, p, p, r, r + width))
        return [
            ("small_space_pairs", format_block(batch_one)),
            ("small_space_points", format_block(batch_two)),
        ]

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    for i in range(9600):
        a = 1000000000 - (i % 97)
        m = 2 + (i % 5)
        p = 1 + (i % 7)
        q = p + (i % 3)
        r = 999900000 + (i % 90000)
        s = 1000000000
        max_in_cases.append((a, m, p, q, r, s))
    max_in_text = format_block(max_in_cases)
    assert len(max_in_text.encode("utf-8")) * 10 >= max_input_target * 9
    suite.add("08_max_input", "max_width_batch", max_in_text)

    max_out_cases = []
    for i in range(9800):
        r = 0x2AAAAAAA + (i % 4096) * 2
        max_out_cases.append((1, 2, 1, 1, r, r))
    max_out_text = format_block(max_out_cases)
    suite.add("09_max_output", "alternating_max_programs", max_out_text)

    suite.add("10_format", "blank_and_spaces", (
        "\n\n   1   2   2   3   10   20   \n\n"
        "\t1\t3\t2\t3\t22\t33\t\n"
        "  3 2 2 3 4 5\n\n\n"
        "5 3 2 3 2 3   \n"
        "   0   0   0   0   0   0   \n\n"
    ), raw=True)
    suite.add("10_format", "crlf_lines", (
        "1 2 2 3 10 20\r\n"
        "1 3 2 3 22 33\r\n"
        "3 2 2 3 4 5\r\n"
        "5 3 2 3 2 3\r\n"
        "0 0 0 0 0 0\r\n"
    ), raw=True)
    suite.add("10_format", "split_across_lines", (
        "1 2\n2 3\n10 20\n"
        "1\n3\n2\n3\n22\n33\n"
        "0 0 0 0 0 0\n"
    ), raw=True)
    suite.add("10_format", "after_terminator_ignored", (
        "1 2 2 3 10 20\n"
        "0 0 0 0 0 0\n"
        "1 3 2 3 22 33\n"
        "5 3 2 3 2 3\n"
    ), raw=True)

    suite.add("11_state", "repeated_identical", format_block(
        [(1, 3, 2, 3, 22, 33)] * 50
    ))
    suite.add("11_state", "alternating_all_kinds", format_block([
        (1, 2, 1, 1, 1000000000, 1000000000),
        (5, 3, 2, 3, 2, 3),
        (3, 2, 2, 3, 4, 5),
        (1, 1, 1, 1, 999999999, 999999999),
        (1, 2, 2, 3, 10, 20),
        (1, 3, 2, 3, 22, 33),
    ] * 40))

    suite.add("12_numeric", "int32_and_int64_edges", format_block([
        (1, 2, 1, 1, 1000000000, 1000000000),
        (1, 2, 2, 2, 1000000000, 1000000000),
        (1, 2, 1, 1, 536870912, 536870912),
        (1, 2, 1, 1, 536870911, 536870912),
        (1, 2, 1, 1, 536870913, 1000000000),
        (999999999, 1, 1, 1, 1000000000, 1000000000),
        (999999999, 1, 2, 2, 1000000000, 1000000000),
        (1000000000, 1, 1, 1, 1000000000, 1000000000),
        (1, 1, 1, 1, 1000000000, 1000000000),
        (1, 31622, 1, 1, 999950884, 999950884),
        (1, 31623, 1, 1, 1000000000, 1000000000),
        (1, 1000, 1, 1, 1000000000, 1000000000),
        (1, 1000, 1, 1, 999999999, 1000000000),
        (1, 1000, 1, 1, 999999999, 999999999),
        (1, 999, 1, 1, 997002999, 997002999),
        (1, 2, 3, 3, 3 * (1 << 28), 3 * (1 << 28)),
        (1, 2, 3, 3, 3 * (1 << 28) + 1, 3 * (1 << 28) + 1),
    ]))

    long_run_cases = [(1, 2, 1, 1, 999999999 - i, 999999999 - i) for i in range(9500)]
    suite.add("13_long_run", "tight_max_depth_repeated", format_block(long_run_cases))

    extreme_cases = []
    for i in range(9000):
        r = 0x2AAAAAAA + (i % 10000) * 3
        if r > 999999999:
            r = 999999999
        extreme_cases.append((1, 2, 1, 1, r, r))
    suite.add("14_extreme", "max_depth_and_output", format_block(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "1 2 2 3 10 20\n0 0 0 0 0 0", raw=True)
    suite.add("15_envelope", "no_terminator_eof", "1 2 2 3 10 20\n1 3 2 3 22 33", raw=True)
    suite.add("15_envelope", "leading_zeros", (
        "0001 0002 0002 0003 00010 00020\n"
        "000001 000003 000002 000003 000022 000033\n"
        "00000 00000 00000 00000 00000 00000\n"
    ), raw=True)
    suite.add("15_envelope", "crlf_tabs_spaces", (
        "\t  1\t2  2\t3 10\t20 \r\n"
        "  \r\n"
        "5\t3\t2\t3\t2\t3\t\r\n"
        "0\t0\t0\t0\t0\t0"
    ), raw=True)
    suite.add("15_envelope", "leading_blank_and_no_nl", "\n\n1 2 2 3 10 20\n0 0 0 0 0 0", raw=True)

    suite.skip(
        "16_recursion",
        "ADDMUL has no graph, tree, or recursive state; each test case solves an independent scalar interval with at most 29 multiplications iteratively.",
    )
    suite.skip(
        "17_memory",
        "ADDMUL processes one independent 6-integer tuple at a time using fixed 32-element arrays rather than an input-sized table or allocation.",
    )
    suite.skip(
        "18_precision",
        "ADDMUL uses strictly positive integers up to 10^9 and exact integer addition, multiplication, floor, and ceiling division with no floating point.",
    )
    suite.skip(
        "19_collision",
        "ADDMUL needs no hash table, dictionary, or key lookup; each test case computes directly on six integer parameters in bounded array slots.",
    )

    suite.add("20_heuristic_trap", "greedy_and_lex_traps", format_block([
        (1, 10, 1, 1, 20, 110),
        (1, 10, 1, 1, 11, 110),
        (1, 10, 1, 1, 11, 100),
        (1, 10, 1, 1, 10, 100),
        (1, 10, 1, 1, 11, 106),
        (1, 10, 1, 1, 11, 99),
        (1, 10, 1, 1, 10, 99),
        (1, 2, 1, 1, 2, 2),
        (1, 2, 1, 1, 3, 3),
        (1, 2, 1, 1, 4, 4),
        (1, 2, 1, 1, 5, 5),
        (1, 2, 1, 1, 6, 6),
        (1, 2, 1, 1, 7, 7),
        (1, 2, 2, 3, 10, 20),
        (1, 3, 2, 3, 22, 33),
        (10, 2, 2, 2, 4, 4),
        (10, 2, 2, 2, 5, 5),
        (1, 3, 1, 1, 4, 10),
        (1, 3, 1, 1, 5, 10),
        (1, 3, 1, 1, 4, 9),
        (1, 3, 1, 1, 10, 10),
        (1, 5, 1, 1, 6, 26),
        (1, 5, 1, 1, 7, 26),
        (1, 5, 1, 1, 6, 25),
        (1, 5, 1, 1, 26, 26),
        (1, 1, 2, 3, 5, 6),
        (1, 1, 2, 3, 5, 5),
        (1, 2, 1, 1, 12, 25),
        (1, 2, 1, 1, 13, 25),
        (1, 2, 1, 1, 12, 24),
    ]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B, "
        f"seeds={report['random_seed_count']}"
    )


if __name__ == "__main__":
    build_suite()
