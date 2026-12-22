#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 1_000_000
MAX_M = 1_000_000
MAX_INPUT_BYTES = len(f"{MAX_N} {MAX_M}\n") + MAX_M * len(f"2 {MAX_N}\n")
MAX_OUTPUT_BYTES = (MAX_M - 1) * len(f"{MAX_N} {MAX_N - 1}\n") + len(f"{MAX_N} {MAX_N}\n")

SAMPLE = """\
3 8
2 2
2 1
1 1
2 3
2 3
1 2
1 3
2 1
"""

SAMPLE_EXPECTED = """\
2 3
1 3
2 3
2 3
3 2
3 3
Make noise
Make noise
"""


def parse_tokens(text):
    parts = text.split()
    if not parts:
        return 0, 0, []
    num_problems = int(parts[0])
    num_minutes = int(parts[1])
    events = []
    for idx in range(2, 2 + 2 * num_minutes, 2):
        events.append((int(parts[idx]), int(parts[idx + 1])))
    return num_problems, num_minutes, events


def brute_oracle(text):
    num_problems, num_minutes, events = parse_tokens(text)
    counts = [0] * (num_problems + 1)
    solved = [False] * (num_problems + 1)
    remaining = num_problems
    lines = []
    for event_type, problem_id in events:
        counts[problem_id] += 1
        if event_type == 1 and not solved[problem_id]:
            solved[problem_id] = True
            remaining -= 1
        if remaining == 0:
            lines.append("Make noise")
        else:
            easiest = 0
            hardest = 0
            for cand in range(1, num_problems + 1):
                if solved[cand]:
                    continue
                if easiest == 0 or counts[cand] > counts[easiest]:
                    easiest = cand
                if hardest == 0 or counts[cand] <= counts[hardest]:
                    hardest = cand
            lines.append(f"{easiest} {hardest}")
    return "\n".join(lines) + "\n"


def bucket_oracle(text):
    num_problems, num_minutes, events = parse_tokens(text)
    counts = [0] * (num_problems + 1)
    solved = bytearray(num_problems + 1)
    remaining = num_problems
    buckets = {}
    max_count = 0
    zero_min = 1
    zero_max = num_problems
    lines = []
    for event_type, problem_id in events:
        if event_type == 1:
            if not solved[problem_id]:
                solved[problem_id] = 1
                remaining -= 1
                old_c = counts[problem_id]
                if old_c > 0:
                    b = buckets.get(old_c)
                    if b is not None:
                        b.discard(problem_id)
                        if not b:
                            del buckets[old_c]
        else:
            if not solved[problem_id]:
                old_c = counts[problem_id]
                new_c = old_c + 1
                counts[problem_id] = new_c
                if old_c > 0:
                    b = buckets.get(old_c)
                    if b is not None:
                        b.discard(problem_id)
                        if not b:
                            del buckets[old_c]
                nb = buckets.get(new_c)
                if nb is None:
                    buckets[new_c] = {problem_id}
                else:
                    nb.add(problem_id)
                if new_c > max_count:
                    max_count = new_c
        if remaining == 0:
            lines.append("Make noise")
            continue
        while max_count > 0 and max_count not in buckets:
            max_count -= 1
        if max_count > 0:
            easiest = min(buckets[max_count])
        else:
            while solved[zero_min] or counts[zero_min] > 0:
                zero_min += 1
            easiest = zero_min
        while zero_max >= 1 and (solved[zero_max] or counts[zero_max] > 0):
            zero_max -= 1
        if zero_max >= 1:
            hardest = zero_max
        else:
            min_c = min(buckets)
            hardest = max(buckets[min_c])
        lines.append(f"{easiest} {hardest}")
    return "\n".join(lines) + "\n"


def oracle(text):
    num_problems, num_minutes, _ = parse_tokens(text)
    if num_problems * num_minutes <= 500_000:
        return brute_oracle(text)
    return bucket_oracle(text)


assert brute_oracle(SAMPLE) == SAMPLE_EXPECTED
assert bucket_oracle(SAMPLE) == SAMPLE_EXPECTED
assert brute_oracle("1 2\n2 1\n1 1\n") == "1 1\nMake noise\n"
assert bucket_oracle("1 2\n2 1\n1 1\n") == "1 1\nMake noise\n"
assert brute_oracle("4 5\n2 4\n2 2\n1 4\n2 2\n1 1\n") == bucket_oracle("4 5\n2 4\n2 2\n1 4\n2 2\n1 1\n")


