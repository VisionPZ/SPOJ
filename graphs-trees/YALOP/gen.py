#!/usr/bin/env python3
from collections import deque
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 1000000000
MAX_H = 39
MAX_K = 10000
MAX_T = 50
MAX_INPUT_TARGET = 3 + MAX_T * (14 + 6 + 30 * 14 + (MAX_K - 30) * 13)
MAX_OUTPUT_TARGET = MAX_T * 4

CHUNK_BITS = 10
CHUNK_SIZE = 1 << CHUNK_BITS
CHUNK_MASK = CHUNK_SIZE - 1

_TABLE_CACHE = {}
_MAT_POW_CACHE = {}


def _tridiag_vec(vec, h):
    return (vec ^ (vec << 1) ^ (vec >> 1)) & ((1 << h) - 1)


def _tridiag_mat(mat, h):
    mask = (1 << h) - 1
    return [((row ^ (row << 1) ^ (row >> 1)) & mask) for row in mat]


def _mat_mul_vec(mat, vec):
    acc = 0
    while vec:
        lb = vec & -vec
        acc ^= mat[lb.bit_length() - 1]
        vec ^= lb
    return acc


def _mat_mul_mat(left, right, h):
    out_mat = [0] * h
    for i in range(h):
        row = left[i]
        acc = 0
        while row:
            lb = row & -row
            acc ^= right[lb.bit_length() - 1]
            row ^= lb
        out_mat[i] = acc
    return out_mat


def _pow_pair_matrix(h, k):
    key = (h, k)
    if key in _MAT_POW_CACHE:
        return _MAT_POW_CACHE[key]
    if k == 0:
        res = ([0] * h, [1 << i for i in range(h)])
        _MAT_POW_CACHE[key] = res
        return res
    prev_m = [0] * h
    curr_m = [1 << i for i in range(h)]
    mask = (1 << h) - 1
    for bit in range(k.bit_length() - 1, -1, -1):
        prev_sq = _mat_mul_mat(prev_m, prev_m, h)
        curr_sq = _mat_mul_mat(curr_m, curr_m, h)
        next_prev = _tridiag_mat(prev_sq, h)
        next_curr = [prev_sq[i] ^ curr_sq[i] for i in range(h)]
        if (k >> bit) & 1:
            step_next = [(((next_curr[i] ^ (next_curr[i] << 1) ^ (next_curr[i] >> 1)) & mask) ^ next_prev[i]) for i in range(h)]
            next_prev = next_curr
            next_curr = step_next
        prev_m = next_prev
        curr_m = next_curr
    res = (prev_m, curr_m)
    _MAT_POW_CACHE[key] = res
    return res


def _get_matrix_tables(h):
    if h in _TABLE_CACHE:
        return _TABLE_CACHE[h]
    mask = (1 << h) - 1
    ident = [1 << i for i in range(h)]
    t0_a = [[0] * h, ident]
    t0_b = [ident, [((v ^ (v << 1) ^ (v >> 1)) & mask) for v in ident]]
    for _ in range(2, CHUNK_SIZE):
        pa = t0_b[-1]
        pb_prev = t0_a[-1]
        pb = [(((pa[i] ^ (pa[i] << 1) ^ (pa[i] >> 1)) & mask) ^ pb_prev[i]) for i in range(h)]
        t0_a.append(pa)
        t0_b.append(pb)

    s1a, s1b = _pow_pair_matrix(h, CHUNK_SIZE)
    tr1 = _tridiag_mat(s1a, h)
    t1_a = [[0] * h, s1a]
    t1_b = [ident, s1b]
    t1_c = [ident, [s1b[i] ^ tr1[i] for i in range(h)]]
    for _ in range(2, CHUNK_SIZE):
        na = [_mat_mul_vec(tr1, t1_a[-1][i]) ^ t1_a[-2][i] for i in range(h)]
        nb = [_mat_mul_vec(tr1, t1_b[-1][i]) ^ t1_b[-2][i] for i in range(h)]
        nc = [nb[i] ^ ((na[i] ^ (na[i] << 1) ^ (na[i] >> 1)) & mask) for i in range(h)]
        t1_a.append(na)
        t1_b.append(nb)
        t1_c.append(nc)

    s2a, s2b = _pow_pair_matrix(h, CHUNK_SIZE * CHUNK_SIZE)
    tr2 = _tridiag_mat(s2a, h)
    t2_a = [[0] * h, s2a]
    t2_b = [ident, s2b]
    for _ in range(2, CHUNK_SIZE):
        na = [_mat_mul_vec(tr2, t2_a[-1][i]) ^ t2_a[-2][i] for i in range(h)]
        nb = [_mat_mul_vec(tr2, t2_b[-1][i]) ^ t2_b[-2][i] for i in range(h)]
        t2_a.append(na)
        t2_b.append(nb)

    tables = (t0_a, t0_b, t1_a, t1_b, t1_c, t2_a, t2_b)
    _TABLE_CACHE[h] = tables
    return tables


