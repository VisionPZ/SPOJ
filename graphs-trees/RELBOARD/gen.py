#!/usr/bin/env python3
from __future__ import annotations

import os
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """6
 0  1  1  1  2  2
-2  0  1  0  2  2
-2 -1  0  3  0  1
-2 -2  3  0  1  1
-1 -2  0 -1  0  1
-1 -2 -1 -1 -1  0
"""


def parse_matrix(text: str) -> tuple[int, list[list[int]]]:
    tokens = text.split()
    if not tokens:
        raise ValueError("empty input")
    size = int(tokens[0])
    if len(tokens) != 1 + size * size:
        raise ValueError(f"expected {1 + size * size} tokens, got {len(tokens)}")
    matrix = []
    pos = 1
    for _ in range(size):
        matrix.append([int(x) for x in tokens[pos : pos + size]])
        pos += size
    return size, matrix


def verify_certificate(inp_text: str, out_text: str) -> int:
    size, matrix = parse_matrix(inp_text)
    tokens = out_text.split()
    if len(tokens) != size + 1:
        raise AssertionError(f"expected {size + 1} output tokens, got {len(tokens)}")
    reported_max = int(tokens[0])
    values = [int(x) for x in tokens[1:]]
    if any(val < 1 for val in values):
        raise AssertionError("output contains non-positive integer")
    actual_max = max(values)
    if reported_max != actual_max:
        raise AssertionError(f"reported max {reported_max} != actual max {actual_max}")
    for row_idx in range(size):
        row = matrix[row_idx]
        left_val = values[row_idx]
        for col_idx in range(size):
            entry = row[col_idx]
            right_val = values[col_idx]
            if entry == 0 and left_val != right_val:
                raise AssertionError(f"violation at ({row_idx},{col_idx}): 0 requires eq")
            elif entry == 1 and not (left_val < right_val):
                raise AssertionError(f"violation at ({row_idx},{col_idx}): 1 requires lt")
            elif entry == -1 and not (left_val > right_val):
                raise AssertionError(f"violation at ({row_idx},{col_idx}): -1 requires gt")
            elif entry == 2 and not (left_val <= right_val):
                raise AssertionError(f"violation at ({row_idx},{col_idx}): 2 requires le")
            elif entry == -2 and not (left_val >= right_val):
                raise AssertionError(f"violation at ({row_idx},{col_idx}): -2 requires ge")
            elif entry == 3 and left_val == right_val:
                raise AssertionError(f"violation at ({row_idx},{col_idx}): 3 requires neq")
    return actual_max


def format_matrix(matrix: list[list[int]], line_end: str = "\n", sep: str = " ") -> str:
    size = len(matrix)
    lines = [str(size)]
    for row in matrix:
        lines.append(sep.join(str(val) for val in row))
    return line_end.join(lines) + line_end


def format_values(values: list[int]) -> str:
    return f"{max(values)}\n" + " ".join(str(val) for val in values) + "\n"


