#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_input(text):
    tokens = text.split()
    if not tokens:
        return []
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(test_count):
        if pos + 2 > len(tokens):
            break
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        letters = []
        while len(letters) < rows * cols and pos < len(tokens):
            for ch in tokens[pos]:
                if "A" <= ch <= "Z":
                    letters.append(ch)
                    if len(letters) == rows * cols:
                        break
            pos += 1
        grid = ["".join(letters[r * cols:(r + 1) * cols]) for r in range(rows)]
        cases.append((rows, cols, grid))
    return cases


def brute_distinct(grid):
    rows = len(grid)
    cols = len(grid[0])
    seen = set()
    for r1 in range(rows):
        for r2 in range(r1, rows):
            for c1 in range(cols):
                for c2 in range(c1, cols):
                    seen.add(tuple(grid[r][c1:c2 + 1] for r in range(r1, r2 + 1)))
    return len(seen)


def dup_substrings_sa(seq):
    m = len(seq)
    if m <= 1:
        return 0
    ranks = list(seq)
    sa = list(range(m))
    k = 1
    while k < m:
        pairs = [(ranks[i], ranks[i + k] if i + k < m else -1) for i in range(m)]
        sa.sort(key=lambda i: pairs[i])
        new_ranks = [0] * m
        cur = 0
        for idx in range(1, m):
            if pairs[sa[idx]] != pairs[sa[idx - 1]]:
                cur += 1
            new_ranks[sa[idx]] = cur
        ranks = new_ranks
        if cur == m - 1:
            break
        k <<= 1
    pos = [0] * m
    for i, s in enumerate(sa):
        pos[s] = i
    dup_sum = 0
    h = 0
    for i in range(m):
        p = pos[i]
        if p > 0:
            j = sa[p - 1]
            while i + h < m and j + h < m and seq[i + h] == seq[j + h]:
                h += 1
            dup_sum += h
            if h > 0:
                h -= 1
        else:
            h = 0
    return dup_sum


_GRID_CACHE = {}


