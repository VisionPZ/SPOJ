#!/usr/bin/env python3
import itertools
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_BYTES = 10 + 10000 * (6 + 100 + 5)
MAX_OUTPUT_BYTES = 10000 * 4


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    string_count = int(tokens[0])
    season_count = int(tokens[1])
    garden = [""] * string_count
    answers = []
    token_pos = 2
    for _ in range(season_count):
        prune_count = int(tokens[token_pos])
        letters = tokens[token_pos + 1]
        query_pos = int(tokens[token_pos + 2])
        token_pos += 3
        if prune_count > 0:
            if prune_count >= len(garden[0]):
                garden = [""] * string_count
            else:
                garden = [word[:-prune_count] for word in garden]
        garden = [garden[idx] + letters[idx] for idx in range(string_count)]
        ranked = sorted(range(string_count), key=lambda idx: (garden[idx], idx))
        answers.append(str(ranked[query_pos - 1] + 1))
    return "\n".join(answers) + "\n"


def format_case(string_count, seasons):
    lines = [f"{string_count} {len(seasons)}"]
    for prune_count, letters, query_pos in seasons:
        lines.append(f"{prune_count} {letters} {query_pos}")
    return "\n".join(lines) + "\n"


def check_oracle_constants():
    ex1 = (
        "2 4\n"
        "0 aa 1\n"
        "0 ba 1\n"
        "1 ba 2\n"
        "2 aa 2\n"
    )
    assert oracle(ex1) == "1\n2\n1\n2\n"
    ex2_lines = ["26 26"]
    alpha = "abcdefghijklmnopqrstuvwxyz"
    for idx in range(26):
        shifted = alpha[idx:] + alpha[:idx]
        prune = 0 if idx == 0 else 1
        ex2_lines.append(f"{prune} {shifted} {idx + 1}")
    ex2 = "\n".join(ex2_lines) + "\n"
    assert oracle(ex2) == "1\n" * 26
    huge_prune = "3 3\n0 cba 1\n999999999999999999999 aaa 2\n10 bca 3\n"
    assert oracle(huge_prune) == "3\n2\n2\n"


def make_random_block(rng, per_seed):
    string_count = rng.choice([2, 3, 5, 10, 26, 50, 100])
    season_count = per_seed
    alphabet_pool = rng.choice([
        "ab",
        "abc",
        "abcd",
        "abcdefghijklmnopqrstuvwxyz",
    ])
    seasons = []
    cur_len = 0
    for _ in range(season_count):
        mode = rng.random()
        if mode < 0.35:
            prune_count = 0
        elif mode < 0.65:
            prune_count = 1
        elif mode < 0.85:
            prune_count = rng.randint(0, max(1, cur_len))
        else:
            prune_count = rng.randint(cur_len, cur_len + 20)
        cur_len = max(0, cur_len - prune_count) + 1
        letters = "".join(rng.choice(alphabet_pool) for _ in range(string_count))
        query_pos = rng.randint(1, string_count)
        seasons.append((prune_count, letters, query_pos))
    return format_case(string_count, seasons)


def make_exhaustive_cases():
    cases = []
    for s1 in ("aa", "ab", "ba", "bb"):
        seasons = []
        for c2, s2, p2 in itertools.product((0, 1, 2), ("aa", "ab", "ba", "bb"), (1, 2)):
            seasons.append((10, s1, 1))
            seasons.append((c2, s2, p2))
        cases.append((f"n2_start_{s1}", format_case(2, seasons)))
    seasons_n3 = []
    s1_list = ["".join(t) for t in itertools.product("ab", repeat=3)]
    for s1 in s1_list:
        for s2 in ("aaa", "aab", "aba", "baa", "bbb"):
            seasons_n3.append((10, s1, 1))
            seasons_n3.append((0, s2, 2))
            seasons_n3.append((1, s2, 3))
    cases.append(("n3_transitions", format_case(3, seasons_n3)))
    return cases