def make_matrix_from_values(
    values: list[int],
    rng: random.Random,
    prob_weak: float = 0.4,
    prob_neq: float = 0.35,
    prob_eq_weak: float = 0.5,
    asymmetric_prob: float = 0.3,
    acyclic_eq: bool = False,
) -> list[list[int]]:
    size = len(values)
    matrix = [[0] * size for _ in range(size)]
    for i in range(size):
        vi = values[i]
        for j in range(i + 1, size):
            vj = values[j]
            if vi == vj:
                if acyclic_eq:
                    matrix[i][j] = 2
                    matrix[j][i] = -2
                elif rng.random() < prob_eq_weak:
                    if rng.random() < 0.5:
                        matrix[i][j] = 2
                        matrix[j][i] = 0 if rng.random() < asymmetric_prob else -2
                    else:
                        matrix[i][j] = -2
                        matrix[j][i] = 0 if rng.random() < asymmetric_prob else 2
                else:
                    matrix[i][j] = 0
                    matrix[j][i] = 2 if rng.random() < asymmetric_prob * 0.5 else 0
            elif vi < vj:
                draw = rng.random()
                if draw < prob_neq:
                    matrix[i][j] = 3
                    if rng.random() < asymmetric_prob:
                        matrix[j][i] = -2 if rng.random() < 0.5 else -1
                    else:
                        matrix[j][i] = 3
                elif draw < prob_neq + prob_weak:
                    matrix[i][j] = 2
                    if rng.random() < asymmetric_prob:
                        matrix[j][i] = -1 if rng.random() < 0.5 else 3
                    else:
                        matrix[j][i] = -2
                else:
                    matrix[i][j] = 1
                    if rng.random() < asymmetric_prob:
                        matrix[j][i] = -2 if rng.random() < 0.5 else 3
                    else:
                        matrix[j][i] = -1
            else:
                draw = rng.random()
                if draw < prob_neq:
                    matrix[i][j] = 3
                    if rng.random() < asymmetric_prob:
                        matrix[j][i] = 2 if rng.random() < 0.5 else 1
                    else:
                        matrix[j][i] = 3
                elif draw < prob_neq + prob_weak:
                    matrix[i][j] = -2
                    if rng.random() < asymmetric_prob:
                        matrix[j][i] = 1 if rng.random() < 0.5 else 3
                    else:
                        matrix[j][i] = 2
                else:
                    matrix[i][j] = -1
                    if rng.random() < asymmetric_prob:
                        matrix[j][i] = 2 if rng.random() < 0.5 else 3
                    else:
                        matrix[j][i] = 1
    return matrix


def shuffle_matrix(matrix: list[list[int]], values: list[int], rng: random.Random) -> tuple[list[list[int]], list[int]]:
    size = len(matrix)
    perm = list(range(size))
    rng.shuffle(perm)
    new_mat = [[matrix[perm[i]][perm[j]] for j in range(size)] for i in range(size)]
    new_vals = [values[perm[i]] for i in range(size)]
    return new_mat, new_vals


def make_crown(k: int) -> tuple[list[list[int]], list[int]]:
    size = 2 * k
    matrix = [[0] * size for _ in range(size)]
    values = [i + 1 for i in range(k)] + [i + 1 for i in range(k)]
    for i in range(k):
        for j in range(k):
            if i != j:
                matrix[i][j] = 3
                matrix[k + i][k + j] = 3
            if i <= j:
                matrix[i][k + j] = 2
                matrix[k + j][i] = -2
            else:
                matrix[i][k + j] = 3
                matrix[k + j][i] = 3
    return matrix, values


def make_trap_blocks(blocks: int, block_k: int, seed: int) -> tuple[list[list[int]], list[int]]:
    rng = random.Random(seed)
    size = blocks * block_k * 2
    matrix = [[0] * size for _ in range(size)]
    values = [0] * size
    for b in range(blocks):
        off = b * 2 * block_k
        base = b * block_k
        for i in range(block_k):
            values[off + i] = base + i + 1
            values[off + block_k + i] = base + i + 1
            for j in range(block_k):
                if i != j:
                    matrix[off + i][off + j] = 3
                    matrix[off + block_k + i][off + block_k + j] = 3
                if i <= j:
                    matrix[off + i][off + block_k + j] = 2
                    matrix[off + block_k + j][off + i] = -2
                else:
                    matrix[off + i][off + block_k + j] = 3
                    matrix[off + block_k + j][off + i] = 3
        for b2 in range(b + 1, blocks):
            off2 = b2 * 2 * block_k
            for i in range(2 * block_k):
                for j in range(2 * block_k):
                    draw = rng.random()
                    if draw < 0.5:
                        matrix[off + i][off2 + j] = 3
                        matrix[off2 + j][off + i] = 3
                    elif draw < 0.85:
                        matrix[off + i][off2 + j] = 2
                        matrix[off2 + j][off + i] = -2
                    else:
                        matrix[off + i][off2 + j] = 1
                        matrix[off2 + j][off + i] = -1
    return shuffle_matrix(matrix, values, rng)


