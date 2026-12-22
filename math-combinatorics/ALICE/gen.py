#!/usr/bin/env python3
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent.parent / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))
from spoj_hardcases import Suite

MAX_T = 4000
MAX_N = 50
MAX_A = 1000
MAX_INPUT_TARGET = 5 + MAX_T * (3 + (MAX_N - 1) * 5 + 5)
MAX_OUTPUT_TARGET = sum(len(f"Case #{i}: Alice\n") for i in range(1, MAX_T + 1))

SAMPLE_INPUT = """3
3
1 1 2
2
3 4
3
2 3 5
"""


def format_cases(cases):
    lines = [str(len(cases))]
    for arr in cases:
        lines.append(str(len(arr)))
        lines.append(" ".join(str(x) for x in arr))
    return "\n".join(lines) + "\n"


def format_case_with_prefix(cases, sep="\n", trailing="\n"):
    parts = [str(len(cases))]
    for arr in cases:
        parts.append(str(len(arr)))
        parts.append(" ".join(str(x) for x in arr))
    return sep.join(parts) + trailing


def parse_tokens(text):
    tokens = text.split()
    t = int(tokens[0])
    pos = 1
    cases = []
    for _ in range(t):
        n = int(tokens[pos])
        pos += 1
        arr = [int(x) for x in tokens[pos:pos + n]]
        pos += n
        cases.append(arr)
    return cases


def multiset_to_ab(arr):
    ones = 0
    large_count = 0
    large_sum = 0
    for val in arr:
        if val == 1:
            ones += 1
        else:
            large_count += 1
            large_sum += val
    rest_score = 0 if large_count == 0 else large_sum + large_count - 1
    return ones, rest_score


def build_three_valued_dp(max_a, max_b):
    dp = {}
    order = []
    for a in range(max_a + 1):
        for b in range(max_b + 1):
            if b == 1:
                continue
            order.append((5 * a + 3 * b, a, b))
    order.sort()
    for _, a, b in order:
        if a == 0 and b == 0:
            dp[(0, 0)] = False
            continue
        guaranteed = []
        if a >= 1:
            guaranteed.append((a - 1, b))
        if a >= 2:
            guaranteed.append((a - 2, 2 if b == 0 else b + 3))
        if a >= 1 and b >= 2:
            guaranteed.append((a - 1, b + 1))
        if b >= 3:
            guaranteed.append((a, b - 1))
        if b == 2:
            guaranteed.append((a + 1, 0))
        possible = list(guaranteed)
        if b >= 5:
            possible.append((a + 1, b - 3))
        if any(nxt in dp and dp[nxt] is False for nxt in guaranteed):
            dp[(a, b)] = True
        elif all(nxt in dp and dp[nxt] is True for nxt in possible):
            dp[(a, b)] = False
        else:
            dp[(a, b)] = None
    return dp


@lru_cache(maxsize=None)
def exact_game_win(state):
    if not state:
        return False
    n = len(state)
    seen_dec = set()
    for i in range(n):
        v = state[i]
        if v in seen_dec:
            continue
        seen_dec.add(v)
        nxt = list(state)
        if v == 1:
            nxt.pop(i)
        else:
            nxt[i] = v - 1
            nxt.sort()
        if not exact_game_win(tuple(nxt)):
            return True
    seen_merge = set()
    for i in range(n):
        for j in range(i + 1, n):
            pair = (state[i], state[j])
            if pair in seen_merge:
                continue
            seen_merge.add(pair)
            nxt = [state[k] for k in range(n) if k != i and k != j]
            nxt.append(state[i] + state[j])
            nxt.sort()
            if not exact_game_win(tuple(nxt)):
                return True
    return False


def formula_win(ones, rest_score):
    if rest_score == 0 or rest_score == 2:
        return (ones % 3) != 0
    return (ones % 2 == 1) or (rest_score % 2 == 1)


