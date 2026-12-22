#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools").is_dir():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = """\
2
4 3 2
1110
0111
1111
4 3 3
1110
0111
1111
"""

SAMPLE_OUTPUT = """\
5
1 2
0 4
4 3
0 3
4 7
5 6 8
4
1 2
0 4
4 3
5 3
5 6 7
"""

MAX_INPUT_TARGET = 1_974_213
MAX_OUTPUT_TARGET = 10_000_000
MAX_GATES_PER_CASE = 100_000
MAX_TOTAL_OUTPUT_BYTES = 64 * 1024 * 1024


def ceil_log2(value: int) -> int:
    if value <= 1:
        return 0
    return (value - 1).bit_length()


def parse_input(inp_text: str) -> list[tuple[int, int, int, list[int]]]:
    tokens = inp_text.split()
    if not tokens:
        raise ValueError("empty input")
    it = iter(tokens)
    case_count = int(next(it))
    cases = []
    for _ in range(case_count):
        n = int(next(it))
        m = int(next(it))
        d = int(next(it))
        rows = []
        for _ in range(m):
            row_str = next(it)
            if len(row_str) != n:
                raise ValueError(f"row length {len(row_str)} != n={n}")
            mask = 0
            for j, ch in enumerate(row_str):
                if ch == "1":
                    mask |= 1 << j
                elif ch != "0":
                    raise ValueError(f"invalid bit char {ch!r}")
            rows.append(mask)
        cases.append((n, m, d, rows))
    try:
        extra = next(it)
    except StopIteration:
        return cases
    raise ValueError(f"unexpected extra input token: {extra!r}")


def format_cases(cases: list[tuple[int, int, int, list[int]]]) -> str:
    lines = [str(len(cases))]
    for n, m, d, rows in cases:
        lines.append(f"{n} {m} {d}")
        for mask in rows:
            lines.append("".join("1" if ((mask >> j) & 1) else "0" for j in range(n)))
    return "\n".join(lines) + "\n"


def naive_bound(rows: list[int]) -> int:
    return sum(max(0, r.bit_count() - 1) for r in rows)


def verify_certificate(inp_text: str, out_text: str) -> tuple[float, int, int]:
    raw_bytes = len(out_text.encode("utf-8"))
    if raw_bytes > MAX_TOTAL_OUTPUT_BYTES:
        raise AssertionError(f"output {raw_bytes} bytes exceeds 64 MB limit")
    cases = parse_input(inp_text)
    tokens = out_text.split()
    it = iter(tokens)
    total_score = 0.0
    total_gates = 0
    total_b = 0
    for tc, (n, m, max_d, rows) in enumerate(cases):
        b_val = naive_bound(rows)
        if b_val < 1:
            raise AssertionError(f"case {tc}: invalid B={b_val}")
        try:
            k = int(next(it))
        except StopIteration as exc:
            raise AssertionError(f"case {tc}: missing k") from exc
        if not (0 <= k <= MAX_GATES_PER_CASE):
            raise AssertionError(f"case {tc}: k={k} out of [0, {MAX_GATES_PER_CASE}]")
        sigs = [1 << j for j in range(n)]
        depths = [0] * n
        for g in range(k):
            try:
                sa = int(next(it))
                sb = int(next(it))
            except StopIteration as exc:
                raise AssertionError(f"case {tc} gate {g}: missing operand") from exc
            limit = n + g
            if not (0 <= sa < limit and 0 <= sb < limit):
                raise AssertionError(f"case {tc} gate {g}: operand ({sa}, {sb}) >= {limit}")
            if sa == sb:
                raise AssertionError(f"case {tc} gate {g}: identical operands ({sa}, {sb})")
            sigs.append(sigs[sa] ^ sigs[sb])
            depths.append(max(depths[sa], depths[sb]) + 1)
        total_sigs = n + k
        for i in range(m):
            try:
                oid = int(next(it))
            except StopIteration as exc:
                raise AssertionError(f"case {tc} out {i}: missing output signal") from exc
            if not (0 <= oid < total_sigs):
                raise AssertionError(f"case {tc} out {i}: oid={oid} out of [0, {total_sigs})")
            if sigs[oid] != rows[i]:
                raise AssertionError(f"case {tc} out {i}: vector mismatch")
            if depths[oid] > max_d:
                raise AssertionError(f"case {tc} out {i}: depth {depths[oid]} > D={max_d}")
        total_gates += k
        total_b += b_val
        total_score += 1000.0 * k / b_val
    try:
        extra = next(it)
    except StopIteration:
        return total_score, total_gates, total_b
    raise AssertionError(f"unexpected extra output token: {extra!r}")


def oracle(inp_text: str) -> str:
    cases = parse_input(inp_text)
    lines = []
    for n, m, _, rows in cases:
        gates = []
        outs = []
        for mask in rows:
            cur = []
            x = mask
            while x:
                lsb = x & -x
                cur.append(lsb.bit_length() - 1)
                x ^= lsb
            while len(cur) > 1:
                nxt = []
                idx = 0
                while idx + 1 < len(cur):
                    nid = n + len(gates)
                    gates.append(f"{cur[idx]} {cur[idx + 1]}")
                    nxt.append(nid)
                    idx += 2
                if idx < len(cur):
                    nxt.append(cur[idx])
                cur = nxt
            outs.append(str(cur[0]))
        lines.append(str(len(gates)))
        lines.extend(gates)
        lines.append(" ".join(outs))
    return "\n".join(lines) + "\n"


def rand_row(rng: random.Random, n: int, pct: int) -> int:
    mask = 0
    for j in range(n):
        if rng.randint(0, 99) < pct:
            mask |= 1 << j
    if mask == 0:
        mask = 1 << rng.randrange(n)
    return mask


def rand_case(rng: random.Random, n: int, m: int, pct: int, d_mode: str = "loose") -> tuple[int, int, int, list[int]]:
    rows = [rand_row(rng, n, pct) for _ in range(m)]
    if naive_bound(rows) == 0:
        if n >= 2:
            rows[0] |= 3
        else:
            raise ValueError("cannot build valid B>=1 case with n=1")
    min_d = max(ceil_log2(r.bit_count()) for r in rows)
    if d_mode == "tight":
        d = min_d
    elif d_mode == "near":
        d = min_d + rng.randint(0, 2)
    elif d_mode == "mid":
        d = min(100000, min_d + rng.randint(1, 10))
    else:
        d = 100000
    return (n, m, d, rows)


def aes_mixcols_rows() -> list[int]:
    def xtime(b: int) -> int:
        return ((b << 1) ^ (0x1B if (b & 0x80) else 0)) & 0xFF

    coeffs = [2, 3, 1, 1]
    rows = [0] * 32
    for r in range(4):
        for c in range(4):
            cf = coeffs[(c - r) % 4]
            for bi in range(8):
                inp = 1 << bi
                prod = 0
                if cf & 1:
                    prod ^= inp
                if cf & 2:
                    prod ^= xtime(inp)
                for bo in range(8):
                    if (prod >> bo) & 1:
                        rows[r * 8 + bo] |= 1 << (c * 8 + bi)
    return rows


def all_minus_one(n: int) -> list[int]:
    full = (1 << n) - 1
    return [full ^ (1 << i) for i in range(n)]


def lower_tri(n: int) -> list[int]:
    return [(1 << (i + 1)) - 1 for i in range(n)]


def upper_tri(n: int) -> list[int]:
    full = (1 << n) - 1
    return [full ^ ((1 << i) - 1) for i in range(n)]


def low_rank_rows(rng: random.Random, n: int, m: int, rank: int) -> list[int]:
    basis = [rand_row(rng, n, 50) for _ in range(rank)]
    rows = []
    for _ in range(m):
        v = 0
        while v == 0:
            for b in basis:
                if rng.getrandbits(1):
                    v ^= b
        rows.append(v)
    return rows


def perturbed_rows(rng: random.Random, n: int, m: int, tmpl_count: int, noise: int) -> list[int]:
    tmpls = [rand_row(rng, n, 50) for _ in range(tmpl_count)]
    rows = []
    for i in range(m):
        v = tmpls[i % tmpl_count]
        for _ in range(noise):
            v ^= 1 << rng.randrange(n)
        if v == 0:
            v = 1
        rows.append(v)
    return rows


def min_d_for(rows: list[int]) -> int:
    return max(ceil_log2(r.bit_count()) for r in rows)


def run_solver(binary: str, inp_text: str) -> str:
    cmd = binary.split()
    proc = subprocess.run(cmd, input=inp_text, text=True, capture_output=True, check=True)
    return proc.stdout


def verify_directory(binary: str) -> None:
    in_dir = ROOT / "in"
    files = sorted(in_dir.glob("*.txt"))
    total_score = 0.0
    total_cases = 0
    for path in files:
        inp_text = path.read_text(encoding="utf-8")
        out_text = run_solver(binary, inp_text)
        score, k_sum, b_sum = verify_certificate(inp_text, out_text)
        if k_sum > b_sum:
            raise AssertionError(f"{path.name}: k={k_sum} > naive B={b_sum}")
        total_score += score
        total_cases += 1
        print(f"VERIFIED {path.name} k={k_sum}/{b_sum} ratio={k_sum / b_sum:.3f} score={score:.1f}")
    print(f"ALL {total_cases} FILES VERIFIED (avg score/file={total_score / max(1, total_cases):.1f})")


def sanity_checks() -> None:
    sc, ks, bs = verify_certificate(SAMPLE_INPUT, SAMPLE_OUTPUT)
    assert ks == 9 and bs == 14, (ks, bs)
    assert abs(sc - (5000.0 / 7.0 + 4000.0 / 7.0)) < 1e-6, sc
    o_out = oracle(SAMPLE_INPUT)
    osc, oks, obs = verify_certificate(SAMPLE_INPUT, o_out)
    assert oks == 14 and obs == 14 and abs(osc - 2000.0) < 1e-6
    aes = aes_mixcols_rows()
    assert len(aes) == 32 and naive_bound(aes) == 152


def build_suite() -> None:
    sanity_checks()
    suite = Suite(
        "XORDEPTH",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_2x1", format_cases([(2, 1, 1, [3])]))
    suite.add("02_tiny", "mixed_single_and_pair", format_cases([(3, 3, 1, [1, 3, 4]), (2, 2, 1, [3, 3])]))
    suite.add("02_tiny", "tiny_3x1_all1", format_cases([(3, 1, 2, [7]), (3, 2, 2, [7, 5])]))
    suite.add("02_tiny", "tiny_4x4_single_heavy", format_cases([(4, 4, 2, [1, 2, 4, 15])]))

    suite.add("03_boundary", "row_256_tight", format_cases([(256, 1, 8, [(1 << 256) - 1])]))
    suite.add("03_boundary", "row_256_loose", format_cases([(256, 1, 100000, [(1 << 256) - 1])]))
    suite.add("03_boundary", "narrow_2x256", format_cases([(2, 256, 1, [3 if i % 3 == 0 else (1 + (i % 2)) for i in range(256)])]))
    suite.add("03_boundary", "wide_256x2_tight", format_cases([(256, 2, 8, [(1 << 256) - 1, ((1 << 256) - 1) ^ 1])]))
    b_rows = [(1 << 64) - 1, (1 << 63) - 1, (1 << 65) - 1, (1 << 127) - 1, (1 << 128) - 1, (1 << 129) - 1]
    suite.add("03_boundary", "power2_weights", format_cases([(256, len(b_rows), 8, b_rows)]))
    suite.add("03_boundary", "d_60_61_62_63_255_256", format_cases([
        (64, 16, d, [(1 << 64) - 1 ^ (1 << (i * 3)) for i in range(16)])
        for d in (6, 59, 60, 61, 62, 63, 255, 256, 100000)
    ]))

    suite.add("04_structured", "all_ones_256x32", format_cases([(256, 32, 8, [(1 << 256) - 1] * 32)]))
    am1_64 = all_minus_one(64)
    suite.add("04_structured", "all_minus_one_64", format_cases([(64, 64, 6, am1_64), (64, 64, 7, am1_64), (64, 64, 100000, am1_64)]))
    lt_64 = lower_tri(64)
    ut_64 = upper_tri(64)
    suite.add("04_structured", "triangular_64", format_cases([(64, 64, 6, lt_64), (64, 64, 100000, lt_64), (64, 64, 6, ut_64), (64, 64, 100000, ut_64)]))
    aes = aes_mixcols_rows()
    suite.add("04_structured", "aes_mixcols", format_cases([(32, 32, 3, aes), (32, 32, 4, aes), (32, 32, 100000, aes)]))
    dup_cols = [sum((3 << (j * 2)) for j in range(16) if ((i >> (j % 6)) & 1) or j == 0) for i in range(32)]
    suite.add("04_structured", "dup_cols_and_rows", format_cases([(32, 32, min_d_for(dup_cols), dup_cols)]))
    banded = [((1 << 5) - 1) << i for i in range(60)]
    suite.add("04_structured", "banded_64x60", format_cases([(64, 60, 3, banded), (64, 60, 100000, banded)]))
    circ = [(((1 << 11) - 1) << i | (((1 << 11) - 1) >> (64 - i))) & ((1 << 64) - 1) for i in range(64)]
    suite.add("04_structured", "circulant_64", format_cases([(64, 64, 4, circ), (64, 64, 100000, circ)]))

    rng_adv = random.Random(50505)
    suite.add("05_adversarial", "dense_90pct_128", format_cases([
        rand_case(rng_adv, 128, 128, 90, "loose"),
        rand_case(rng_adv, 128, 128, 90, "near"),
    ]))
    suite.add("05_adversarial", "sparse_5pct_256", format_cases([
        rand_case(rng_adv, 256, 256, 5, "loose"),
        rand_case(rng_adv, 256, 256, 5, "tight"),
    ]))
    lr_12 = low_rank_rows(rng_adv, 128, 128, 12)
    suite.add("05_adversarial", "low_rank_12_128", format_cases([
        (128, 128, min_d_for(lr_12), lr_12),
        (128, 128, 100000, lr_12),
    ]))
    pert_64 = perturbed_rows(rng_adv, 128, 128, 6, 3)
    suite.add("05_adversarial", "perturbed_128", format_cases([
        (128, 128, min_d_for(pert_64), pert_64),
        (128, 128, 100000, pert_64),
    ]))
    suite.add("05_adversarial", "rect_256x16_16x256", format_cases([
        rand_case(rng_adv, 256, 16, 50, "loose"),
        rand_case(rng_adv, 16, 256, 50, "loose"),
        rand_case(rng_adv, 256, 16, 50, "tight"),
        rand_case(rng_adv, 16, 256, 50, "tight"),
    ]))
    chk = [sum(1 << j for j in range(64) if ((i + j) & 1) == 0) for i in range(64)]
    suite.add("05_adversarial", "checkerboard_64", format_cases([(64, 64, 5, chk), (64, 64, 100000, chk)]))

    def make_rand_block(rng: random.Random, per_seed: int) -> str:
        cases = []
        total_rows = 0
        while total_rows < per_seed or len(cases) < 6:
            n = rng.choice([2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64])
            m = rng.choice([1, 2, 4, 8, 12, 16, 24, 32])
            if n == 2 and m == 1:
                pct = 100
            else:
                pct = rng.choice([10, 25, 50, 75, 90])
            d_mode = rng.choice(["tight", "near", "mid", "loose"])
            cases.append(rand_case(rng, n, m, pct, d_mode))
            total_rows += m
        return format_cases(cases)

    suite.random_cases(make_rand_block, seeds=32, per_seed=200)

    ex_cases_1 = []
    for m1 in range(1, 8):
        for m2 in range(m1, 8):
            if m1.bit_count() + m2.bit_count() >= 3:
                ex_cases_1.append((3, 2, min_d_for([m1, m2]), [m1, m2]))
    suite.add("07_exhaustive", "all_3bit_pairs_tight", format_cases(ex_cases_1))
    ex_cases_2 = []
    for m1 in range(1, 16):
        ex_cases_2.append((4, 2, 2, [m1, 15]))
    suite.add("07_exhaustive", "all_4bit_with_full", format_cases(ex_cases_2))

    rng_max = random.Random(80808)
    max_in_cases = [rand_case(rng_max, 256, 256, 15, "loose") for _ in range(30)]
    suite.add("08_max_input", "t30_256x256_sparse", format_cases(max_in_cases))

    rng_out = random.Random(90909)
    max_out_cases = [rand_case(rng_out, 256, 256, 50, "loose") for _ in range(30)]
    suite.add("09_max_output", "t30_256x256_dense", format_cases(max_out_cases))

    fmt_text = (
        "\n  2  \n\n"
        "  4   3   2 \n"
        "1110 \n"
        "0111\n"
        "1111\n\n"
        "4 3  3\n"
        "1110\n"
        "0111\n"
        "1111\n"
    )
    suite.add("10_format", "blank_lines_spaces", fmt_text, raw=True, expected=oracle(fmt_text))

    rng_st = random.Random(11111)
    r_base = [rand_row(rng_st, 32, 50) for _ in range(24)]
    st_cases = [
        (32, 24, 100000, r_base),
        (32, 24, min_d_for(r_base), r_base),
        (2, 1, 1, [3]),
        (32, 24, 100000, r_base),
        (8, 8, 3, [1 << i if i % 2 == 0 else (1 << 8) - 1 for i in range(8)]),
        (32, 24, min_d_for(r_base), r_base),
    ]
    suite.add("11_state", "mixed_and_repeated", format_cases(st_cases))

    num_cases = []
    for d in (1, 2, 7, 8, 59, 60, 61, 62, 63, 64, 127, 128, 254, 255, 256, 99999, 100000):
        rows = [3] if d == 1 else [(1 << min(256, 1 << min(d, 8))) - 1, (1 << 63) - 1 if d >= 6 else 7]
        if max(ceil_log2(r.bit_count()) for r in rows) > d:
            rows = [(1 << (1 << min(d, 8))) - 1]
        num_cases.append((256, len(rows), d, rows))
    suite.add("12_numeric", "depth_and_shift_edges", format_cases(num_cases))

    rng_lr = random.Random(13131)
    long_cases = [rand_case(rng_lr, 256, 256, 50, "loose") for _ in range(30)]
    suite.add("13_long_run", "t30_256x256_worst", format_cases(long_cases))

    rng_ex = random.Random(14141)
    ext_cases = [rand_case(rng_ex, 256, 256, 50, "tight") for _ in range(30)]
    suite.add("14_extreme", "t30_256x256_tight_d", format_cases(ext_cases))

    env_text = (
        "0002\r\n"
        "004\t003\t0002  \r\n"
        "1110\r\n"
        "0111\t\r\n"
        "1111\r\n"
        "  04   03   100000\r\n"
        "1110\r\n"
        "0111\r\n"
        "1111"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof", env_text, raw=True, expected=oracle(env_text))

    am1_256 = all_minus_one(256)
    lt_256 = lower_tri(256)
    suite.add("16_recursion", "leave_one_out_and_chain_256", format_cases([
        (256, 256, 8, am1_256),
        (256, 256, 100000, lt_256),
    ]))

    rng_mem = random.Random(17171)
    mem_cases = []
    for idx in range(30):
        kind = idx % 5
        if kind == 0:
            mem_cases.append(rand_case(rng_mem, 256, 256, 50, "loose"))
        elif kind == 1:
            mem_cases.append(rand_case(rng_mem, 256, 256, 85, "loose"))
        elif kind == 2:
            r = low_rank_rows(rng_mem, 256, 256, 10)
            mem_cases.append((256, 256, 100000, r))
        elif kind == 3:
            r = perturbed_rows(rng_mem, 256, 256, 8, 4)
            mem_cases.append((256, 256, 100000, r))
        else:
            mem_cases.append(rand_case(rng_mem, 256, 256, 25, "tight"))
    suite.add("17_memory", "mixed_t30_256x256", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "All matrix bits, signal ids, gate depths, and counts are exact integers over GF(2) with no floating-point arithmetic.",
    )

    col_rows = []
    base_pat = (1 << 256) - 1
    for i in range(128):
        col_rows.append(base_pat ^ (1 << i) if i < 64 else (base_pat ^ (1 << (i - 64))))
    for i in range(128):
        col_rows.append((1 << ((i % 8) + 2)) - 1)
    suite.add("19_collision", "heavy_duplicates_and_prefixes", format_cases([(256, 256, 9, col_rows)]))

    rng_ht = random.Random(20202)
    suite.add("20_heuristic_trap", "all_minus_one_256", format_cases([(256, 256, 8, am1_256), (256, 256, 9, am1_256), (256, 256, 100000, am1_256)]))
    suite.add("20_heuristic_trap", "low_rank_6_256", format_cases([(256, 256, 100000, low_rank_rows(rng_ht, 256, 256, 6))]))
    suite.add("20_heuristic_trap", "lower_tri_256", format_cases([(256, 256, 8, lt_256), (256, 256, 100000, lt_256)]))
    suite.add("20_heuristic_trap", "perturbed_256", format_cases([(256, 256, 100000, perturbed_rows(rng_ht, 256, 256, 4, 2))]))
    suite.add("20_heuristic_trap", "dense_95pct_128", format_cases([rand_case(rng_ht, 128, 128, 95, "loose"), rand_case(rng_ht, 128, 128, 95, "near")]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}, total={report['total_input_bytes'] + report['total_output_bytes']}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Level-2 suite generator and verifier for SPOJ XORDEPTH")
    parser.add_argument("--verify-dir", metavar="BIN")
    parser.add_argument("--verify-pair", nargs=2, metavar=("INP", "OUT"))
    args = parser.parse_args()
    if args.verify_pair:
        inp_text = Path(args.verify_pair[0]).read_text(encoding="utf-8")
        out_text = Path(args.verify_pair[1]).read_text(encoding="utf-8")
        sc, ks, bs = verify_certificate(inp_text, out_text)
        print(f"OK k={ks}/{bs} score={sc:.2f}")
        return 0
    if args.verify_dir:
        verify_directory(args.verify_dir)
        return 0
    build_suite()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
