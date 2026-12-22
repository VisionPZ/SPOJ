#!/usr/bin/env python3
import itertools
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INT64_MAX = (1 << 63) - 1


def parse_case(text):
    i = 0
    length = len(text)
    while i < length and text[i] <= " ":
        i += 1
    j = i
    while j < length and "0" <= text[j] <= "9":
        j += 1
    n = int(text[i:j])
    i = j
    while i < length and text[i] <= " ":
        i += 1
    j = i
    while j < length and "a" <= text[j] <= "z":
        j += 1
    word = text[i:j]
    i = j
    letters = []
    while i < length and len(letters) < n * n:
        ch = text[i]
        if "a" <= ch <= "z":
            letters.append(ch)
        i += 1
    assert len(letters) == n * n
    grid = ["".join(letters[r * n : (r + 1) * n]) for r in range(n)]
    return n, word, grid


def brute_oracle(text):
    n, word, grid = parse_case(text)
    m = len(word)
    total = 0
    lines = []
    for r in range(n):
        lines.append(grid[r])
    for c in range(n):
        lines.append("".join(grid[r][c] for r in range(n)))
    for d in range(-(n - 1), n):
        r = d if d >= 0 else 0
        c = 0 if d >= 0 else -d
        chars = []
        while r < n and c < n:
            chars.append(grid[r][c])
            r += 1
            c += 1
        lines.append("".join(chars))
    for s in range(2 * n - 1):
        r = 0 if s < n else s - n + 1
        c = s if s < n else n - 1
        chars = []
        while r < n and c >= 0:
            chars.append(grid[r][c])
            r += 1
            c -= 1
        lines.append("".join(chars))
    target = tuple(word)
    target_rev = tuple(reversed(word))
    for line in lines:
        if len(line) < m:
            continue
        for comb in itertools.combinations(line, m):
            if comb == target:
                total += 1
            if comb == target_rev:
                total += 1
    return f"{total}\n"


def count_subseq_fast(seq, word, pos_map, w_len, is_single_char, has_adj_dup):
    if len(seq) < w_len:
        return 0
    if is_single_char:
        cnt = seq.count(word[0])
        return math.comb(cnt, w_len) if cnt >= w_len else 0
    if not has_adj_dup:
        dp = [0] * (w_len + 1)
        dp[0] = 1
        i = 0
        length = len(seq)
        while i < length:
            ch = seq[i]
            j = i + 1
            while j < length and seq[j] == ch:
                j += 1
            if ch in pos_map:
                mult = j - i
                for p in pos_map[ch]:
                    dp[p] += mult * dp[p - 1]
            i = j
        return dp[w_len]
    dp = [0] * (w_len + 1)
    dp[0] = 1
    for ch in seq:
        if ch in pos_map:
            for p in pos_map[ch]:
                dp[p] += dp[p - 1]
    return dp[w_len]


def has_adjacent_duplicate(word):
    for i in range(len(word) - 1):
        if word[i] == word[i + 1]:
            return True
    return False


