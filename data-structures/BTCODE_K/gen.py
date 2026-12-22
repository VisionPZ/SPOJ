#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path("/home/pingz/Code/SPOJ/skills/spoj/tools")))
from spoj_hardcases import Suite


def parse_case(text):
    tokens = text.split()
    n = int(tokens[0])
    q = int(tokens[1])
    arr = [int(tokens[2 + i]) for i in range(n)]
    ops = []
    pos = 2 + n
    for _ in range(q):
        v = int(tokens[pos])
        i = int(tokens[pos + 1])
        j = int(tokens[pos + 2])
        pos += 3
        ops.append((v, i, j))
    return n, arr, ops


def brute_oracle(n, arr, ops):
    a = list(arr)
    out = []
    for v, l, r in ops:
        if v == 0:
            inc = True
            dec = True
            for k in range(l, r):
                if a[k] > a[k + 1]:
                    inc = False
                if a[k] < a[k + 1]:
                    dec = False
                if not inc and not dec:
                    break
            out.append(str((1 if inc else 0) + (2 if dec else 0)))
        else:
            for k in range(l, r + 1):
                a[k] = v - a[k]
    return "\n".join(out) + ("\n" if out else "")


def sqrt_oracle(n, arr, ops):
    bs = max(1, int(math.isqrt(n)))
    nb = (n + bs - 1) // bs
    a = list(arr)
    b_flip = [0] * nb
    b_off = [0] * nb
    b_mask = [3] * nb
    b_first = [0] * nb
    b_last = [0] * nb

    def push(b):
        flip = b_flip[b]
        off = b_off[b]
        if flip:
            lo = b * bs
            hi = min(n, lo + bs)
            for k in range(lo, hi):
                a[k] = off - a[k]
            b_flip[b] = 0
            b_off[b] = 0
        elif off:
            lo = b * bs
            hi = min(n, lo + bs)
            for k in range(lo, hi):
                a[k] += off
            b_off[b] = 0

    def rebuild(b):
        lo = b * bs
        hi = min(n, lo + bs)
        m = 3
        prev = a[lo]
        for k in range(lo + 1, hi):
            cur = a[k]
            if prev > cur:
                m &= 2
                if m == 0:
                    break
            elif prev < cur:
                m &= 1
                if m == 0:
                    break
            prev = cur
        b_mask[b] = m
        b_first[b] = a[lo]
        b_last[b] = a[hi - 1]

    for b in range(nb):
        rebuild(b)

    out = []
    append = out.append
    for v, l, r in ops:
        if v == 0:
            if l == r:
                append("3")
                continue
            bl = l // bs
            br = r // bs
            m = 3
            if bl == br:
                flip = b_flip[bl]
                off = b_off[bl]
                if flip:
                    prev = off - a[l]
                    for k in range(l + 1, r + 1):
                        cur = off - a[k]
                        if prev > cur:
                            m &= 2
                            if m == 0:
                                break
                        elif prev < cur:
                            m &= 1
                            if m == 0:
                                break
                        prev = cur
                else:
                    prev = a[l] + off
                    for k in range(l + 1, r + 1):
                        cur = a[k] + off
                        if prev > cur:
                            m &= 2
                            if m == 0:
                                break
                        elif prev < cur:
                            m &= 1
                            if m == 0:
                                break
                        prev = cur
            else:
                flip = b_flip[bl]
                off = b_off[bl]
                end_l = (bl + 1) * bs
                if flip:
                    prev = off - a[l]
                    for k in range(l + 1, end_l):
                        cur = off - a[k]
                        if prev > cur:
                            m &= 2
                            if m == 0:
                                break
                        elif prev < cur:
                            m &= 1
                            if m == 0:
                                break
                        prev = cur
                else:
                    prev = a[l] + off
                    for k in range(l + 1, end_l):
                        cur = a[k] + off
                        if prev > cur:
                            m &= 2
                            if m == 0:
                                break
                        elif prev < cur:
                            m &= 1
                            if m == 0:
                                break
                        prev = cur
                if m:
                    for b in range(bl + 1, br):
                        fb = b_first[b]
                        if prev > fb:
                            m &= 2
                        elif prev < fb:
                            m &= 1
                        m &= b_mask[b]
                        if m == 0:
                            break
                        prev = b_last[b]
                if m:
                    flip = b_flip[br]
                    off = b_off[br]
                    start_r = br * bs
                    if flip:
                        for k in range(start_r, r + 1):
                            cur = off - a[k]
                            if prev > cur:
                                m &= 2
                                if m == 0:
                                    break
                            elif prev < cur:
                                m &= 1
                                if m == 0:
                                    break
                            prev = cur
                    else:
                        for k in range(start_r, r + 1):
                            cur = a[k] + off
                            if prev > cur:
                                m &= 2
                                if m == 0:
                                    break
                            elif prev < cur:
                                m &= 1
                                if m == 0:
                                    break
                            prev = cur
            append(str(m))
        else:
            bl = l // bs
            br = r // bs
            if bl == br:
                push(bl)
                for k in range(l, r + 1):
                    a[k] = v - a[k]
                rebuild(bl)
            else:
                push(bl)
                end_l = (bl + 1) * bs
                for k in range(l, end_l):
                    a[k] = v - a[k]
                rebuild(bl)
                for b in range(bl + 1, br):
                    b_flip[b] ^= 1
                    b_off[b] = v - b_off[b]
                    mb = b_mask[b]
                    b_mask[b] = ((mb & 1) << 1) | ((mb & 2) >> 1)
                    b_first[b] = v - b_first[b]
                    b_last[b] = v - b_last[b]
                push(br)
                start_r = br * bs
                for k in range(start_r, r + 1):
                    a[k] = v - a[k]
                rebuild(br)
    return "\n".join(out) + ("\n" if out else "")