def make_case(num_problems, events):
    body = [f"{num_problems} {len(events)}"]
    for event_type, problem_id in events:
        body.append(f"{event_type} {problem_id}")
    return "\n".join(body) + "\n"


def make_random_block(rng, per_seed):
    mode = rng.randrange(4)
    if mode == 0:
        num_problems = rng.randint(1, 8)
    elif mode == 1:
        num_problems = rng.randint(9, 40)
    else:
        num_problems = rng.randint(41, 250)
    num_minutes = per_seed
    solved = [False] * (num_problems + 1)
    unsolved = list(range(1, num_problems + 1))
    events = []
    solve_prob = rng.uniform(0.05, 0.45)
    for _ in range(num_minutes):
        if unsolved and rng.random() < solve_prob:
            idx = rng.randrange(len(unsolved))
            pid = unsolved[idx]
            unsolved[idx] = unsolved[-1]
            unsolved.pop()
            solved[pid] = True
            events.append((1, pid))
        else:
            if rng.random() < 0.25:
                pid = rng.choice([1, num_problems, max(1, num_problems // 2)])
            else:
                pid = rng.randint(1, num_problems)
            events.append((2, pid))
    return make_case(num_problems, events)


def make_exhaustive():
    cases = []
    ops = [(1, 1), (1, 2), (2, 1), (2, 2)]
    idx = 0
    for first in ops:
        for second in ops:
            if first[0] == 1 and second[0] == 1 and first[1] == second[1]:
                continue
            cases.append((f"n2m2_{idx:02d}", make_case(2, [first, second])))
            idx += 1
    return cases


def build_single_hot_case(num_problems, num_minutes, target_id, solve_last=False):
    header = f"{num_problems} {num_minutes}\n"
    normal_line = f"2 {target_id}\n"
    if solve_last:
        text = header + normal_line * (num_minutes - 1) + f"1 {target_id}\n"
        hardest = num_problems - 1 if target_id == num_problems else num_problems
        easiest = 1 if target_id != 1 else 2
        expected = (f"{target_id} {hardest}\n" * (num_minutes - 1)) + f"{easiest} {hardest}\n"
    else:
        text = header + normal_line * num_minutes
        hardest = num_problems - 1 if target_id == num_problems else num_problems
        expected = f"{target_id} {hardest}\n" * num_minutes
    return text, expected


def build_round_robin_desc_case(num_problems, num_minutes):
    lines = [f"{num_problems} {num_minutes}"]
    out = []
    for step in range(num_minutes):
        pid = num_problems - (step % num_problems)
        lines.append(f"2 {pid}")
        cycle = step // num_problems
        pos = step % num_problems
        easiest = num_problems - pos
        if pos == num_problems - 1:
            hardest = num_problems
        else:
            hardest = num_problems - pos - 1
        out.append(f"{easiest} {hardest}")
    return "\n".join(lines) + "\n", "\n".join(out) + "\n"


def build_max_n_solve_ends_and_bump(num_problems, num_minutes):
    events = []
    out = []
    left = 1
    right = num_problems
    hot_id = 0
    for step in range(num_minutes):
        if step % 4 == 0:
            events.append((1, left))
            left += 1
        elif step % 4 == 1:
            events.append((1, right))
            right -= 1
            if hot_id > right:
                hot_id = 0
        elif step % 4 == 2:
            events.append((2, right))
            hot_id = right
        else:
            events.append((2, left - 1))
        easiest = hot_id if hot_id != 0 else left
        hardest = right - 1 if (hot_id == right and left < right) else right
        out.append(f"{easiest} {hardest}")
    return make_case(num_problems, events), "\n".join(out) + "\n"


def main():
    suite = Suite(
        "GOODC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "n1_solve", make_case(1, [(1, 1)]))
    suite.add("02_tiny", "n1_other", make_case(1, [(2, 1)]))
    suite.add("02_tiny", "n1_other_then_solve_then_other", make_case(1, [(2, 1), (1, 1), (2, 1)]))
    suite.add("02_tiny", "n2_all_zero_solve_one", make_case(2, [(1, 1)]))
    suite.add("02_tiny", "n2_all_solve_reverse", make_case(2, [(1, 2), (1, 1), (2, 2)]))

    suite.add("03_boundary", "max_n_single_other_first", make_case(MAX_N, [(2, 1)]))
    suite.add("03_boundary", "max_n_single_other_last", make_case(MAX_N, [(2, MAX_N)]))
    suite.add("03_boundary", "max_n_single_solve_first", make_case(MAX_N, [(1, 1)]))
    suite.add("03_boundary", "max_n_single_solve_last", make_case(MAX_N, [(1, MAX_N)]))
    suite.add("03_boundary", "n1_many_after_solve", make_case(1, [(1, 1)] + [(2, 1)] * 5000))

    suite.add("04_structured", "asc_other", make_case(300, [(2, idx) for idx in range(1, 301)]))
    suite.add("04_structured", "desc_other", make_case(300, [(2, idx) for idx in range(300, 0, -1)]))
    suite.add("04_structured", "solve_all_asc", make_case(300, [(1, idx) for idx in range(1, 301)]))
    suite.add("04_structured", "solve_all_desc", make_case(300, [(1, idx) for idx in range(300, 0, -1)]))
    suite.add("04_structured", "alternating_ends", make_case(200, [(2, 1 if idx % 2 == 0 else 200) for idx in range(400)]))
    suite.add("04_structured", "solve_even_after_bump", make_case(100, [(2, idx) for idx in range(1, 101)] + [(1, idx) for idx in range(2, 101, 2)]))
    suite.add("04_structured", "pyramid_counts", make_case(50, [(2, idx) for idx in range(1, 51) for _ in range(idx % 5 + 1)]))

    rr_adv_n = 20_000
    rr_adv_in, rr_adv_out = build_round_robin_desc_case(rr_adv_n, 40_000)
    suite.add("05_adversarial", "minheap_churn_rr", rr_adv_in, expected=rr_adv_out)
    suite.add("05_adversarial", "maxheap_stale_flood", make_case(5_000, [(2, idx) for idx in range(1, 5_001)] + [(2, idx) for idx in range(1, 5_001)] + [(1, idx) for idx in range(5_000, 0, -1)]))
    suite.add("05_adversarial", "zero_ptr_skip_flood", make_case(10_000, [(2, idx) for idx in range(1, 10_000)] + [(1, idx) for idx in range(1, 10_000)]))
    suite.add("05_adversarial", "solved_ignored_hammer", make_case(5_000, [(1, 1), (1, 5_000)] + [(2, 1 if idx % 2 == 0 else 5_000) for idx in range(30_000)]))
    suite.add("05_adversarial", "equal_count_bounce", make_case(2_000, [(2, idx) for idx in range(2_000, 0, -1)] * 5))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    max_in_text, max_in_exp = build_single_hot_case(MAX_N, 902_000, MAX_N, solve_last=True)
    suite.add("08_max_input", "max_n_m902k_solve_last", max_in_text, expected=max_in_exp)

    max_out_text, max_out_exp = build_single_hot_case(MAX_N, 915_000, MAX_N, solve_last=False)
    suite.add("09_max_output", "max_n_m915k_hot_last", max_out_text, expected=max_out_exp)

    suite.add("10_format", "blank_lines", "3 5\n\n2 2\n\n2 1\n\n1 1\n\n2 3\n\n1 2\n")
    suite.add("10_format", "extra_spaces", "  4   6  \n  2   3 \n 2  1\n1   1\n 2 4 \n1 3\n 1 2 \n")
    suite.add("10_format", "crlf", "3 4\r\n2 2\r\n1 2\r\n2 3\r\n1 1\r\n", raw=True, expected="2 3\n1 3\n3 1\n3 3\n")
    suite.add("10_format", "single_line_stream", "3 4 2 3 2 1 1 1 2 2\n")

    suite.add("11_state", "noise_then_updates", make_case(5, [(1, 3), (1, 1), (1, 5), (1, 2), (1, 4), (2, 1), (2, 3), (2, 5), (2, 2), (2, 4)]))
    suite.add("11_state", "re_bump_solved_mid", make_case(10, [(2, 5), (2, 5), (1, 5), (2, 5), (2, 5), (2, 6), (1, 6), (2, 6)]))
    suite.add("11_state", "solve_all_leave_one_then_bump", make_case(8, [(1, 1), (1, 2), (1, 3), (1, 4), (1, 6), (1, 7), (1, 8), (2, 5), (2, 1), (2, 5), (1, 5), (2, 5)]))

    num_text, num_exp = build_single_hot_case(MAX_N, 120_000, MAX_N, solve_last=False)
    suite.add("12_numeric", "max_id_high_count", num_text, expected=num_exp)
    num2_text, num2_exp = build_single_hot_case(MAX_N, 80_000, 1, solve_last=False)
    suite.add("12_numeric", "min_id_high_count", num2_text, expected=num2_exp)

    lr_text, lr_exp = build_round_robin_desc_case(MAX_N, 200_000)
    suite.add("13_long_run", "max_n_m200k_rr_desc", lr_text, expected=lr_exp)
    lr2_text, lr2_exp = build_round_robin_desc_case(50_000, 150_000)
    suite.add("13_long_run", "n50k_m150k_triple_wrap", lr2_text, expected=lr2_exp)

    ext_text, ext_exp = build_max_n_solve_ends_and_bump(MAX_N, 150_000)
    suite.add("14_extreme", "max_n_ends_and_bump", ext_text, expected=ext_exp)

    suite.add("15_envelope", "no_trailing_newline", "3 4\n2 2\n2 1\n1 1\n2 3", raw=True, expected="2 3\n1 3\n2 3\n2 3\n")
    suite.add("15_envelope", "leading_zeros", "00003 00005\n02 002\n02 001\n01 001\n02 003\n01 003\n")
    suite.add("15_envelope", "tabs_and_spaces", "3\t\t4\n2\t2\n\t2\t1\n1\t1\t\n2\t3\n")
    suite.add("15_envelope", "crlf_no_eof_nl", "2 3\r\n2 2\r\n1 2\r\n1 1", raw=True, expected="2 1\n1 1\nMake noise\n")
    suite.add("15_envelope", "trailing_blank_lines", "2 2\n2 1\n1 1\n\n\n   \n\t\n")

    suite.skip(
        "16_recursion",
        "GOODC is an iterative event stream with no trees, graphs, or recursive structure in the statement.",
    )

    mem_text, mem_exp = build_round_robin_desc_case(MAX_N, 2_000)
    suite.add("17_memory", "max_n_table_init", mem_text, expected=mem_exp)
    suite.add("17_memory", "max_n_sparse_solve", make_case(MAX_N, [(1, 1), (1, MAX_N), (2, MAX_N - 1), (2, 2), (1, MAX_N - 1), (1, 2)]))

    suite.skip(
        "18_precision",
        "GOODC uses only exact integer balloon counts and problem indices; the statement has no floating-point values.",
    )

    suite.add("19_collision", "adjacent_max_id_ties", make_case(MAX_N, [(2, MAX_N - 1), (2, MAX_N), (2, MAX_N - 2), (2, MAX_N - 1), (1, MAX_N - 1), (1, MAX_N), (2, MAX_N - 2), (2, 1), (2, 2)]))
    suite.add("19_collision", "equal_bucket_tie_cascade", make_case(100, [(2, idx) for idx in range(100, 0, -1)] + [(1, idx) for idx in range(1, 51)] + [(2, idx) for idx in range(100, 50, -1)] + [(1, idx) for idx in range(100, 50, -1)]))

    suite.add("20_heuristic_trap", "ignore_solved_opposing", make_case(3, [(1, 1), (2, 1), (2, 1), (2, 3), (2, 2)]))
    suite.add("20_heuristic_trap", "solve_current_easiest_fallback_zero", make_case(5, [(2, 4), (2, 4), (1, 4), (2, 2), (1, 2)]))
    suite.add("20_heuristic_trap", "tie_direction_min_vs_max", make_case(6, [(2, 3), (2, 4), (2, 3), (1, 3), (1, 4)]))
    suite.add("20_heuristic_trap", "maxheap_empties_before_noise", make_case(4, [(2, 2), (2, 3), (1, 2), (1, 3), (2, 4), (1, 4)]))

    suite.write()


if __name__ == "__main__":
    main()
