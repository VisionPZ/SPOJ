#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

CONSONANTS = "BCDFGHJKLMNPQRSTVWXYZ"
VOWELS = "AEIOU"
CHAR_IDX = {ch: i for i, ch in enumerate(CONSONANTS)}
MOD = 100000007
MAX_INPUT_BYTES = 11005
MAX_OUTPUT_BYTES = 9


def parse_matrix(text):
    tokens = text.split()
    if not tokens:
        return [[0] * 21 for _ in range(21)], 0
    n = int(tokens[0])
    mat = [[0] * 21 for _ in range(21)]
    for word in tokens[1 : 1 + n]:
        u = CHAR_IDX[word[0].upper()]
        v = CHAR_IDX[word[-1].upper()]
        mat[u][v] += 1
    return mat, n


def ryser_permanent(mat):
    n = len(mat)
    if n == 0:
        return 1
    if n == 1:
        return mat[0][0] % MOD
    if n == 2:
        return (mat[0][0] * mat[1][1] + mat[0][1] * mat[1][0]) % MOD
    cols = [tuple(mat[r][c] for r in range(n)) for c in range(n)]
    limit = 1 << n
    prev = 0
    total = 0
    parity = 0
    if n == 21:
        r0 = r1 = r2 = r3 = r4 = r5 = r6 = 0
        r7 = r8 = r9 = r10 = r11 = r12 = r13 = 0
        r14 = r15 = r16 = r17 = r18 = r19 = r20 = 0
        for k in range(1, limit):
            g = k ^ (k >> 1)
            diff = g ^ prev
            bit = (diff & -diff).bit_length() - 1
            col = cols[bit]
            if g & diff:
                r0 += col[0]; r1 += col[1]; r2 += col[2]; r3 += col[3]; r4 += col[4]; r5 += col[5]; r6 += col[6]
                r7 += col[7]; r8 += col[8]; r9 += col[9]; r10 += col[10]; r11 += col[11]; r12 += col[12]; r13 += col[13]
                r14 += col[14]; r15 += col[15]; r16 += col[16]; r17 += col[17]; r18 += col[18]; r19 += col[19]; r20 += col[20]
            else:
                r0 -= col[0]; r1 -= col[1]; r2 -= col[2]; r3 -= col[3]; r4 -= col[4]; r5 -= col[5]; r6 -= col[6]
                r7 -= col[7]; r8 -= col[8]; r9 -= col[9]; r10 -= col[10]; r11 -= col[11]; r12 -= col[12]; r13 -= col[13]
                r14 -= col[14]; r15 -= col[15]; r16 -= col[16]; r17 -= col[17]; r18 -= col[18]; r19 -= col[19]; r20 -= col[20]
            parity ^= 1
            prev = g
            p = (r0 * r1 * r2 * r3 * r4 * r5 * r6 * r7 * r8 * r9 * r10 * r11 * r12 * r13 * r14 * r15 * r16 * r17 * r18 * r19 * r20) % MOD
            if parity:
                total -= p
            else:
                total += p
        return (-total) % MOD
    rs = [0] * n
    for k in range(1, limit):
        g = k ^ (k >> 1)
        diff = g ^ prev
        bit = (diff & -diff).bit_length() - 1
        col = cols[bit]
        if g & diff:
            for r in range(n):
                rs[r] += col[r]
        else:
            for r in range(n):
                rs[r] -= col[r]
        parity ^= 1
        prev = g
        p = 1
        for val in rs:
            p *= val
            if p == 0:
                break
        if parity:
            total -= p % MOD
        else:
            total += p % MOD
    return (-total if (n & 1) else total) % MOD