def oracle(text):
    n, arr, ops = parse_case(text)
    if n * len(ops) <= 2000000:
        return brute_oracle(n, arr, ops)
    return sqrt_oracle(n, arr, ops)


def format_case(arr, ops):
    lines = [f"{len(arr)} {len(ops)}", " ".join(map(str, arr))]
    lines.extend(f"{v} {l} {r}" for v, l, r in ops)
    return "\n".join(lines) + "\n"


def self_check():
    sample = "4 5\n3 -2 -5 1\n1 1 3\n0 0 3\n0 0 2\n0 2 3\n0 0 1\n"
    assert oracle(sample) == "0\n1\n2\n3\n"
    n, arr, ops = parse_case(sample)
    assert sqrt_oracle(n, arr, ops) == brute_oracle(n, arr, ops)
    rng = random.Random(20261222)
    for trial in range(25):
        sz = rng.randint(1, 60)
        qc = rng.randint(1, 80)
        data = [rng.randint(-5000, 5000) for _ in range(sz)]
        cmds = []
        for _ in range(qc):
            l = rng.randint(0, sz - 1)
            r = rng.randint(l, sz - 1)
            v = 0 if rng.random() < 0.5 else rng.choice([-5000, -1, 1, 5000, rng.randint(-5000, 5000)])
            if v == 0 and rng.random() < 0.25:
                v = 1
            cmds.append((v, l, r))
        assert sqrt_oracle(sz, data, cmds) == brute_oracle(sz, data, cmds)


