from __future__ import annotations

import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INT64_MIN = -(1 << 63)
INT64_MAX = (1 << 63) - 1
MAX_K = 200
MAX_INPUT_BYTES = len(f"{MAX_K}\n" + " ".join(["-9 ?"] * MAX_K) + "\n")
MAX_OUTPUT_BYTES = MAX_K * 38 + 1


def parse_case(text: str) -> tuple[list[int], list[str]]:
    tokens = text.split()
    ring_size = int(tokens[0])
    assert 2 <= ring_size <= MAX_K, f"invalid k={ring_size}"
    assert len(tokens) == 1 + 2 * ring_size, f"bad token count {len(tokens)}"
    nums = []
    ops = []
    for idx in range(ring_size):
        val = int(tokens[1 + 2 * idx])
        sym = tokens[2 + 2 * idx]
        assert -9 <= val <= 9, f"number out of range: {val}"
        assert sym in ("+", "-", "*", "?"), f"bad symbol: {sym}"
        nums.append(val)
        ops.append(sym)
    return nums, ops


def format_case(nums: list[int], ops: list[str]) -> str:
    pairs = " ".join(f"{val} {sym}" for val, sym in zip(nums, ops))
    return f"{len(nums)}\n{pairs}\n"


def brute_values(nums: list[int], ops: list[str]) -> set[int]:
    length = len(nums)
    if length == 1:
        return {nums[0]}
    results: set[int] = set()
    for split in range(1, length):
        left_vals = brute_values(nums[:split], ops[: split - 1])
        right_vals = brute_values(nums[split:], ops[split:])
        sym = ops[split - 1]
        choices = ("+", "-", "*") if sym == "?" else (sym,)
        for left_val in left_vals:
            for right_val in right_vals:
                for chosen in choices:
                    if chosen == "+":
                        results.add(left_val + right_val)
                    elif chosen == "-":
                        results.add(left_val - right_val)
                    else:
                        results.add(left_val * right_val)
    return results


def brute_oracle(text: str) -> str:
    nums, ops = parse_case(text)
    ring_size = len(nums)
    parts = []
    for start in range(ring_size):
        rot_nums = [nums[(start + offset) % ring_size] for offset in range(ring_size)]
        rot_ops = [ops[(start + offset) % ring_size] for offset in range(ring_size - 1)]
        vals = brute_values(rot_nums, rot_ops)
        parts.append(f"{abs(min(vals))}{abs(max(vals))}")
    return "".join(parts) + "\n"


def eval_ring(nums: list[int], ops: list[str], check_int64: bool = True) -> list[tuple[int, int]]:
    ring_size = len(nums)
    stride = ring_size + 1
    size = ring_size * stride
    min_dp = [0] * size
    max_dp = [0] * size
    double_ops = ops + ops

    for start in range(ring_size):
        base = start * stride + 1
        min_dp[base] = nums[start]
        max_dp[base] = nums[start]

    for seg_len in range(2, ring_size + 1):
        for start in range(ring_size):
            left_row = start * stride
            lo = None
            hi = None
            for left_len in range(1, seg_len):
                right_start = start + left_len
                if right_start >= ring_size:
                    right_start -= ring_size
                right_len = seg_len - left_len
                left_idx = left_row + left_len
                right_idx = right_start * stride + right_len
                a_min = min_dp[left_idx]
                a_max = max_dp[left_idx]
                b_min = min_dp[right_idx]
                b_max = max_dp[right_idx]
                sym = double_ops[start + left_len - 1]
                if sym == "+":
                    c_min = a_min + b_min
                    c_max = a_max + b_max
                elif sym == "-":
                    c_min = a_min - b_max
                    c_max = a_max - b_min
                elif sym == "*":
                    p1 = a_min * b_min
                    p2 = a_min * b_max
                    p3 = a_max * b_min
                    p4 = a_max * b_max
                    c_min = min(p1, p2, p3, p4)
                    c_max = max(p1, p2, p3, p4)
                else:
                    p1 = a_min * b_min
                    p2 = a_min * b_max
                    p3 = a_max * b_min
                    p4 = a_max * b_max
                    c_min = min(a_min + b_min, a_min - b_max, p1, p2, p3, p4)
                    c_max = max(a_max + b_max, a_max - b_min, p1, p2, p3, p4)
                if lo is None or c_min < lo:
                    lo = c_min
                if hi is None or c_max > hi:
                    hi = c_max
            if check_int64:
                assert INT64_MIN <= lo and hi <= INT64_MAX, (
                    f"int64 overflow at len={seg_len}, start={start}: [{lo}, {hi}]"
                )
            target = left_row + seg_len
            min_dp[target] = lo
            max_dp[target] = hi

    return [
        (min_dp[start * stride + ring_size], max_dp[start * stride + ring_size])
        for start in range(ring_size)
    ]


