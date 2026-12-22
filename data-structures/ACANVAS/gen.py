#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
TOOLS = REPO / "skills" / "spoj" / "tools"
if TOOLS.is_dir():
    sys.path.insert(0, str(TOOLS))
else:
    sys.path.insert(0, str(HERE.parent / "bin"))

from spoj_hardcases import Suite

SAMPLE = """5
4 5 7 8 9
7
33 65 57 64 63 61 49
1
1000000000
3
2 2 3
3
1 3 1
4
2 2 2 2
-1
"""

MAX_INPUT_BYTES = 390000
MAX_OUTPUT_BYTES = 5500


def is_valid_canvas(seq):
    poly = [0] + list(seq) + [0]
    for i in range(1, len(poly) - 1):
        if 2 * poly[i] <= poly[i - 1] + poly[i + 1]:
            return False
    return True


def brute_count(heights):
    n = len(heights)
    if n == 0:
        return 0
    if n == 1:
        return 1
    seen = set(itertools.permutations(heights))
    return sum(1 for perm in seen if is_valid_canvas(perm))


def oracle_case(heights):
    n = len(heights)
    if n == 0:
        return 0
    if n == 1:
        return 1
    s = sorted(heights)
    freq = {}
    for x in s:
        c = freq.get(x, 0) + 1
        if c >= 3:
            return 0
        freq[x] = c

    desc = sorted(freq.items(), key=lambda kv: kv[0], reverse=True)
    peak_val, peak_cnt = desc[0]
    rest = desc[1:]
    if not rest:
        return 1

    all_pairs = all(c == 2 for _, c in rest)
    if all_pairs:
        chain = [0] + [v for v, _ in reversed(rest)] + [peak_val]
        for i in range(1, len(chain) - 1):
            if 2 * chain[i] <= chain[i - 1] + chain[i + 1]:
                return 0
        return 1

    m = len(rest)
    vals = [v for v, _ in rest]
    cnts = [c for _, c in rest]
    NONE = -1

    def ok_floor(prev_v, first_v):
        if prev_v == NONE:
            return True
        if first_v == NONE:
            return True
        return 2 * first_v > prev_v

    def can_put_mid(p2, p1, nxt):
        if p1 == NONE:
            return True
        return 2 * p1 > p2 + nxt

    state = {(NONE, NONE, NONE, NONE): 1}
    for v, c in rest:
        nxt_state = {}
        for (l2, l1, r2, r1), w in state.items():
            if c == 1:
                if can_put_mid(l2, l1, v):
                    nl2 = l1 if l1 != NONE else peak_val
                    k = (nl2, v, r2, r1)
                    nxt_state[k] = nxt_state.get(k, 0) + w
                if can_put_mid(r2, r1, v):
                    nr2 = r1 if r1 != NONE else peak_val
                    k = (l2, l1, nr2, v)
                    nxt_state[k] = nxt_state.get(k, 0) + w
            else:
                if can_put_mid(l2, l1, v) and can_put_mid(r2, r1, v):
                    nl2 = l1 if l1 != NONE else peak_val
                    nr2 = r1 if r1 != NONE else peak_val
                    k = (nl2, v, nr2, v)
                    nxt_state[k] = nxt_state.get(k, 0) + w
        state = nxt_state
        if not state:
            return 0

    ans = 0
    for (l2, l1, r2, r1), w in state.items():
        if ok_floor(l2, l1) and ok_floor(r2, r1):
            ans += w
    return ans