def verify_oracles():
    dp = build_three_valued_dp(25, 160)
    for a in range(21):
        for b in range(100):
            if b == 1:
                continue
            val = dp[(a, b)]
            assert val is not None, f"ambiguous DP state ({a}, {b})"
            assert val == formula_win(a, b), f"DP mismatch at ({a}, {b})"

    def check_partitions(rem, min_v, cur):
        if cur:
            a, b = multiset_to_ab(cur)
            exact = exact_game_win(tuple(cur))
            assert exact == formula_win(a, b), f"exact mismatch on {cur}"
        for v in range(min_v, rem + 1):
            cur.append(v)
            check_partitions(rem - v, v, cur)
            cur.pop()

    for total in range(1, 13):
        check_partitions(total, 1, [])


def oracle_single(arr):
    ones, rest_score = multiset_to_ab(arr)
    if sum(arr) <= 13:
        expected = exact_game_win(tuple(sorted(arr)))
        assert expected == formula_win(ones, rest_score), f"oracle disagree on {arr}"
        return "Alice" if expected else "Bob"
    return "Alice" if formula_win(ones, rest_score) else "Bob"


def oracle(text):
    cases = parse_tokens(text)
    out_lines = []
    for idx, arr in enumerate(cases, 1):
        out_lines.append(f"Case #{idx}: {oracle_single(arr)}")
    return "\n".join(out_lines) + "\n"


def make_random_block(rng, per_seed):
    t = rng.randint(25, max(25, per_seed))
    cases = []
    for idx in range(t):
        mode = (idx + rng.randint(0, 5)) % 6
        if mode == 0:
            n = rng.randint(1, 10)
            arr = [rng.randint(1, 3) for _ in range(n)]
        elif mode == 1:
            n = rng.randint(1, MAX_N)
            ones = rng.randint(0, n)
            arr = [1] * ones + [rng.randint(2, MAX_A) for _ in range(n - ones)]
            rng.shuffle(arr)
        elif mode == 2:
            n = rng.randint(1, 15)
            arr = [1] * (n - 1) + [2]
            rng.shuffle(arr)
        elif mode == 3:
            n = rng.randint(1, 15)
            arr = [1] * (n - 1) + [3]
            rng.shuffle(arr)
        elif mode == 4:
            n = rng.randint(1, MAX_N)
            arr = [rng.choice([1, 2, 3, 4, 5, 999, 1000]) for _ in range(n)]
        else:
            n = rng.randint(1, MAX_N)
            arr = [rng.randint(1, MAX_A) for _ in range(n)]
        cases.append(arr)
    return format_cases(cases)


