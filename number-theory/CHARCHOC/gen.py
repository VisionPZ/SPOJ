#!/usr/bin/env python3
import bisect
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MASK64 = (1 << 64) - 1
MAX_S = 100_000_000

_SPECIAL_CACHE = {}


def is_prime_trial(value):
    if value < 2:
        return False
    if value == 2:
        return True
    if value % 2 == 0:
        return False
    limit = math.isqrt(value)
    factor = 3
    while factor <= limit:
        if value % factor == 0:
            return False
        factor += 2
    return True


def is_kuddus_by_definition(value):
    if not is_prime_trial(value):
        return False
    limit = math.isqrt(value)
    for first in range(1, limit + 1):
        rem = value - first * first
        if rem <= first * first:
            break
        second = math.isqrt(rem)
        if second * second == rem and second > first:
            return True
    return False


def make_new_array(arr, depth):
    if depth == 1:
        return arr
    prev = make_new_array(arr, depth - 1)
    size = len(prev)
    out = []
    for val in prev:
        if 1 <= val <= size:
            out.append(prev[val - 1])
        else:
            break
    return out


def ensure_specials(limit):
    if limit <= 0:
        return
    cached = _SPECIAL_CACHE.get("limit", 0)
    if cached >= limit:
        return
    target = max(limit, 1000)
    if limit > 1_000_000:
        target = MAX_S
    if cached >= target:
        return
    half = target // 2
    sieve = bytearray(b"\x01") * (half + 1)
    sieve[0] = 0
    root = math.isqrt(target)
    for i in range(3, root + 1, 2):
        if sieve[i >> 1]:
            start = (i * i) >> 1
            sieve[start::i] = bytearray(len(range(start, half + 1, i)))
    layer1 = [5 + 4 * idx for idx, flag in enumerate(sieve[2::2]) if flag]
    layer2 = make_new_array(layer1, 2)
    layer3 = make_new_array(layer1, 3)
    gaps1 = [p - q - 1 for q, p in zip([0] + layer1[:-1], layer1)]
    _SPECIAL_CACHE["limit"] = target
    _SPECIAL_CACHE[1] = layer1
    _SPECIAL_CACHE[2] = layer2
    _SPECIAL_CACHE[3] = layer3
    _SPECIAL_CACHE["gaps1"] = gaps1


def get_special(depth, step_limit):
    if depth >= 4:
        return []
    ensure_specials(step_limit)
    return _SPECIAL_CACHE[depth]


def build_homogeneous_matrix(box_count, ops):
    dim = box_count + 1
    mat = [[1 if r == c else 0 for c in range(dim)] for r in range(dim)]
    for op in ops:
        kind = op[0]
        row = op[1] - 1
        if kind == 1:
            mat[row][box_count] = (mat[row][box_count] + op[2]) & MASK64
        elif kind == 2:
            factor = op[2]
            mat[row] = [(val * factor) & MASK64 for val in mat[row]]
        elif kind == 3:
            other = op[2] - 1
            if row != other:
                mat[row], mat[other] = mat[other], mat[row]
        elif kind == 4:
            mat[row] = [0] * dim
    return mat


def mat_mul(left, right):
    dim = len(left)
    out = [[0] * dim for _ in range(dim)]
    mask = MASK64
    for r in range(dim):
        lrow = left[r]
        orow = out[r]
        for k in range(dim):
            coeff = lrow[k]
            if coeff == 0:
                continue
            rrow = right[k]
            for c in range(dim):
                orow[c] = (orow[c] + coeff * rrow[c]) & mask
    return out


def mat_vec_mul(mat, vec):
    dim = len(mat)
    mask = MASK64
    out = [0] * dim
    for r in range(dim):
        row = mat[r]
        total = 0
        for c in range(dim):
            total = (total + row[c] * vec[c]) & mask
        out[r] = total
    return out


def mat_pow_homogeneous(base, exp):
    dim = len(base)
    res = [[1 if r == c else 0 for c in range(dim)] for r in range(dim)]
    cur = base
    while exp > 0:
        if exp & 1:
            res = mat_mul(cur, res)
        exp >>= 1
        if exp > 0:
            cur = mat_mul(cur, cur)
    return res


