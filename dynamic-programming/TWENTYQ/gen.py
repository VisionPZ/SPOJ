#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_BYTES = 160000
MAX_OUTPUT_BYTES = 3000

SAMPLE_TEXT = """8 1 
11010101 
11 4 
00111001100 
01001101011 
01010000011 
01100110001 
11 16 
01000101111 
01011000000 
01011111001 
01101101001 
01110010111 
01110100111 
10000001010 
10010001000 
10010110100 
10100010100 
10101010110 
10110100010 
11001010011 
11011001001 
11111000111 
11111011101 
11 12 
10000000000 
01000000000 
00100000000 
00010000000 
00001000000 
00000100000 
00000010000 
00000001000 
00000000100 
00000000010 
00000000001 
00000000000
9 32 
001000000 
000100000 
000010000 
000001000 
000000100 
000000010 
000000001
000000000 
011000000 
010100000 
010010000 
010001000 
010000100 
010000010 
010000001 
010000000 
101000000 
100100000 
100010000 
100001000 
100000100 
100000010 
100000001 
100000000 
111000000 
110100000 
110010000 
110001000 
110000100 
110000010 
110000001 
110000000 
0 0
"""


def parse_datasets(text):
    tokens = text.split()
    pos = 0
    datasets = []
    while pos < len(tokens):
        m = int(tokens[pos])
        n = int(tokens[pos + 1])
        pos += 2
        if m == 0 and n == 0:
            break
        objs = tokens[pos:pos + n]
        pos += n
        assert len(objs) == n
        assert 0 < m <= 11
        assert 0 < n <= 128
        assert all(len(s) == m and set(s) <= {"0", "1"} for s in objs)
        assert len(set(objs)) == n
        datasets.append((m, objs))
    return datasets


def solve_subset_dp(m, objs):
    n = len(objs)
    if n <= 1:
        return 0
    if n == 2:
        return 1
    feat_masks = [0] * m
    for idx, s in enumerate(objs):
        bit = 1 << idx
        for f, ch in enumerate(s):
            if ch == "1":
                feat_masks[f] |= bit
    all_mask = (1 << n) - 1
    seen = set()
    kept = []
    for fm in feat_masks:
        if fm == 0 or fm == all_mask:
            continue
        cm = all_mask ^ fm
        canon = fm if fm < cm else cm
        if canon not in seen:
            seen.add(canon)
            kept.append(fm)
    memo = {}

    def dfs(mask):
        cnt = mask.bit_count()
        if cnt <= 1:
            return 0
        if cnt == 2:
            return 1
        cached = memo.get(mask)
        if cached is not None:
            return cached
        lb = (cnt - 1).bit_length()
        cands = []
        for fm in kept:
            one = mask & fm
            if one == 0 or one == mask:
                continue
            oc = one.bit_count()
            zc = cnt - oc
            mx = oc if oc >= zc else zc
            cands.append((mx, mask ^ one, one, zc, oc))
        cands.sort(key=lambda item: item[0])
        best = m + 1
        for mx, zero, one, zc, oc in cands:
            if (mx - 1).bit_length() + 1 >= best:
                break
            if zc >= oc:
                d1 = dfs(zero)
                if d1 + 1 >= best:
                    continue
                d2 = dfs(one)
            else:
                d1 = dfs(one)
                if d1 + 1 >= best:
                    continue
                d2 = dfs(zero)
            cost = 1 + (d1 if d1 >= d2 else d2)
            if cost < best:
                best = cost
                if best == lb:
                    break
        memo[mask] = best
        return best

    return dfs(all_mask)