def main():
    verify_oracles()
    suite = Suite(
        "ALICE",
        oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_1", format_cases([[1]]))
    suite.add("02_tiny", "single_2", format_cases([[2]]))
    suite.add("02_tiny", "single_3", format_cases([[3]]))
    suite.add("02_tiny", "single_4", format_cases([[4]]))
    suite.add("02_tiny", "pairs", format_cases([[1, 1], [1, 2], [1, 3], [2, 2], [2, 3], [3, 3]]))

    suite.add("03_boundary", "single_high", format_cases([[5], [6], [500], [998], [999], [1000]]))
    suite.add("03_boundary", "n50_ones_and_twos", format_cases([
        [1] * 50,
        [1] * 49 + [2],
        [1] * 48 + [2],
        [1] * 47 + [2],
        [1] * 49 + [3],
        [1] * 48 + [2, 2],
        [2] * 50,
    ]))
    suite.add("03_boundary", "n50_extremes", format_cases([
        [1000] * 50,
        [999] * 50,
        [1000] * 49 + [999],
        [1000] * 49 + [1],
        [1] * 49 + [1000],
        [1] * 48 + [999, 1000],
        [1] * 48 + [1000, 1000],
    ]))
    suite.add("03_boundary", "max_t_minimal", format_cases([[1 + (i % 4)] for i in range(MAX_T)]))

    suite.add("04_structured", "sorted_and_reversed", format_cases([
        list(range(1, 51)),
        list(range(50, 0, -1)),
        list(range(2, 52)),
        list(range(951, 1001)),
        list(range(1000, 950, -1)),
    ]))
    suite.add("04_structured", "all_equal_sweep", format_cases([[v] * n for v in range(1, 8) for n in [1, 2, 3, 4, 5, 6, 50]]))
    suite.add("04_structured", "alternating_patterns", format_cases([
        [1 if i % 2 == 0 else 2 for i in range(50)],
        [1 if i % 2 == 0 else 3 for i in range(50)],
        [2 if i % 2 == 0 else 3 for i in range(50)],
        [1 if i % 2 == 0 else 1000 for i in range(50)],
        [999 if i % 2 == 0 else 1000 for i in range(50)],
    ]))
    suite.add("04_structured", "powers_of_two", format_cases([
        [1, 2, 4, 8, 16, 32, 64, 128, 256, 512],
        [2, 4, 8, 16, 32, 64, 128, 256, 512],
        [1, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512],
    ]))

    suite.add("05_adversarial", "b0_and_b2_mod3", format_cases(
        [[1] * a for a in range(1, 20)] + [[1] * a + [2] for a in range(0, 20)]
    ))
    suite.add("05_adversarial", "b3_with_even_a", format_cases([[1] * a + [3] for a in range(0, 21)]))
    suite.add("05_adversarial", "equal_rest_score_shapes", format_cases([
        [5], [2, 2],
        [1, 5], [1, 2, 2],
        [1, 1, 5], [1, 1, 2, 2],
        [8], [2, 3], [2, 2, 2],
        [1, 8], [1, 2, 3], [1, 2, 2, 2],
        [1, 1, 8], [1, 1, 2, 3], [1, 1, 2, 2, 2],
        [10], [4, 5], [2, 2, 3], [2, 2, 2, 2],
    ]))
    suite.add("05_adversarial", "parity_grid", format_cases(
        [[1] * a + [b] for a in range(0, 8) for b in [4, 5, 6, 7, 8, 9, 10, 11, 12]]
    ))

    suite.random_cases(make_random_block, seeds=36, per_seed=60)

    exhaustive = []
    def collect(rem, min_v, cur):
        if cur:
            exhaustive.append(list(cur))
        for v in range(min_v, rem + 1):
            cur.append(v)
            collect(rem - v, v, cur)
            cur.pop()
    for total in range(1, 11):
        collect(total, 1, [])
    suite.add("07_exhaustive", "all_partitions_sum_le_10", format_cases(exhaustive))
    suite.add("07_exhaustive", "ab_pairs_grid", format_cases(
        [[1] * a for a in range(1, 31)] +
        [[1] * a + [2] for a in range(0, 31)] +
        [[1] * a + [b] for a in range(0, 15) for b in range(3, 18)]
    ))

    suite.add("08_max_input", "all_1000_t4000_n50", format_cases([[MAX_A] * MAX_N for _ in range(MAX_T)]))
    suite.add("09_max_output", "all_alice_t4000_n1", format_cases([[1] if i % 2 == 0 else [3] for i in range(MAX_T)]))

    wrapped_lines = ["4", "", "  3  ", "1   1", "  2  ", "", "2", "3", "4", "", "", "4", "1", "2", "3", "4", "", "1", "   1000   ", ""]
    suite.add("10_format", "blank_and_wrapped", "\n".join(wrapped_lines) + "\n")
    suite.add("10_format", "spaced_grid", "  5  \n\n 1   1   1 \n\n\n 1   1   1   2 \n 2   2   2   2 \n 50 \n" + "  ".join(["1000"] * 25) + "\n" + "  ".join(["999"] * 25) + "\n")

    state_cases = []
    for i in range(600):
        ones = i % 12
        mode = (i // 12) % 10
        if mode == 0:
            arr = [1] * max(1, ones)
        elif mode == 1:
            arr = [1] * ones + [2]
        elif mode == 2:
            arr = [1] * ones + [3]
        elif mode == 3:
            arr = [1] * ones + [4]
        elif mode == 4:
            arr = [1] * ones + [2, 2]
        else:
            arr = [1] * ones + [mode, mode + 1]
        state_cases.append(arr)
    suite.add("11_state", "alternating_states", format_cases(state_cases))

    suite.add("12_numeric", "near_max_rest_score", format_cases([
        [1000] * 50,
        [1000] * 49 + [999],
        [1000] * 49 + [998],
        [1000] * 49 + [997],
        [1000] * 49 + [951],
        [1000] * 49 + [950],
        [1000] * 49 + [2],
        [1000] * 49 + [1],
        [1000] * 48 + [1, 1],
        [1000] * 48 + [1, 2],
        [1000] * 48 + [2, 2],
        [999] * 50,
    ]))

    long_cases = []
    for i in range(MAX_T):
        if i % 4 == 0:
            long_cases.append([1000] * MAX_N)
        elif i % 4 == 1:
            long_cases.append([1000] * (MAX_N - 1) + [999])
        elif i % 4 == 2:
            long_cases.append([1] + [1000] * (MAX_N - 1))
        else:
            long_cases.append([1] * 2 + [1000] * (MAX_N - 2))
    suite.add("13_long_run", "t4000_n50_mixed_winners", format_cases(long_cases))

    extreme_cases = []
    for i in range(MAX_T):
        if i % 5 == 0:
            extreme_cases.append([1000] * MAX_N)
        elif i % 5 == 1:
            extreme_cases.append([1000] * (MAX_N - 1) + [999])
        elif i % 5 == 2:
            extreme_cases.append([1] * 49 + [1000])
        elif i % 5 == 3:
            extreme_cases.append([1] * 49 + [2])
        else:
            extreme_cases.append([1] * 50)
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_cases))

    crlf_body = (
        "\r\n\t0005\t\r\n"
        "0003\r\n0001\t0001\t0002  \r\n"
        "0002\r\n0003\t0004\r\n"
        "0001\r\n0002\r\n"
        "0004\r\n01\t01\t01\t02\r\n"
        "0050\r\n" + "\t".join(["01000"] * 50) + "   "
    )
    crlf_expected = oracle(crlf_body)
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", crlf_body, expected=crlf_expected, raw=True)
    suite.add("15_envelope", "trailing_spaces_blank_prefix", "\n\n  3   \n 1 \t\n 1   \n\t 2 \t\n 2  \n  2   2 \n 1 \n 0003 \n", raw=True)

    suite.skip("16_recursion", "Statement defines a non-recursive two-parameter parity and mod-3 game on N<=50 integers with zero recursion or chain depth.")
    suite.skip("17_memory", "Statement bounds each test case to N<=50 integers in [1,1000], requiring O(1) working memory beyond the input and output buffers.")
    suite.skip("18_precision", "Statement uses only exact integer counts and sums up to 50049 with zero floating-point arithmetic, rounding, or modular division.")
    suite.skip("19_collision", "Statement requires only scalar counting of ones and summing values >=2, with zero hashing, maps, or key lookups that could collide.")

    suite.add("20_heuristic_trap", "b2_and_b3_and_xor_traps", format_cases([
        [1, 1, 2],
        [1, 1, 1, 2],
        [1, 1, 1, 1, 2],
        [1, 1, 3],
        [1, 1, 1, 1, 3],
        [3, 4],
        [2, 3, 5],
        [1, 2, 2],
        [2, 2],
        [2, 2, 2],
        [1, 1, 2, 2],
        [1, 1, 1, 1, 1, 2],
        [1, 1, 1, 1, 1, 1, 2],
        [1, 3, 5, 7],
        [2, 4, 6],
        [1, 1, 4, 6],
    ]))

    report = suite.write()
    print(f"ALICE level-2 suite: {report['case_count']} cases, "
          f"max_in={report['max_input_bytes']}B (target {MAX_INPUT_TARGET}B), "
          f"max_out={report['max_output_bytes']}B (target {MAX_OUTPUT_TARGET}B)")


if __name__ == "__main__":
    main()