def _vec_in_col_space(mat, target, h):
    rows = [mat[i] | (((target >> i) & 1) << h) for i in range(h)]
    rk = 0
    for col in range(h):
        piv = -1
        for i in range(rk, h):
            if (rows[i] >> col) & 1:
                piv = i
                break
        if piv == -1:
            continue
        rows[rk], rows[piv] = rows[piv], rows[rk]
        pr = rows[rk]
        for i in range(rk + 1, h):
            if (rows[i] >> col) & 1:
                rows[i] ^= pr
        rk += 1
    for i in range(rk, h):
        if (rows[i] >> h) & 1:
            return False
    return True


def _mat3_mul(a, b):
    res = [0, 0, 0]
    for i in range(3):
        val = 0
        row = a[i]
        for j in range(3):
            if (row >> j) & 1:
                val ^= b[j]
        res[i] = val
    return res


def _solve_1d_matrix_oracle(length, positions):
    if length == 1:
        return len(positions) == 0
    def p_val(d):
        r = d % 3
        return 0 if r == 2 else 1
    def s_val(d):
        return 1 if (d % 3) == 1 else 0
    rhs = 0
    base_sum = 0
    for pos in positions:
        dist = length - 1 - pos
        rhs ^= p_val(dist)
        base_sum ^= s_val(dist)
    need = (length - 1) & 1
    pw = p_val(length)
    sw = s_val(length)
    for w0 in (0, 1):
        if (pw & w0) == rhs and (((sw & w0) ^ base_sum) == need):
            return True
    return False


def _solve_case_oracle(rows, cols, reds):
    if rows == 1 and cols == 1:
        return len(reds) == 0
    if rows == 1:
        return _solve_1d_matrix_oracle(cols, [c - 1 for _, c in reds])
    if cols == 1:
        return _solve_1d_matrix_oracle(rows, [r - 1 for r, _ in reds])
    if rows > cols:
        h, w = cols, rows
        cells = [(c - 1, r - 1) for r, c in reds]
    else:
        h, w = rows, cols
        cells = [(r - 1, c - 1) for r, c in reds]
    if not cells:
        return True
    _, m_mat = _pow_pair_matrix(h, w)
    if _vec_in_col_space(m_mat, 0, h):
        aug = [m_mat[i] for i in range(h)]
        rk = 0
        for col in range(h):
            piv = -1
            for i in range(rk, h):
                if (aug[i] >> col) & 1:
                    piv = i
                    break
            if piv == -1:
                continue
            aug[rk], aug[piv] = aug[piv], aug[rk]
            pr = aug[rk]
            for i in range(rk + 1, h):
                if (aug[i] >> col) & 1:
                    aug[i] ^= pr
            rk += 1
        if rk == h:
            return True
    if len(cells) <= 200:
        syndrome = 0
        for r, c in cells:
            _, pc = _pow_pair_matrix(h, c)
            syndrome ^= pc[r]
        return _vec_in_col_space(m_mat, syndrome, h)
    t0_a, t0_b, t1_a, t1_b, t1_c, t2_a, t2_b = _get_matrix_tables(h)
    syndrome = 0
    by_col = {}
    for r, c in cells:
        by_col[c] = by_col.get(c, 0) ^ (1 << r)
    for c, v_mask in by_col.items():
        c0 = c & CHUNK_MASK
        c1 = (c >> CHUNK_BITS) & CHUNK_MASK
        c2 = c >> (CHUNK_BITS * 2)
        u = _mat_mul_vec(t0_b[c0], v_mask)
        v = _mat_mul_vec(t0_a[c0], v_mask)
        if c1:
            nu = _mat_mul_vec(t1_b[c1], u) ^ _mat_mul_vec(t1_a[c1], v)
            nv = _mat_mul_vec(t1_a[c1], u) ^ _mat_mul_vec(t1_c[c1], v)
            u, v = nu, nv
        if c2:
            syndrome ^= _mat_mul_vec(t2_b[c2], u) ^ _mat_mul_vec(t2_a[c2], v)
        else:
            syndrome ^= u
    return _vec_in_col_space(m_mat, syndrome, h)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    t = int(tokens[pos])
    pos += 1
    answers = []
    for _ in range(t):
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        k = int(tokens[pos + 2])
        pos += 3
        reds = []
        for _ in range(k):
            r = int(tokens[pos])
            c = int(tokens[pos + 1])
            pos += 2
            reds.append((r, c))
        answers.append("YES" if _solve_case_oracle(rows, cols, reds) else "NO")
    return "\n".join(answers) + "\n"