def oracle(text: str) -> str:
    nums, ops = parse_case(text)
    pairs = eval_ring(nums, ops, check_int64=True)
    return "".join(f"{abs(lo)}{abs(hi)}" for lo, hi in pairs) + "\n"


def self_check() -> None:
    sample_text = "5\n1 ? 5 + 0 ? -2 - -3 *\n"
    assert oracle(sample_text) == "914710203014163336\n"
    assert oracle(sample_text) == brute_oracle(sample_text)
    assert oracle("2\n-9 * -9 +\n") == "81811818\n"
    assert oracle("2\n-5 - -2 ?\n") == "33710\n"
    for nums in ((-2, -3, 4), (1, -4, 3)):
        for ops in itertools.product(("+", "-", "*", "?"), repeat=3):
            text = format_case(list(nums), list(ops))
            assert oracle(text) == brute_oracle(text), text


def make_safe_random(rng, target_k: int) -> str:
    mode = rng.randrange(4)
    if mode == 0:
        nums = [rng.randint(-9, 9) for _ in range(target_k)]
        ops = [rng.choice(("+", "-")) for _ in range(target_k)]
    elif mode == 1:
        active = min(target_k, rng.randint(2, 18))
        positions = set(rng.sample(range(target_k), active))
        nums = [rng.randint(-9, 9) if idx in positions else 0 for idx in range(target_k)]
        ops = [rng.choice(("+", "-", "*", "?")) for _ in range(target_k)]
    elif mode == 2:
        active = min(target_k, rng.randint(2, 18))
        positions = set(rng.sample(range(target_k), active))
        nums = [
            rng.choice((-9, -8, -7, -2, 2, 7, 8, 9)) if idx in positions else rng.choice((-1, 1))
            for idx in range(target_k)
        ]
        ops = ["*" for _ in range(target_k)]
    else:
        nums = [0] * target_k
        ops = [rng.choice(("+", "-", "*", "?")) for _ in range(target_k)]
        active = min(target_k, 16)
        positions = set(rng.sample(range(target_k), active))
        for idx in positions:
            nums[idx] = rng.randint(-9, 9)
        if target_k > 40:
            for idx in range(target_k):
                if nums[idx] == 0 and rng.random() < 0.25:
                    nums[idx] = rng.choice((-1, 1))
                    ops[idx] = rng.choice(("+", "-"))
                    prev = (idx - 1) % target_k
                    if ops[prev] in ("*", "?"):
                        ops[prev] = rng.choice(("+", "-"))
    return format_case(nums, ops)