def oracle_matrix(mat):
    work = [row[:] for row in mat]
    factor = 1
    while work:
        n = len(work)
        changed = False
        for r in range(n):
            nz = [c for c in range(n) if work[r][c] != 0]
            if not nz:
                return 0
            if len(nz) == 1:
                c = nz[0]
                factor = (factor * work[r][c]) % MOD
                work = [
                    [work[i][j] for j in range(n) if j != c]
                    for i in range(n)
                    if i != r
                ]
                changed = True
                break
        if changed:
            continue
        for c in range(n):
            nz = [r for r in range(n) if work[r][c] != 0]
            if not nz:
                return 0
            if len(nz) == 1:
                r = nz[0]
                factor = (factor * work[r][c]) % MOD
                work = [
                    [work[i][j] for j in range(n) if j != c]
                    for i in range(n)
                    if i != r
                ]
                changed = True
                break
        if not changed:
            break
    if not work:
        return factor % MOD
    n = len(work)
    visited = [False] * n
    row_to_cols = [[c for c in range(n) if work[r][c] != 0] for r in range(n)]
    col_to_rows = [[r for r in range(n) if work[r][c] != 0] for c in range(n)]
    vis_col = [False] * n
    for start in range(n):
        if visited[start]:
            continue
        rows = []
        cols = []
        stack = [("r", start)]
        visited[start] = True
        while stack:
            kind, idx = stack.pop()
            if kind == "r":
                rows.append(idx)
                for c in row_to_cols[idx]:
                    if not vis_col[c]:
                        vis_col[c] = True
                        stack.append(("c", c))
            else:
                cols.append(idx)
                for r in col_to_rows[idx]:
                    if not visited[r]:
                        visited[r] = True
                        stack.append(("r", r))
        if len(rows) != len(cols):
            return 0
        sub = [[work[r][c] for c in cols] for r in rows]
        factor = (factor * ryser_permanent(sub)) % MOD
    return factor % MOD


def oracle(text):
    mat, n = parse_matrix(text)
    if n < 21:
        return "0"
    return str(oracle_matrix(mat))


def brute_perm(mat):
    n = len(mat)
    total = 0
    for perm in itertools.permutations(range(n)):
        prod = 1
        for r in range(n):
            prod *= mat[r][perm[r]]
            if prod == 0:
                break
        total += prod
    return total % MOD


def make_word(u, v, length=4, tag=0, rng=None):
    mid_len = max(0, length - 2)
    if rng is not None:
        mids = "".join(rng.choice(VOWELS) for _ in range(mid_len))
    else:
        chars = []
        x = tag
        for _ in range(mid_len):
            chars.append(VOWELS[x % 5])
            x //= 5
        mids = "".join(chars)
    return CONSONANTS[u] + mids + CONSONANTS[v]


def format_words(words):
    return f"{len(words)}\n" + "\n".join(words) + "\n" if words else "0\n"


def words_from_matrix(mat, length=4, rng=None, shuffle=False, unique_tags=False):
    words = []
    tag = 0
    for u in range(21):
        for v in range(21):
            cnt = mat[u][v]
            for _ in range(cnt):
                ln = rng.randint(2, 10) if isinstance(length, str) and length == "rand" else length
                words.append(make_word(u, v, length=ln, tag=tag if unique_tags else 0, rng=rng))
                tag += 1
    if shuffle and rng is not None:
        rng.shuffle(words)
    return words


def identity_matrix(val=1):
    return [[val if i == j else 0 for j in range(21)] for i in range(21)]


def dense_matrix(target_n, seed, min_val=1):
    rng = random.Random(seed)
    mat = [[min_val for _ in range(21)] for _ in range(21)]
    rem = target_n - 441 * min_val
    for _ in range(rem):
        mat[rng.randrange(21)][rng.randrange(21)] += 1
    return mat, rng


def build_block_matrix(sizes, fill=1):
    mat = [[0] * 21 for _ in range(21)]
    pos = 0
    for sz in sizes:
        for i in range(pos, pos + sz):
            for j in range(pos, pos + sz):
                mat[i][j] = fill
        pos += sz
    while pos < 21:
        mat[pos][pos] = 1
        pos += 1
    return mat