def main():
    self_check()
    root = Path(__file__).resolve().parent
    suite = Suite(
        "BTCODE_K",
        oracle,
        root,
        min_random_seeds=32,
        level=2,
        max_input_bytes=2400014,
        max_output_bytes=200000,
    )

    suite.sample(
        "4 5\n"
        "3 -2 -5 1\n"
        "1 1 3\n"
        "0 0 3\n"
        "0 0 2\n"
        "0 2 3\n"
        "0 0 1\n"
    )

    suite.add("02_tiny", "n1_q1", format_case([0], [(0, 0, 0)]))
    suite.add("02_tiny", "n1_upd_q", format_case([-5000], [(5000, 0, 0), (0, 0, 0), (-5000, 0, 0), (0, 0, 0)]))
    suite.add("02_tiny", "n2_flip", format_case([1, 2], [(0, 0, 1), (3, 0, 1), (0, 0, 1), (5, 1, 1), (0, 0, 1)]))
    suite.add("02_tiny", "n3_eq", format_case([4, 4, 4], [(0, 0, 2), (8, 0, 0), (0, 0, 2), (9, 2, 2), (0, 0, 2)]))

    suite.add(
        "03_boundary",
        "extremes_v",
        format_case(
            [-5000, -5000, 0, 5000, 5000],
            [
                (0, 0, 4),
                (0, 0, 1),
                (0, 3, 4),
                (-5000, 0, 4),
                (0, 0, 4),
                (5000, 1, 3),
                (0, 0, 4),
                (0, 0, 1),
                (0, 1, 3),
                (0, 3, 4),
                (1, 0, 0),
                (-1, 4, 4),
                (0, 0, 4),
            ],
        ),
    )
    suite.add(
        "03_boundary",
        "off_by_one",
        format_case(
            [10, 20, 30, 40, 50, 60],
            [
                (0, 1, 4),
                (70, 1, 4),
                (0, 0, 5),
                (0, 1, 4),
                (0, 0, 1),
                (0, 4, 5),
                (0, 2, 2),
                (0, 0, 0),
                (0, 5, 5),
            ],
        ),
    )
    suite.add(
        "03_boundary",
        "single_adj",
        format_case(
            [1, 1, 2, 2, 1, 1],
            [
                (0, 0, 1),
                (0, 1, 2),
                (0, 2, 3),
                (0, 3, 4),
                (0, 4, 5),
                (3, 2, 3),
                (0, 0, 5),
                (0, 0, 2),
                (0, 3, 5),
                (0, 1, 4),
            ],
        ),
    )

    suite.add("04_structured", "strict_asc", format_case(list(range(-50, 50)), [(0, 0, 99), (1, 0, 99), (0, 0, 99), (-1, 0, 99), (0, 0, 99)]))
    suite.add("04_structured", "strict_desc", format_case(list(range(50, -50, -1)), [(0, 0, 99), (2, 0, 99), (0, 0, 99), (2, 25, 74), (0, 0, 99), (0, 25, 74)]))
    suite.add("04_structured", "all_equal", format_case([7] * 100, [(0, 0, 99), (14, 10, 89), (0, 0, 99), (15, 50, 99), (0, 0, 99), (0, 50, 99), (0, 0, 49)]))
    suite.add("04_structured", "zigzag", format_case([-5000 if i % 2 == 0 else 5000 for i in range(64)], [(0, 0, 63), (0, 0, 1), (0, 1, 2), (10, 0, 63), (0, 0, 63), (0, 0, 2)]))
    suite.add(
        "04_structured",
        "mountain_valley",
        format_case(
            list(range(0, 40)) + list(range(40, -1, -1)),
            [(0, 0, 80), (0, 0, 40), (0, 40, 80), (80, 40, 80), (0, 0, 80), (0, 39, 41)],
        ),
    )
    suite.add(
        "04_structured",
        "plateaus",
        format_case(
            [i // 5 for i in range(50)],
            [(0, 0, 49), (0, 10, 14), (0, 10, 15), (9, 15, 29), (0, 0, 49), (0, 15, 29), (0, 0, 14), (0, 30, 49)],
        ),
    )

    n_adv = 100000
    arr_adv = list(range(-5000, 5000)) * 10
    ops_adv = []
    for s in range(50000):
        v = 5000 if s % 2 == 0 else -5000
        l = (s * 3) % 40000
        r = n_adv - 1 - ((s * 7) % 40000)
        ops_adv.append((v, l, r))
        ops_adv.append((0, 0 if s % 3 == 0 else l, n_adv - 1 if s % 2 == 0 else r))
    suite.add("05_adversarial", "overlap_flips", format_case(arr_adv, ops_adv))

    arr_eq_adv = [1234] * n_adv
    ops_eq_adv = [
        (0, 0, n_adv - 1),
        (2469, 0, 0),
        (0, 0, n_adv - 1),
        (0, 1, n_adv - 1),
        (2469, 0, 0),
        (0, 0, n_adv - 1),
        (2467, n_adv - 1, n_adv - 1),
        (0, 0, n_adv - 1),
        (0, 0, n_adv - 2),
        (2467, n_adv - 1, n_adv - 1),
        (0, 0, n_adv - 1),
        (5000, 50000, 50000),
        (0, 0, n_adv - 1),
        (0, 0, 49999),
        (0, 50001, n_adv - 1),
        (0, 49999, 50001),
    ]
    suite.add("05_adversarial", "single_defect_big", format_case(arr_eq_adv, ops_eq_adv))

    def make_random_block(rng, _per_seed):
        n = rng.randint(2, 220)
        q = rng.randint(40, 260)
        mode = rng.randint(0, 3)
        if mode == 0:
            arr = [rng.randint(-5000, 5000) for _ in range(n)]
        elif mode == 1:
            arr = sorted(rng.randint(-10, 10) for _ in range(n))
        elif mode == 2:
            arr = [rng.randint(-3, 3) for _ in range(n)]
        else:
            val = rng.randint(-5000, 5000)
            arr = [val] * n
        ops = []
        for _ in range(q):
            l = rng.randint(0, n - 1)
            r = rng.randint(l, n - 1)
            if rng.random() < 0.52:
                ops.append((0, l, r))
            else:
                v = rng.choice([-5000, -1, 1, 5000, rng.randint(-5000, 5000)])
                if v == 0:
                    v = 1
                ops.append((v, l, r))
        return format_case(arr, ops)

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    def make_exhaustive():
        cases = []
        idx = 0
        for a0 in (-1, 0, 1):
            for a1 in (-1, 0, 1):
                for a2 in (-1, 0, 1):
                    ops = [
                        (0, 0, 2),
                        (0, 0, 1),
                        (0, 1, 2),
                        (1, 0, 1),
                        (0, 0, 2),
                        (-1, 1, 2),
                        (0, 0, 2),
                        (0, 0, 0),
                    ]
                    if idx < 12:
                        cases.append((f"tri_{idx:02d}", format_case([a0, a1, a2], ops)))
                    idx += 1
        return cases

    suite.exhaustive_cases(make_exhaustive)

    n_max = 100000
    arr_max = [-5000] * n_max
    ops_max = []
    for s in range(95000):
        l = 10000 + (s % 40000)
        r = 99999 - (s % 10000)
        ops_max.append((-5000, l, r))
    for s in range(5000):
        l = 10000 + (s % 40000)
        r = 99999 - (s % 10000)
        ops_max.append((0, l, r))
    suite.add("08_max_input", "max_bytes", format_case(arr_max, ops_max))

    arr_out = [i % 2 for i in range(n_max)]
    ops_out = []
    for s in range(100000):
        l = s % (n_max - 1)
        r = l + 1 if s % 3 == 0 else n_max - 1
        ops_out.append((0, l, r))
    suite.add("09_max_output", "all_queries", format_case(arr_out, ops_out))

    suite.add(
        "10_format",
        "extra_spaces_blanks",
        "  4   5  \n\n   3   -2  -5   1   \n\n  1   1   3\n0   0   3  \n\n0 0 2\n 0  2  3 \n0 0 1\n\n",
    )

    state_arr = [0, 1, 2, 3, 2, 1, 0, 1, 2, 3]
    state_ops = []
    for k in range(1, 25):
        l = (k * 3) % 7
        r = l + (k % 4)
        state_ops.append((k if k % 2 == 1 else -k, l, r))
        state_ops.append((-k if k % 2 == 1 else k, l, r))
        state_ops.append((0, 0, 9))
        state_ops.append((0, l, r))
    suite.add("11_state", "cancel_and_leak", format_case(state_arr, state_ops))

    num_arr = [-5000, 0, 5000, 5000, 0, -5000]
    num_ops = []
    for s in range(5000):
        num_ops.append((5000 if s % 2 == 0 else -5000, 0, 5))
        if s % 500 == 499:
            num_ops.append((0, 0, 5))
            num_ops.append((0, 0, 2))
            num_ops.append((0, 2, 3))
            num_ops.append((0, 3, 5))
    suite.add("12_numeric", "extreme_offset", format_case(num_arr, num_ops))

    long_arr = [(i % 200) - 100 for i in range(n_max)]
    long_ops = []
    for s in range(50000):
        l = (s * 17) % 50000
        r = l + 40000
        long_ops.append((5000 if s % 2 == 0 else -5000, l, r))
        long_ops.append((0, l, r))
    suite.add("13_long_run", "sustained_mix", format_case(long_arr, long_ops))

    ext_arr = [-5000 if i % 2 == 0 else 5000 for i in range(n_max)]
    ext_ops = []
    for s in range(99000):
        ext_ops.append((5000 if s % 2 == 0 else -5000, 0, n_max - 1))
    for s in range(1000):
        ext_ops.append((0, s % 500, n_max - 1 - (s % 500)))
    suite.add("14_extreme", "max_offset_chain", format_case(ext_arr, ext_ops))

    suite.add(
        "15_envelope",
        "crlf_tabs_zeros",
        "004\t005  \r\n+003\t-002\t-0005\t0001\t\r\n001\t001\t003\r\n000\t000\t003\r\n0\t0\t2\r\n0\t2\t3\r\n0\t0\t1  \r\n",
        raw=True,
        expected="0\n1\n2\n3\n",
    )
    eof_text = "4 5\n3 -2 -5 1\n1 1 3\n0 0 3\n0 0 2\n0 2 3\n0 0 1"
    suite.add("15_envelope", "no_trailing_nl", eof_text, raw=True, expected=oracle(eof_text))

    suite.skip(
        "16_recursion",
        "The statement defines a flat array with independent range updates and queries and no recursive, tree, or chain structure.",
    )

    mem_arr = [(-5000 + (i * 13) % 10001) for i in range(n_max)]
    mem_ops = []
    for s in range(50000):
        idx = (s * 9973) % n_max
        mem_ops.append((1 + (s % 4999), idx, idx))
        mem_ops.append((0, max(0, idx - 10), min(n_max - 1, idx + 10)))
    suite.add("17_memory", "full_tree_touch", format_case(mem_arr, mem_ops))

    prec_arr = [5000, 5000, 5000, 5000]
    prec_ops = []
    for s in range(99990):
        prec_ops.append((5000 if s % 2 == 0 else -5000, 0, 3))
    prec_ops.extend(
        [
            (0, 0, 3),
            (5000, 1, 2),
            (0, 0, 3),
            (0, 1, 2),
            (0, 0, 1),
            (0, 2, 3),
            (-5000, 2, 3),
            (0, 0, 3),
            (0, 0, 2),
            (0, 1, 3),
        ]
    )
    suite.add("18_precision", "long_affine_chain", format_case(prec_arr, prec_ops))

    suite.skip(
        "19_collision",
        "The statement uses dense integer array indices 0..n-1 and integer values in [-5000, 5000] with no string keys or hashing needed.",
    )

    suite.add(
        "20_heuristic_trap",
        "double_flip_shift",
        format_case(
            [1, 2, 3, 4, 5, 6],
            [
                (0, 0, 5),
                (10, 2, 4),
                (20, 2, 4),
                (0, 2, 4),
                (0, 0, 4),
                (0, 2, 5),
                (0, 0, 5),
                (10, 2, 4),
                (0, 0, 5),
                (20, 2, 4),
                (0, 0, 5),
            ],
        ),
    )
    suite.add(
        "20_heuristic_trap",
        "fixed_point_update",
        format_case(
            [1, 5, 5, 5, 9],
            [
                (0, 0, 4),
                (10, 1, 3),
                (0, 0, 4),
                (10, 0, 4),
                (0, 0, 4),
                (10, 2, 2),
                (0, 0, 4),
                (11, 2, 2),
                (0, 0, 4),
                (0, 1, 3),
            ],
        ),
    )

    suite.write()


if __name__ == "__main__":
    main()