def solve_ternary_bottom_up(m, objs):
    total = 3 ** m
    pow3 = [3 ** i for i in range(m)]
    counts = [0] * total
    for s in objs:
        state = 0
        for i, ch in enumerate(s):
            state += (2 if ch == "1" else 1) * pow3[i]
        counts[state] = 1
    for i in range(m):
        step = pow3[i]
        block = step * 3
        for base in range(0, total, block):
            for offset in range(step):
                s0 = base + offset
                counts[s0] = counts[s0 + step] + counts[s0 + 2 * step]
    dp = [0] * total
    for state in range(total - 1, -1, -1):
        c = counts[state]
        if c <= 1:
            continue
        best = m + 1
        rem = state
        for i in range(m):
            digit = rem % 3
            rem //= 3
            if digit == 0:
                s1 = state + pow3[i]
                s2 = s1 + pow3[i]
                if counts[s1] > 0 and counts[s2] > 0:
                    d1 = dp[s1]
                    d2 = dp[s2]
                    cost = 1 + (d1 if d1 >= d2 else d2)
                    if cost < best:
                        best = cost
        dp[state] = best
    return dp[0]


def greedy_best_tie(m, objs):
    n = len(objs)
    fm = [0] * m
    for i, s in enumerate(objs):
        for f, ch in enumerate(s):
            if ch == "1":
                fm[f] |= 1 << i
    memo = {}

    def dfs(mask):
        cnt = mask.bit_count()
        if cnt <= 1:
            return 0
        if mask in memo:
            return memo[mask]
        best_max = cnt + 1
        splits = []
        for f in range(m):
            one = mask & fm[f]
            if one == 0 or one == mask:
                continue
            oc = one.bit_count()
            zc = cnt - oc
            mx = oc if oc >= zc else zc
            if mx < best_max:
                best_max = mx
                splits = [(mask ^ one, one)]
            elif mx == best_max:
                splits.append((mask ^ one, one))
        ans = min(1 + max(dfs(z), dfs(o)) for z, o in splits)
        memo[mask] = ans
        return ans

    return dfs((1 << n) - 1)


def oracle(text):
    datasets = parse_datasets(text)
    out_lines = []
    for m, objs in datasets:
        ans = solve_subset_dp(m, objs)
        out_lines.append(str(ans))
    return "\n".join(out_lines) + "\n"


def fmt_dataset(m, objs):
    return f"{m} {len(objs)}\n" + "\n".join(objs) + "\n"


def fmt_case(datasets, tail="0 0\n"):
    return "".join(fmt_dataset(m, objs) for m, objs in datasets) + tail


def make_star(m, center=0):
    objs = [f"{center:0{m}b}"]
    for b in range(m):
        objs.append(f"{center ^ (1 << b):0{m}b}")
    return objs


def make_int_objs(m, vals):
    return [f"{v:0{m}b}" for v in vals]


def make_random_dataset(rng, m=None, n=None, mode=None):
    if m is None:
        m = rng.randint(1, 11)
    cap = min(128, 1 << m)
    if n is None:
        n = rng.randint(1, cap)
    if mode is None:
        mode = rng.choice(["uniform", "skew_low", "skew_high", "low_weight"])
    if mode == "uniform":
        vals = rng.sample(range(1 << m), n)
    elif mode == "skew_low":
        p = rng.uniform(0.12, 0.35)
        s = set()
        tries = 0
        while len(s) < n and tries < 20000:
            v = 0
            for b in range(m):
                if rng.random() < p:
                    v |= 1 << b
            s.add(v)
            tries += 1
        while len(s) < n:
            s.add(rng.randrange(1 << m))
        vals = list(s)
    elif mode == "skew_high":
        p = rng.uniform(0.65, 0.88)
        s = set()
        tries = 0
        while len(s) < n and tries < 20000:
            v = 0
            for b in range(m):
                if rng.random() < p:
                    v |= 1 << b
            s.add(v)
            tries += 1
        while len(s) < n:
            s.add(rng.randrange(1 << m))
        vals = list(s)
    else:
        max_w = min(m, rng.randint(2, 4))
        pool = [v for v in range(1 << m) if v.bit_count() <= max_w]
        if len(pool) >= n:
            vals = rng.sample(pool, n)
        else:
            vals = pool + rng.sample([v for v in range(1 << m) if v.bit_count() > max_w], n - len(pool))
    return (m, make_int_objs(m, vals))