def solve_one_sa(grid):
    key = tuple(grid)
    cached = _GRID_CACHE.get(key)
    if cached is not None:
        return cached
    rows = len(grid)
    cols = len(grid[0])
    if rows > cols:
        grid = ["".join(grid[r][c] for r in range(rows)) for c in range(cols)]
        rows, cols = cols, rows
    all_sub = cols * (cols + 1) // 2
    total = 0
    ids = [[0] * cols for _ in range(rows)]
    for h in range(1, rows + 1):
        row_count = rows - h + 1
        mapping = {}
        nxt = 0
        new_ids = []
        unique_rows = []
        seen_rows = set()
        for r in range(row_count):
            src = ids[r]
            bottom = grid[r + h - 1]
            cur = [0] * cols
            for c in range(cols):
                pair = (src[c], bottom[c])
                val = mapping.get(pair)
                if val is None:
                    val = nxt
                    mapping[pair] = nxt
                    nxt += 1
                cur[c] = val
            new_ids.append(cur)
            tcur = tuple(cur)
            if tcur not in seen_rows:
                seen_rows.add(tcur)
                unique_rows.append(cur)
        if nxt == row_count * cols:
            total += all_sub * (row_count * (row_count + 1) // 2)
            break
        if nxt == 1:
            total += cols
        else:
            concat = []
            sep = nxt
            for idx, urow in enumerate(unique_rows):
                concat.extend(urow)
                if idx + 1 < len(unique_rows):
                    concat.append(sep)
                    sep += 1
            total += len(unique_rows) * all_sub - dup_substrings_sa(concat)
        ids = new_ids
    _GRID_CACHE[key] = total
    return total


def oracle(text):
    cases = parse_input(text)
    lines = []
    for idx, (rows, cols, grid) in enumerate(cases, start=1):
        ans = solve_one_sa(grid)
        if rows * cols <= 25:
            check = brute_distinct(grid)
            assert ans == check, f"oracle mismatch on case {idx}: sa={ans} brute={check}"
        lines.append(f"Case #{idx}: {ans}")
    return "\n".join(lines) + ("\n" if lines else "")


def fmt_cases(matrices, sep="\n", eol="\n"):
    parts = [str(len(matrices))]
    for grid in matrices:
        parts.append(f"{len(grid)} {len(grid[0])}")
        parts.extend(grid)
    return sep.join(parts) + eol


def make_all_same(n, m, ch="A"):
    return [ch * m for _ in range(n)]


def make_identity(n, m, bg="A", fg="B"):
    return ["".join(fg if r == c else bg for c in range(m)) for r in range(n)]


def make_checker(n, m, a="A", b="B"):
    return ["".join(a if (r + c) % 2 == 0 else b for c in range(m)) for r in range(n)]


def make_two_diag(n, m):
    return ["".join("B" if (r + c) % 128 in (0, 64) else "A" for c in range(m)) for r in range(n)]


def make_mod_lower(n, m, mod=7):
    return ["".join("B" if c <= r and (r - c) % mod == 0 else "A" for c in range(m)) for r in range(n)]


def make_slow_tri(n, m):
    return ["".join(chr(ord("A") + ((r + c) % 2)) if c < r else "A" for c in range(m)) for r in range(n)]


def make_star_trap(n, m):
    rows = []
    for r in range(n):
        line = []
        for c in range(m):
            if c % 2 == 0:
                line.append("A")
            elif (c // 2) == (r // 2):
                line.append("B")
            else:
                line.append("A")
        rows.append("".join(line))
    return rows


def make_star_high_deg(n, m):
    rows = []
    for r in range(n):
        line = []
        for c in range(m):
            if c % 2 == 0:
                line.append("A")
            else:
                k = c // 2
                if r < 6 and ((k >> r) & 1):
                    line.append("B")
                elif r == k:
                    line.append("C")
                else:
                    line.append("A")
        rows.append("".join(line))
    return rows


def make_random(rng, n, m, alphabet=26):
    letters = [chr(ord("A") + i) for i in range(alphabet)]
    return ["".join(rng.choice(letters) for _ in range(m)) for _ in range(n)]


def make_late_split(n, m):
    top = ["A" * m for _ in range(n - 1)]
    last = "".join(chr(ord("A") + (c % 26)) for c in range(m))
    return top + [last]


def make_thue_morse(n, m):
    rows = []
    for r in range(n):
        line = []
        for c in range(m):
            val = ((r ^ c).bit_count()) & 1
            line.append("B" if val else "A")
        rows.append("".join(line))
    return rows


def make_fibonacci_shifted(n, m):
    a, b = "A", "B"
    while len(b) < n + m:
        a, b = b, b + a
    return [b[r:r + m] for r in range(n)]


def make_transposed(grid):
    rows = len(grid)
    cols = len(grid[0])
    return ["".join(grid[r][c] for r in range(rows)) for c in range(cols)]


def make_random_block(rng, _per_seed):
    count = rng.randint(2, 6)
    mats = []
    for _ in range(count):
        n = rng.randint(1, 14)
        m = rng.randint(1, 14)
        alpha = rng.choice([1, 2, 2, 3, 4, 6, 13, 26])
        mats.append(make_random(rng, n, m, alpha))
    return fmt_cases(mats)


def build_suite():
    suite = Suite(
        "DSUBMTR",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=320000,
        max_output_bytes=12000,
    )

    suite.sample(
        "2\n"
        "2 2\n"
        "AB\n"
        "BA\n"
        "3 3\n"
        "ABA\n"
        "BAA\n"
        "AAA\n"
    )

    suite.add("02_tiny", "single_a", fmt_cases([make_all_same(1, 1, "A")]))
    suite.add("02_tiny", "single_z", fmt_cases([make_all_same(1, 1, "Z")]))
    suite.add("02_tiny", "pair_shapes", fmt_cases([
        ["AA"], ["AB"], ["A", "A"], ["A", "B"],
        ["AA", "AA"], ["AB", "CD"], ["AA", "BB"], ["AB", "AB"],
    ]))

    suite.add("03_boundary", "one_by_max", fmt_cases([
        make_all_same(1, 128, "A"),
        ["".join(chr(ord("A") + (c % 26)) for c in range(128))],
    ]))
    suite.add("03_boundary", "max_by_one", fmt_cases([
        make_all_same(128, 1, "Z"),
        [chr(ord("A") + (r % 26)) for r in range(128)],
    ]))
    suite.add("03_boundary", "near_max_rect", fmt_cases([
        make_checker(2, 128),
        make_checker(128, 2),
        make_identity(127, 128),
        make_identity(128, 127),
    ]))

    suite.add("04_structured", "all_equal_max", fmt_cases([
        make_all_same(128, 128, "A"),
        make_all_same(128, 128, "Z"),
    ]))
    suite.add("04_structured", "checker_and_stripes", fmt_cases([
        make_checker(128, 128),
        [("A" if r % 2 == 0 else "B") * 128 for r in range(128)],
        ["AB" * 64 for _ in range(128)],
    ]))
    suite.add("04_structured", "sorted_and_rev", fmt_cases([
        ["".join(chr(ord("A") + min(25, (r + c) // 10)) for c in range(128)) for r in range(128)],
        ["".join(chr(ord("Z") - min(25, (r + c) // 10)) for c in range(128)) for r in range(128)],
    ]))

    suite.add("05_adversarial", "identity_max", fmt_cases([make_identity(128, 128)]))
    suite.add("05_adversarial", "mod7_lower", fmt_cases([make_mod_lower(128, 128, 7)]))
    suite.add("05_adversarial", "two_diag", fmt_cases([make_two_diag(128, 128)]))
    suite.add("05_adversarial", "slow_tri", fmt_cases([make_slow_tri(128, 128)]))
    suite.add("05_adversarial", "star_trap", fmt_cases([make_star_trap(128, 128)]))
    suite.add("05_adversarial", "star_high_deg", fmt_cases([make_star_high_deg(128, 128)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    ex_2x2 = []
    for mask in range(16):
        ex_2x2.append([
            ("B" if (mask & 1) else "A") + ("B" if (mask & 2) else "A"),
            ("B" if (mask & 4) else "A") + ("B" if (mask & 8) else "A"),
        ])
    suite.add("07_exhaustive", "all_2x2_binary", fmt_cases(ex_2x2))
    ex_1x4 = [["".join("B" if (mask >> i) & 1 else "A" for i in range(4))] for mask in range(16)]
    suite.add("07_exhaustive", "all_1x4_binary", fmt_cases(ex_1x4))
    ex_4x1 = [["B" if (mask >> i) & 1 else "A" for i in range(4)] for mask in range(16)]
    suite.add("07_exhaustive", "all_4x1_binary", fmt_cases(ex_4x1))

    rng_big = random.Random(20260801)
    max_input_mats = [
        make_random(rng_big, 128, 128, 26) for _ in range(8)
    ] + [
        make_random(rng_big, 128, 128, 2) for _ in range(6)
    ] + [
        make_all_same(128, 128, "M"),
        make_checker(128, 128),
        make_identity(128, 128),
        make_two_diag(128, 128),
        make_mod_lower(128, 128, 7),
        make_slow_tri(128, 128),
    ]
    suite.add("08_max_input", "twenty_128x128", fmt_cases(max_input_mats))

    rng_out = random.Random(20260901)
    out_mats = [make_random(rng_out, rng_out.randint(1, 5), rng_out.randint(1, 5), 26) for _ in range(1000)]
    suite.add("09_max_output", "thousand_cases", fmt_cases(out_mats))

    suite.add(
        "10_format",
        "blank_lines_spaces",
        "\n  3  \n\n  2   2   \nAB  \n\nBA\n\n   3\t3\nABA\nBAA\nAAA  \n\n1\t1\nZ\n",
    )

    suite.add("11_state", "mixed_reset", fmt_cases([
        make_identity(128, 128),
        make_all_same(1, 1, "A"),
        make_all_same(128, 128, "B"),
        make_checker(128, 128),
        make_identity(1, 128),
        make_all_same(128, 1, "C"),
        ["AB", "BA"],
        ["ABA", "BAA", "AAA"],
    ]))

    rng_num = random.Random(20261201)
    suite.add("12_numeric", "extrema", fmt_cases([
        make_all_same(1, 1, "A"),
        make_all_same(128, 128, "A"),
        make_random(rng_num, 128, 128, 26),
        ["".join(chr(ord("A") + i) for i in range(26))],
    ]))

    rng_long = random.Random(20261301)
    long_mats = [
        make_identity(128, 128),
        make_mod_lower(128, 128, 7),
        make_slow_tri(128, 128),
        make_two_diag(128, 128),
        make_star_trap(128, 128),
        make_star_high_deg(128, 128),
    ] * 3 + [
        make_random(rng_long, 128, 128, 2) for _ in range(4)
    ] + [
        make_random(rng_long, 128, 128, 26) for _ in range(3)
    ]
    suite.add("13_long_run", "twentyfive_hard_max", fmt_cases(long_mats))

    rng_ext = random.Random(20261401)
    ext_mats = [
        make_identity(128, 128),
        make_transposed(make_slow_tri(128, 128)),
        make_random(rng_ext, 128, 128, 26),
        make_all_same(128, 128, "Z"),
        make_random(rng_ext, 128, 127, 2),
        make_random(rng_ext, 127, 128, 2),
        make_all_same(1, 128, "A"),
        make_all_same(128, 1, "Z"),
    ]
    suite.add("14_extreme", "combined_maxima", fmt_cases(ext_mats))

    env_text = (
        "0003\r\n"
        "002\t002  \r\n"
        "AB\r\n"
        "BA\r\n"
        "\r\n"
        "003 003\r\n"
        "ABA\r\n"
        "BAA\r\n"
        "AAA\r\n"
        "001 001\r\n"
        "Q"
    )
    suite.add(
        "15_envelope",
        "crlf_zeros_no_eof_nl",
        env_text,
        expected="Case #1: 7\nCase #2: 22\nCase #3: 1\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "No recursive calls exist; row refinement and automaton walks are fully iterative for N,M <= 128.",
    )

    rng_mem = random.Random(20261701)
    mem_mats = [make_random(rng_mem, 128, 128, 3) for _ in range(18)]
    suite.add("17_memory", "buffer_refill_18x128", fmt_cases(mem_mats))

    suite.skip(
        "18_precision",
        "Exact integer counting up to 68161536 uses no floating point, rounding, or modular arithmetic.",
    )

    suite.add("19_collision", "thue_morse_fib_star", fmt_cases([
        make_thue_morse(128, 128),
        make_fibonacci_shifted(128, 128),
        make_star_high_deg(128, 128),
    ]))

    suite.add("20_heuristic_trap", "traps", fmt_cases([
        make_late_split(128, 128),
        make_late_split(16, 16),
        ["AAXAA", "BBXBB", "AAXAA"],
        ["ABA", "BAB", "ABA", "BAB", "AAA", "BBB", "ABA"],
        make_transposed(["ABA", "BAB", "ABA", "BAB", "AAA", "BBB", "ABA"]),
        ["".join(chr(ord("A") + i) for i in range(26))],
        ["ABBA", "BAAB", "ABBA", "BAAB"],
        ["AAAA", "AAAB", "AAAA", "AAAB"],
    ]))

    assert brute_distinct(["AB", "BA"]) == 7
    assert brute_distinct(["ABA", "BAA", "AAA"]) == 22

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases "
        f"({report['unique_inputs']} unique, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B, "
        f"seeds={report['random_seed_count']})"
    )


if __name__ == "__main__":
    build_suite()