def _bfs_truth(rows, cols, reds):
    start_mask = 0
    for r, c in reds:
        start_mask |= 1 << ((r - 1) * cols + (c - 1))
    total = rows * cols
    toggles = [0] * total
    for r in range(rows):
        for c in range(cols):
            m = 0
            for dr, dc in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    m |= 1 << (nr * cols + nc)
            toggles[r * cols + c] = m
    adj = [[] for _ in range(total)]
    for r in range(rows):
        for c in range(cols):
            u = r * cols + c
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        adj[u].append(nr * cols + nc)
    target = (total - 1, 0)
    start = (0, start_mask)
    if start == target:
        return True
    q = deque([start])
    seen = {start}
    while q:
        u, mask = q.popleft()
        for v in adj[u]:
            nxt = (v, mask ^ toggles[v])
            if nxt == target:
                return True
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return False


def _full_matrix_truth(rows, cols, reds):
    total = rows * cols
    red_set = set(reds)
    mat = []
    for r in range(rows):
        for c in range(cols):
            row = 0
            for dr, dc in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    row |= 1 << (nr * cols + nc)
            if (r + 1, c + 1) in red_set:
                row |= 1 << total
            mat.append(row)
    rk = 0
    for col in range(total):
        piv = -1
        for i in range(rk, total):
            if (mat[i] >> col) & 1:
                piv = i
                break
        if piv == -1:
            continue
        mat[rk], mat[piv] = mat[piv], mat[rk]
        pr = mat[rk]
        for i in range(rk + 1, total):
            if (mat[i] >> col) & 1:
                mat[i] ^= pr
        rk += 1
    for i in range(rk, total):
        if (mat[i] >> total) & 1:
            return False
    return True