def simulate_brute(box_count, depth, ord_ops, spec_ops, steps):
    k_small = [v for v in range(2, steps + 1) if is_kuddus_by_definition(v)]
    special_set = set(make_new_array(k_small, depth)) if depth <= 3 else set()
    boxes = [0] * box_count
    for step in range(1, steps + 1):
        ops = spec_ops if step in special_set else ord_ops
        for op in ops:
            kind = op[0]
            a = op[1] - 1
            if kind == 1:
                boxes[a] = (boxes[a] + op[2]) & MASK64
            elif kind == 2:
                boxes[a] = (boxes[a] * op[2]) & MASK64
            elif kind == 3:
                b = op[2] - 1
                boxes[a], boxes[b] = boxes[b], boxes[a]
            elif kind == 4:
                boxes[a] = 0
    return sum(boxes) & MASK64


def mul_affine2(second, first):
    mask = MASK64
    return (
        (second[0] * first[0] + second[1] * first[3]) & mask,
        (second[0] * first[1] + second[1] * first[4]) & mask,
        (second[0] * first[2] + second[1] * first[5] + second[2]) & mask,
        (second[3] * first[0] + second[4] * first[3]) & mask,
        (second[3] * first[1] + second[4] * first[4]) & mask,
        (second[3] * first[2] + second[4] * first[5] + second[5]) & mask,
    )


def solve_case_d1_n2(ord_mat, spec_mat, steps):
    ensure_specials(steps)
    layer1 = _SPECIAL_CACHE[1]
    gaps1 = _SPECIAL_CACHE["gaps1"]
    count = bisect.bisect_right(layer1, steps)
    ord_a = (ord_mat[0][0], ord_mat[0][1], ord_mat[0][2],
             ord_mat[1][0], ord_mat[1][1], ord_mat[1][2])
    spec_b = (spec_mat[0][0], spec_mat[0][1], spec_mat[0][2],
              spec_mat[1][0], spec_mat[1][1], spec_mat[1][2])
    if count == 0:
        pow_a = mat_pow_homogeneous(ord_mat, steps)
        return (pow_a[0][2] + pow_a[1][2]) & MASK64
    max_gap = max(gaps1[:count])
    pows = [(1, 0, 0, 0, 1, 0)]
    for _ in range(max_gap):
        pows.append(mul_affine2(ord_a, pows[-1]))
    fused = [mul_affine2(spec_b, p) for p in pows]
    v0 = 0
    v1 = 0
    mask = MASK64
    for g in gaps1[:count]:
        m0, m1, m2, m3, m4, m5 = fused[g]
        nv0 = (m0 * v0 + m1 * v1 + m2) & mask
        nv1 = (m3 * v0 + m4 * v1 + m5) & mask
        v0 = nv0
        v1 = nv1
    tail = steps - layer1[count - 1]
    if tail > 0:
        if tail < len(pows):
            m0, m1, m2, m3, m4, m5 = pows[tail]
            nv0 = (m0 * v0 + m1 * v1 + m2) & mask
            nv1 = (m3 * v0 + m4 * v1 + m5) & mask
            v0, v1 = nv0, nv1
        else:
            pow_t = mat_pow_homogeneous(ord_mat, tail)
            nv0 = (pow_t[0][0] * v0 + pow_t[0][1] * v1 + pow_t[0][2]) & mask
            nv1 = (pow_t[1][0] * v0 + pow_t[1][1] * v1 + pow_t[1][2]) & mask
            v0, v1 = nv0, nv1
    return (v0 + v1) & mask


def solve_case_oracle(box_count, depth, ord_ops, spec_ops, steps):
    ord_mat = build_homogeneous_matrix(box_count, ord_ops)
    spec_mat = build_homogeneous_matrix(box_count, spec_ops)
    if depth == 1 and box_count == 2 and steps > 2000:
        return solve_case_d1_n2(ord_mat, spec_mat, steps)
    special = get_special(depth, steps)
    count = bisect.bisect_right(special, steps)
    if count == 0:
        pow_m = mat_pow_homogeneous(ord_mat, steps)
        return sum(pow_m[r][box_count] for r in range(box_count)) & MASK64
    max_gap = 0
    prev = 0
    for idx in range(count):
        gap = special[idx] - prev - 1
        if gap > max_gap:
            max_gap = gap
        prev = special[idx]
    if steps - prev > max_gap:
        max_gap = steps - prev
    bit_pows = [ord_mat]
    span = 1
    while span <= max_gap // 2:
        bit_pows.append(mat_mul(bit_pows[-1], bit_pows[-1]))
        span <<= 1
    vec = [0] * box_count + [1]
    prev = 0
    for idx in range(count):
        cur = special[idx]
        gap = cur - prev - 1
        bit = 0
        while gap > 0:
            if gap & 1:
                vec = mat_vec_mul(bit_pows[bit], vec)
            gap >>= 1
            bit += 1
        vec = mat_vec_mul(spec_mat, vec)
        prev = cur
    tail = steps - prev
    bit = 0
    while tail > 0:
        if tail & 1:
            vec = mat_vec_mul(bit_pows[bit], vec)
        tail >>= 1
        bit += 1
    return sum(vec[:box_count]) & MASK64