def verify_cross_checks():
    for m, objs in parse_datasets(SAMPLE_TEXT):
        a = solve_subset_dp(m, objs)
        b = solve_ternary_bottom_up(m, objs)
        assert a == b, f"sample mismatch: {a} != {b}"
    sample_expected = [0, 2, 4, 11, 9]
    sample_got = [solve_subset_dp(m, objs) for m, objs in parse_datasets(SAMPLE_TEXT)]
    assert sample_got == sample_expected, f"{sample_got} != {sample_expected}"
    for mask in range(1, 1 << 8):
        objs = [f"{i:03b}" for i in range(8) if (mask >> i) & 1]
        a = solve_subset_dp(3, objs)
        b = solve_ternary_bottom_up(3, objs)
        assert a == b
    rng = random.Random(20261222)
    for _ in range(40):
        m = rng.randint(1, 7)
        n = rng.randint(1, min(64, 1 << m))
        _, objs = make_random_dataset(rng, m=m, n=n)
        assert solve_subset_dp(m, objs) == solve_ternary_bottom_up(m, objs)


def main():
    verify_cross_checks()
    suite = Suite(
        "TWENTYQ",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_TEXT)

    suite.add("02_tiny", "m1_single_zero", fmt_case([(1, ["0"])]))
    suite.add("02_tiny", "m1_single_one", fmt_case([(1, ["1"])]))
    suite.add("02_tiny", "m1_pair", fmt_case([(1, ["0", "1"])]))
    suite.add("02_tiny", "m2_variants", fmt_case([
        (2, ["00"]),
        (2, ["01", "10"]),
        (2, ["00", "01", "10"]),
        (2, ["00", "01", "10", "11"]),
    ]))
    suite.add("02_tiny", "m11_one_two", fmt_case([
        (11, ["0" * 11]),
        (11, ["1" * 11]),
        (11, ["0" * 11, "1" * 11]),
        (11, ["0" * 10 + "0", "0" * 10 + "1"]),
    ]))

    rng_b = random.Random(20260303)
    suite.add("03_boundary", "full_cube_7", fmt_case([(7, make_int_objs(7, list(range(128))))]))
    suite.add("03_boundary", "half_cube_8", fmt_case([(8, make_int_objs(8, [x for x in range(256) if x.bit_count() % 2 == 0]))]))
    suite.add("03_boundary", "n_edges_m11", fmt_case([
        make_random_dataset(rng_b, m=11, n=n, mode="uniform")
        for n in [1, 2, 3, 4, 5, 16, 17, 32, 33, 63, 64, 65, 127, 128]
    ]))

    dup_col_objs = [f"{x:04b}{x:04b}{x ^ 15:04b}"[:11] for x in range(16)]
    const_col_objs = ["010" + f"{x:05b}" + "101" for x in range(32)]
    all_stars = [(m, make_star(m, 0)) for m in range(1, 12)]
    inv_stars = [(m, make_star(m, (1 << m) - 1)) for m in range(1, 12)]
    suite.add("04_structured", "stars_all_m", fmt_case(all_stars))
    suite.add("04_structured", "inv_stars_all_m", fmt_case(inv_stars))
    suite.add("04_structured", "dup_and_const_cols", fmt_case([
        (11, dup_col_objs),
        (11, const_col_objs),
        (11, sorted(dup_col_objs, reverse=True)),
        (11, ["01" * 5 + "0", "10" * 5 + "1", "00" * 5 + "0", "11" * 5 + "1"]),
    ]))

    rng_adv = random.Random(20260505)
    w_le2 = [x for x in range(2048) if x.bit_count() <= 2]
    w_eq3 = [x for x in range(2048) if x.bit_count() == 3]
    w_eq2 = [x for x in range(2048) if x.bit_count() == 2]
    ball_128 = w_le2 + w_eq3[:128 - len(w_le2)]
    antiball_128 = (w_le2 + [x ^ 2047 for x in w_le2])[:128]
    w3_sample = rng_adv.sample(w_eq3, 128)
    w3_all = [x for x in range(2048) if x.bit_count() <= 3]
    wle3_sample = rng_adv.sample(w3_all, 128)
    rest = [x for x in range(2048) if x.bit_count() != 2]
    mixed_w2 = w_eq2 + rng_adv.sample(rest, 128 - len(w_eq2))
    suite.add("05_adversarial", "hamming_ball_128", fmt_case([(11, make_int_objs(11, ball_128))]))
    suite.add("05_adversarial", "ball_antiball_128", fmt_case([(11, make_int_objs(11, antiball_128))]))
    suite.add("05_adversarial", "weight3_128", fmt_case([(11, make_int_objs(11, w3_sample))]))
    suite.add("05_adversarial", "weight_le3_128", fmt_case([(11, make_int_objs(11, wle3_sample))]))
    suite.add("05_adversarial", "w2_plus_rest_128", fmt_case([(11, make_int_objs(11, mixed_w2))]))

    def make_rand_block(rng, _per_seed):
        count = rng.randint(4, 8)
        ds = []
        for idx in range(count):
            if idx == 0:
                ds.append(make_random_dataset(rng, m=11, n=rng.randint(32, 128)))
            else:
                ds.append(make_random_dataset(rng))
        return fmt_case(ds)

    suite.random_cases(make_rand_block, seeds=32, per_seed=6)

    def make_exhaustive():
        chunks = []
        for group in range(4):
            ds = []
            for mask in range(group * 64 + (1 if group == 0 else 0), (group + 1) * 64):
                vals = [i for i in range(8) if (mask >> i) & 1]
                ds.append((3, make_int_objs(3, vals)))
            chunks.append((f"m3_g{group}", fmt_case(ds)))
        return chunks

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20260808)
    max_in_ds = []
    for i in range(104):
        if i % 4 == 0:
            max_in_ds.append(make_random_dataset(rng_max, m=11, n=128, mode="low_weight"))
        elif i % 4 == 1:
            max_in_ds.append(make_random_dataset(rng_max, m=11, n=128, mode="skew_low"))
        elif i % 4 == 2:
            max_in_ds.append(make_random_dataset(rng_max, m=11, n=128, mode="skew_high"))
        else:
            max_in_ds.append(make_random_dataset(rng_max, m=11, n=128, mode="uniform"))
    suite.add("08_max_input", "m11_n128_x104", fmt_case(max_in_ds))

    max_out_ds = [(11, make_star(11, c)) for c in range(1000)]
    suite.add("09_max_output", "stars_x1000", fmt_case(max_out_ds))

    format_text = (
        "\n\n  3   4  \n"
        "  000  \n\n"
        "001 \n"
        "   010\n"
        "100  \n\n"
        "  11  12\n"
        + "\n\n".join(" " + s + "   " for s in make_star(11, 5))
        + "\n\n   0   0   \n\n"
    )
    suite.add("10_format", "blank_lines_spaces", format_text)

    state_ds = [
        (1, ["0"]),
        (11, make_int_objs(11, ball_128)),
        (1, ["0", "1"]),
        (11, dup_col_objs),
        (11, make_star(11, 0)),
        (11, const_col_objs),
        (11, make_star(11, 2047)),
        (7, make_int_objs(7, list(range(128)))),
        (2, ["01", "10", "11"]),
        (11, make_int_objs(11, w3_sample)),
        (11, ["0" * 11]),
    ]
    suite.add("11_state", "mixed_reset", fmt_case(state_ds))

    rng_num = random.Random(20261212)
    num_ds = []
    for n in [1, 2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 32, 33, 62, 63, 64, 65, 66, 126, 127, 128]:
        num_ds.append(make_random_dataset(rng_num, m=11, n=n, mode="uniform"))
    suite.add("12_numeric", "word_and_log_bounds", fmt_case(num_ds))

    long_ds = []
    rng_long = random.Random(20261313)
    for i in range(100):
        if i % 5 == 0:
            long_ds.append((11, make_int_objs(11, ball_128)))
        elif i % 5 == 1:
            long_ds.append((11, make_int_objs(11, antiball_128)))
        elif i % 5 == 2:
            long_ds.append((11, make_int_objs(11, rng_long.sample(w_eq3, 128))))
        elif i % 5 == 3:
            long_ds.append((11, make_int_objs(11, rng_long.sample(w3_all, 128))))
        else:
            long_ds.append(make_random_dataset(rng_long, m=11, n=128, mode="skew_low"))
    suite.add("13_long_run", "hard_m11_n128_x100", fmt_case(long_ds))

    ext_ds = []
    rng_ext = random.Random(20261414)
    for i in range(100):
        shift = rng_ext.randrange(2048)
        base = w_eq3 if i % 2 == 0 else w3_all
        ext_ds.append((11, make_int_objs(11, [x ^ shift for x in rng_ext.sample(base, 128)])))
    suite.add("14_extreme", "shifted_hard_x100", fmt_case(ext_ds))

    env_text = (
        "\r\n011\t004 \r\n"
        "00111001100\t \r\n"
        "01001101011  \r\n"
        "01010000011\r\n"
        "01100110001\r\n"
        "\r\n"
        "0008\t0001\r\n"
        "11010101 \r\n"
        "00\t00 \r\n"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_text, raw=True)

    rec_ds = [(11, make_star(11, c)) for c in range(0, 200, 10)]
    rec_ds.append((11, make_int_objs(11, ball_128)))
    suite.add("16_recursion", "deepest_depth_11", fmt_case(rec_ds))

    mem_ds = []
    rng_mem = random.Random(20261717)
    for _ in range(10):
        mem_ds.append((11, make_int_objs(11, rng_mem.sample(w_eq3, 128))))
    for _ in range(10):
        mem_ds.append(make_random_dataset(rng_mem, m=11, n=128, mode="skew_low"))
    suite.add("17_memory", "max_memo_states", fmt_case(mem_ds))

    suite.skip(
        "18_precision",
        "TWENTYQ computes discrete integer decision-tree depths in 0..11 over binary vectors with no floating-point or multi-digit rounding arithmetic.",
    )

    col_vals = set()
    for center in [0, 1, 2, 4, 2047, 2046]:
        col_vals.add(center)
        for b in range(11):
            col_vals.add(center ^ (1 << b))
    col_list = sorted(col_vals)[:128]
    suite.add("19_collision", "clustered_hamming1", fmt_case([
        (11, make_int_objs(11, col_list)),
        (11, dup_col_objs),
        (11, const_col_objs),
    ]))

    trap1_vals = [6, 23, 9, 5, 3, 7, 10, 31, 14]
    trap1_objs = make_int_objs(5, trap1_vals)
    opt1 = solve_subset_dp(5, trap1_objs)
    grd1 = greedy_best_tie(5, trap1_objs)
    assert grd1 > opt1, f"expected greedy {grd1} > optimal {opt1}"
    assert opt1 == 4 and grd1 == 5

    trap2_objs = make_int_objs(11, [
        0, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512,
        1024 | 1, 1024 | 2, 1024 | 3, 1024 | 4, 1024 | 5, 1024 | 6, 1024 | 7,
    ])
    trap_cases = [(5, trap1_objs)]
    rng_trap = random.Random(20262020)
    extra_traps = 0
    for _ in range(400):
        m_t = 6
        vals_t = rng_trap.sample(range(64), 12)
        objs_t = make_int_objs(m_t, vals_t)
        if greedy_best_tie(m_t, objs_t) > solve_subset_dp(m_t, objs_t):
            trap_cases.append((m_t, objs_t))
            extra_traps += 1
            if extra_traps >= 3:
                break
    trap_cases.append((11, trap2_objs))
    suite.add("20_heuristic_trap", "strict_greedy_traps", fmt_case(trap_cases))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
