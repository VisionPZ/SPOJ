#!/usr/bin/env python3
import collections
import functools
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 300000
MAX_H = 1000000
MAX_T = 3
MAX_INPUT_BYTES = 2 + MAX_T * (7 + MAX_N * 8)
MAX_OUTPUT_BYTES = MAX_T * (len(str((MAX_N - 1) * MAX_H)) + 1)

SAMPLE_INPUT = """3
5
0 1 0 1 0
3
0 7 0
5
1 0 1 0 1
"""


@functools.lru_cache(None)
def is_winning_state(sorted_positive):
    if not sorted_positive:
        return False
    highest = sorted_positive[-1]
    rest = sorted_positive[:-1]
    for reduced in range(highest):
        if reduced > 0:
            nxt = tuple(sorted(rest + (reduced,)))
        else:
            nxt = rest
        if not is_winning_state(nxt):
            return True
    return False


def brute_game_ways(heights):
    pos = tuple(sorted(h for h in heights if h > 0))
    if not pos:
        return 0
    highest = pos[-1]
    freq = pos.count(highest)
    rest = pos[:-1]
    good = 0
    for reduced in range(highest):
        if reduced > 0:
            nxt = tuple(sorted(rest + (reduced,)))
        else:
            nxt = rest
        if not is_winning_state(nxt):
            good += 1
    return good * freq


def oracle_case(heights):
    counts = collections.Counter(h for h in heights if h > 0)
    if not counts:
        return 0
    ranked = sorted(counts.items(), key=lambda pair: pair[0], reverse=True)
    top_h, top_c = ranked[0]
    if top_c % 2 == 0:
        return 0
    if top_c >= 3:
        return top_c * top_h
    if len(ranked) == 1:
        return 1
    sec_h, sec_c = ranked[1]
    if sec_c % 2 == 1:
        return 1
    return sec_h