def parse_input(text):
    tokens = text.split()
    cases = []
    idx = 0
    total = len(tokens)
    while idx < total:
        n = int(tokens[idx])
        d = int(tokens[idx + 1])
        idx += 2
        op1 = int(tokens[idx])
        idx += 1
        ord_ops = []
        for _ in range(op1):
            kind = int(tokens[idx])
            a = int(tokens[idx + 1])
            idx += 2
            if kind <= 3:
                b = int(tokens[idx])
                idx += 1
                ord_ops.append((kind, a, b))
            else:
                ord_ops.append((kind, a))
        op2 = int(tokens[idx])
        idx += 1
        spec_ops = []
        for _ in range(op2):
            kind = int(tokens[idx])
            a = int(tokens[idx + 1])
            idx += 2
            if kind <= 3:
                b = int(tokens[idx])
                idx += 1
                spec_ops.append((kind, a, b))
            else:
                spec_ops.append((kind, a))
        s = int(tokens[idx])
        idx += 1
        cases.append((n, d, ord_ops, spec_ops, s))
    return cases


def oracle(text):
    cases = parse_input(text)
    out = [str(solve_case_oracle(*case)) for case in cases]
    return "\n".join(out) + ("\n" if out else "")


def format_case(n, d, ord_ops, spec_ops, s, sep=" ", nl="\n"):
    lines = [f"{n}{sep}{d}", str(len(ord_ops))]
    for op in ord_ops:
        lines.append(sep.join(str(x) for x in op))
    lines.append(str(len(spec_ops)))
    for op in spec_ops:
        lines.append(sep.join(str(x) for x in op))
    lines.append(str(s))
    return nl.join(lines) + nl


def format_cases(cases):
    return "\n".join(format_case(*c).rstrip("\n") for c in cases) + "\n"


def make_mixing_ops(rng, n, count, allow_zero_mul=True):
    ops = []
    for _ in range(count):
        kind = rng.randint(1, 4)
        a = rng.randint(1, n)
        if kind == 1:
            ops.append((1, a, rng.randint(0, 1000)))
        elif kind == 2:
            low = 0 if allow_zero_mul else 1
            ops.append((2, a, rng.randint(low, 1000)))
        elif kind == 3:
            ops.append((3, a, rng.randint(1, n)))
        else:
            ops.append((4, a))
    return ops


def make_dense_nondegenerate_ops(rng, n, count):
    ops = []
    for i in range(n):
        ops.append((1, i + 1, rng.randint(1, 1000)))
    for i in range(n):
        ops.append((2, i + 1, rng.randint(2, 999)))
    while len(ops) < count:
        pick = rng.randint(1, 10)
        a = rng.randint(1, n)
        if pick <= 4:
            ops.append((1, a, rng.randint(1, 1000)))
        elif pick <= 7:
            ops.append((2, a, rng.randint(1, 1000)))
        elif pick <= 9:
            b = rng.randint(1, n)
            if b == a and n >= 2:
                b = (a % n) + 1
            ops.append((3, a, b))
        else:
            ops.append((1, a, rng.randint(1, 1000)))
    return ops[:count]


def make_ten_byte_max_ops(n, count):
    ops = []
    a = min(n, 10) if n >= 10 else n
    for i in range(count):
        if i % 3 == 0:
            ops.append((1, a, 1000))
        elif i % 3 == 1:
            ops.append((2, a, 1000))
        else:
            other = (a % n) + 1
            ops.append((3, a, other if n >= 10 else a))
    return ops