def make_bipartite_match(k: int, seed: int) -> tuple[list[list[int]], list[int]]:
    rng = random.Random(seed)
    size = 2 * k
    matrix = [[3] * size for _ in range(size)]
    values = [i + 1 for i in range(k)] + [i + 1 for i in range(k)]
    for i in range(size):
        matrix[i][i] = 0
    for i in range(k):
        matrix[i][k + i] = 2
        matrix[k + i][i] = -2
        for j in range(i + 1, k):
            if rng.random() < 0.6:
                matrix[i][k + j] = 2
                matrix[k + j][i] = -2
    return matrix, values


def make_chain_matrix(size: int, reverse: bool = False) -> tuple[list[list[int]], list[int]]:
    matrix = [[0] * size for _ in range(size)]
    for i in range(size):
        for j in range(i + 1, size):
            if reverse:
                matrix[i][j] = -1
                matrix[j][i] = 1
            else:
                matrix[i][j] = 1
                matrix[j][i] = -1
    values = list(range(size, 0, -1)) if reverse else list(range(1, size + 1))
    return matrix, values


def make_all_neq(size: int) -> tuple[list[list[int]], list[int]]:
    matrix = [[0 if i == j else 3 for j in range(size)] for i in range(size)]
    return matrix, list(range(1, size + 1))


def exact_optimal_score(matrix: list[list[int]]) -> int:
    size = len(matrix)
    for limit in range(1, size + 1):
        assign = [0] * size

        def dfs(idx: int) -> bool:
            if idx == size:
                return True
            row = matrix[idx]
            for val in range(1, limit + 1):
                ok = True
                for prev in range(idx):
                    a1 = row[prev]
                    a2 = matrix[prev][idx]
                    pv = assign[prev]
                    if (
                        (a1 == 0 and val != pv)
                        or (a1 == 1 and not (val < pv))
                        or (a1 == -1 and not (val > pv))
                        or (a1 == 2 and not (val <= pv))
                        or (a1 == -2 and not (val >= pv))
                        or (a1 == 3 and val == pv)
                        or (a2 == 0 and pv != val)
                        or (a2 == 1 and not (pv < val))
                        or (a2 == -1 and not (pv > val))
                        or (a2 == 2 and not (pv <= val))
                        or (a2 == -2 and not (pv >= val))
                        or (a2 == 3 and pv == val)
                    ):
                        ok = False
                        break
                if ok:
                    assign[idx] = val
                    if dfs(idx + 1):
                        return True
            return False

        if dfs(0):
            return limit
    return size


def oracle(text: str) -> str:
    size, matrix = parse_matrix(text)
    values = list(range(1, size + 1))
    if size <= 10:
        opt = exact_optimal_score(matrix)
        assign = [0] * size

        def dfs(idx: int) -> bool:
            if idx == size:
                return True
            row = matrix[idx]
            for val in range(1, opt + 1):
                ok = True
                for prev in range(idx):
                    a1 = row[prev]
                    a2 = matrix[prev][idx]
                    pv = assign[prev]
                    if (
                        (a1 == 0 and val != pv)
                        or (a1 == 1 and not (val < pv))
                        or (a1 == -1 and not (val > pv))
                        or (a1 == 2 and not (val <= pv))
                        or (a1 == -2 and not (val >= pv))
                        or (a1 == 3 and val == pv)
                        or (a2 == 0 and pv != val)
                        or (a2 == 1 and not (pv < val))
                        or (a2 == -1 and not (pv > val))
                        or (a2 == 2 and not (pv <= val))
                        or (a2 == -2 and not (pv >= val))
                        or (a2 == 3 and pv == val)
                    ):
                        ok = False
                        break
                if ok:
                    assign[idx] = val
                    if dfs(idx + 1):
                        return True
            return False

        if dfs(0):
            return format_values(assign)
    return format_values(values)