def build_suite():
    check_oracle_constants()
    suite = Suite(
        "TAP2014F",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    ex1 = (
        "2 4\n"
        "0 aa 1\n"
        "0 ba 1\n"
        "1 ba 2\n"
        "2 aa 2\n"
    )
    suite.sample(ex1)
    alpha = "abcdefghijklmnopqrstuvwxyz"
    ex2 = format_case(
        26,
        [(0 if idx == 0 else 1, alpha[idx:] + alpha[:idx], idx + 1) for idx in range(26)],
    )
    suite.add("01_sample", "example2", ex2)

    suite.add("02_tiny", "min_n_min_t", format_case(2, [(0, "aa", 1)]))
    suite.add("02_tiny", "min_n_tie_p2", format_case(2, [(0, "aa", 2)]))
    suite.add(
        "02_tiny",
        "prune_past_empty",
        format_case(2, [(5, "ba", 1), (10, "aa", 2), (100, "ab", 1)]),
    )
    suite.add(
        "02_tiny",
        "prefix_beats_new_char",
        format_case(2, [(0, "ba", 1), (0, "ab", 1), (0, "az", 2)]),
    )

    suite.add(
        "03_boundary",
        "n2_t10000_no_prune",
        format_case(
            2,
            [(0, "aa", 1) for _ in range(9998)] + [(0, "ba", 1), (0, "ab", 2)],
        ),
    )
    rev100 = "".join(chr(ord("z") - (idx % 26)) for idx in range(100))
    suite.add("03_boundary", "n100_t1_p1", format_case(100, [(0, rev100, 1)]))
    suite.add("03_boundary", "n100_t1_p100", format_case(100, [(0, "a" * 100, 100)]))
    exact_prune = []
    for block in range(10):
        for step in range(9):
            exact_prune.append((0, "".join(chr(ord("a") + (step + i) % 10) for i in range(10)), (block % 10) + 1))
        exact_prune.append((10, "abcdefghij", 1))
    suite.add("03_boundary", "exact_prune_to_zero", format_case(10, exact_prune))
    past_zero = []
    for block in range(10):
        for step in range(9):
            past_zero.append((0, "".join(chr(ord("a") + (step * 3 + i) % 10) for i in range(10)), 10 - (block % 10)))
        past_zero.append((11, "jihgfedcba", 10))
    suite.add("03_boundary", "prune_one_past_zero", format_case(10, past_zero))

    suite.add(
        "04_structured",
        "all_equal_letters",
        format_case(50, [(0 if i % 20 != 0 else 5, "m" * 50, (i % 50) + 1) for i in range(200)]),
    )
    suite.add(
        "04_structured",
        "all_distinct_sorted",
        format_case(26, [(0, alpha, 1)] + [(0, alpha[::-1], (i % 26) + 1) for i in range(199)]),
    )
    suite.add(
        "04_structured",
        "all_distinct_reverse",
        format_case(
            26,
            [(0 if i % 2 == 0 else 1, alpha[::-1] if i % 4 < 2 else alpha, (i % 26) + 1) for i in range(200)],
        ),
    )
    sawtooth = []
    for rep in range(20):
        for step in range(19):
            row = "".join(chr(ord("a") + ((step + i) % 26)) for i in range(40))
            sawtooth.append((0, row, ((rep + step) % 40) + 1))
        sawtooth.append((19, "z" * 20 + "a" * 20, 40))
    suite.add("04_structured", "sawtooth_prune", format_case(40, sawtooth))
    alt_prune = []
    for step in range(400):
        c = 0 if step % 2 == 0 else 1
        row = "".join("a" if (i + step) % 3 == 0 else "b" for i in range(60))
        alt_prune.append((c, row, (step % 60) + 1))
    suite.add("04_structured", "alternating_prune_0_1", format_case(60, alt_prune))
    clustered = []
    for step in range(300):
        if step < 100:
            row = "a" * 40 + "b" * 40
        elif step < 200:
            row = "".join(chr(ord("a") + (i % 2)) for i in range(80))
        else:
            row = "".join(chr(ord("a") + ((i + step) % 4)) for i in range(80))
        clustered.append((0 if step % 5 != 0 else 3, row, (step % 80) + 1))
    suite.add("04_structured", "clustered_groups", format_case(80, clustered))

    late_tie = [(0, "a" * 100, 100) for _ in range(9998)]
    late_tie.append((0, "".join(chr(ord("z") - (i % 26)) for i in range(100)), 1))
    late_tie.append((1, "".join(chr(ord("a") + (i % 26)) for i in range(100)), 100))
    suite.add("05_adversarial", "late_tiebreak_deep", format_case(100, late_tie))
    churn = []
    for step in range(5000):
        c = 0 if step == 0 else 1
        if step % 2 == 0:
            row = "".join("a" if i < 50 else "z" for i in range(100))
        else:
            row = "".join("z" if i < 50 else "a" for i in range(100))
        churn.append((c, row, 50 if step % 2 == 0 else 51))
    suite.add("05_adversarial", "rapid_rank_churn", format_case(100, churn))
    deep_undo = [(0, "".join(chr(ord("a") + ((step // 100 == i) % 2)) for i in range(100)), 1) for step in range(4999)]
    deep_undo.append((4999, "".join(chr(ord("z") - (i % 26)) for i in range(100)), 1))
    for step in range(5000):
        deep_undo.append((0 if step % 2 == 0 else 1, "a" * 50 + "b" * 50, 100))
    suite.add("05_adversarial", "deep_undo_and_regrow", format_case(100, deep_undo))
    gradual = []
    for step in range(10000):
        if step % 100 == 0 and step < 9900:
            target = step // 100
            row = "".join("b" if i == target else "a" for i in range(100))
        else:
            row = "a" * 100
        gradual.append((0, row, (step % 100) + 1))
    suite.add("05_adversarial", "gradual_rank_split", format_case(100, gradual))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_seasons = [(10000, "a" * 100, 100) for _ in range(10000)]
    suite.add("08_max_input", "max_bytes_full_prune", format_case(100, max_in_seasons))
    max_in_grow = [(9999 if step % 200 == 199 else 0, "a" * 100, 100) for step in range(10000)]
    suite.add("08_max_input", "max_bytes_deep_grow", format_case(100, max_in_grow))

    max_out_seasons = [(0, "a" * 100, 100) for _ in range(10000)]
    suite.add("09_max_output", "all_id_100", format_case(100, max_out_seasons))

    suite.add(
        "10_format",
        "extra_spaces",
        "  2   4  \n   0   aa   1  \n  0  ba   1\n   1   ba  2  \n  2  aa   2   \n",
    )
    suite.add(
        "10_format",
        "blank_lines",
        "2 4\n\n0 aa 1\n\n\n0 ba 1\n\n1 ba 2\n\n2 aa 2\n\n",
    )
    suite.add(
        "10_format",
        "crlf_lines",
        "2 4\r\n0 aa 1\r\n0 ba 1\r\n1 ba 2\r\n2 aa 2\r\n",
        expected="1\n2\n1\n2\n",
        raw=True,
    )

    state_block = [
        (0, "baacdb", 1),
        (0, "aabbcc", 3),
        (1, "zyxwvu", 6),
        (0, "aaaaaa", 4),
        (2, "cbafed", 2),
    ]
    repeated_blocks = []
    for _ in range(5):
        repeated_blocks.append((1000, "abcdef", 1))
        repeated_blocks.extend(state_block)
    suite.add("11_state", "repeated_reset_blocks", format_case(6, repeated_blocks))
    regrow = []
    for _ in range(100):
        regrow.append((0, "".join(chr(ord("a") + (i % 26)) for i in range(50)), 1))
    regrow.append((100, "".join(chr(ord("z") - (i % 26)) for i in range(50)), 1))
    for step in range(100):
        regrow.append((0, "a" * 50, (step % 50) + 1))
    suite.add("11_state", "grow_truncate_regrow", format_case(50, regrow))

    huge_c_values = [
        0,
        1,
        9999,
        10000,
        10001,
        (1 << 31) - 1,
        1 << 31,
        (1 << 32) - 1,
        1 << 32,
        10 ** 12,
        (1 << 63) - 1,
        1 << 63,
        (1 << 64) - 1,
        10 ** 30,
        10 ** 100,
    ]
    numeric_seasons = []
    for idx, c_val in enumerate(huge_c_values):
        row = "cba" if idx % 2 == 0 else "abc"
        numeric_seasons.append((c_val, row, (idx % 3) + 1))
        numeric_seasons.append((0, "bba", 2))
        numeric_seasons.append((0, "aab", 3))
    suite.add("12_numeric", "huge_prune_counts", format_case(3, numeric_seasons))

    long_run = []
    for step in range(10000):
        if step % 2 == 0:
            row = "".join(chr(ord("a") + ((i + step) % 2)) for i in range(100))
            long_run.append((0 if step < 2 else 1, row, (step % 100) + 1))
        else:
            row = "".join(chr(ord("z") - ((i + step) % 2)) for i in range(100))
            long_run.append((1, row, 100 - (step % 100)))
    suite.add("13_long_run", "max_n_max_t_full_sort", format_case(100, long_run))

    extreme = []
    for step in range(10000):
        if step < 5000:
            c = 0
            if step % 50 == 0:
                row = "".join(chr(ord("a") + ((i // 5 + step) % 2)) for i in range(100))
            else:
                row = "a" * 100
        else:
            c = 1 if step % 3 != 0 else 2
            row = "".join(chr(ord("a") + ((i * 7 + step) % 26)) for i in range(100))
        extreme.append((c, row, 100))
    suite.add("14_extreme", "combined_max", format_case(100, extreme))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2 4\n0 aa 1\n0 ba 1\n1 ba 2\n2 aa 2",
        expected="1\n2\n1\n2\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "002\t004  \r\n\r\n  0000\taa\t001\r\n00\tba\t01  \r\n0001\tba\t002\r\n0002\taa\t002",
        expected="1\n2\n1\n2\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "thousand_digit_prune",
        format_case(4, [(0, "dcba", 1), (10 ** 999, "abba", 2), (0, "zxyw", 4)]),
    )

    suite.skip(
        "16_recursion",
        "iterative flat stack simulation processes each season in a loop with zero recursive calls",
    )

    max_mem = []
    for step in range(10000):
        if step % 100 == 0 and step < 9900:
            row = "".join("b" if i == step // 100 else "a" for i in range(100))
        else:
            row = "".join(chr(ord("a") + ((i + step) % 26)) for i in range(100))
        max_mem.append((0, row, (step % 100) + 1))
    suite.add("17_memory", "max_stack_depth_10000", format_case(100, max_mem))

    suite.skip(
        "18_precision",
        "statement uses only exact lowercase strings and integer counts with no floating point values",
    )
    suite.skip(
        "19_collision",
        "solution uses flat fixed-size arrays indexed by rank and letter with no hash table container",
    )
    suite.skip(
        "20_heuristic_trap",
        "problem asks for an exact lexicographical order simulation per season with no greedy or heuristic choice",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