def oracle(text):
    n, word, grid = parse_case(text)
    m = len(word)
    word_rev = word[::-1]
    word_set = set(word)
    is_pal = word == word_rev
    is_single = len(word_set) == 1
    req = {ch: word.count(ch) for ch in word_set}
    fwd_map = {
        ch: [i + 1 for i in range(m - 1, -1, -1) if word[i] == ch]
        for ch in word_set
    }
    bwd_map = {
        ch: [i + 1 for i in range(m - 1, -1, -1) if word_rev[i] == ch]
        for ch in word_set
    }
    fwd_adj = has_adjacent_duplicate(word)
    bwd_adj = has_adjacent_duplicate(word_rev)

    if is_single:
        ch0 = word[0]
        total = 0
        for r in range(n):
            c = grid[r].count(ch0)
            if c >= m:
                total += math.comb(c, m)
        for col in range(n):
            c = sum(1 for r in range(n) if grid[r][col] == ch0)
            if c >= m:
                total += math.comb(c, m)
        for d in range(-(n - 1), n):
            r = d if d >= 0 else 0
            col = 0 if d >= 0 else -d
            c = 0
            while r < n and col < n:
                if grid[r][col] == ch0:
                    c += 1
                r += 1
                col += 1
            if c >= m:
                total += math.comb(c, m)
        for s in range(2 * n - 1):
            r = 0 if s < n else s - n + 1
            col = s if s < n else n - 1
            c = 0
            while r < n and col >= 0:
                if grid[r][col] == ch0:
                    c += 1
                r += 1
                col -= 1
            if c >= m:
                total += math.comb(c, m)
        total *= 2
        assert total <= INT64_MAX
        return f"{total}\n"

    total_grid = {ch: 0 for ch in word_set}
    for row in grid:
        for ch in word_set:
            total_grid[ch] += row.count(ch)
    for ch, need in req.items():
        if total_grid[ch] < need:
            return "0\n"

    def line_ok(seq):
        if len(seq) < m:
            return False
        for ch, need in req.items():
            if seq.count(ch) < need:
                return False
        return True

    def eval_line(seq):
        if not line_ok(seq):
            return 0
        ans = count_subseq_fast(seq, word, fwd_map, m, False, fwd_adj)
        if not is_pal:
            ans += count_subseq_fast(seq, word_rev, bwd_map, m, False, bwd_adj)
        return ans

    total = 0
    for r in range(n):
        total += eval_line(grid[r])
    cols = ["".join(col) for col in zip(*grid)]
    for col in cols:
        total += eval_line(col)
    for d in range(-(n - 1), n):
        r = d if d >= 0 else 0
        col = 0 if d >= 0 else -d
        if n - max(r, col) < m:
            continue
        seq = "".join(grid[r + k][col + k] for k in range(n - max(r, col)))
        total += eval_line(seq)
    for s in range(2 * n - 1):
        r = 0 if s < n else s - n + 1
        col = s if s < n else n - 1
        steps = s + 1 if s < n else 2 * n - 1 - s
        if steps < m:
            continue
        seq = "".join(grid[r + k][col - k] for k in range(steps))
        total += eval_line(seq)
    if is_pal:
        total *= 2
    assert total <= INT64_MAX
    return f"{total}\n"


def format_case(n, word, grid):
    return f"{n} {word}\n" + "\n".join(grid) + "\n"


def uniform_grid(n, ch):
    row = ch * n
    return [row] * n


def random_case(rng, n_range=(2, 40), m_range=(2, 10), alpha_sizes=(2, 3, 5, 10, 26)):
    n = rng.randint(n_range[0], n_range[1])
    m = rng.randint(m_range[0], m_range[1])
    alpha_sz = rng.choice(alpha_sizes)
    alpha = "abcdefghijklmnopqrstuvwxyz"[:alpha_sz]
    if rng.random() < 0.25:
        half = (m + 1) // 2
        prefix = "".join(rng.choices(alpha, k=half))
        word = prefix + prefix[: m - half][::-1]
    else:
        word = "".join(rng.choices(alpha, k=m))
    if len(set(word)) == 1 and n > 6 and m >= 5:
        m = min(m, 4)
        word = word[:m]
    grid = []
    if len(set(word)) <= 2 and n > 15:
        fill_alpha = "abcdefghijklmnopqrstuvwxyz"
        for _ in range(n):
            grid.append("".join(rng.choices(fill_alpha, k=n)))
    else:
        for _ in range(n):
            grid.append("".join(rng.choices(alpha, k=n)))
    text = format_case(n, word, grid)
    val = int(oracle_raw_check(text))
    if val > INT64_MAX:
        grid = ["".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=n)) for _ in range(n)]
        text = format_case(n, "abcdefghij"[:m], grid)
    return text


def oracle_raw_check(text):
    try:
        return oracle(text).strip()
    except AssertionError:
        return str(INT64_MAX + 1)