def build_suite() -> None:
    max_input_bytes = 2499504
    max_output_bytes = 3898
    suite = Suite(
        "RELBOARD",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.add("01_sample", "sample", SAMPLE_INPUT, expected="4\n1 2 3 2 3 4\n", raw=True)

    suite.add("02_tiny", "n2_eq", "2\n0 0\n0 0\n", expected="1\n1 1\n")
    suite.add("02_tiny", "n2_lt", "2\n0 1\n-1 0\n", expected="2\n1 2\n")
    suite.add("02_tiny", "n2_gt", "2\n0 -1\n1 0\n", expected="2\n2 1\n")
    suite.add("02_tiny", "n2_le", "2\n0 2\n-2 0\n", expected="1\n1 1\n")
    suite.add("02_tiny", "n2_neq", "2\n0 3\n3 0\n", expected="2\n1 2\n")
    suite.add("02_tiny", "n2_le_neq", "2\n0 2\n3 0\n", expected="2\n1 2\n")
    suite.add("02_tiny", "n2_weak_eq", "2\n0 2\n2 0\n", expected="1\n1 1\n")

    suite.add("03_boundary", "n2_mix", "2\n0 1\n-2 0\n", expected="2\n1 2\n")
    suite.add("03_boundary", "n3_hidden_lt", "3\n0 2 3\n-2 0 2\n-2 -2 0\n", expected="2\n1 1 2\n")
    suite.add("03_boundary", "n3_cycle_eq", "3\n0 2 -2\n-2 0 2\n2 -2 0\n", expected="1\n1 1 1\n")
    all_zero_1000 = [[0] * 1000 for _ in range(1000)]
    suite.add("03_boundary", "n1000_all_zero", format_matrix(all_zero_1000), expected=format_values([1] * 1000))

    eq_12 = [[0] * 12 for _ in range(12)]
    suite.add("04_structured", "all_equal_12", format_matrix(eq_12), expected=format_values([1] * 12))
    chain_15, vals_15 = make_chain_matrix(15, reverse=False)
    suite.add("04_structured", "inc_chain_15", format_matrix(chain_15), expected=format_values(vals_15))
    rev_15, rvals_15 = make_chain_matrix(15, reverse=True)
    suite.add("04_structured", "dec_chain_15", format_matrix(rev_15), expected=format_values(rvals_15))
    alt_vals = [1 if i % 2 == 0 else 2 for i in range(40)]
    alt_mat = make_matrix_from_values(alt_vals, random.Random(101), prob_weak=0.5, prob_neq=0.4, acyclic_eq=True)
    suite.add("04_structured", "alternating_40", format_matrix(alt_mat), expected=format_values(alt_vals))
    dup_vals = [i // 10 + 1 for i in range(60)]
    dup_mat = make_matrix_from_values(dup_vals, random.Random(102), prob_weak=0.3, prob_neq=0.5, acyclic_eq=False)
    suite.add("04_structured", "dup_blocks_60", format_matrix(dup_mat), expected=format_values(dup_vals))
    neq_25, nvals_25 = make_all_neq(25)
    suite.add("04_structured", "all_neq_25", format_matrix(neq_25), expected=format_values(nvals_25))

    crown_20, cvals_20 = make_crown(20)
    suite.add("05_adversarial", "crown_20", format_matrix(crown_20), expected=format_values(cvals_20))
    crown_500, cvals_500 = make_crown(500)
    suite.add("05_adversarial", "crown_500", format_matrix(crown_500), expected=format_values(cvals_500))
    bip_500, bvals_500 = make_bipartite_match(500, 301)
    suite.add("05_adversarial", "bip_match_500", format_matrix(bip_500), expected=format_values(bvals_500))
    trap_10x50, tvals_10x50 = make_trap_blocks(10, 50, 302)
    suite.add("05_adversarial", "trap_10x50", format_matrix(trap_10x50), expected=format_values(tvals_10x50))
    neq_1000, nvals_1000 = make_all_neq(1000)
    suite.add("05_adversarial", "all_neq_1000", format_matrix(neq_1000), expected=format_values(nvals_1000))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        if seed < 12:
            size = rng.randint(4, 8)
            k = rng.randint(1, size)
            vals = [rng.randint(1, k) for _ in range(size)]
            mat = make_matrix_from_values(
                vals,
                rng,
                prob_weak=rng.uniform(0.1, 0.7),
                prob_neq=rng.uniform(0.1, 0.7),
                prob_eq_weak=rng.uniform(0.2, 1.0),
                asymmetric_prob=rng.uniform(0.0, 0.5),
                acyclic_eq=(seed % 2 == 0),
            )
            suite.add("06_random", f"s{seed:02d}", format_matrix(mat), seed=seed)
        elif seed < 24:
            size = rng.randint(15, 120)
            k = rng.randint(2, min(size, 40))
            vals = [rng.randint(1, k) for _ in range(size)]
            mat = make_matrix_from_values(
                vals,
                rng,
                prob_weak=rng.uniform(0.15, 0.6),
                prob_neq=rng.uniform(0.2, 0.8),
                prob_eq_weak=rng.uniform(0.4, 1.0),
                asymmetric_prob=rng.uniform(0.0, 0.4),
                acyclic_eq=(seed % 2 == 0),
            )
            mat, vals = shuffle_matrix(mat, vals, rng)
            suite.add("06_random", f"s{seed:02d}", format_matrix(mat), seed=seed, expected=format_values(vals))
        else:
            size = rng.randint(150, 400)
            k = rng.randint(2, min(size, 150))
            vals = [rng.randint(1, k) for _ in range(size)]
            mat = make_matrix_from_values(
                vals,
                rng,
                prob_weak=rng.uniform(0.05, 0.55),
                prob_neq=rng.uniform(0.35, 0.9),
                prob_eq_weak=1.0,
                asymmetric_prob=rng.uniform(0.0, 0.35),
                acyclic_eq=True,
            )
            mat, vals = shuffle_matrix(mat, vals, rng)
            suite.add("06_random", f"s{seed:02d}", format_matrix(mat), seed=seed, expected=format_values(vals))

    exh_idx = 0
    seen_exh = set()
    for t_vec in [(1, 1, 1), (1, 1, 2), (1, 2, 2), (1, 2, 3)]:
        choices_per_pair = []
        for i in range(3):
            for j in range(i + 1, 3):
                vi, vj = t_vec[i], t_vec[j]
                if vi == vj:
                    choices_per_pair.append([(0, 0), (2, -2)])
                elif vi < vj:
                    choices_per_pair.append([(1, -1), (2, -2), (3, 3)])
                else:
                    choices_per_pair.append([(-1, 1), (-2, 2), (3, 3)])
        for c01 in choices_per_pair[0]:
            for c02 in choices_per_pair[1]:
                for c12 in choices_per_pair[2]:
                    mat = [[0, c01[0], c02[0]], [c01[1], 0, c12[0]], [c02[1], c12[1], 0]]
                    body = format_matrix(mat)
                    if body in seen_exh:
                        continue
                    seen_exh.add(body)
                    if exh_idx < 24:
                        suite.add("07_exhaustive", f"t{exh_idx:02d}", body)
                        exh_idx += 1

    max_in_rng = random.Random(8080)
    max_in_vals = [max_in_rng.randint(1, 50) for _ in range(1000)]
    max_in_mat = make_matrix_from_values(max_in_vals, max_in_rng, prob_weak=0.5, prob_neq=0.0, prob_eq_weak=1.0, asymmetric_prob=0.0, acyclic_eq=True)
    max_in_text = format_matrix(max_in_mat)
    suite.add("08_max_input", "dense_neg_1000", max_in_text, expected=format_values(max_in_vals))

    chain_1000, cvals_1000 = make_chain_matrix(1000, reverse=False)
    suite.add("09_max_output", "chain_1000", format_matrix(chain_1000), expected=format_values(cvals_1000))

    fmt_text = "6\n\n  0   1   1   1   2   2  \n\n-2   0   1   0   2   2\n-2  -1   0   3   0   1\n\n-2  -2   3   0   1   1\n-1  -2   0  -1   0   1\n-1  -2  -1  -1  -1   0\n\n"
    suite.add("10_format", "blank_spaces", fmt_text, expected="4\n1 2 3 2 3 4\n", raw=True)

    st_rng = random.Random(1111)
    st_vals = [st_rng.randint(1, 200) for _ in range(1000)]
    st_mat = make_matrix_from_values(st_vals, st_rng, prob_weak=0.25, prob_neq=0.6, asymmetric_prob=0.2, acyclic_eq=True)
    st_mat, st_vals = shuffle_matrix(st_mat, st_vals, st_rng)
    suite.add("11_state", "mixed_scc_1000", format_matrix(st_mat), expected=format_values(st_vals))

    num_rng = random.Random(1212)
    num_vals = [num_rng.randint(1, 100) for _ in range(1000)]
    num_mat = make_matrix_from_values(num_vals, num_rng, prob_weak=0.45, prob_neq=0.3, prob_eq_weak=0.6, asymmetric_prob=0.45, acyclic_eq=False)
    suite.add("12_numeric", "all_six_1000", format_matrix(num_mat), expected=format_values(num_vals))

    lr_rng = random.Random(1313)
    lr_vals = [lr_rng.randint(1, 250) for _ in range(1000)]
    lr_mat = make_matrix_from_values(lr_vals, lr_rng, prob_weak=0.05, prob_neq=0.95, asymmetric_prob=0.0, acyclic_eq=True)
    lr_mat, lr_vals = shuffle_matrix(lr_mat, lr_vals, lr_rng)
    suite.add("13_long_run", "acyc_k250_1000", format_matrix(lr_mat), expected=format_values(lr_vals))

    lr2_rng = random.Random(1314)
    lr2_vals = [lr2_rng.randint(1, 300) for _ in range(1000)]
    lr2_mat = make_matrix_from_values(lr2_vals, lr2_rng, prob_weak=0.1, prob_neq=0.9, asymmetric_prob=0.0, acyclic_eq=True)
    lr2_mat, lr2_vals = shuffle_matrix(lr2_mat, lr2_vals, lr2_rng)
    suite.add("13_long_run", "acyc_k300_1000", format_matrix(lr2_mat), expected=format_values(lr2_vals))

    ext_mat, ext_vals = make_trap_blocks(2, 250, 1414)
    suite.add("14_extreme", "trap_2x250_1000", format_matrix(ext_mat), expected=format_values(ext_vals))

    env_text = (
        "06\r\n"
        " 00\t01\t+1\t01\t02\t02 \r\n"
        "-02\t00\t01\t00\t02\t02 \r\n"
        "-02\t-01\t00\t03\t00\t01\r\n"
        "-02\t-02\t03\t00\t01\t01\r\n"
        "-01\t-02\t00\t-01\t00\t01\r\n"
        "-01\t-02\t-01\t-01\t-01\t00"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_eof", env_text, expected="4\n1 2 3 2 3 4\n", raw=True)

    rec_chain, rec_vals = make_chain_matrix(1000, reverse=True)
    suite.add("16_recursion", "rev_chain_1000", format_matrix(rec_chain), expected=format_values(rec_vals))

    mem_rng = random.Random(1717)
    mem_vals = [mem_rng.randint(1, 500) for _ in range(1000)]
    mem_mat = make_matrix_from_values(mem_vals, mem_rng, prob_weak=0.5, prob_neq=0.5, asymmetric_prob=0.0, acyclic_eq=True)
    mem_mat, mem_vals = shuffle_matrix(mem_mat, mem_vals, mem_rng)
    suite.add("17_memory", "dense_poset_1000", format_matrix(mem_mat), expected=format_values(mem_vals))

    suite.skip(
        "18_precision",
        "Statement uses only integer entries in {-2,-1,0,1,2,3} and positive integer outputs with no floating-point math.",
    )
    suite.skip(
        "19_collision",
        "Solver indexes nodes directly in dense 0..N-1 bitset arrays without hash tables or keyed lookups.",
    )

    crown_2, cvals_2 = make_crown(2)
    suite.add("20_heuristic_trap", "crown_2", format_matrix(crown_2), expected=format_values(cvals_2))
    trap_50x10, tvals_50x10 = make_trap_blocks(50, 10, 2020)
    suite.add("20_heuristic_trap", "trap_50x10", format_matrix(trap_50x10), expected=format_values(tvals_50x10))
    ht_rng = random.Random(2021)
    ht_vals = [ht_rng.randint(1, 200) for _ in range(1000)]
    ht_mat = make_matrix_from_values(ht_vals, ht_rng, prob_weak=0.05, prob_neq=0.95, asymmetric_prob=0.0, acyclic_eq=True)
    ht_mat, ht_vals = shuffle_matrix(ht_mat, ht_vals, ht_rng)
    suite.add("20_heuristic_trap", "acyc_k200_sparse", format_matrix(ht_mat), expected=format_values(ht_vals))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


def run_verify_dir(cmd: str) -> int:
    in_dir = ROOT / "in"
    for path in sorted(in_dir.glob("*.txt")):
        inp_text = path.read_text(encoding="utf-8")
        proc = subprocess.run(cmd.split(), input=inp_text, text=True, capture_output=True, timeout=5)
        if proc.returncode != 0:
            print(f"FAIL runtime {path.name}: rc={proc.returncode} {proc.stderr}")
            return 1
        try:
            verify_certificate(inp_text, proc.stdout)
        except Exception as exc:
            print(f"FAIL certificate {path.name}: {exc}")
            return 1
    print(f"certificate OK ({len(list(in_dir.glob('*.txt')))} cases)")
    return 0


def run_verify_optimal(cmd: str) -> int:
    in_dir = ROOT / "in"
    checked = 0
    for path in sorted(in_dir.glob("*.txt")):
        if not (
            path.name.startswith("01_sample")
            or path.name.startswith("02_tiny")
            or path.name.startswith("03_boundary_n2")
            or path.name.startswith("03_boundary_n3")
            or path.name.startswith("07_exhaustive")
            or path.name.startswith("20_heuristic_trap_crown_2")
            or (path.name.startswith("06_random_") and int(path.stem.split("_s")[1]) < 12)
        ):
            continue
        inp_text = path.read_text(encoding="utf-8")
        size, matrix = parse_matrix(inp_text)
        opt = exact_optimal_score(matrix)
        proc = subprocess.run(cmd.split(), input=inp_text, text=True, capture_output=True, timeout=5)
        if proc.returncode != 0:
            print(f"FAIL runtime {path.name}: rc={proc.returncode}")
            return 1
        got = verify_certificate(inp_text, proc.stdout)
        if got != opt:
            print(f"FAIL suboptimal {path.name}: got={got} opt={opt}")
            return 1
        checked += 1
    print(f"optimal OK ({checked} small cases)")
    return 0


def main() -> int:
    if len(sys.argv) >= 3 and sys.argv[1] == "--verify-dir":
        return run_verify_dir(sys.argv[2])
    if len(sys.argv) >= 3 and sys.argv[1] == "--verify-optimal":
        return run_verify_optimal(sys.argv[2])
    build_suite()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
