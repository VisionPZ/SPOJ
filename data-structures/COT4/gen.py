#!/usr/bin/env python3
"""Level-2 hard-case generator and verifier for SPOJ COT4."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


SAMPLE_INPUT = """18
1 1 a
1 2 a
1 3 b
1 2 b
1 5 a
1 5 b
2 1 1 a
3 2 2
2 0 3 b
2 1 2 b
3 2 5
3 5 2
4 7 6
4 5 6
4 3 4
4 2 4
4 2 7
4 2 6
"""


def count_overlapping(text, pattern):
    if not pattern or len(pattern) > len(text):
        return 0
    total = 0
    pos = 0
    while True:
        idx = text.find(pattern, pos)
        if idx == -1:
            break
        total += 1
        pos = idx + 1
    return total


def oracle_bruteforce(raw_text):
    tokens = raw_text.split()
    if not tokens:
        return ""
    q = int(tokens[0])
    pos = 1
    s_list = [None, ""]
    t_list = [None, ""]
    max_s_len = 0
    ops = []
    for _ in range(q):
        kind = int(tokens[pos])
        pos += 1
        if kind == 1:
            si = int(tokens[pos])
            ch = tokens[pos + 1]
            pos += 2
            ns = s_list[si] + ch
            s_list.append(ns)
            if len(ns) > max_s_len:
                max_s_len = len(ns)
            ops.append((1,))
        elif kind == 2:
            side = int(tokens[pos])
            ti = int(tokens[pos + 1])
            ch = tokens[pos + 2]
            pos += 3
            ops.append((2, side, ti, ch))
        elif kind == 3:
            ti = int(tokens[pos])
            tj = int(tokens[pos + 1])
            pos += 2
            ops.append((3, ti, tj))
        elif kind == 4:
            ti = int(tokens[pos])
            si = int(tokens[pos + 1])
            pos += 2
            ops.append((4, ti, si))
    out_lines = []
    for op in ops:
        kind = op[0]
        if kind == 1:
            continue
        if kind == 2:
            _, side, ti, ch = op
            base = t_list[ti]
            if base is None or len(base) + 1 > max_s_len:
                t_list.append(None)
            elif side == 0:
                t_list.append(ch + base)
            else:
                t_list.append(base + ch)
        elif kind == 3:
            _, ti, tj = op
            a = t_list[ti]
            b = t_list[tj]
            if a is None or b is None or len(a) + len(b) > max_s_len:
                t_list.append(None)
            else:
                t_list.append(a + b)
        else:
            _, ti, si = op
            pat = t_list[ti]
            if pat is None or not pat:
                out_lines.append("0")
            else:
                out_lines.append(str(count_overlapping(s_list[si], pat)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def make_all_char_chain(n_s, n_t_build, n_concat, n_query, ch="a"):
    lines = []
    total_q = n_s + n_t_build + n_concat + n_query
    lines.append(str(total_q))
    for i in range(1, n_s + 1):
        lines.append(f"1 {i} {ch}")
    for i in range(1, n_t_build + 1):
        side = i & 1
        lines.append(f"2 {side} {i} {ch}")
    t_len = [0, 0] + [i for i in range(1, n_t_build + 1)]
    cur_t = n_t_build + 1
    for i in range(n_concat):
        half = n_s // 2
        if i % 3 == 0 and half >= 1 and half + 1 <= len(t_len) - 1:
            a = half
            b = n_s - half
        elif i % 3 == 1:
            a = (i % min(n_t_build, 5000)) + 1
            b = ((i * 7) % min(n_t_build, 5000)) + 1
        else:
            a = n_t_build + 1
            b = n_t_build + 1
        lines.append(f"3 {a} {b}")
        la = t_len[a]
        lb = t_len[b]
        if la < 0 or lb < 0 or la + lb > n_s:
            t_len.append(-1)
        else:
            t_len.append(la + lb)
        cur_t += 1
    out_lines = []
    s_max = n_s + 1
    for i in range(n_query):
        tid = (i % cur_t) + 1
        sid = s_max if (i % 4 != 0) else max(1, s_max - (i % max(1, n_s)))
        lines.append(f"4 {tid} {sid}")
        pl = t_len[tid]
        sl = sid - 1
        if pl <= 0 or pl > sl:
            out_lines.append("0")
        else:
            out_lines.append(str(sl - pl + 1))
    return "\n".join(lines) + "\n", "\n".join(out_lines) + "\n"


def make_near_miss_concat_case():
    n_a = 49999
    n_s_chain = 99998
    lines = ["300000"]
    for i in range(1, n_s_chain + 1):
        lines.append(f"1 {i} a")
    lines.append(f"1 {n_s_chain + 1} b")
    lines.append(f"1 {n_a + 1} z")
    s_main = n_s_chain + 2
    for i in range(1, n_a + 2):
        lines.append(f"2 1 {i} a")
    lines.append(f"2 1 {n_a + 1} z")
    lines.append(f"2 1 {n_a + 1} b")
    t_a_long = n_a + 2
    t_near_z = n_a + 3
    t_near_b = n_a + 4
    remaining_t2 = 70000 - (n_a + 3)
    cur_t = t_near_b
    for _ in range(remaining_t2):
        lines.append(f"2 0 {cur_t} a")
        cur_t += 1
    first_concat_t = cur_t + 1
    concat_count = 30000
    ans_map = {}
    for i in range(concat_count):
        if i % 2 == 0:
            lines.append(f"3 {n_a + 1} {t_near_z}")
            ans_map[cur_t + 1] = 0
        else:
            lines.append(f"3 {n_a + 1} {t_near_b}")
            ans_map[cur_t + 1] = 1
        cur_t += 1
    out_lines = []
    for i in range(100000):
        if i % 3 == 0:
            tid = first_concat_t + ((i * 2) % concat_count)
            lines.append(f"4 {tid} {s_main}")
            out_lines.append(str(ans_map[tid]))
        elif i % 3 == 1:
            tid = first_concat_t + ((i * 2 + 1) % concat_count)
            lines.append(f"4 {tid} {s_main}")
            out_lines.append(str(ans_map[tid]))
        else:
            tid = 2 + (i % (n_a - 1))
            lines.append(f"4 {tid} {s_main}")
            pl = tid - 1
            out_lines.append(str(n_s_chain - pl + 1))
    return "\n".join(lines) + "\n", "\n".join(out_lines) + "\n"


def make_max_output_case():
    n_s = 100000
    n_q = 100000
    lines = [str(n_s + 1 + n_q)]
    for i in range(1, n_s + 1):
        lines.append(f"1 {i} a")
    lines.append("2 1 1 a")
    out_lines = []
    for _ in range(n_q):
        lines.append(f"4 2 {n_s + 1}")
        out_lines.append(str(n_s))
    return "\n".join(lines) + "\n", "\n".join(out_lines) + "\n"


def make_periodic_chain_case(period_str, repeats, n_concat, n_query):
    n_s = len(period_str) * repeats
    p = len(period_str)
    lines = []
    t_build = min(n_s, 70000)
    lines.append(str(n_s + t_build + n_concat + n_query))
    for i in range(n_s):
        lines.append(f"1 {i + 1} {period_str[i % p]}")
    for i in range(t_build):
        lines.append(f"2 1 {i + 1} {period_str[i % p]}")
    t_len = [0, 0] + [i + 1 for i in range(t_build)]
    cur_t = t_build + 1
    for i in range(n_concat):
        a = p * ((i % 2000) + 1) + 1
        b = p * ((i % 2000) + 1) + 1
        if a > t_build + 1:
            a = t_build + 1
        if b > t_build + 1:
            b = t_build + 1
        lines.append(f"3 {a} {b}")
        la = t_len[a]
        lb = t_len[b]
        if la < 0 or lb < 0 or la + lb > n_s:
            t_len.append(-1)
        else:
            t_len.append(la + lb)
        cur_t += 1
    out_lines = []
    for i in range(n_query):
        tid = (i % cur_t) + 1
        lines.append(f"4 {tid} {n_s + 1}")
        pl = t_len[tid]
        if pl <= 0 or pl > n_s:
            out_lines.append("0")
        else:
            out_lines.append(str(((n_s - pl) // p) + 1))
    return "\n".join(lines) + "\n", "\n".join(out_lines) + "\n"


def make_thue_morse_case():
    n = 65536
    bits = [0] * n
    for i in range(1, n):
        bits[i] = bits[i >> 1] ^ (i & 1)
    s_chars = ["a" if b == 0 else "b" for b in bits]
    lines = []
    t_build = 1000
    n_concat = 14
    t_ids_pow = [1]
    lines_ops = []
    for i in range(n):
        lines_ops.append(f"1 {i + 1} {s_chars[i]}")
    lines_ops.append("2 1 1 a")
    lines_ops.append("2 1 1 b")
    t_a = [2]
    t_b = [3]
    cur_t = 3
    for k in range(1, 15):
        lines_ops.append(f"3 {t_a[-1]} {t_b[-1]}")
        cur_t += 1
        na = cur_t
        lines_ops.append(f"3 {t_b[-1]} {t_a[-1]}")
        cur_t += 1
        nb = cur_t
        t_a.append(na)
        t_b.append(nb)
    full_s = "".join(s_chars)
    out_lines = []
    for k in range(len(t_a)):
        pat_len = 1 << k
        pat_a = "".join("a" if (bits[j] == 0) else "b" for j in range(pat_len))
        pat_b = "".join("b" if (bits[j] == 0) else "a" for j in range(pat_len))
        lines_ops.append(f"4 {t_a[k]} {n + 1}")
        out_lines.append(str(count_overlapping(full_s, pat_a)))
        lines_ops.append(f"4 {t_b[k]} {n + 1}")
        out_lines.append(str(count_overlapping(full_s, pat_b)))
    pat_prepend = "a" + "".join("a" if (bits[j] == 0) else "b" for j in range(1 << 10))
    cnt_prepend = str(count_overlapping(full_s, pat_prepend))
    for i in range(500):
        lines_ops.append(f"2 0 {t_a[10]} a")
        cur_t += 1
        lines_ops.append(f"4 {cur_t} {n + 1}")
        out_lines.append(cnt_prepend)
    lines_ops.append(f"3 {t_a[14]} {t_b[14]}")
    cur_t += 1
    lines_ops.append(f"4 {cur_t} {n + 1}")
    out_lines.append("1")
    lines_ops.append(f"3 {t_a[14]} {t_a[14]}")
    cur_t += 1
    lines_ops.append(f"4 {cur_t} {n + 1}")
    out_lines.append("0")
    lines.append(str(len(lines_ops)))
    lines.extend(lines_ops)
    return "\n".join(lines) + "\n", "\n".join(out_lines) + "\n"


def make_branching_memory_case():
    lines = []
    n_s = 100000
    n_build = 50000
    n_branch = 20000
    n_concat = 30000
    n_query = 100000
    lines.append(str(n_s + n_build + n_branch + n_concat + n_query))
    for i in range(1, n_build + 1):
        lines.append(f"1 {i} a")
    for i in range(n_s - n_build):
        parent = (i % n_build) + 1
        ch = chr(ord("b") + (i % 25))
        lines.append(f"1 {parent} {ch}")
    for i in range(1, n_build + 1):
        lines.append(f"2 1 {i} a")
    for i in range(n_branch):
        ch = chr(ord("b") + (i % 25))
        lines.append(f"2 1 {n_build + 1} {ch}")
    cur_t = n_build + n_branch + 1
    ans_map = {}
    for i in range(n_concat):
        half = (i % 2000) + 1
        a = half + 1
        b = half + 1
        lines.append(f"3 {a} {b}")
        cur_t += 1
        ans_map[cur_t] = half * 2
    out_lines = []
    for i in range(n_query):
        if i % 3 == 0:
            tid = n_build + n_branch + 2 + (i % n_concat)
            pl = ans_map[tid]
            lines.append(f"4 {tid} {n_build + 1}")
            out_lines.append(str(n_build - pl + 1))
        elif i % 3 == 1:
            tid = n_build + 2 + (i % n_branch)
            ch_idx = i % n_branch
            sid = n_build + 2 + ch_idx
            lines.append(f"4 {tid} {sid}")
            branch_parent = (ch_idx % n_build) + 1
            branch_depth = branch_parent - 1
            out_lines.append("1" if branch_depth == n_build else "0")
        else:
            tid = (i % n_build) + 2
            pl = tid - 1
            lines.append(f"4 {tid} {n_build + 1}")
            out_lines.append(str(n_build - pl + 1))
    return "\n".join(lines) + "\n", "\n".join(out_lines) + "\n"


def make_random_block(rng, per_seed=120):
    alpha = rng.choice(["ab", "abc", "abcd", "abcdefgh", "abcdefghijklmnopqrstuvwxyz"])
    n_s = rng.randint(1, 30)
    lines = []
    s_count = 1
    t_count = 1
    for _ in range(per_seed):
        r = rng.random()
        if r < 0.30 and s_count <= n_s:
            si = rng.randint(1, s_count)
            ch = rng.choice(alpha)
            lines.append(f"1 {si} {ch}")
            s_count += 1
        elif r < 0.60:
            side = rng.randint(0, 1)
            ti = rng.randint(1, t_count)
            ch = rng.choice(alpha)
            lines.append(f"2 {side} {ti} {ch}")
            t_count += 1
        elif r < 0.78:
            ti = rng.randint(1, t_count)
            tj = rng.randint(1, t_count)
            lines.append(f"3 {ti} {tj}")
            t_count += 1
        else:
            ti = rng.randint(1, t_count)
            si = rng.randint(1, s_count)
            lines.append(f"4 {ti} {si}")
    if not any(line.startswith("4 ") for line in lines):
        lines.append(f"4 {t_count} {s_count}")
    return str(len(lines)) + "\n" + "\n".join(lines) + "\n"


def make_exhaustive_cases():
    cases = []
    alpha = "ab"
    for length in (1, 2, 3):
        for mask in range(1 << length):
            s = "".join(alpha[(mask >> i) & 1] for i in range(length))
            lines = []
            for i, ch in enumerate(s):
                lines.append(f"1 {i + 1} {ch}")
            lines.append("2 1 1 a")
            lines.append("2 1 1 b")
            t_id = 3
            for p_len in range(1, length + 1):
                if p_len == 1:
                    continue
                for pm in range(1 << p_len):
                    p = "".join(alpha[(pm >> i) & 1] for i in range(p_len))
                    prev = 2 if p[0] == "a" else 3
                    if p_len == 2:
                        lines.append(f"2 1 {prev} {p[1]}")
                    else:
                        lines.append(f"2 1 {prev} {p[1]}")
                        t_id += 1
                        lines.append(f"2 1 {t_id} {p[2]}")
                    t_id += 1
            for ti in range(1, t_id + 1):
                lines.append(f"4 {ti} {length + 1}")
            cases.append((f"bin_len{length}_m{mask}", f"{len(lines)}\n" + "\n".join(lines) + "\n"))
    return cases


def make_prepend_append_combo_case():
    n_s = 100000
    lines = [str(300000)]
    for i in range(1, n_s + 1):
        lines.append(f"1 {i} a")
    cur_t = 1
    for i in range(100000):
        lines.append(f"2 0 {cur_t} a")
        cur_t += 1
    for i in range(100000):
        lines.append(f"4 {i + 1} {n_s + 1}")
    out_lines = ["0"]
    for i in range(1, 100000):
        out_lines.append(str(n_s - i + 1))
    return "\n".join(lines) + "\n", "\n".join(out_lines) + "\n"


def make_doubling_overflow_case():
    ops = []
    ops.append("1 1 a")
    ops.append("1 2 a")
    ops.append("2 1 1 a")
    for k in range(2, 62):
        ops.append(f"3 {k} {k}")
    ops.append("2 0 61 a")
    ops.append("2 1 61 a")
    for k in range(1, 37):
        ops.append(f"4 {k} 3")
    text = str(len(ops)) + "\n" + "\n".join(ops) + "\n"
    out_lines = ["0", "2", "1"] + ["0"] * 33
    return text, "\n".join(out_lines) + "\n"


def build_suite():
    suite = Suite(
        "COT4",
        oracle_bruteforce,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=4000000,
        max_output_bytes=700000,
    )
    suite.skip(
        "18_precision",
        "COT4 counts exact integer substring occurrences with no floating point or rounding in the statement",
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "only_empty_query", "1\n4 1 1\n")
    suite.add("02_tiny", "single_char_hit", "3\n1 1 a\n2 1 1 a\n4 2 2\n")
    suite.add("02_tiny", "single_char_miss", "3\n1 1 a\n2 1 1 b\n4 2 2\n")
    suite.add("02_tiny", "prepend_empty", "3\n1 1 z\n2 0 1 z\n4 2 2\n")
    suite.add("02_tiny", "empty_concat", "4\n1 1 a\n2 1 1 a\n3 1 1\n4 3 2\n")
    suite.add("02_tiny", "no_type1_ops", "5\n2 0 1 a\n2 1 1 b\n3 2 3\n4 4 1\n4 1 1\n")

    suite.add(
        "03_boundary",
        "alpha_az_extremes",
        "12\n1 1 a\n1 2 z\n1 3 a\n2 0 1 a\n2 1 1 z\n3 2 3\n3 4 2\n4 1 4\n4 2 4\n4 3 4\n4 4 4\n4 5 4\n",
    )
    suite.add(
        "03_boundary",
        "pat_longer_than_s",
        "7\n1 1 a\n1 2 b\n2 1 1 a\n2 1 2 b\n2 1 3 a\n4 4 3\n4 3 3\n",
    )
    suite.add(
        "03_boundary",
        "empty_sides_concat",
        "10\n1 1 a\n1 2 b\n2 1 1 a\n2 0 2 b\n3 1 3\n3 3 1\n4 4 3\n4 5 3\n4 1 3\n4 3 1\n",
    )
    suite.add(
        "03_boundary",
        "dead_propagation",
        "9\n1 1 a\n2 1 1 b\n2 0 2 a\n2 1 2 a\n3 2 1\n3 1 2\n4 3 2\n4 4 2\n4 5 2\n",
    )

    suite.add(
        "04_structured",
        "duplicate_s_edges",
        "11\n1 1 a\n1 1 a\n1 2 b\n1 3 b\n2 1 1 a\n2 1 2 b\n4 2 2\n4 2 3\n4 3 4\n4 3 5\n4 3 2\n",
    )
    suite.add(
        "04_structured",
        "star_26_alphabet",
        "53\n"
        + "\n".join(f"1 1 {chr(ord('a') + i)}" for i in range(26))
        + "\n"
        + "\n".join(f"2 1 1 {chr(ord('a') + i)}" for i in range(26))
        + "\n4 27 27\n",
    )
    suite.add(
        "04_structured",
        "alternating_ab_small",
        "28\n"
        + "\n".join(f"1 {i + 1} {'ab'[i % 2]}" for i in range(10))
        + "\n2 1 1 a\n2 1 2 b\n2 0 3 a\n2 1 4 b\n3 3 3\n3 5 6\n"
        + "\n".join(f"4 {t} 11" for t in range(1, 8))
        + "\n"
        + "\n".join(f"4 3 {s}" for s in (2, 4, 6, 8, 11)),
    )
    suite.add(
        "04_structured",
        "binary_tree_s",
        "17\n1 1 a\n1 1 b\n1 2 a\n1 2 b\n1 3 a\n1 3 b\n2 1 1 a\n2 1 1 b\n3 2 2\n3 2 3\n3 3 2\n3 3 3\n4 4 4\n4 5 5\n4 6 6\n4 7 7\n4 2 5\n",
    )

    adv_all_a_text, adv_all_a_exp = make_all_char_chain(100000, 70000, 30000, 100000, "a")
    suite.add("05_adversarial", "all_a_full", adv_all_a_text, expected=adv_all_a_exp)
    adv_nm_text, adv_nm_exp = make_near_miss_concat_case()
    suite.add("05_adversarial", "near_miss_concat", adv_nm_text, expected=adv_nm_exp)

    suite.random_cases(make_random_block, seeds=32, per_seed=120)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_text, max_in_exp = make_periodic_chain_case("ab", 50000, 30000, 100000)
    suite.add("08_max_input", "periodic_ab_300k", max_in_text, expected=max_in_exp)

    max_out_text, max_out_exp = make_max_output_case()
    suite.add("09_max_output", "max_100k_answers", max_out_text, expected=max_out_exp)

    suite.add(
        "10_format",
        "extra_spaces_blank_lines",
        "  6  \n\n1   1   a\n1\t2\tb\n\n2  0  1  b\n2   1   2   a\n4   3   3\n\n4  2  3\n\n",
    )

    suite.add(
        "11_state",
        "interleaved_dead_alive_early_s",
        "16\n1 1 a\n1 2 b\n1 3 a\n2 1 1 a\n2 1 2 b\n2 1 2 c\n4 3 4\n4 4 4\n4 3 2\n4 2 2\n4 2 3\n4 2 4\n3 2 3\n4 5 4\n1 4 b\n4 5 5\n",
    )

    dbl_text, dbl_exp = make_doubling_overflow_case()
    suite.add("12_numeric", "doubling_overflow", dbl_text, expected=dbl_exp)

    lr_z_text, lr_z_exp = make_all_char_chain(100000, 70000, 30000, 100000, "z")
    suite.add("13_long_run", "all_z_300k", lr_z_text, expected=lr_z_exp)
    lr_p_text, lr_p_exp = make_prepend_append_combo_case()
    suite.add("13_long_run", "prepend_100k", lr_p_text, expected=lr_p_exp)
    lr_per_text, lr_per_exp = make_periodic_chain_case("abcde", 20000, 30000, 100000)
    suite.add("13_long_run", "period5_300k", lr_per_text, expected=lr_per_exp)

    ext_text, ext_exp = make_periodic_chain_case("abcdefghijklmnopqrstuvwxyz", 3846, 30000, 100000)
    suite.add("14_extreme", "full_alpha_300k", ext_text, expected=ext_exp)

    env_text = (
        "006\r\n"
        "\t01  01   a  \r\n"
        "1\t2\tb\r\n"
        "\r\n"
        "02 00 01 b  \r\n"
        "2\t1\t002\ta\r\n"
        "4  03  03\r\n"
        "4 02 03"
    )
    env_exp = oracle_bruteforce(env_text)
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_text, expected=env_exp, raw=True)

    rec_text, rec_exp = make_all_char_chain(100000, 100000, 0, 100000, "m")
    suite.add("16_recursion", "depth_100k_chain", rec_text, expected=rec_exp)

    mem_text, mem_exp = make_branching_memory_case()
    suite.add("17_memory", "branching_26way_100k", mem_text, expected=mem_exp)

    tm_text, tm_exp = make_thue_morse_case()
    suite.add("19_collision", "thue_morse_65536", tm_text, expected=tm_exp)

    suite.add(
        "20_heuristic_trap",
        "overlap_and_sam_clone",
        "19\n1 1 a\n1 2 b\n1 3 a\n1 4 b\n1 5 a\n1 1 b\n2 1 1 a\n2 1 1 b\n3 2 3\n3 4 2\n2 0 4 b\n3 5 3\n4 5 6\n4 4 6\n4 3 6\n4 6 6\n4 7 6\n4 3 7\n4 2 6\n",
    )

    return suite


def verify_dir(cmd):
    in_dir = ROOT / "in"
    out_dir = ROOT / "out"
    files = sorted(in_dir.glob("*.txt"))
    for in_file in files:
        exp_file = out_dir / f"{in_file.stem}.out"
        with open(in_file, "rb") as fin:
            proc = subprocess.run(cmd.split(), stdin=fin, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5)
        if proc.returncode != 0:
            print(f"FAIL {in_file.stem}: exit={proc.returncode}")
            return 1
        got = proc.stdout
        exp = exp_file.read_bytes()
        if got != exp:
            print(f"FAIL {in_file.stem}: mismatch (got {len(got)}B vs exp {len(exp)}B)")
            got_lines = got.splitlines()[:5]
            exp_lines = exp.splitlines()[:5]
            print(f"  got[:5]={got_lines}")
            print(f"  exp[:5]={exp_lines}")
            return 1
    print(f"verified {len(files)} cases OK")
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-dir", default=None)
    args = parser.parse_args()
    if args.verify_dir:
        raise SystemExit(verify_dir(args.verify_dir))
    suite = build_suite()
    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B, out={report['total_output_bytes']}B, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