def make_big_output_case(d, s, seed_val):
    n = 2 * d * d
    rng = random.Random(seed_val)
    ord_ops = [(1, i + 1, rng.randint(1, 999)) for i in range(n)]
    ord_ops.extend((2, i + 1, rng.randint(3, 997)) for i in range(n))
    for i in range(n - 1):
        ord_ops.append((3, i + 1, i + 2))
    spec_ops = [(1, i + 1, rng.randint(1, 999)) for i in range(n)]
    spec_ops.extend((2, i + 1, rng.randint(3, 997)) for i in range(n))
    for i in range(n - 1):
        spec_ops.append((3, i + 1, i + 2))
    return (n, d, ord_ops, spec_ops, s)


def find_twenty_digit_case(d, s, base_seed):
    for offset in range(100):
        candidate = make_big_output_case(d, s, base_seed + offset * 37)
        ans = solve_case_oracle(*candidate)
        if ans >= 10**19:
            return candidate
    raise RuntimeError(f"failed to find 20-digit output for d={d}, s={s}")


def verify_oracle_against_brute():
    sample_ord = [(1, 1, 1), (1, 2, 1), (2, 1, 2), (2, 2, 3), (3, 1, 2)]
    sample_spec = [(1, 1, 1), (1, 2, 1), (3, 1, 2)]
    assert simulate_brute(2, 1, sample_ord, sample_spec, 4) == 119
    assert simulate_brute(2, 1, sample_ord, sample_spec, 5) == 121
    assert solve_case_oracle(2, 1, sample_ord, sample_spec, 4) == 119
    assert solve_case_oracle(2, 1, sample_ord, sample_spec, 5) == 121
    assert solve_case_d1_n2(
        build_homogeneous_matrix(2, sample_ord),
        build_homogeneous_matrix(2, sample_spec),
        5,
    ) == 121
    assert make_new_array([2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31], 2)[:3] == [3, 5, 11]
    assert not is_kuddus_by_definition(2)
    assert is_kuddus_by_definition(5)
    assert not is_kuddus_by_definition(7)
    assert is_kuddus_by_definition(13)
    assert is_kuddus_by_definition(17)
    rng = random.Random(42)
    for d in (1, 2, 3):
        n = min(2 * d * d, 6)
        for s in (1, 2, 5, 13, 37, 50, 110):
            ord_ops = make_mixing_ops(rng, n, 12)
            spec_ops = make_mixing_ops(rng, n, 10)
            brute = simulate_brute(n, d, ord_ops, spec_ops, s)
            fast = solve_case_oracle(n, d, ord_ops, spec_ops, s)
            assert brute == fast, f"mismatch d={d} s={s}: {brute} != {fast}"