def build_suite() -> Suite:
    self_check()
    suite = Suite(
        "SWERC14I",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = "5\n1 ? 5 + 0 ? -2 - -3 *\n"
    suite.sample(sample)

    suite.add("02_tiny", "k2_zero_add", "2\n0 + 0 +\n")
    suite.add("02_tiny", "k2_neg_sub", "2\n-9 - 9 -\n")
    suite.add("02_tiny", "k2_neg_mul", "2\n-9 * -9 *\n")
    suite.add("02_tiny", "k2_all_q", "2\n-3 ? 7 ?\n")
    suite.add("02_tiny", "k3_zero_mix", "3\n0 ? 0 - 0 *\n")

    suite.add("03_boundary", "k2_min_min_q", "2\n-9 ? -9 ?\n")
    suite.add("03_boundary", "k2_max_max_q", "2\n9 ? 9 ?\n")
    suite.add("03_boundary", "k2_min_max_q", "2\n-9 ? 9 ?\n")
    suite.add("03_boundary", "k200_all_add_max", format_case([9] * MAX_K, ["+"] * MAX_K))
    suite.add("03_boundary", "k200_all_sub_min", format_case([-9] * MAX_K, ["-"] * MAX_K))
    suite.add("03_boundary", "k200_all_zero_q", format_case([0] * MAX_K, ["?"] * MAX_K))

    suite.add("04_structured", "alt_pm_9", format_case([9 if i % 2 == 0 else -9 for i in range(60)], ["+" if i % 2 == 0 else "-" for i in range(60)]))
    suite.add("04_structured", "all_ones_mul", format_case([1] * 80, ["*"] * 80))
    suite.add("04_structured", "alt_neg1_mul", format_case([-1 if i % 2 == 0 else 1 for i in range(80)], ["*"] * 80))
    suite.add("04_structured", "palindrome_q", format_case([9, -9, 0, 0, 9, -9, 0, 9, -9, 0, 0, -9, 9], ["?"] * 13))
    suite.add("04_structured", "clustered_nonzero", format_case([9] * 9 + [-9] * 9 + [0] * 62, ["?"] * 80))

    adv_nums_a = [9, -9] * 9 + [9] + [0] * (MAX_K - 19)
    suite.add("05_adversarial", "k200_all_q_alt19", format_case(adv_nums_a, ["?"] * MAX_K))
    adv_nums_b = [9 if i % 10 == 0 else 0 for i in range(MAX_K)]
    adv_nums_b[0] = -9
    adv_nums_b[100] = -9
    adv_nums_b[190] = 0
    suite.add("05_adversarial", "k200_all_q_spread19", format_case(adv_nums_b, ["?"] * MAX_K))
    adv_nums_c = [-1] * 181 + [-9] * 19
    suite.add("05_adversarial", "k200_all_mul_neg", format_case(adv_nums_c, ["*"] * MAX_K))

    def make_random_block(rng, _per_seed):
        bucket = rng.randrange(4)
        if bucket == 0:
            target_k = rng.randint(2, 12)
        elif bucket == 1:
            target_k = rng.randint(13, 40)
        elif bucket == 2:
            target_k = rng.randint(41, 90)
        else:
            target_k = rng.choice((100, 120, 150))
        return make_safe_random(rng, target_k)

    suite.random_cases(make_random_block, seeds=36, per_seed=200)

    def make_exhaustive():
        for left_op in ("+", "-", "*", "?"):
            for right_op in ("+", "-", "*", "?"):
                yield f"k2_{ord(left_op)}_{ord(right_op)}", format_case([-3, 5], [left_op, right_op])
        for first_sign in (-1, 0, 1):
            for second_sign in (-1, 0, 1):
                yield f"k2_s_{first_sign + 1}_{second_sign + 1}", format_case([first_sign * 4, second_sign * 7], ["?", "?"])

    suite.exhaustive_cases(make_exhaustive)

    max_in_nums = [-9] * MAX_K
    max_in_ops = ["+" if i % 2 == 0 else "-" for i in range(MAX_K)]
    suite.add("08_max_input", "k200_neg9_pm", format_case(max_in_nums, max_in_ops))

    max_out_nums = [-9, -9, -1] + [9] * 17 + [0] * (MAX_K - 20)
    max_out_ops = ["?"] * 19 + ["+"] * (MAX_K - 19)
    suite.add("09_max_output", "k200_19digit_rotations", format_case(max_out_nums, max_out_ops))

    expected_sample = oracle(sample)
    suite.add("10_format", "extra_spaces", "  5  \n  1   ?   5   +   0   ?   -2   -   -3   *  \n", expected=expected_sample, raw=True)
    suite.add("10_format", "blank_lines", "\n5\n\n1 ? 5 + 0 ? -2 - -3 *\n\n", expected=expected_sample, raw=True)
    suite.add("10_format", "crlf", "5\r\n1 ? 5 + 0 ? -2 - -3 *\r\n", expected=expected_sample, raw=True)

    suite.add("11_state", "all_negative_no_zero", format_case([-9, -8, -7, -6, -5, -4], ["+", "+", "+", "+", "+", "+"]))
    suite.add("11_state", "all_positive_no_zero", format_case([9, 8, 7, 6, 5, 4], ["+", "+", "+", "+", "+", "+"]))
    suite.add("11_state", "only_negative_bounds", format_case([-9, -8, -7, -6], ["+", "+", "+", "+"]))

    low_i64_nums = [-8] + [8] * 20 + [1] * (MAX_K - 21)
    suite.add("12_numeric", "exact_int64_min", format_case(low_i64_nums, ["*"] * MAX_K))
    near_max_nums = [9] * 19 + [0] * (MAX_K - 19)
    suite.add("12_numeric", "pow9_19_max", format_case(near_max_nums, ["?"] * MAX_K))
    neg_mul_nums = [-9, -9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9]
    suite.add("12_numeric", "exact_both_signs_19", format_case(neg_mul_nums, ["?"] * 19))
    suite.add("12_numeric", "negative_only_output", format_case([-5, -4, -3], ["+", "+", "+"]))

    lr_nums = [9 if i % 11 == 0 else 0 for i in range(MAX_K)]
    lr_nums[0] = -9
    lr_nums[55] = -9
    suite.add("13_long_run", "k200_all_q_sparse_a", format_case(lr_nums, ["?"] * MAX_K))
    lr_nums_b = [9 if (i % 10 == 3) else 0 for i in range(MAX_K)]
    lr_nums_b[3] = -9
    lr_nums_b[193] = -9
    lr_nums_b[183] = 0
    suite.add("13_long_run", "k200_all_q_sparse_b", format_case(lr_nums_b, ["?"] * MAX_K))

    ext_nums = [-9] * 19 + [-1] * (MAX_K - 19)
    suite.add("14_extreme", "k200_max_in_mul_19", format_case(ext_nums, ["*"] * MAX_K))

    suite.add("15_envelope", "no_trailing_newline", "5\n1 ? 5 + 0 ? -2 - -3 *", expected=expected_sample, raw=True)
    suite.add("15_envelope", "leading_zeros_tabs_crlf", "05\r\n01\t?\t05\t+\t00\t?\t-02\t-\t-03\t*\t\r\n", expected=expected_sample, raw=True)
    suite.add("15_envelope", "leading_zeros_no_nl", "02\n-09 * 09 ?", expected=oracle("2\n-9 * 9 ?\n"), raw=True)

    suite.skip(
        "16_recursion",
        "The iterative bottom-up interval DP over k <= 200 ring elements uses no recursion or graph depth.",
    )

    mem_nums = [9] * 18 + [-9] + [0] * (MAX_K - 19)
    suite.add("17_memory", "k200_full_dp_tables", format_case(mem_nums, ["?"] * MAX_K))

    suite.skip(
        "18_precision",
        "All inputs and operations (+, -, *) are exact signed 64-bit integers with no floating point.",
    )
    suite.skip(
        "19_collision",
        "Dense flat DP arrays indexed directly by ring position and length use no hash containers.",
    )

    suite.add("20_heuristic_trap", "neg_times_neg_flip", "4\n-5 - -2 ? 3 * -4 ?\n")
    suite.add("20_heuristic_trap", "sub_min_from_max", "5\n2 - 9 * -3 - 8 * -1 ?\n")
    suite.add("20_heuristic_trap", "triple_neg_flip", "3\n-3 * -4 * -2 ?\n")

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, {report['unique_inputs']} unique, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    build_suite()