def oracle(text):
    tokens = text.split()
    pos = 0
    out_lines = []
    while pos < len(tokens):
        n = int(tokens[pos])
        pos += 1
        if n < 0:
            break
        heights = [int(tokens[pos + i]) for i in range(n)]
        pos += n
        out_lines.append(str(oracle_case(heights)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_cases(cases):
    lines = []
    for arr in cases:
        lines.append(str(len(arr)))
        lines.append(" ".join(str(x) for x in arr))
    lines.append("-1")
    return "\n".join(lines) + "\n"


def make_block_seq(n=60, bs=3, mult=2.5, top=10**9, start_d=1):
    arr = [top]
    cur = top
    d = start_d
    while len(arr) < n:
        for k in range(bs):
            if len(arr) >= n:
                break
            cur -= d + k
            arr.append(cur)
        d = int(d * mult) + bs
    assert min(arr) >= 1 and max(arr) <= 10**9
    return arr


def make_const_step_blocks(n=60, bs=3, mult=2, top=10**9):
    arr = [top]
    cur = top
    d = 1
    while len(arr) < n:
        for _ in range(bs):
            if len(arr) >= n:
                break
            cur -= d
            arr.append(cur)
        d = d * mult + 1
    assert min(arr) >= 1 and max(arr) <= 10**9
    return arr


def make_quad_top(n=60, scale=1, top=10**9):
    arr = [top - scale * i * i for i in range(n)]
    assert min(arr) >= 1
    return arr


def make_cubic_top(n=60, top=10**9):
    arr = [top - i * i * i for i in range(n)]
    assert min(arr) >= 1
    return arr


def make_tri_top(n=60, top=10**9):
    arr = [top - (i * (i + 1)) // 2 for i in range(n)]
    assert min(arr) >= 1
    return arr


def make_slow_grow(n=60, base_d=1000, top=10**9):
    arr = [top]
    cur = top
    for i in range(n - 1):
        cur -= base_d + i
        arr.append(cur)
    assert min(arr) >= 1
    return arr


def make_noise_seq(n=60, noise=1, top=10**9):
    arr = [top]
    cur = top
    d = 1
    for i in range(n - 1):
        cur -= d
        arr.append(cur)
        d += i + noise
    assert min(arr) >= 1
    return arr


def make_const_d_dec(n=60, start=1000000, d0=10000, drop=1):
    arr = [start]
    d = d0
    for _ in range(n - 1):
        arr.append(arr[-1] + d)
        d = max(1, d - drop)
    assert min(arr) >= 1 and max(arr) <= 10**9
    return arr


def make_random_concave(rng, n, top_min=10**8, top_max=10**9):
    top = rng.randint(top_min, top_max)
    mode = rng.randint(0, 4)
    if mode == 0:
        bs = rng.choice([2, 3, 4])
        mult = rng.uniform(1.5, 2.5 if bs == 3 else 3.0)
        arr = [top]
        cur = top
        d = rng.randint(1, 3)
        while len(arr) < n:
            for k in range(bs):
                if len(arr) >= n:
                    break
                step = d + k
                if cur - step < 1:
                    break
                cur -= step
                arr.append(cur)
            d = int(d * mult) + bs
            if cur - d < 1:
                break
        while len(arr) < n:
            arr.append(max(1, cur - rng.randint(1, 5)))
            cur = arr[-1]
        return arr
    elif mode == 1:
        arr = [top]
        cur = top
        d = rng.randint(1, 50)
        for i in range(n - 1):
            step = d + i * rng.randint(1, 3)
            if cur - step < 1:
                break
            cur -= step
            arr.append(cur)
        while len(arr) < n:
            arr.append(max(1, arr[-1] - 1))
        return arr
    elif mode == 2:
        k = rng.randint(max(1, n // 2), n)
        pool = rng.sample(range(max(1, top - 10000), top + 1), k)
        arr = list(pool)
        while len(arr) < n:
            arr.append(rng.choice(pool))
        rng.shuffle(arr)
        return arr
    elif mode == 3:
        lo = rng.randint(1, max(1, min(100, top)))
        return [rng.randint(lo, min(top, lo + rng.randint(5, 200))) for _ in range(n)]
    else:
        arr = [top]
        cur = top
        d = rng.randint(1, 1000)
        while len(arr) < n:
            cur -= d
            if cur < 1:
                cur = 1
            arr.append(cur)
            if len(arr) < n and rng.random() < 0.25:
                arr.append(cur)
            d = max(1, d + rng.randint(0, max(1, d // 2)))
        return arr[:n]


def self_check():
    assert oracle_case([4, 5, 7, 8, 9]) == 2
    assert oracle_case([33, 65, 57, 64, 63, 61, 49]) == 16
    assert oracle_case([1000000000]) == 1
    assert oracle_case([2, 2, 3]) == 1
    assert oracle_case([1, 3, 1]) == 0
    assert oracle_case([2, 2, 2, 2]) == 0
    rng = random.Random(999111)
    for _ in range(300):
        n = rng.randint(1, 7)
        mx = rng.randint(1, 20)
        arr = [rng.randint(1, mx) for _ in range(n)]
        b = brute_count(arr)
        o = oracle_case(arr)
        assert b == o, f"mismatch {arr}: brute={b} oracle={o}"
    for _ in range(200):
        n = rng.randint(2, 7)
        vals = sorted(rng.sample(range(1, 40), rng.randint(1, n)))
        arr = [rng.choice(vals) for _ in range(n)]
        b = brute_count(arr)
        o = oracle_case(arr)
        assert b == o, f"dup mismatch {arr}: brute={b} oracle={o}"


def build_suite():
    self_check()
    suite = Suite(
        "ACANVAS",
        oracle,
        HERE,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE)

    suite.add("02_tiny", "basic", format_cases([
        [1],
        [2],
        [1, 1],
        [1, 2],
        [2, 1],
        [2, 3],
        [1, 1, 1],
        [1, 2, 3],
        [2, 2, 3],
        [2, 3, 3],
        [3, 3, 5, 5],
        [2, 2, 5, 5],
        [4, 4, 7, 7, 8],
        [3, 4, 5, 5],
    ]))

    suite.add("03_boundary", "limits", format_cases([
        [1],
        [10**9],
        [1, 1],
        [10**9, 10**9],
        [1, 10**9],
        [500000000, 10**9],
        [500000001, 10**9],
        [499999999, 10**9],
        list(range(1, 61)),
        list(range(10**9 - 59, 10**9 + 1)),
        [10**9 - 59] * 59 + [10**9],
        [1] * 59 + [10**9],
        [10**9] * 60,
        [10**9] * 58 + [10**9 - 1, 10**9 - 2],
    ]))

    suite.add("04_structured", "shapes", format_cases([
        sorted(make_quad_top(60)),
        make_quad_top(60),
        [7] * 60,
        [7] * 2 + [12] * 2 + [16] * 2 + [19] * 2 + [21] * 2 + [22],
        [5] * 2 + [9] * 2 + [12] * 2 + [14] * 2 + [15] * 2 + [15],
        [10, 20, 30, 40, 50, 60],
        [60, 50, 40, 30, 20, 10],
        [1000, 1000, 1800, 2400, 2800, 3000],
        [1000, 1800, 1800, 2400, 2800, 3000],
        [1000, 1800, 2400, 2800, 2800, 3000],
        [1000, 1800, 2400, 2800, 3000, 3000],
        [1, 100, 2, 99, 3, 98, 4, 97],
        [100, 1, 100, 1, 100],
        make_tri_top(60),
        list(reversed(make_tri_top(60))),
        [10**9 - 2 * i * i for i in range(60)],
    ]))

    adv_cases = [
        make_block_seq(60, bs=3, mult=2.5),
        make_block_seq(60, bs=3, mult=2.2),
        make_block_seq(60, bs=4, mult=2.5),
        make_block_seq(60, bs=4, mult=3.0),
        make_block_seq(60, bs=4, mult=3.5),
        make_block_seq(60, bs=3, mult=2.5, top=10**9 - 1000),
        make_block_seq(59, bs=3, mult=2.5),
        make_block_seq(58, bs=3, mult=2.5),
        make_const_step_blocks(60, bs=3, mult=2),
        make_quad_top(60, scale=1),
        make_quad_top(60, scale=10),
        make_quad_top(60, scale=1000),
        make_cubic_top(60),
        make_tri_top(60),
        make_slow_grow(60, base_d=1000),
        make_slow_grow(60, base_d=50000),
        make_noise_seq(60, noise=1),
        make_noise_seq(60, noise=2),
        make_noise_seq(60, noise=5),
        make_noise_seq(60, noise=10),
        make_const_d_dec(60, start=1000000, d0=10000, drop=1),
        make_const_d_dec(60, start=10000000, d0=100000, drop=1),
        make_const_d_dec(60, start=1000000, d0=10000, drop=100),
        [10**9] + make_block_seq(59, bs=3, mult=2.5, top=10**9),
    ]
    suite.add("05_adversarial", "block_huge", format_cases(adv_cases[:9]))
    suite.add("05_adversarial", "concave_poly", format_cases(adv_cases[9:16]))
    suite.add("05_adversarial", "noise_const", format_cases(adv_cases[16:]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            if idx < 10:
                n = rng.randint(1, 8)
                arr = [rng.randint(1, rng.randint(2, 30)) for _ in range(n)]
            elif idx < 22:
                n = rng.randint(5, 30)
                arr = make_random_concave(rng, n, top_min=50, top_max=10**6)
            else:
                n = rng.randint(30, 60)
                arr = make_random_concave(rng, n, top_min=10**7, top_max=10**9)
            rng.shuffle(arr)
            cases.append(arr)
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=40, per_seed=30)

    for n in range(1, 5):
        ex_cases = []
        for combo in itertools.combinations_with_replacement(range(1, 5), n):
            arr = list(combo)
            assert brute_count(arr) == oracle_case(arr)
            ex_cases.append(arr)
        suite.add("07_exhaustive", f"n{n}_h1_to_4", format_cases(ex_cases))

    max_in_cases = []
    rng_in = random.Random(20260808)
    for i in range(600):
        base = 10**9 - (i % 50) * 100
        if i % 3 == 0:
            arr = make_quad_top(60, scale=1, top=base)
        elif i % 3 == 1:
            arr = make_block_seq(60, bs=3, mult=2.5, top=base)
        else:
            arr = [base - j * (j + 1) // 2 for j in range(60)]
        rng_in.shuffle(arr)
        max_in_cases.append(arr)
    suite.add("08_max_input", "600_x_n60_10digits", format_cases(max_in_cases))

    max_out_cases = []
    for i in range(500):
        top = 10**9 - i * 37
        arr = make_block_seq(60, bs=3, mult=2.5, top=top)
        if i % 2 == 1:
            arr.reverse()
        max_out_cases.append(arr)
    suite.add("09_max_output", "500_x_huge_answers", format_cases(max_out_cases))

    fmt_text = (
        "\n\n  5  \n   4    5\t7   8  9  \n\n"
        "7\n33 65 57\n64 63 61 49\n\n"
        "   3\n\t2\t2\t3\n"
        "  1  \n  1000000000  \n\n"
        "  -1  \n\n"
    )
    suite.add("10_format", "whitespace_layout", fmt_text, raw=True)

    state_cases = []
    for _ in range(10):
        state_cases.extend([
            [1],
            [2, 2, 2, 2],
            [2, 2, 3],
            make_block_seq(60, bs=3, mult=2.5),
            [10**9] * 60,
            make_quad_top(60),
            [3, 3, 5, 5],
            [4, 5, 7, 8, 9],
            make_const_step_blocks(60, bs=3, mult=2),
            [1, 3, 1],
            [33, 65, 57, 64, 63, 61, 49],
            make_tri_top(60),
        ])
    suite.add("11_state", "repeated_mixed", format_cases(state_cases))

    suite.add("12_numeric", "collinear_1e9", format_cases([
        [10**9],
        [10**9, 10**9],
        [10**9, 10**9, 10**9],
        [500000000, 10**9],
        [500000001, 10**9],
        [499999999, 10**9],
        [999999999, 10**9],
        [999999998, 999999999, 10**9],
        [999999997, 999999999, 10**9],
        [999999996, 999999999, 10**9],
        [666666666, 999999999, 10**9],
        [666666667, 999999999, 10**9],
        [750000000, 10**9, 10**9],
    ]))
    suite.add("12_numeric", "over_32bit", format_cases([
        make_block_seq(60, bs=3, mult=2.5),
        make_block_seq(60, bs=3, mult=2.5, top=10**9 - 1),
        make_block_seq(60, bs=3, mult=2.5, top=10**9 - 123456),
        make_const_step_blocks(60, bs=3, mult=2),
    ]))

    long_cases = []
    rng_long = random.Random(20261313)
    for i in range(600):
        kind = i % 6
        top = 10**9 - rng_long.randint(0, 100000)
        if kind == 0:
            arr = make_block_seq(60, bs=3, mult=2.5, top=top)
        elif kind == 1:
            arr = make_quad_top(60, scale=1, top=top)
        elif kind == 2:
            arr = make_tri_top(60, top=top)
        elif kind == 3:
            arr = make_noise_seq(60, noise=(i % 10) + 1, top=top)
        elif kind == 4:
            arr = make_slow_grow(60, base_d=1000 + (i % 50) * 10, top=top)
        else:
            arr = make_const_d_dec(60, start=1000000 + i * 100, d0=10000, drop=1)
        long_cases.append(arr)
    suite.add("13_long_run", "600_x_n60_varied", format_cases(long_cases))

    extreme_cases = []
    for i in range(400):
        top = 10**9 - i * 19
        if i % 4 == 0:
            arr = make_block_seq(60, bs=3, mult=2.5, top=top)
        elif i % 4 == 1:
            arr = make_block_seq(60, bs=3, mult=2.5, top=top)
            arr[0] = top
            arr[1] = top
        elif i % 4 == 2:
            arr = [top - 59 + j for j in range(60)]
        else:
            arr = make_block_seq(60, bs=4, mult=3.5, top=top)
        extreme_cases.append(arr)
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_cases))

    env_text = (
        "0005\r\n00004\t0005 0007\t0008  0009  \r\n"
        "\r\n"
        "00003\r\n002 002 003\r\n"
        "0001\r\n1000000000\r\n"
        "0002\r\n0000000002 0000000002\r\n"
        "-1"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_eof", env_text, raw=True)

    suite.skip(
        "16_recursion",
        "heights form a flat list of at most 60 integers with no recursive or nested structure",
    )
    suite.skip(
        "17_memory",
        "each test case has at most 60 scalar heights so per-case state is strictly constant-bounded",
    )

    suite.add("18_precision", "exact_collinearity", format_cases([
        [999999997, 999999998, 999999999],
        [999999996, 999999998, 999999999],
        [500000000, 10**9],
        [500000001, 10**9],
        [499999999, 10**9],
        [1, 500000000, 10**9],
        [1, 500000001, 10**9],
        [500000000, 500000000, 10**9],
        [500000001, 500000001, 10**9],
        [333333334, 666666667, 10**9],
        [333333333, 666666667, 10**9],
        [2, 4, 6, 8, 10],
        [4, 6, 8, 9, 10],
        [5, 7, 8, 9],
        [10**9 - 10, 10**9 - 6, 10**9 - 3, 10**9 - 1, 10**9],
        [10**9 - 10, 10**9 - 6, 10**9 - 3, 10**9 - 2, 10**9],
    ]))

    suite.skip(
        "19_collision",
        "input holds at most 60 integers that are sorted directly with no hashing or key bucketing",
    )

    suite.add("20_heuristic_trap", "naive_traps", format_cases([
        [2, 2],
        [2, 2, 3],
        [1, 3, 1],
        [2, 2, 2, 2],
        [3, 3, 5, 5],
        [2, 2, 5, 5],
        [4, 4, 7, 7, 8],
        [4, 4, 7, 7, 8, 8],
        [3, 4, 5, 5],
        [4, 5, 6, 7],
        [5, 8, 9, 7, 4],
        [2, 4, 5],
        [3, 5, 6],
        [1, 2, 3, 4, 5],
        [5, 5, 6, 6, 7],
        [6, 6, 8, 8, 9, 10],
        [500000000, 10**9],
        [500000001, 10**9],
        [10**9, 10**9],
        [10**9, 10**9, 10**9],
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