def oracle_text(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    t_count = int(tokens[pos])
    pos += 1
    lines = []
    for _ in range(t_count):
        if pos >= len(tokens):
            break
        n = int(tokens[pos])
        pos += 1
        heights = [int(tokens[pos + i]) for i in range(n)]
        pos += n
        lines.append(str(oracle_case(heights)))
    return "\n".join(lines) + "\n" if lines else ""


def format_cases(blocks):
    parts = [str(len(blocks))]
    for seq in blocks:
        parts.append(str(len(seq)))
        parts.append(" ".join(str(x) for x in seq))
    return "\n".join(parts) + "\n"


def format_constant_case(n, value, overrides=None):
    if not overrides:
        row = " ".join([str(value)] * n)
        return f"{n}\n{row}\n"
    arr = [value] * n
    for idx, val in overrides.items():
        arr[idx] = val
    return f"{n}\n" + " ".join(str(x) for x in arr) + "\n"


def verify_oracle_against_brute():
    for length in range(1, 6):
        for seq in itertools.combinations_with_replacement(range(5), length):
            expected = brute_game_ways(seq)
            actual = oracle_case(seq)
            assert actual == expected, f"Mismatch on {seq}: oracle={actual} brute={expected}"
    for seq in (
        [0, 1, 0, 1, 0],
        [0, 7, 0],
        [1, 0, 1, 0, 1],
        [6, 6, 4, 1],
        [10, 5, 5, 1],
        [10, 5, 5, 5],
        [10, 10, 10],
        [10, 10, 9, 8],
        [10, 7, 3, 3],
    ):
        assert oracle_case(seq) == brute_game_ways(seq), f"Mismatch on {seq}"
    assert oracle_text(SAMPLE_INPUT) == "0\n1\n3\n"


def make_random_block(rng, _per_seed):
    t_count = rng.randint(1, MAX_T)
    blocks = []
    for case_idx in range(t_count):
        mode = rng.randint(0, 7)
        if mode == 0:
            n = rng.randint(1, 40)
            hi = rng.randint(1, 10)
            seq = [rng.randint(0, hi) for _ in range(n)]
        elif mode == 1:
            n = rng.randint(1, 200)
            top = rng.randint(2, MAX_H)
            sec = rng.randint(1, top - 1)
            top_c = rng.choice([1, 2, 3, 4, 5])
            sec_c = rng.choice([1, 2, 3, 4])
            seq = [top] * top_c + [sec] * sec_c
            while len(seq) < n:
                seq.append(rng.randint(0, sec - 1))
            rng.shuffle(seq)
        elif mode == 2:
            n = rng.randint(50, 500)
            top = rng.randint(1, MAX_H)
            seq = [top if rng.random() < 0.35 else rng.randint(0, top) for _ in range(n)]
        elif mode == 3:
            n = rng.randint(1, 150)
            top = rng.randint(1, MAX_H)
            seq = [0] * n
            for _ in range(rng.choice([1, 2, 3])):
                seq[rng.randrange(n)] = top
            if top > 1 and n > 4:
                sec = rng.randint(1, top - 1)
                for _ in range(rng.choice([1, 2, 3])):
                    pos = rng.randrange(n)
                    if seq[pos] == 0:
                        seq[pos] = sec
        elif mode == 4:
            n = rng.randint(1, 80)
            hi = rng.randint(1, MAX_H)
            seq = [rng.randint(0, hi) for _ in range(n)]
        elif mode == 5:
            n = rng.randint(10, 300)
            top = rng.randint(2, MAX_H)
            seq = [top] + [rng.randint(0, top - 1) for _ in range(n - 1)]
            rng.shuffle(seq)
        elif mode == 6:
            n = rng.randint(1, 300)
            val = rng.randint(0, MAX_H)
            seq = [val] * n
        else:
            n = rng.randint(1, 500)
            vals = [rng.randint(0, MAX_H) for _ in range(rng.randint(1, 5))]
            seq = [rng.choice(vals) for _ in range(n)]
        if case_idx == 0 and len(seq) == 0:
            seq = [0]
        blocks.append(seq)
    return format_cases(blocks)


def make_exhaustive_cases():
    all_seqs = []
    for n in (1, 2, 3):
        for seq in itertools.product((0, 1, 2), repeat=n):
            all_seqs.append(list(seq))
    cases = []
    for idx in range(0, len(all_seqs), 3):
        chunk = all_seqs[idx : idx + 3]
        cases.append((f"p{idx // 3:02d}", format_cases(chunk)))
    return cases


def build_suite():
    verify_oracle_against_brute()
    suite = Suite(
        "GAME2",
        oracle_text,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_one", format_cases([[0], [1], [7]]))
    suite.add("02_tiny", "pairs", format_cases([[0, 0], [1, 1], [2, 1]]))
    suite.add("02_tiny", "triples", format_cases([[1, 1, 1], [2, 2, 1], [3, 2, 1]]))
    suite.add("02_tiny", "single_t1_zero", format_cases([[0, 0, 0]]))

    suite.add("03_boundary", "max_h_counts", format_cases([[MAX_H], [MAX_H, MAX_H], [MAX_H, MAX_H, MAX_H]]))
    suite.add("03_boundary", "sec_h_boundaries", format_cases([
        [MAX_H, MAX_H - 1, MAX_H - 1],
        [MAX_H, MAX_H - 1, MAX_H - 1, MAX_H - 1],
        [MAX_H, 1, 1],
    ]))
    suite.add("03_boundary", "count_4_5", format_cases([
        [MAX_H] * 4,
        [MAX_H] * 5,
        [1] * 4 + [0],
    ]))
    suite.add("03_boundary", "all_ones_max_mix", format_cases([
        [1],
        [1, 1],
        [1, 1, 1],
    ]))

    suite.add("04_structured", "sorted_asc_desc", format_cases([
        list(range(1, 201)),
        list(range(200, 0, -1)),
        list(range(0, 100)) + list(range(99, -1, -1)),
    ]))
    suite.add("04_structured", "alternating", format_cases([
        [100, 50] * 50,
        [100, 50] * 50 + [100],
        [100, 50] * 49 + [100, 0],
    ]))
    suite.add("04_structured", "all_zeros_and_equal", format_cases([
        [0] * 1000,
        [42] * 1000,
        [42] * 999,
    ]))

    suite.add("05_adversarial", "many_second_updates", format_cases([
        [MAX_H] + list(range(1, 5000)) + [4999],
        [MAX_H] + list(range(1, 5000)) + [4999, 4999],
        [MAX_H] + [0] * 10000 + [MAX_H - 1] * 2,
    ]))
    suite.add("05_adversarial", "late_and_early_max", format_cases([
        [1] * 1000 + [MAX_H - 2] * 2 + [MAX_H],
        [MAX_H] + [MAX_H - 2] * 3 + [1] * 1000,
        [MAX_H] * 1001 + [MAX_H - 1] * 2000,
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=1)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_text = "3\n" + format_constant_case(MAX_N, MAX_H) * 3
    suite.add("08_max_input", "all_max", max_in_text)

    max_out_text = (
        "3\n"
        + format_constant_case(MAX_N, MAX_H, {0: 0})
        + format_constant_case(MAX_N, MAX_H, {MAX_N // 2: 0})
        + format_constant_case(MAX_N, MAX_H, {MAX_N - 1: 0})
    )
    suite.add("09_max_output", "max_odd_all", max_out_text)

    suite.add("10_format", "blank_lines_spaces", "\n3\n\n  5\n  0   1\t 0   1   0  \n\n\n3\n  0    7   0\n\n5\n1 0 1 0 1\n\n", raw=True, expected="0\n1\n3\n")

    suite.add("11_state", "high_to_low_to_zero", format_cases([
        [MAX_H] * 3 + [MAX_H - 1] * 2,
        [5, 3, 3],
        [0, 0, 0, 0],
    ]))
    suite.add("11_state", "clear_second_between_cases", format_cases([
        [1000, 999, 999],
        [500, 0, 0],
        [200, 200],
    ]))

    suite.add("12_numeric", "int32_overflow_threshold", format_cases([
        [MAX_H] * 2147,
        [MAX_H] * 2149,
        [MAX_H] * 4295,
    ]))
    suite.add("12_numeric", "large_second_and_max", format_cases([
        [MAX_H] + [MAX_H - 1] * 2,
        [MAX_H] + [MAX_H - 1] * 3,
        [MAX_H] * 50001 + [MAX_H - 1] * 100000,
    ]))

    long_run_text = (
        "3\n"
        + format_constant_case(MAX_N, MAX_H, {0: MAX_H - 1, 1: MAX_H - 1, 2: MAX_H - 2})
        + format_constant_case(MAX_N, MAX_H - 1, {MAX_N - 1: MAX_H})
        + format_constant_case(MAX_N, MAX_H - 2, {10: MAX_H, 20: MAX_H - 1, 30: MAX_H - 1})
    )
    suite.add("13_long_run", "full_size_mixed", long_run_text)

    extreme_text = (
        "3\n"
        + format_constant_case(MAX_N, MAX_H, {MAX_N - 1: MAX_H - 1})
        + format_constant_case(MAX_N, MAX_H - 1, {0: MAX_H, MAX_N - 1: 0})
        + format_constant_case(MAX_N, MAX_H - 1, {MAX_N // 2: MAX_H})
    )
    suite.add("14_extreme", "combined_maxima", extreme_text)

    env_text = "3\r\n  5\r\n000 001\t000 0001  00\r\n\r\n3\r\n00\t000007 0000 \r\n5\r\n01 0 001 0 1"
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof", env_text, raw=True, expected="0\n1\n3\n")

    suite.skip("16_recursion", "Iterative single-pass scan uses no recursion because the statement has no tree or graph structure.")
    suite.skip("17_memory", "Streaming scan stores only four int64 counters in constant memory regardless of N up to 300000.")
    suite.skip("18_precision", "All heights and winning move counts are exact integers with no floating-point or rounding arithmetic.")
    suite.skip("19_collision", "No hash table or key lookup is needed because only the top two distinct heights affect the answer.")

    suite.add("20_heuristic_trap", "nim_xor_and_parity_traps", format_cases([
        [6, 6, 4, 1],
        [10, 5, 5, 1],
        [10, 5, 5, 5],
    ]))
    suite.add("20_heuristic_trap", "delete_only_and_zero_traps", format_cases([
        [10, 4, 4],
        [7, 7, 7],
        [0, 0, 5, 0, 5, 0],
    ]))
    suite.add("20_heuristic_trap", "distinct_decreasing_trap", format_cases([
        [10, 9, 8, 7],
        [10, 9, 9, 8, 8, 8],
        [10, 9, 9, 9, 8, 8],
    ]))

    report = suite.write()
    assert report["case_count"] >= 60
    assert report["random_seed_count"] >= 32
    print(f"generated GAME2 suite: {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