def self_check():
    samples = [
        ("2 aa\naa\naa\n", "12\n"),
        ("3 aa\naaa\naaa\naaa\n", "56\n"),
        (
            "8 silba\n"
            "siolobba\n"
            "oooaoooo\n"
            "oooboooo\n"
            "aooooooo\n"
            "oboloooo\n"
            "oolooooo\n"
            "oooioooo\n"
            "ooossooo\n",
            "4\n",
        ),
    ]
    for inp, exp in samples:
        assert brute_oracle(inp) == exp
        assert oracle(inp) == exp
    rng = random.Random(12345)
    for _ in range(80):
        n = rng.randint(2, 6)
        m = rng.randint(2, min(4, n + 1))
        alpha = "abcde"[: rng.randint(2, 4)]
        word = "".join(rng.choices(alpha, k=m))
        grid = ["".join(rng.choices(alpha, k=n)) for _ in range(n)]
        text = format_case(n, word, grid)
        assert oracle(text) == brute_oracle(text)


def main():
    self_check()
    suite = Suite(
        "EIGHT",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=1001016,
        max_output_bytes=20,
    )

    suite.add("01_sample", "sample1", "2 aa\naa\naa\n", expected="12\n")
    suite.add("01_sample", "sample2", "3 aa\naaa\naaa\naaa\n", expected="56\n")
    suite.add(
        "01_sample",
        "sample3",
        "8 silba\n"
        "siolobba\n"
        "oooaoooo\n"
        "oooboooo\n"
        "aooooooo\n"
        "oboloooo\n"
        "oolooooo\n"
        "oooioooo\n"
        "ooossooo\n",
        expected="4\n",
    )

    suite.add("02_tiny", "no_match", format_case(2, "ab", ["zz", "zz"]))
    suite.add("02_tiny", "row_only", format_case(2, "ab", ["ab", "zz"]))
    suite.add("02_tiny", "col_only", format_case(2, "ab", ["az", "bz"]))
    suite.add("02_tiny", "main_diag", format_case(2, "ab", ["az", "zb"]))
    suite.add("02_tiny", "anti_diag", format_case(2, "ab", ["za", "bz"]))
    suite.add("02_tiny", "word_longer", format_case(2, "abc", ["ab", "ca"]))
    suite.add("02_tiny", "reverse_row", format_case(2, "ab", ["ba", "zz"]))

    suite.add("03_boundary", "n9_m10_zero", format_case(9, "abcdefghij", uniform_grid(9, "a")))
    suite.add(
        "03_boundary",
        "n10_m10_diag",
        format_case(
            10,
            "abcdefghij",
            [
                "".join(
                    "abcdefghij"[r] if r == c else "z"
                    for c in range(10)
                )
                for r in range(10)
            ],
        ),
    )
    suite.add(
        "03_boundary",
        "n10_m10_anti_rev",
        format_case(
            10,
            "abcdefghij",
            [
                "".join(
                    "jihgfedcba"[r] if r + c == 9 else "z"
                    for c in range(10)
                )
                for r in range(10)
            ],
        ),
    )
    suite.add("03_boundary", "m2_n1000_all_a", format_case(1000, "aa", uniform_grid(1000, "a")))
    suite.add("03_boundary", "n10_m10_all_a_no_b", format_case(10, "aaaaaaaaab", uniform_grid(10, "a")))
    suite.add(
        "03_boundary",
        "corner_miss_short_diag",
        format_case(
            5,
            "abc",
            [
                "azzzz",
                "zbzzz",
                "zzzzz",
                "zzzzz",
                "zzzzz",
            ],
        ),
    )
    suite.add(
        "03_boundary",
        "exact_n_fit_row_rev",
        format_case(
            10,
            "abcdefghij",
            ["jihgfedcba"] + ["z" * 10 for _ in range(9)],
        ),
    )
    suite.add(
        "03_boundary",
        "exact_n_fit_col_up",
        format_case(
            10,
            "abcdefghij",
            ["jihgfedcba"[r] + "z" * 9 for r in range(10)],
        ),
    )

    suite.add("04_structured", "all_equal_pal", format_case(10, "aba", uniform_grid(10, "a")))
    suite.add(
        "04_structured",
        "checkerboard_ab",
        format_case(
            20,
            "ab",
            ["".join("a" if (r + c) % 2 == 0 else "b" for c in range(20)) for r in range(20)],
        ),
    )
    suite.add(
        "04_structured",
        "row_stripes",
        format_case(30, "abab", [("a" if r % 2 == 0 else "b") * 30 for r in range(30)]),
    )
    suite.add(
        "04_structured",
        "col_stripes",
        format_case(30, "abab", ["".join("a" if c % 2 == 0 else "b" for c in range(30)) for _ in range(30)]),
    )
    suite.add(
        "04_structured",
        "main_diag_stripes",
        format_case(30, "aba", ["".join("a" if (r - c) % 2 == 0 else "b" for c in range(30)) for r in range(30)]),
    )
    suite.add(
        "04_structured",
        "anti_diag_stripes",
        format_case(30, "bab", ["".join("a" if (r + c) % 2 == 0 else "b" for c in range(30)) for r in range(30)]),
    )
    suite.add(
        "04_structured",
        "border_only",
        format_case(
            15,
            "abcde",
            [
                "".join(
                    "abcde"[(r + c) % 5] if r in (0, 14) or c in (0, 14) else "z"
                    for c in range(15)
                )
                for r in range(15)
            ],
        ),
    )
    suite.add(
        "04_structured",
        "identity_pal",
        format_case(
            25,
            "abba",
            ["".join("a" if r == c else ("b" if abs(r - c) == 1 else "z") for c in range(25)) for r in range(25)],
        ),
    )

    diag_stripes_1000 = [
        "".join("a" if ((r + c) // 400) % 2 == 0 else "b" for c in range(1000))
        for r in range(1000)
    ]
    suite.add("05_adversarial", "diag_stripes_ab_1000", format_case(1000, "ababababab", diag_stripes_1000))

    split_ab_1000 = ["a" * (1000 - r) + "b" * r for r in range(1000)]
    suite.add("05_adversarial", "split_ab_1000", format_case(1000, "ababababab", split_ab_1000))

    stripe3_1000 = ["a" * 334 + "b" * 333 + "a" * 333 for _ in range(1000)]
    suite.add("05_adversarial", "stripe3_ab_1000", format_case(1000, "ababababab", stripe3_1000))

    two_b_rows = ["a" * 1000 for _ in range(1000)]
    two_b_rows[0] = "b" + "a" * 999
    two_b_rows[1] = "aa" + "b" + "a" * 997
    suite.add("05_adversarial", "aa_two_b_noncollinear", format_case(1000, "aaaaaaaabb", two_b_rows))

    rng_adv = random.Random(9001)
    suite.add(
        "05_adversarial",
        "ab_no_c_1000",
        format_case(1000, "ababababac", [("ab" * 500 if r % 2 == 0 else "ba" * 500) for r in range(1000)]),
    )
    suite.add(
        "05_adversarial",
        "rand_distinct_1000",
        format_case(
            1000,
            "abcdefghij",
            ["".join(rng_adv.choices("abcdefghijklmnopqrstuvwxyz", k=1000)) for _ in range(1000)],
        ),
    )

    def make_rand(rng, _per_seed):
        return random_case(rng, n_range=(2, 45), m_range=(2, 10))

    suite.random_cases(make_rand, seeds=32, per_seed=1)

    for bits in range(16):
        g = [
            ("b" if (bits & 1) else "a") + ("b" if (bits & 2) else "a"),
            ("b" if (bits & 4) else "a") + ("b" if (bits & 8) else "a"),
        ]
        ab_text = format_case(2, "ab", g)
        if ab_text not in [c["text"] for c in suite.cases]:
            suite.add("07_exhaustive", f"ab_{bits:02d}", ab_text, expected=brute_oracle(ab_text))
        aa_text = format_case(2, "aa", g)
        if aa_text not in [c["text"] for c in suite.cases]:
            suite.add("07_exhaustive", f"aa_{bits:02d}", aa_text, expected=brute_oracle(aa_text))

    rng_max = random.Random(80808)
    max_in_grid = ["".join(rng_max.choices("abcdefghijklmnopqrstuvwxyz", k=1000)) for _ in range(1000)]
    suite.add("08_max_input", "full_1000_m10", format_case(1000, "abcdefghij", max_in_grid))

    suite.add("09_max_output", "all_a_1000_m6", format_case(1000, "aaaaaa", uniform_grid(1000, "a")))
    suite.add("09_max_output", "all_a_1000_m5", format_case(1000, "aaaaa", uniform_grid(1000, "a")))

    suite.add(
        "10_format",
        "extra_spaces_blank_lines",
        "   5    silba   \n\n"
        "s i o l b\n"
        "o o o o o\n\n"
        "b l o i s\n"
        "  a b c d e  \n"
        "s i l b a\t\n",
    )

    suite.add(
        "11_state",
        "late_match_only",
        format_case(
            12,
            "xyz",
            ["a" * 12 for _ in range(11)] + ["a" * 9 + "xyz"],
        ),
    )

    suite.add("12_numeric", "dp9_overflow_zero", format_case(1000, "aaaaaaaaab", uniform_grid(1000, "a")))
    suite.add("12_numeric", "dp8_overflow_zero", format_case(1000, "aaaaaaaabb", uniform_grid(1000, "a")))
    suite.add("12_numeric", "m10_n100_all_a", format_case(100, "aaaaaaaaaa", uniform_grid(100, "a")))
    one_hole = uniform_grid(1000, "a")
    one_hole[500] = "a" * 500 + "z" + "a" * 499
    suite.add("12_numeric", "near_max_one_hole", format_case(1000, "aaaaaa", one_hole))

    long_run_grid = ["a" * 1000 for _ in range(1000)]
    long_run_grid[0] = "z" * 1000
    suite.add("13_long_run", "full_row_run_z", format_case(1000, "zz", long_run_grid))

    rng_ext = random.Random(141414)
    ext_grid = ["".join(rng_ext.choices("abcdefghijklmnopqrstuvwxyz", k=1000)) for _ in range(1000)]
    suite.add("14_extreme", "pal_m10_n1000", format_case(1000, "abcdeedcba", ext_grid))

    env_text = (
        "  0008\t  silba  \r\n"
        "\r\n"
        "siolobba  \r\n"
        "oooaoooo\r\n"
        "oooboooo\r\n"
        "aooooooo\r\n"
        "oboloooo\r\n"
        "oolooooo\r\n"
        "oooioooo\r\n"
        "ooossooo"
    )
    suite.add("15_envelope", "crlf_leading_zero_no_eof_nl", env_text, expected="4\n", raw=True)

    suite.skip(
        "16_recursion",
        "Statement defines a fixed-size grid subsequence count with no recursive tree, graph, or nested expression structure.",
    )

    rng_mem = random.Random(171717)
    mem_grid = ["".join(rng_mem.choices("abcdefghijklmnopqrstuvwxyz", k=1000)) for _ in range(1000)]
    suite.add("17_memory", "full_1000_dup_m10", format_case(1000, "aabbccddee", mem_grid))

    suite.skip(
        "18_precision",
        "Statement requires only exact non-negative integer counting with no floating-point numbers, rounding, or division.",
    )

    suite.skip(
        "19_collision",
        "Statement uses only 26 lowercase English letters on an N by N grid with no hash table or arbitrary integer keys.",
    )

    suite.add(
        "20_heuristic_trap",
        "skip_and_pal_double_count",
        format_case(
            5,
            "aba",
            [
                "axbxa",
                "xzzzx",
                "bzzzb",
                "xzzzx",
                "axbxa",
            ],
        ),
    )

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"unique={report['unique_inputs']}, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