def run_self_checks():
    sample_mat = identity_matrix(1)
    sample_mat[0][1] = 1
    sample_mat[1][0] = 1
    assert oracle_matrix(sample_mat) == 2

    rng = random.Random(12345)
    for sz in (3, 4, 5):
        small = [[rng.randint(0, 3) for _ in range(sz)] for _ in range(sz)]
        assert ryser_permanent(small) == brute_perm(small)

    assert oracle_matrix(identity_matrix(3)) == pow(3, 21, MOD)
    assert oracle_matrix(identity_matrix(3)) != pow(3, 21, 1000000007)
    assert oracle_matrix(build_block_matrix([3] * 7, 1)) == pow(6, 7, MOD)


def main():
    run_self_checks()
    suite = Suite(
        "PLCNMGME",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = (
        "23\n"
        "BBBB\nCCCC\nDDDD\nFFFF\nGGGG\nHHHH\nJJJJ\nKKKK\nLLLL\nMMMM\nNNNN\n"
        "PPPP\nQQQQ\nRRRR\nSSSS\nTTTT\nVVVV\nWWWW\nXXXX\nYYYY\nZZZZ\n"
        "BAAC\nCAAB\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "n0", "0\n")
    suite.add("02_tiny", "n1", "1\nBB\n")
    suite.add("02_tiny", "n20", format_words([make_word(i, i, 2) for i in range(20)]))
    suite.add("02_tiny", "id21", format_words([make_word(i, i, 3) for i in range(21)]))
    miss_start = [make_word(0, i, 3) for i in range(21)]
    suite.add("02_tiny", "miss_start", format_words(miss_start))
    miss_end = [make_word(i, 0, 3) for i in range(21)]
    suite.add("02_tiny", "miss_end", format_words(miss_end))

    suite.add("03_boundary", "all_len2", format_words(words_from_matrix(identity_matrix(1), length=2)))
    suite.add("03_boundary", "all_len10", format_words(words_from_matrix(identity_matrix(1), length=10)))
    m_dup = identity_matrix(1)
    m_dup[0][0] = 2
    suite.add("03_boundary", "one_dup", format_words(words_from_matrix(m_dup, length=5)))
    suite.add("03_boundary", "cyclic_shift", format_words([make_word(i, (i + 1) % 21, 6) for i in range(21)]))
    suite.add("03_boundary", "all_same_1000", format_words(["BB"] * 1000))
    m_980 = identity_matrix(1)
    m_980[0][0] = 980
    suite.add("03_boundary", "one_row_980", format_words(words_from_matrix(m_980, length=4)))

    suite.add("04_structured", "diag_2", format_words(words_from_matrix(identity_matrix(2), length=4)))
    suite.add("04_structured", "diag_3", format_words(words_from_matrix(identity_matrix(3), length=4)))
    suite.add("04_structured", "diag_47", format_words(words_from_matrix(identity_matrix(47), length=3)))
    suite.add("04_structured", "blocks_2x2", format_words(words_from_matrix(build_block_matrix([2] * 10), length=4)))
    suite.add("04_structured", "blocks_3x3", format_words(words_from_matrix(build_block_matrix([3] * 7), length=4)))
    w_sorted = sorted(words_from_matrix(build_block_matrix([4, 4, 4, 4, 5]), length=5, unique_tags=True))
    suite.add("04_structured", "sorted_blocks", format_words(w_sorted))
    suite.add("04_structured", "reverse_blocks", format_words(list(reversed(w_sorted))))

    m_dense2, rng_d2 = dense_matrix(1000, 9001, min_val=2)
    suite.add("05_adversarial", "dense_min2", format_words(words_from_matrix(m_dense2, length="rand", rng=rng_d2, shuffle=True)))
    m_almost = [[0 if i == j else 1 for j in range(21)] for i in range(21)]
    suite.add("05_adversarial", "derangement_k21", format_words(words_from_matrix(m_almost, length=4)))
    m_miss1 = [[1 for _ in range(21)] for _ in range(21)]
    m_miss1[10][10] = 0
    suite.add("05_adversarial", "complete_minus_one", format_words(words_from_matrix(m_miss1, length=3)))
    m_20_1 = [[1 if (i < 20 and j < 20) or (i == 20 and j == 20) else 0 for j in range(21)] for i in range(21)]
    suite.add("05_adversarial", "core_20_plus_1", format_words(words_from_matrix(m_20_1, length=4)))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        if seed < 12:
            n = rng.randint(21, 140)
            words = [make_word(i, rng.randrange(21), rng.randint(2, 10), rng=rng) for i in range(21)]
            for _ in range(n - 21):
                words.append(make_word(rng.randrange(21), rng.randrange(21), rng.randint(2, 10), rng=rng))
            rng.shuffle(words)
        elif seed < 22:
            sizes = []
            rem = 21
            while rem > 0:
                take = min(rem, rng.randint(1, 5))
                sizes.append(take)
                rem -= take
            mat = build_block_matrix(sizes, fill=1)
            extra = rng.randint(20, 400)
            for _ in range(extra):
                u = rng.randrange(21)
                v = rng.randrange(21)
                if mat[u][v] > 0:
                    mat[u][v] += 1
            words = words_from_matrix(mat, length="rand", rng=rng, shuffle=True)
        elif seed < 28:
            mat = identity_matrix(1)
            n = rng.randint(500, 1000)
            for _ in range(n - 21):
                if rng.random() < 0.7:
                    k = rng.randrange(21)
                    mat[k][k] += 1
                else:
                    u = rng.randrange(21)
                    v = rng.randrange(21)
                    if u < 6 and v < 6:
                        mat[u][v] += 1
                    elif u >= 6 and u < 14 and v >= 6 and v < 14:
                        mat[u][v] += 1
                    else:
                        mat[rng.randrange(14, 21)][rng.randrange(14, 21)] += 1
            words = words_from_matrix(mat, length="rand", rng=rng, shuffle=True)
        else:
            target = rng.randint(850, 1000)
            mat, _ = dense_matrix(target, 50000 + seed * 131, min_val=1)
            words = words_from_matrix(mat, length="rand", rng=rng, shuffle=True)
        suite.add("06_random", f"s{seed:02d}", format_words(words), seed=seed)

    for mask in range(16):
        mat = identity_matrix(1)
        mat[0][0] = 1 if (mask & 1) else 0
        mat[0][1] = 1 if (mask & 2) else 0
        mat[1][0] = 1 if (mask & 4) else 0
        mat[1][1] = 1 if (mask & 8) else 0
        suite.add("07_exhaustive", f"m2_{mask:02d}", format_words(words_from_matrix(mat, length=7)))

    m_max_in, rng_mi = dense_matrix(1000, 77777, min_val=2)
    max_in_txt = format_words(words_from_matrix(m_max_in, length=10, rng=rng_mi, shuffle=True))
    assert len(max_in_txt.encode("utf-8")) == MAX_INPUT_BYTES
    suite.add("08_max_input", "len10_n1000", max_in_txt)

    m_max_out, rng_mo = dense_matrix(1000, 88888, min_val=2)
    max_out_txt = format_words(words_from_matrix(m_max_out, length=4, rng=rng_mo, shuffle=True))
    max_out_ans = oracle(max_out_txt)
    assert int(max_out_ans) >= 10000000
    suite.add("09_max_output", "dense_8digits", max_out_txt, expected=max_out_ans)

    fmt_lines = ["  ", "  23\t ", ""]
    for w in sample.splitlines()[1:]:
        fmt_lines.append("   " + w + "\t ")
        if w in ("BBBB", "MMMM", "BAAC"):
            fmt_lines.append("   ")
    suite.add("10_format", "blank_spaces_tabs", "\n".join(fmt_lines) + "\n")

    state_words = []
    for u in range(21):
        for v in range(21):
            state_words.append(make_word(u, v, 4, tag=0))
    for u in range(20, -1, -1):
        for v in range(20, -1, -1):
            state_words.append(make_word(u, v, 6, tag=1))
    suite.add("11_state", "all_pairs_fwd_rev", format_words(state_words))

    suite.add("12_numeric", "pow3_wrap", format_words(words_from_matrix(identity_matrix(3), length=2)))
    suite.add("12_numeric", "pow4_wrap", format_words(words_from_matrix(identity_matrix(4), length=2)))
    suite.add("12_numeric", "pow47_maxdiag", format_words(words_from_matrix(identity_matrix(47), length=2)))
    m_fact = build_block_matrix([4, 4, 4, 4, 5], fill=1)
    suite.add("12_numeric", "fact_blocks", format_words(words_from_matrix(m_fact, length=3)))
    m_fact2 = build_block_matrix([4, 4, 4, 4, 5], fill=1)
    m_fact2[0][0] = 3
    m_fact2[0][1] = 3
    m_fact2[0][2] = 3
    m_fact2[0][3] = 3
    suite.add("12_numeric", "fact_blocks_wrap", format_words(words_from_matrix(m_fact2, length=3)))

    m_lr, rng_lr = dense_matrix(1000, 99991, min_val=2)
    suite.add("13_long_run", "dense_1000", format_words(words_from_matrix(m_lr, length="rand", rng=rng_lr, shuffle=True)))

    m_ext, rng_ext = dense_matrix(1000, 11111, min_val=2)
    ext_txt = format_words(words_from_matrix(m_ext, length=10, rng=rng_ext, shuffle=True))
    assert len(ext_txt.encode("utf-8")) == MAX_INPUT_BYTES
    ext_ans = oracle(ext_txt)
    assert int(ext_ans) >= 10000000
    suite.add("14_extreme", "max_dense_len10", ext_txt, expected=ext_ans)

    env_words = words_from_matrix(build_block_matrix([3] * 7), length=10)
    env_body = "\r\n  " + str(len(env_words)) + "\t  \r\n" + "\r\n".join(" " + w + " \t" for w in env_words)
    suite.add("15_envelope", "crlf_tabs_noeof", env_body, expected=oracle(env_body) + "\n", raw=True)

    suite.skip(
        "16_recursion",
        "Single N <= 1000 city count computes a 21x21 matrix permanent iteratively with no recursive structure",
    )

    m_mem, rng_mem = dense_matrix(1000, 33333, min_val=1)
    suite.add("17_memory", "max_buf_1000", format_words(words_from_matrix(m_mem, length=10, rng=rng_mem, shuffle=True, unique_tags=True)))

    m_prec = identity_matrix(1)
    m_prec[0][0] = 979
    m_prec[1][1] = 2
    suite.add("18_precision", "row_sum_979", format_words(words_from_matrix(m_prec, length=10)))
    suite.add("18_precision", "pow5_mod", format_words(words_from_matrix(identity_matrix(5), length=3)))

    col_words = [make_word(i, i, 10, tag=0) for i in range(21)]
    for k in range(979):
        col_words.append("B" + "A" * 8 + "B")
    suite.add("19_collision", "same_pair_bb", format_words(col_words))

    trap_words = [make_word(i, i, 4, tag=0) for i in range(21)]
    trap_words.extend(["B" + "A" * 2 + "C"] * 3)
    trap_words.extend(["C" + "A" * 2 + "B"] * 3)
    trap_words.extend(["B" + "A" * 2 + "B"] * 2)
    trap_words.extend(["C" + "A" * 2 + "C"] * 2)
    suite.add("20_heuristic_trap", "mult_vs_dedup", format_words(trap_words))
    suite.add("20_heuristic_trap", "mod_1e8_vs_1e9", format_words(words_from_matrix(identity_matrix(3), length=5)))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
