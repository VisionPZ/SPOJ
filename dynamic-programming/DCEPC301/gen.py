#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 1000000007
MAX_INPUT_BYTES = 2 + 5 * (5 + 3000 * 5)
MAX_OUTPUT_BYTES = 5 * (8 + 1)


def solve_oracle_single(values):
    memo = {}

    def dfs(left, right):
        if left > right:
            return 0
        if left == right:
            return values[left]
        if right - left == 1:
            return values[left] if values[left] >= values[right] else values[right]
        key = (left << 16) | right
        cached = memo.get(key)
        if cached is not None:
            return cached
        length = right - left + 1
        first_pos = left + (length // 2)
        second_pos = first_pos + 1
        first_child = dfs(left, first_pos - 1)
        first_right = dfs(first_pos + 1, right)
        if first_right > first_child:
            first_child = first_right
        best = values[first_pos] + 2 * first_child
        second_child = dfs(left, second_pos - 1)
        second_right = dfs(second_pos + 1, right)
        if second_right > second_child:
            second_child = second_right
        second_score = values[second_pos] + 2 * second_child
        if second_score > best:
            best = second_score
        memo[key] = best
        return best

    return dfs(0, len(values) - 1) % MOD


def brute_force(values):
    def walk(left, right, speed):
        if left > right:
            return 0
        length = right - left + 1
        if length == 1:
            return values[left] * speed
        if length == 2:
            return max(values[left], values[right]) * speed
        best = 0
        for rel in (length // 2, length // 2 + 1):
            pick = left + rel
            gain = values[pick] * speed
            left_total = gain + walk(left, pick - 1, speed * 2)
            right_total = gain + walk(pick + 1, right, speed * 2)
            if left_total > best:
                best = left_total
            if right_total > best:
                best = right_total
        return best

    return walk(0, len(values) - 1, 1) % MOD


def verify_oracle():
    assert solve_oracle_single([2, 4, 1, 3, 5]) == 21
    assert solve_oracle_single([7]) == 7
    assert solve_oracle_single([3, 9]) == 9
    assert solve_oracle_single([9, 3]) == 9
    assert solve_oracle_single([3000] * 3000) == 24573000
    assert solve_oracle_single([1] * 3000) == 8191
    for sample in (
        [1, 2, 3],
        [5, 1, 4],
        [2, 4, 1, 3, 5],
        [10, 1, 2, 3, 4, 5],
        [1, 100, 2, 50, 3, 4, 90],
        [8, 7, 6, 5, 4, 3, 2, 1],
    ):
        assert solve_oracle_single(sample) == brute_force(sample)


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    case_count = tokens[0]
    pos = 1
    outputs = []
    for _ in range(case_count):
        stall_count = tokens[pos]
        pos += 1
        values = tokens[pos : pos + stall_count]
        pos += stall_count
        outputs.append(str(solve_oracle_single(values)))
    return "\n".join(outputs) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for values in cases:
        lines.append(str(len(values)))
        lines.append(" ".join(str(val) for val in values))
    return "\n".join(lines)


def make_random_block(rng, per_seed):
    cases = []
    total_items = 0
    for idx in range(5):
        remaining_cases = 5 - idx
        min_needed = max(1, (per_seed - total_items + remaining_cases - 1) // remaining_cases)
        mode = rng.randrange(4)
        if mode == 0:
            n = rng.randint(max(1, min_needed), max(45, min_needed + 20))
            vals = [rng.randint(1, 5) for _ in range(n)]
        elif mode == 1:
            n = rng.randint(max(1, min_needed), max(80, min_needed + 40))
            vals = [rng.randint(1, 100) for _ in range(n)]
        elif mode == 2:
            n = rng.randint(max(1, min_needed), max(120, min_needed + 60))
            vals = [rng.randint(1, 3000) for _ in range(n)]
        else:
            n = rng.randint(max(1, min_needed), max(60, min_needed + 30))
            vals = [rng.choice((1, 2, 1500, 2999, 3000)) for _ in range(n)]
        cases.append(vals)
        total_items += n
    return format_cases(cases)


def build_exhaustive_cases():
    cases = []
    all_n1 = [[1], [2], [3000]]
    cases.append(("n1_vals", format_cases(all_n1)))
    all_n2 = [[1, 1], [1, 2], [2, 1], [2, 2]]
    cases.append(("n2_bin", format_cases(all_n2)))
    all_n3 = []
    for mask in range(8):
        all_n3.append([1 + ((mask >> bit) & 1) for bit in range(3)])
    cases.append(("n3_bin_part0", format_cases(all_n3[:4])))
    cases.append(("n3_bin_part1", format_cases(all_n3[4:])))
    all_n4 = []
    for mask in range(16):
        all_n4.append([1 + ((mask >> bit) & 1) for bit in range(4)])
    for chunk in range(4):
        cases.append((f"n4_bin_part{chunk}", format_cases(all_n4[chunk * 4 : chunk * 4 + 4])))
    return cases


def main():
    verify_oracle()
    suite = Suite(
        "DCEPC301",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n5\n2 4 1 3 5")

    suite.add("02_tiny", "n1_min", format_cases([[1]]))
    suite.add("02_tiny", "n1_max", format_cases([[3000]]))
    suite.add("02_tiny", "n2_mix", format_cases([[1, 3000], [3000, 1], [42, 42]]))
    suite.add("02_tiny", "n3_mix", format_cases([[1, 5, 2], [5, 1, 2], [2, 1, 5], [1, 2, 1], [9, 9, 9]]))
    suite.add("02_tiny", "n5_mix", format_cases([[1, 1, 1, 1, 1], [1, 3000, 1, 1, 1], [1, 1, 1, 3000, 1], [1, 2, 3, 4, 5], [5, 4, 3, 2, 1]]))

    suite.add("03_boundary", "sizes_low", format_cases([[100], [100, 200], [100, 200, 300], [100, 200, 300, 400], [100, 200, 300, 400, 500]]))
    suite.add("03_boundary", "all_min_n3000", format_cases([[1] * 3000]))
    suite.add("03_boundary", "all_max_n3000", format_cases([[3000] * 3000]))
    suite.add("03_boundary", "n2999_edges", format_cases([[1 if idx % 2 == 0 else 3000 for idx in range(2999)], [3000 if idx % 2 == 0 else 1 for idx in range(2999)]]))
    suite.add("03_boundary", "pow2_sizes", format_cases([[((idx * 17) % 3000) + 1 for idx in range(sz)] for sz in (16, 64, 256, 1024, 2048)]))

    suite.add("04_structured", "sorted_asc", format_cases([[idx + 1 for idx in range(sz)] for sz in (10, 50, 250, 1000, 3000)]))
    suite.add("04_structured", "sorted_desc", format_cases([[sz - idx for idx in range(sz)] for sz in (10, 50, 250, 1000, 3000)]))
    suite.add("04_structured", "alternating", format_cases([[1 if idx % 2 == 0 else 3000 for idx in range(sz)] for sz in (11, 101, 501, 1501, 3000)]))
    suite.add("04_structured", "palindrome", format_cases([[1 + min(idx, sz - 1 - idx) for idx in range(sz)] for sz in (15, 127, 511, 1023, 2999)]))
    suite.add("04_structured", "single_spike", format_cases([
        [3000 if idx == 0 else 1 for idx in range(2000)],
        [3000 if idx == 1000 else 1 for idx in range(2000)],
        [3000 if idx == 1001 else 1 for idx in range(2000)],
        [3000 if idx == 1999 else 1 for idx in range(2000)],
        [3000 if idx == 1500 else 1 for idx in range(3000)],
    ]))

    suite.add("05_adversarial", "max_depth_2099", format_cases([[3000 if idx % 3 != 0 else 1 for idx in range(2099)] for _ in range(2)] + [[((idx * 37) % 3000) + 1 for idx in range(2099)]]))
    suite.add("05_adversarial", "max_len_count_2818", format_cases([[((idx * 53 + shift) % 3000) + 1 for idx in range(2818)] for shift in range(5)]))
    suite.add("05_adversarial", "max_cell_count_2996", format_cases([[((idx * 97 + shift) % 3000) + 1 for idx in range(2996)] for shift in range(5)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(build_exhaustive_cases)

    suite.add("08_max_input", "t5_n3000_all3000", format_cases([[3000] * 3000 for _ in range(5)]))
    suite.add("08_max_input", "t5_n3000_4digit", format_cases([[1000 + ((idx * 131 + case_idx * 257) % 2001) for idx in range(3000)] for case_idx in range(5)]))

    max_out_variant = []
    for case_idx in range(5):
        row = [3000] * 3000
        row[case_idx] = 2999
        max_out_variant.append(row)
    suite.add("09_max_output", "t5_n3000_max_sum", format_cases(max_out_variant))

    suite.add("10_format", "blank_lines_spaces", "\n  3  \n\n  5  \n  2   4   1   3   5  \n\n\n 1 \n  99 \n\n 2 \n   17    42   \n")

    mixed_a = [((idx * 19) % 3000) + 1 for idx in range(3000)]
    mixed_b = [3000 - ((idx * 11) % 3000) for idx in range(7)]
    suite.add("11_state", "interleaved_repeat", format_cases([mixed_a, mixed_b, mixed_a, mixed_b, mixed_a]))
    suite.add("11_state", "asc_then_desc", format_cases([[1], [10, 20], [5] * 2999, [1, 2, 3], [3000] * 2999]))

    suite.add("12_numeric", "max_total_and_min", format_cases([[3000] * 3000, [3000] * 2099, [1] * 3000, [2999] * 3000, [3000] * 1500]))

    suite.add("13_long_run", "t5_n2996_dense", format_cases([[1000 + ((idx * 211 + case_idx * 389) % 2001) for idx in range(2996)] for case_idx in range(5)]))
    suite.add("13_long_run", "t5_n3000_dense", format_cases([[1000 + ((idx * 179 + case_idx * 401) % 2001) for idx in range(3000)] for case_idx in range(5)]))

    extreme_cases = []
    for case_idx in range(5):
        row = [3000] * 3000
        row[2999 - case_idx] = 2999
        extreme_cases.append(row)
    suite.add("14_extreme", "t5_n3000_combined", format_cases(extreme_cases))

    env_no_nl = "2\n5\n2 4 1 3 5\n3\n1 9 2"
    suite.add("15_envelope", "no_trailing_nl", env_no_nl, expected=oracle(env_no_nl), raw=True)
    env_crlf = "2\r\n0005\r\n002\t004\t001\t003\t005 \r\n\r\n00003\r\n001   0009\t002  \r\n"
    suite.add("15_envelope", "crlf_tabs_zeros", env_crlf, expected=oracle(env_crlf), raw=True)
    env_blanks = "  \t \n  02  \n  \n  003 \n  01\t02\t03  \n\t\n  0001 \n  00003000  "
    suite.add("15_envelope", "blank_only_no_nl", env_blanks, expected=oracle(env_blanks), raw=True)

    suite.skip(
        "16_recursion",
        "n <= 3000 halves each move to at most 13 steps, and the solution is iterative bottom-up DP with zero recursion.",
    )

    suite.add("17_memory", "t5_n2818_53_rows", format_cases([[1000 + ((idx * 71 + case_idx * 103) % 2001) for idx in range(2818)] for case_idx in range(5)]))
    suite.add("17_memory", "t5_n2996_max_cells", format_cases([[1 + ((idx * 157 + case_idx * 223) % 3000) for idx in range(2996)] for case_idx in range(5)]))

    suite.skip(
        "18_precision",
        "All stall values, power-of-two speeds, and sums modulo 1000000007 are exact integers with no floating-point math.",
    )
    suite.skip(
        "19_collision",
        "The solution indexes flat arrays directly by reachable length slot and left stall index with no hash containers.",
    )

    suite.add("20_heuristic_trap", "greedy_mid_loses", format_cases([
        [1, 3000, 1, 20, 1],
        [3000, 1, 1, 20, 1, 1, 1],
        [1, 1, 1, 1, 10, 1, 1, 3000],
        [1, 3000, 1, 1, 50, 49, 1, 1],
        [1, 2, 1, 3000, 1, 100, 101, 1, 1],
    ]))
    suite.add("20_heuristic_trap", "greedy_big_half_loses", format_cases([
        [1, 1, 1, 1, 1, 3000, 1, 1, 1, 1],
        [1, 3000, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [2, 1, 3000, 2, 2, 2, 2, 2, 2, 2, 2, 2],
        [1, 1, 1, 1, 1, 1, 1, 1, 3000, 1, 1, 1, 1],
    ]))

    suite.write()


if __name__ == "__main__":
    main()