def main():
    verify_oracle_against_brute()

    sample_text = (
        "2 1\n"
        "5\n"
        "1 1 1\n"
        "1 2 1\n"
        "2 1 2\n"
        "2 2 3\n"
        "3 1 2\n"
        "3\n"
        "1 1 1\n"
        "1 2 1\n"
        "3 1 2\n"
        "4\n"
        "\n"
        "2 1\n"
        "5\n"
        "1 1 1\n"
        "1 2 1\n"
        "2 1 2\n"
        "2 2 3\n"
        "3 1 2\n"
        "3\n"
        "1 1 1\n"
        "1 2 1\n"
        "3 1 2\n"
        "5\n"
    )

    max_input_target = (
        3 * (18024 + 18024 + 20025 + 20025 + 20025) + 14
    )
    max_output_target = 15 * 21

    suite = Suite(
        "CHARCHOC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    suite.sample(sample_text)

    sample_ord = [(1, 1, 1), (1, 2, 1), (2, 1, 2), (2, 2, 3), (3, 1, 2)]
    sample_spec = [(1, 1, 1), (1, 2, 1), (3, 1, 2)]
    suite.add("02_tiny", "zero_ops_s1", format_case(2, 1, [], [], 1))
    suite.add("02_tiny", "s1_single_add", format_case(2, 1, [(1, 1, 7)], [(1, 2, 9)], 1))
    suite.add("02_tiny", "s2_not_kuddus", format_case(2, 1, [(1, 1, 3)], [(1, 1, 100)], 2))
    suite.add("02_tiny", "s3_ordinary", format_case(2, 1, sample_ord, sample_spec, 3))
    suite.add("02_tiny", "s5_first_special", format_case(2, 1, [(1, 1, 1)], [(4, 1)], 5))
    suite.add("02_tiny", "s6_after_special", format_case(2, 1, [(1, 1, 1)], [(4, 1)], 6))
    suite.add("02_tiny", "mul_by_zero", format_case(2, 1, [(1, 1, 5), (2, 1, 0)], [(1, 2, 3)], 10))
    suite.add("02_tiny", "zero_ops_all_d", format_cases([(2 * d * d, d, [], [], MAX_S) for d in range(1, 6)]))

    suite.add("03_boundary", "d1_around_13", format_cases([
        (2, 1, sample_ord, [(4, 1), (1, 2, 99)], s) for s in (12, 13, 14)
    ]))
    suite.add("03_boundary", "d2_around_37", format_cases([
        (8, 2, [(1, 1, 3), (2, 1, 2), (3, 1, 2)], [(4, 1), (1, 8, 50)], s) for s in (36, 37, 38)
    ]))
    suite.add("03_boundary", "d2_around_109", format_cases([
        (8, 2, [(1, 1, 1), (3, 1, 2), (2, 2, 3)], [(1, 8, 77), (4, 2)], s) for s in (108, 109, 110)
    ]))
    suite.add("03_boundary", "d3_around_6229", format_cases([
        (18, 3, [(1, 1, 2), (2, 1, 3), (3, 1, 18)], [(4, 1), (1, 18, 500)], s) for s in (6228, 6229, 6230)
    ]))
    suite.add("03_boundary", "all_d_max_n_max_s", format_cases([
        (2 * d * d, d, [(1, 1, 1000), (2, 1, 3), (3, 1, 2 * d * d)],
         [(1, 2 * d * d, 999), (2, 2 * d * d, 5)], MAX_S)
        for d in range(1, 6)
    ]))
    suite.add("03_boundary", "swap_self_noop", format_case(
        50, 5, [(1, 1, 42), (3, 1, 1), (3, 50, 50)], [], 100
    ))
    suite.add("03_boundary", "zero_b_values", format_case(
        8, 2, [(1, 1, 0), (1, 2, 10), (2, 2, 0), (2, 1, 1)], [(1, 1, 0), (4, 2)], 200
    ))

    suite.add("04_structured", "swap_cycle", format_case(
        18, 3, [(1, 1, 1)] + [(3, i, i + 1) for i in range(1, 18)],
        [(2, 1, 2)], 7000
    ))
    suite.add("04_structured", "add_only_all_d", format_cases([
        (2 * d * d, d, [(1, i + 1, i + 1) for i in range(2 * d * d)],
         [(1, i + 1, 1000 - i) for i in range(2 * d * d)], 10000)
        for d in range(1, 6)
    ]))
    suite.add("04_structured", "mul_from_zero", format_case(
        32, 4, [(2, i + 1, 1000) for i in range(32)], [(2, i + 1, 999) for i in range(32)], MAX_S
    ))
    suite.add("04_structured", "special_clears_all", format_case(
        2, 1, [(1, 1, 5), (1, 2, 7)], [(4, 1), (4, 2)], 200
    ))
    suite.add("04_structured", "ordinary_clears_all", format_case(
        8, 2, [(4, i + 1) for i in range(8)], [(1, i + 1, 100) for i in range(8)], 110
    ))
    suite.add("04_structured", "alternating_add_clear", format_case(
        50, 5, [(1, 1, 100), (4, 1), (1, 50, 33), (2, 50, 7)], [], 5000
    ))
    suite.add("04_structured", "double_swap_identity", format_case(
        18, 3, [(1, 1, 11), (3, 1, 18), (3, 1, 18)], [(3, 2, 17), (3, 17, 2)], 15000
    ))

    rng_adv = random.Random(20261222)
    suite.add("05_adversarial", "d1_last_special_edges", format_cases([
        (2, 1, make_dense_nondegenerate_ops(rng_adv, 2, 20),
         make_dense_nondegenerate_ops(rng_adv, 2, 20), s)
        for s in (99_999_988, 99_999_989, 99_999_990)
    ]))
    suite.add("05_adversarial", "d2_last_special_edges", format_cases([
        (8, 2, make_dense_nondegenerate_ops(rng_adv, 8, 40),
         make_dense_nondegenerate_ops(rng_adv, 8, 40), s)
        for s in (99_998_608, 99_998_609, 99_998_610)
    ]))
    suite.add("05_adversarial", "d3_last_special_edges", format_cases([
        (18, 3, make_dense_nondegenerate_ops(rng_adv, 18, 50),
         make_dense_nondegenerate_ops(rng_adv, 18, 50), s)
        for s in (99_658_812, 99_658_813, 99_658_814)
    ]))
    suite.add("05_adversarial", "d1_d2_d3_dense_full_s", format_cases([
        (2, 1, make_dense_nondegenerate_ops(rng_adv, 2, 1000),
         make_dense_nondegenerate_ops(rng_adv, 2, 1000), MAX_S),
        (8, 2, make_dense_nondegenerate_ops(rng_adv, 8, 1000),
         make_dense_nondegenerate_ops(rng_adv, 8, 1000), MAX_S),
        (18, 3, make_dense_nondegenerate_ops(rng_adv, 18, 1000),
         make_dense_nondegenerate_ops(rng_adv, 18, 1000), MAX_S),
    ]))
    suite.add("05_adversarial", "d2_gap_over_256_and_8192", format_cases([
        (8, 2, make_dense_nondegenerate_ops(rng_adv, 8, 30),
         make_dense_nondegenerate_ops(rng_adv, 8, 30), 20000),
        (8, 2, make_dense_nondegenerate_ops(rng_adv, 8, 30),
         make_dense_nondegenerate_ops(rng_adv, 8, 30), 500000),
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        ops_each = max(1, per_seed // 10)
        for d in range(1, 6):
            n = rng.randint(2, 2 * d * d)
            op1 = rng.randint(0, ops_each)
            op2 = rng.randint(0, ops_each)
            if rng.randint(0, 3) == 0:
                s = rng.randint(1, 200)
            elif rng.randint(0, 2) == 0:
                s = rng.randint(1, 50_000)
            else:
                s = rng.randint(1, 1_000_000)
            cases.append((
                n, d,
                make_mixing_ops(rng, n, op1),
                make_mixing_ops(rng, n, op2),
                s,
            ))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for s in (1, 4, 5, 6, 13):
            for op1_kind in ("add", "mul", "swap", "clear"):
                ord_ops = {
                    "add": [(1, 1, 1), (1, 2, 2)],
                    "mul": [(1, 1, 1), (2, 1, 3)],
                    "swap": [(1, 1, 1), (3, 1, 2)],
                    "clear": [(1, 1, 3), (4, 1)],
                }[op1_kind]
                spec_ops = [(1, 2, 5), (3, 1, 2)]
                items.append((f"s{s}_{op1_kind}", format_case(2, 1, ord_ops, spec_ops, s)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    for d in range(1, 6):
        n = 2 * d * d
        for _ in range(3):
            max_in_cases.append((
                n, d,
                make_ten_byte_max_ops(n, 1000),
                make_ten_byte_max_ops(n, 1000),
                MAX_S,
            ))
    suite.add("08_max_input", "max_15_cases", format_cases(max_in_cases))

    max_out_cases = []
    for d in range(1, 6):
        for rep in range(3):
            max_out_cases.append(find_twenty_digit_case(d, MAX_S, 9000 + d * 1000 + rep * 17))
    suite.add("09_max_output", "fifteen_20digit_outputs", format_cases(max_out_cases))

    format_text = (
        "\n\n   2   1  \r\n"
        "  5 \r\n"
        " 1   1   1 \r\n"
        "1\t2\t1\r\n"
        "  2 1 2  \r\n"
        "2 2 3\r\n"
        "3 1 2\r\n\r\n"
        "3\r\n"
        "1 1 1\r\n1 2 1\r\n3 1 2\r\n"
        "   5   \r\n\n"
    )
    suite.add("10_format", "crlf_spaces_tabs", format_text, raw=True, expected="121\n")

    rep_case = (8, 2, [(1, 1, 3), (2, 1, 5), (3, 1, 2)], [(1, 2, 7), (4, 1)], 150)
    suite.add("11_state", "repeated_mixed_state", format_cases([
        (50, 5, [(1, 1, 100), (2, 1, 1000)], [(4, 50)], 50000),
        (2, 1, [], [], 500),
        rep_case,
        rep_case,
        (18, 3, [(1, 18, 17)], [(4, 18)], 7000),
        (2, 1, [], [], 1),
    ]))

    suite.add("12_numeric", "exact_2pow64_wrap_zero", format_case(
        2, 1, [(2, 1, 2)], [(1, 1, 1)], 68
    ))
    suite.add("12_numeric", "exact_2pow64_minus_1", format_case(
        2, 1, [(1, 1, 1), (2, 1, 2)], [(1, 1, 1), (2, 1, 2)], 64
    ))
    suite.add("12_numeric", "signed_high_bit_set", format_case(
        2, 1, [(1, 1, 1), (2, 1, 2)], [(1, 1, 1), (2, 1, 2)], 63
    ))
    suite.add("12_numeric", "pow2_32_cross_term", format_case(
        2, 1, [(1, 1, 1), (2, 1, 1000)], [(1, 1, 999), (2, 1, 997)], 1000
    ))
    suite.add("12_numeric", "max_mul_chain_all_d", format_cases([
        (2 * d * d, d, [(1, 1, 1), (2, 1, 1000), (3, 1, 2)],
         [(1, 2, 999), (2, 2, 997), (3, 2, 1)], MAX_S)
        for d in range(1, 6)
    ]))

    rng_long = random.Random(777777)
    long_cases = []
    for d in range(1, 6):
        n = 2 * d * d
        for _ in range(3):
            long_cases.append((
                n, d,
                make_dense_nondegenerate_ops(rng_long, n, 1000),
                make_dense_nondegenerate_ops(rng_long, n, 1000),
                MAX_S,
            ))
    suite.add("13_long_run", "fifteen_max_s_dense", format_cases(long_cases))

    rng_ext = random.Random(888888)
    ext_cases = []
    for d in range(1, 6):
        n = 2 * d * d
        for rep in range(3):
            ord_ops = make_dense_nondegenerate_ops(rng_ext, n, 1000)
            spec_ops = make_dense_nondegenerate_ops(rng_ext, n, 1000)
            cand = (n, d, ord_ops, spec_ops, MAX_S)
            while solve_case_oracle(*cand) < 10**19:
                ord_ops = make_dense_nondegenerate_ops(rng_ext, n, 1000)
                cand = (n, d, ord_ops, spec_ops, MAX_S)
            ext_cases.append(cand)
    suite.add("14_extreme", "combined_max_all", format_cases(ext_cases))

    env_text = (
        "02\t01\r\n"
        "005  \r\n"
        "01 01 001\r\n"
        "1\t2\t1\r\n"
        "2 1 2   \r\n"
        "2 2 3\r\n"
        "3 1 2\r\n"
        "   \r\n"
        "0003\r\n"
        "1 1 1\r\n"
        "1 2 1\r\n"
        "3 1 2\r\n"
        "000000005"
    )
    suite.add("15_envelope", "no_eof_nl_leading_zeros", env_text, raw=True, expected="121\n")

    suite.skip(
        "16_recursion",
        "MakeNewArray is bounded to d <= 5 and built iteratively with no recursive graph or tree input.",
    )
    suite.add("17_memory", "max_sieve_and_50x51_tables", format_cases([
        (2, 1, [(1, 1, 1), (2, 1, 3)], [(1, 2, 5), (3, 1, 2)], MAX_S),
        (8, 2, [(1, 1, 2), (2, 1, 7), (3, 1, 8)], [(1, 8, 9), (2, 8, 11)], MAX_S),
        (18, 3, [(1, 1, 3), (2, 1, 5), (3, 1, 18)], [(1, 18, 13)], MAX_S),
        (32, 4, [(1, 1, 5), (2, 1, 17), (3, 1, 32)], [], MAX_S),
        (50, 5, [(1, 1, 7), (2, 1, 19), (3, 1, 50)], [], MAX_S),
    ]))
    suite.skip(
        "18_precision",
        "All inputs, box counts, multipliers, and mod 2^64 outputs are exact unsigned integers with no floating point.",
    )
    suite.skip(
        "19_collision",
        "The solution uses flat arrays and bitsets indexed by integer IDs and prime positions with no hash container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The solution computes the exact affine matrix transformation over Z/2^64Z with no greedy or approximate step.",
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