def _run_self_checks():
    sample_text = "3\n2 2\n0\n2 2\n4\n1 1\n1 2\n2 1\n2 2\n4 4\n1\n1 1\n"
    assert oracle(sample_text) == "YES\nYES\nNO\n"
    for r, c in ((1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (3, 1), (4, 1), (2, 2), (2, 3), (3, 2)):
        tot = r * c
        for mask in range(1 << tot):
            reds = [(i // c + 1, i % c + 1) for i in range(tot) if (mask >> i) & 1]
            assert _solve_case_oracle(r, c, reds) == _bfs_truth(r, c, reds)
    check_rng = random.Random(998244353)
    for r, c in ((4, 4), (5, 5), (3, 5), (4, 9), (5, 11)):
        for _ in range(10):
            k = check_rng.randint(0, r * c)
            all_cells = [(x + 1, y + 1) for x in range(r) for y in range(c)]
            reds = check_rng.sample(all_cells, k)
            assert _solve_case_oracle(r, c, reds) == _full_matrix_truth(r, c, reds)


def _fmt_case(rows, cols, reds):
    lines = [f"{rows} {cols}", str(len(reds))]
    lines.extend(f"{x} {y}" for x, y in reds)
    return "\n".join(lines)


def _fmt_test(cases):
    return str(len(cases)) + "\n" + "\n".join(_fmt_case(r, c, reds) for r, c, reds in cases) + "\n"


def _make_disjoint_crosses(rows, cols, cross_count, col_lo, col_hi, row_lo=10, row_hi=None, transposed=False):
    if row_hi is None:
        row_hi = rows
    centers = []
    step_c = 3
    c = col_lo + 1
    r = row_lo + 1
    while len(centers) < cross_count:
        centers.append((r, c))
        r += 3
        if r > row_hi - 1:
            r = row_lo + 1
            c += step_c
            if c > col_hi - 1:
                raise RuntimeError("not enough room for crosses")
    reds = []
    for cr, cc in centers:
        for dr, dc in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = cr + dr, cc + dc
            if transposed:
                reds.append((nc, nr))
            else:
                reds.append((nr, nc))
    return reds


def _make_max_spread_cells(row_lo, row_hi, col_lo, col_hi, count, rng, transposed=False):
    cells = []
    seen = set()
    span = col_hi - col_lo + 1
    base_step = max(1, span // count)
    col_cursor = col_lo
    for i in range(count):
        if col_cursor > col_hi:
            break
        r = rng.randint(row_lo, row_hi)
        c = min(col_hi, col_cursor + rng.randint(0, max(0, min(base_step - 1, col_hi - col_cursor))))
        if (r, c) not in seen:
            seen.add((r, c))
            cells.append((c, r) if transposed else (r, c))
        col_cursor += base_step
    while len(cells) < count:
        r = rng.randint(row_lo, row_hi)
        c = rng.randint(col_lo, col_hi)
        if (r, c) not in seen:
            seen.add((r, c))
            cells.append((c, r) if transposed else (r, c))
    return cells


def _sample_distinct_cells(rows, cols, k, rng):
    if k == 0:
        return []
    if rows * cols <= k * 4:
        all_cells = [(r, c) for r in range(1, rows + 1) for c in range(1, cols + 1)]
        return rng.sample(all_cells, k)
    seen = set()
    out = []
    while len(out) < k:
        pt = (rng.randint(1, rows), rng.randint(1, cols))
        if pt not in seen:
            seen.add(pt)
            out.append(pt)
    return out


def _make_random_block(rng, per_seed):
    singular_heights = [2, 3, 4, 5, 9, 11, 14, 16, 17, 19, 23, 24, 29, 30, 32, 33, 34, 35, 39]
    cases = []
    remaining_k = per_seed
    case_limit = rng.randint(12, 30)
    for idx in range(case_limit):
        if idx < 4:
            h = rng.choice(singular_heights)
            mult = rng.randint(1, 50)
            w = mult * (h + 1) - 1
            if w > MAX_N:
                w = h
            trans = rng.random() < 0.5
            r, c = (w, h) if trans else (h, w)
        elif idx < 8:
            w = rng.choice([2, 3, 4, 5, 6, 7, 100, 999999998, 999999999, MAX_N])
            r, c = (w, 1) if rng.random() < 0.5 else (1, w)
        elif idx < 11:
            h = rng.randint(2, MAX_H)
            w = rng.randint(h, MAX_N)
            r, c = (w, h) if rng.random() < 0.5 else (h, w)
        else:
            h = rng.randint(1, 12)
            w = rng.randint(h, 40)
            r, c = (w, h) if rng.random() < 0.5 else (h, w)
        if idx == case_limit - 1:
            k = min(r * c, max(0, remaining_k))
        else:
            k = min(r * c, rng.randint(0, max(1, remaining_k // max(1, case_limit - idx) + 5)))
        remaining_k -= k
        cases.append((r, c, _sample_distinct_cells(r, c, k, rng)))
    return _fmt_test(cases)


def _build_exhaustive_cases():
    items = []
    one_d = []
    for rows, cols in ((1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (1, 4)):
        tot = rows * cols
        for mask in range(1 << tot):
            reds = [(i // cols + 1, i % cols + 1) for i in range(tot) if (mask >> i) & 1]
            one_d.append((rows, cols, reds))
    items.append(("1d_all", _fmt_test(one_d)))
    two_d = []
    for mask in range(1 << 4):
        reds = [(i // 2 + 1, i % 2 + 1) for i in range(4) if (mask >> i) & 1]
        two_d.append((2, 2, reds))
    items.append(("2x2_all", _fmt_test(two_d)))
    return items


def main():
    _run_self_checks()
    suite = Suite(
        "YALOP",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample("3\n2 2\n0\n2 2\n4\n1 1\n1 2\n2 1\n2 2\n4 4\n1\n1 1\n")

    tiny_cases = [
        ("1x1_zero", [(1, 1, [])]),
        ("1x1_one", [(1, 1, [(1, 1)])]),
        ("1x2_all", [(1, 2, []), (1, 2, [(1, 1)]), (1, 2, [(1, 2)]), (1, 2, [(1, 1), (1, 2)])]),
        ("2x1_all", [(2, 1, []), (2, 1, [(1, 1)]), (2, 1, [(2, 1)]), (2, 1, [(1, 1), (2, 1)])]),
        ("2x2_single", [(2, 2, [(1, 1)]), (2, 2, [(2, 2)])]),
    ]
    for label, group in tiny_cases:
        suite.add("02_tiny", label, _fmt_test(group))

    boundary_cases = [
        ("1x1e9_ends", [
            (1, MAX_N, []),
            (1, MAX_N, [(1, 1)]),
            (1, MAX_N, [(1, MAX_N)]),
            (1, MAX_N, [(1, 1), (1, MAX_N)]),
        ]),
        ("1e9x1_ends", [
            (MAX_N, 1, []),
            (MAX_N, 1, [(1, 1)]),
            (MAX_N, 1, [(MAX_N, 1)]),
        ]),
        ("1x_mod3", [
            (1, MAX_N - 1, []),
            (1, MAX_N - 1, [(1, 1)]),
            (1, MAX_N - 2, []),
            (1, MAX_N - 2, [(1, 1)]),
        ]),
        ("39_edges", [
            (39, 1, []),
            (1, 39, [(1, 39)]),
            (39, 39, []),
            (39, 39, [(1, 1)]),
            (39, MAX_N, [(1, 1), (39, MAX_N)]),
            (MAX_N, 39, [(1, 1), (MAX_N, 39)]),
            (2, MAX_N, [(1, 1), (2, MAX_N)]),
            (MAX_N, 2, [(1, 1), (MAX_N, 2)]),
        ]),
    ]
    for label, group in boundary_cases:
        suite.add("03_boundary", label, _fmt_test(group))

    checker_4 = [(r, c) for r in range(1, 5) for c in range(1, 5) if (r + c) % 2 == 0]
    checker_5 = [(r, c) for r in range(1, 6) for c in range(1, 6) if (r + c) % 2 == 1]
    all_4 = [(r, c) for r in range(1, 5) for c in range(1, 5)]
    all_5 = [(r, c) for r in range(1, 6) for c in range(1, 6)]
    all_9 = [(r, c) for r in range(1, 10) for c in range(1, 10)]
    all_39 = [(r, c) for r in range(1, 40) for c in range(1, 40)]
    diag_39 = [(i, i) for i in range(1, 40)]
    border_39 = sorted(set(
        [(1, c) for c in range(1, 40)] +
        [(39, c) for c in range(1, 40)] +
        [(r, 1) for r in range(1, 40)] +
        [(r, 39) for r in range(1, 40)]
    ))
    stripes_39 = [(r, c) for r in range(1, 40, 2) for c in range(1, 40)]
    suite.add("04_structured", "checker_and_solid", _fmt_test([
        (4, 4, checker_4),
        (5, 5, checker_5),
        (4, 4, all_4),
        (5, 5, all_5),
        (9, 9, all_9),
        (39, 39, all_39),
    ]))
    suite.add("04_structured", "diag_border_stripes", _fmt_test([
        (39, 39, diag_39),
        (39, 39, border_39),
        (39, 39, stripes_39),
        (39, 119, [(r, 1) for r in range(1, 40)]),
        (39, 119, [(1, c) for c in range(1, 120)]),
    ]))

    suite.add("05_adversarial", "deg39_nullity", _fmt_test([
        (39, 119, [(1, 1)]),
        (39, 119, [(20, 60)]),
        (39, 999999959, [(1, 1)]),
        (39, 999999959, [(1, 1), (39, 999999959)]),
        (999999959, 39, [(1, 1)]),
        (39, 999999999, [(1, 1)]),
        (39, 999999999, [(19, 500000000)]),
    ]))
    suite.add("05_adversarial", "squares_and_small_null", _fmt_test([
        (33, 33, [(1, 1)]),
        (33, 33, [(1, 1), (1, 33), (33, 1), (33, 33)]),
        (19, 19, [(1, 1)]),
        (19, 19, [(10, 10)]),
        (30, 30, [(1, 1)]),
        (32, 32, [(1, 1)]),
        (39, 39, [(1, 1)]),
        (39, 39, [(1, 1), (39, 39)]),
        (4, 9, [(1, 1)]),
        (5, 11, [(1, 1)]),
        (2, 3, [(1, 1)]),
        (2, 3, [(1, 1), (1, 3)]),
        (3, 5, [(2, 3)]),
    ]))

    suite.random_cases(_make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(_build_exhaustive_cases)

    rng_max = random.Random(20261222)
    max_in_cases = []
    for i in range(MAX_T):
        cells = _make_max_spread_cells(10, 39, 100000000, 999999959, MAX_K, rng_max, transposed=False)
        max_in_cases.append((39, 999999959, cells))
    suite.add("08_max_input", "max_50_39_1e9", _fmt_test(max_in_cases))

    max_out_cases = []
    for i in range(MAX_T):
        if i % 2 == 0:
            max_out_cases.append((39, 999999959, []))
        else:
            crosses = _make_disjoint_crosses(39, 999999959, 4, 1000 + i * 20, 2000 + i * 20, row_lo=1, row_hi=39)
            max_out_cases.append((39, 999999959, crosses))
    suite.add("09_max_output", "all_yes_50", _fmt_test(max_out_cases))

    suite.add("10_format", "spacing_and_blanks", (
        "4\n\n"
        "  2   2\n"
        "  0  \n\n"
        "4\t4\n"
        "1\n"
        "  1\t1  \n\n"
        "2  2\n"
        "4\n"
        "1 1\n1 2\n2 1\n2 2\n"
        "\n"
        "1   3\n"
        "0\n"
    ), raw=True)

    state_cases = []
    for i in range(MAX_T):
        mod = i % 6
        if mod == 0:
            state_cases.append((39, 999999959, [(1, 1)]))
        elif mod == 1:
            state_cases.append((39, 999999959, []))
        elif mod == 2:
            state_cases.append((1, 2, []))
        elif mod == 3:
            state_cases.append((1, 3, []))
        elif mod == 4:
            state_cases.append((999999959, 39, [(1, 1)]))
        else:
            state_cases.append((4, 4, [(1, 1), (1, 2), (2, 1)]))
    suite.add("11_state", "mixed_alternating", _fmt_test(state_cases))

    numeric_groups = [
        ("1d_1e9_tail", [(1, MAX_N, [(1, i) for i in range(MAX_N - 99, MAX_N + 1)])]),
        ("1d_mod3_edges", [
            (1, MAX_N - 1, [(1, MAX_N - 1)]),
            (1, MAX_N - 2, [(1, MAX_N - 2)]),
            (1, MAX_N - 3, [(1, 1), (1, MAX_N - 3)]),
        ]),
        ("39_near_1e9", [
            (39, MAX_N - 40, [(1, 1), (39, MAX_N - 40)]),
            (39, MAX_N - 41, [(1, 1), (39, MAX_N - 41)]),
            (MAX_N - 41, 39, [(1, 1), (MAX_N - 41, 39)]),
            (39, 1000000000, [(1, 1000000000)]),
            (39, 999999999, [(39, 999999999)]),
            (39, 999999998, [(20, 500000000)]),
        ]),
    ]
    for label, group in numeric_groups:
        suite.add("12_numeric", label, _fmt_test(group))

    rng_long = random.Random(20261223)
    long_cases = []
    for i in range(MAX_T):
        trans = (i % 2) == 1
        cells = _make_max_spread_cells(1, 39, 1, 999999959, MAX_K, rng_long, transposed=trans)
        if trans:
            long_cases.append((999999959, 39, cells))
        else:
            long_cases.append((39, 999999959, cells))
    suite.add("13_long_run", "worst_50_full_degree", _fmt_test(long_cases))

    extreme_cases = []
    for i in range(MAX_T):
        crosses = _make_disjoint_crosses(
            39, 999999959, 2000, 100000000 + i * 5000, 999999959, row_lo=10, row_hi=39, transposed=False
        )
        extreme_cases.append((39, 999999959, crosses))
    suite.add("14_extreme", "max_in_max_out_all_yes", _fmt_test(extreme_cases))

    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof", (
        "003\r\n"
        "\t0002\t0002  \r\n"
        "00\r\n"
        "\r\n"
        "0004   0004\r\n"
        "0001\r\n"
        "0001\t0001  \r\n"
        "  \t  \r\n"
        "0039\t0000000999999959\r\n"
        "0001\r\n"
        "0001 0001"
    ), expected="YES\nNO\nNO\n", raw=True)

    suite.skip(
        "16_recursion",
        "The statement asks for a YES/NO decision on a width-bounded grid solvable iteratively with GF(2) polynomial algebra and no recursion."
    )

    rng_mem = random.Random(20261224)
    mem_cases = []
    for _ in range(MAX_T):
        cells = _make_max_spread_cells(1, 39, 100000000, 999999959, MAX_K, rng_mem, transposed=False)
        mem_cases.append((39, 999999959, cells))
    suite.add("17_memory", "max_alloc_and_buffer", _fmt_test(mem_cases))

    suite.skip(
        "18_precision",
        "All inputs and state transitions in the statement are exact integers and binary GF(2) parities with no floating-point numbers or rounding."
    )

    col_base = 500000000
    clustered_same_chunk = [(r, col_base + c) for r in range(1, 26) for c in range(400)]
    same_row_spread = [(1, 1 + i * 99999) for i in range(MAX_K)]
    suite.add("19_collision", "clustered_chunks", _fmt_test([
        (39, 999999959, clustered_same_chunk),
        (39, 999999959, same_row_spread),
    ]))

    trap_groups = [
        ("1d_parity_fail", [(1, 2, []), (1, 4, []), (1, 6, []), (1, 7, [])]),
        ("1d_mod3_null", [(1, 5, [(1, 1), (1, 5)]), (1, 5, [(1, 2), (1, 4)]), (1, 5, [(1, 1), (1, 2)]), (1, 8, [(1, 1), (1, 8)])]),
        ("1x1_jump_trap", [(1, 1, []), (1, 1, [(1, 1)])]),
        ("2d_no_parity", [(2, 2, []), (2, 2, [(1, 1)]), (2, 3, []), (2, 3, [(1, 1)]), (2, 3, [(1, 1), (1, 3)])]),
        ("4x4_null_trap", [(4, 4, [(1, 1)]), (4, 4, [(1, 1), (1, 2), (2, 1)]), (4, 4, [(1, 1), (1, 2), (1, 3), (1, 4)])]),
        ("39x39_null_trap", [(39, 39, [(1, 1)]), (39, 39, [(1, 1), (1, 2), (2, 1)])]),
    ]
    for label, group in trap_groups:
        suite.add("20_heuristic_trap", label, _fmt_test(group))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
