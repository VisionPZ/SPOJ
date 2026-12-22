#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_ROUNDS = 200000
MAX_COORD = 1000000000
MAX_INPUT_BYTES = len(f"{MAX_ROUNDS}\n") + MAX_ROUNDS * len("100000000 1000000000 900000000\n")
MAX_OUTPUT_BYTES = len("YES\n")


def parse_rounds(text):
    tokens = text.split()
    round_count = int(tokens[0])
    rounds = []
    for idx in range(round_count):
        base = 1 + idx * 3
        start_time = int(tokens[base])
        end_time = int(tokens[base + 1])
        duration = int(tokens[base + 2])
        assert 0 <= start_time < end_time <= MAX_COORD
        assert 2 * duration > end_time - start_time
        assert duration <= end_time - start_time
        rounds.append((start_time, end_time, duration))
    assert 1 <= round_count <= MAX_ROUNDS
    return rounds


def oracle_backward(rounds):
    ordered = sorted(rounds, key=lambda item: (item[0] + item[1], item[0] + item[2], item[1] - item[2]), reverse=True)
    limit = MAX_COORD
    placed = []
    for start_time, end_time, duration in ordered:
        chosen_end = limit if limit < end_time else end_time
        chosen_start = chosen_end - duration
        if chosen_start < start_time:
            return False
        placed.append((chosen_start, chosen_end))
        limit = chosen_start
    for idx in range(1, len(placed)):
        if placed[idx][1] > placed[idx - 1][0]:
            return False
    return True


def brute_force_small(rounds):
    for perm in itertools.permutations(rounds):
        def place(index, prev_end):
            if index == len(perm):
                return True
            start_time, end_time, duration = perm[index]
            earliest = prev_end if prev_end > start_time else start_time
            if earliest + duration <= end_time:
                return place(index + 1, earliest + duration)
            return False

        if place(0, 0):
            return True
    return False


def oracle(text):
    rounds = parse_rounds(text)
    return "YES" if oracle_backward(rounds) else "NO"


def verify_oracle_assertions():
    sample_yes = [(1, 5, 3), (1, 2, 1)]
    sample_no = [(1, 5, 3), (2, 3, 1)]
    disjoint_core_trap = [(0, 11, 6), (4, 10, 4), (3, 14, 6)]
    assert oracle_backward(sample_yes) is True
    assert oracle_backward(sample_no) is False
    assert oracle_backward(disjoint_core_trap) is False
    assert brute_force_small(sample_yes) is True
    assert brute_force_small(sample_no) is False
    assert brute_force_small(disjoint_core_trap) is False
    for a1 in range(5):
        for b1 in range(a1 + 1, 6):
            for c1 in range((b1 - a1) // 2 + 1, b1 - a1 + 1):
                for a2 in range(5):
                    for b2 in range(a2 + 1, 6):
                        for c2 in range((b2 - a2) // 2 + 1, b2 - a2 + 1):
                            pair = [(a1, b1, c1), (a2, b2, c2)]
                            assert oracle_backward(pair) == brute_force_small(pair)


def format_rounds(rounds):
    lines = [str(len(rounds))]
    for start_time, end_time, duration in rounds:
        lines.append(f"{start_time} {end_time} {duration}")
    return "\n".join(lines) + "\n"


def make_random_block(rng, per_seed):
    mode = rng.randrange(4)
    rounds = []
    if mode == 0:
        cursor = rng.randint(0, 500000)
        for _ in range(per_seed):
            duration = rng.randint(1, 500)
            left_slack = rng.randint(0, duration - 1)
            right_slack = rng.randint(0, duration - 1 - left_slack)
            start_time = max(0, cursor - left_slack)
            end_time = min(MAX_COORD, cursor + duration + right_slack)
            if end_time - start_time >= 2 * duration:
                start_time = cursor
                end_time = cursor + duration
            rounds.append((start_time, end_time, duration))
            cursor = cursor + duration + rng.randint(0, 3)
        if rng.random() < 0.35 and len(rounds) >= 2:
            idx = rng.randrange(len(rounds))
            start_time, end_time, duration = rounds[idx]
            rounds.append((start_time, end_time, duration))
        rng.shuffle(rounds)
        return format_rounds(rounds)
    if mode == 1:
        cursor = rng.randint(0, 100000000)
        for _ in range(per_seed):
            duration = rng.randint(1, 20000)
            left_pad = rng.randint(0, duration - 1)
            right_pad = rng.randint(0, duration - 1 - left_pad)
            start_time = max(0, cursor - left_pad)
            end_time = min(MAX_COORD, cursor + duration + right_pad)
            if end_time - start_time >= 2 * duration:
                end_time = start_time + 2 * duration - 1
            actual_duration = max((end_time - start_time) // 2 + 1, duration)
            if actual_duration > end_time - start_time:
                end_time = start_time + actual_duration
            rounds.append((start_time, end_time, actual_duration))
            cursor = cursor + actual_duration + rng.randint(0, 5)
        rng.shuffle(rounds)
        return format_rounds(rounds)
    if mode == 2:
        max_coord = rng.randint(10, 400)
        for _ in range(per_seed):
            start_time = rng.randint(0, max_coord - 1)
            end_time = rng.randint(start_time + 1, max_coord)
            length = end_time - start_time
            duration = rng.randint(length // 2 + 1, length)
            rounds.append((start_time, end_time, duration))
        return format_rounds(rounds)
    base = rng.randint(0, MAX_COORD - 5000000)
    for _ in range(per_seed):
        start_time = base + rng.randint(0, 4000000)
        end_time = start_time + rng.randint(1, 500000)
        length = end_time - start_time
        duration = rng.randint(length // 2 + 1, length)
        rounds.append((start_time, end_time, duration))
    return format_rounds(rounds)


def make_chain_yes(count, base_start, step, slack_mode):
    rounds = []
    for idx in range(count):
        slot_start = base_start + idx * step
        duration = step
        if slack_mode == 0:
            left_pad = 0
            right_pad = 0
        elif slack_mode == 1:
            left_pad = min(slot_start, step - 1)
            right_pad = min(MAX_COORD - (slot_start + duration), step - 1 - left_pad)
        else:
            left_pad = min(slot_start, (idx * 7) % (step // 2))
            right_pad = min(MAX_COORD - (slot_start + duration), step - 1 - left_pad)
        rounds.append((slot_start - left_pad, slot_start + duration + right_pad, duration))
    return rounds


def build_suite():
    verify_oracle_assertions()
    suite = Suite(
        "FUPRCO",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n1 5 3\n1 2 1\n")
    suite.add("01_sample", "sample2", "2\n1 5 3\n2 3 1\n")

    suite.add("02_tiny", "single_unit", format_rounds([(0, 1, 1)]))
    suite.add("02_tiny", "single_wide", format_rounds([(0, 10, 6)]))
    suite.add("02_tiny", "pair_touching_yes", format_rounds([(0, 2, 2), (2, 4, 2)]))
    suite.add("02_tiny", "pair_overlap_no", format_rounds([(0, 4, 3), (2, 5, 3)]))
    suite.add("02_tiny", "pair_nested_no", format_rounds([(0, 6, 4), (2, 4, 2)]))

    suite.add("03_boundary", "zero_to_max_full", format_rounds([(0, MAX_COORD, MAX_COORD)]))
    suite.add("03_boundary", "zero_to_max_min_dur", format_rounds([(0, MAX_COORD, MAX_COORD // 2 + 1)]))
    suite.add("03_boundary", "top_unit", format_rounds([(MAX_COORD - 1, MAX_COORD, 1)]))
    suite.add("03_boundary", "odd_len_min_dur", format_rounds([(0, 999999999, 500000000)]))
    suite.add("03_boundary", "two_halves_yes", format_rounds([(0, 500000000, 500000000), (500000000, MAX_COORD, 500000000)]))
    suite.add("03_boundary", "two_halves_overlap_no", format_rounds([(0, 500000001, 500000001), (500000000, MAX_COORD, 500000000)]))
    suite.add("03_boundary", "two_tight_slack_yes", format_rounds([(0, 999999999, 500000000), (500000000, MAX_COORD, 500000000)]))

    sorted_yes = make_chain_yes(1000, 0, 1000, 1)
    suite.add("04_structured", "sorted_yes", format_rounds(sorted_yes))
    suite.add("04_structured", "reverse_yes", format_rounds(list(reversed(sorted_yes))))
    alternating_yes = sorted_yes[::2] + list(reversed(sorted_yes[1::2]))
    suite.add("04_structured", "alternating_yes", format_rounds(alternating_yes))
    suite.add("04_structured", "all_equal_no", format_rounds([(100, 200, 60)] * 100))
    suite.add("04_structured", "clustered_no", format_rounds([(1000 + idx % 5, 1010 + idx % 5, 6) for idx in range(50)]))
    tight_odd = [(idx * 5, idx * 5 + 5, 3) for idx in range(200)]
    suite.add("04_structured", "tight_odd_yes", format_rounds(tight_odd))

    disjoint_trap_big = [(0, 11, 6), (4, 10, 4), (3, 14, 6)]
    suite.add("05_adversarial", "radix_worst_reverse_yes", format_rounds(list(reversed(make_chain_yes(5000, 0, 2000, 2)))))
    suite.add("05_adversarial", "same_core_start_tie_no", format_rounds([(idx, 1000000 + idx, 500001) for idx in range(20)]))
    late_fail = make_chain_yes(5000, 10, 100, 0)
    late_fail[-1] = (late_fail[-1][0] - 1, late_fail[-1][1] - 1, late_fail[-1][2])
    suite.add("05_adversarial", "late_conflict_no", format_rounds(late_fail))
    suite.add("05_adversarial", "many_disjoint_then_trap_no", format_rounds(
        [(1000 + idx * 10, 1010 + idx * 10, 10) for idx in range(100)] + disjoint_core_trap_shifted(5000)
    ))
    suite.add("05_adversarial", "mid_pow2_boundaries_yes", format_rounds([
        (1 << 29, (1 << 29) + 1000, 600),
        (1024, 2048, 600),
        (1 << 20, (1 << 20) + 1000, 600),
        (999990000, MAX_COORD, 6000),
        (0, 1024, 600),
        (1 << 22, (1 << 22) + 1000, 600),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    single_rounds = []
    for start_time in range(4):
        for end_time in range(start_time + 1, 4):
            length = end_time - start_time
            for duration in range(length // 2 + 1, length + 1):
                single_rounds.append((start_time, end_time, duration))
    exhaustive = []
    for first_idx in range(len(single_rounds)):
        for second_idx in range(first_idx, len(single_rounds)):
            first = single_rounds[first_idx]
            second = single_rounds[second_idx]
            label = f"p{first_idx}_{second_idx}"
            exhaustive.append((label, format_rounds([first, second])))
    suite.exhaustive_cases(lambda: exhaustive)

    max_bytes_rounds = [(100000000 + idx, MAX_COORD, 900000000 - idx) for idx in range(MAX_ROUNDS)]
    suite.add("08_max_input", "max_bytes_no", format_rounds(max_bytes_rounds))
    max_yes_rounds = make_chain_yes(MAX_ROUNDS, 100000000, 4000, 2)
    suite.add("08_max_input", "max_n_yes_sorted", format_rounds(max_yes_rounds))

    suite.add("09_max_output", "yes_output", format_rounds([(0, 100, 60), (60, 160, 60)]))

    suite.add("10_format", "blank_and_spaces", "\n  2  \n\n  1   5   3  \n  1\t2\t1  \n\n", raw=True, expected="YES\n")
    suite.add("10_format", "crlf_no", "2\r\n1 5 3\r\n2 3 1\r\n", raw=True, expected="NO\n")

    suite.add("11_state", "repeated_pair_yes", format_rounds([(10, 20, 6), (16, 26, 6), (22, 32, 6)]))
    suite.add("11_state", "repeated_pair_no", format_rounds([(10, 20, 6), (16, 26, 6), (16, 26, 6)]))

    suite.add("12_numeric", "int32_sum_boundary_yes", format_rounds([
        (0, 1000000000, 500000001),
        (500000001, 1000000000, 499999999),
    ]))
    suite.add("12_numeric", "near_billion_yes", format_rounds([
        (999999990, 999999994, 4),
        (999999994, 999999998, 4),
        (999999998, 1000000000, 2),
    ]))
    suite.add("12_numeric", "near_billion_no", format_rounds([
        (999999990, 999999995, 4),
        (999999993, 999999998, 4),
    ]))
    suite.add("12_numeric", "max_mid_sum_pair_yes", format_rounds([
        (999999998, MAX_COORD, 2),
        (999999990, 999999998, 5),
    ]))

    reversed_max_yes = list(reversed(make_chain_yes(MAX_ROUNDS, 100000000, 4000, 2)))
    suite.add("13_long_run", "max_n_reverse_yes", format_rounds(reversed_max_yes))
    interleaved_max_yes = max_yes_rounds[::2] + list(reversed(max_yes_rounds[1::2]))
    suite.add("13_long_run", "max_n_interleaved_yes", format_rounds(interleaved_max_yes))

    extreme_rounds = make_chain_yes(MAX_ROUNDS, 200000000, 3999, 0)
    extreme_rounds[0] = (0, 200003999, 200003999)
    extreme_rounds[-1] = (999796001, MAX_COORD, MAX_COORD - 999796001)
    suite.add("14_extreme", "max_n_wide_coords_reverse_yes", format_rounds(list(reversed(extreme_rounds))))

    suite.add("15_envelope", "no_trailing_newline", "2\n1 5 3\n1 2 1", raw=True, expected="YES\n")
    suite.add("15_envelope", "leading_zeros_tabs_crlf", "0002\r\n0001\t0005\t0003   \r\n0001\t0002\t0001\t", raw=True, expected="YES\n")
    suite.add("15_envelope", "blank_separators_no", "\n\n\n2\n\n1 5 3\n\n2 3 1\n\n", raw=True, expected="NO\n")

    suite.skip("16_recursion", "The problem statement specifies independent time intervals with no tree or graph structure, and the solution is strictly iterative with zero recursion.")

    memory_rounds = make_chain_yes(MAX_ROUNDS, 0, 5000, 2)
    memory_rounds = list(reversed(memory_rounds))
    suite.add("17_memory", "max_n_full_alloc_yes", format_rounds(memory_rounds))

    suite.skip("18_precision", "All input times ai, bi, ci and scheduling decisions are exact integers, and the half-length inequality reduces to exact integer arithmetic without floating point.")
    suite.skip("19_collision", "The problem uses no hash table or dictionary lookup because rounds are ordered directly by exact integer coreStart values via radix sort.")

    suite.add("20_heuristic_trap", "disjoint_cores_impossible_no", format_rounds(disjoint_trap_big))
    suite.add("20_heuristic_trap", "sort_by_start_wrong_yes", format_rounds([(0, 10, 6), (1, 3, 2)]))
    suite.add("20_heuristic_trap", "sort_by_end_wrong_yes", format_rounds([(0, 10, 6), (7, 9, 2)]))
    suite.add("20_heuristic_trap", "sort_by_duration_wrong_yes", format_rounds([(0, 10, 6), (6, 8, 2)]))
    suite.add("20_heuristic_trap", "core_touch_chain_trap_no", format_rounds(
        [(0, 11, 6), (4, 10, 4), (3, 14, 6), (100, 110, 6)]
    ))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


def disjoint_core_trap_shifted(offset):
    return [
        (offset, offset + 11, 6),
        (offset + 4, offset + 10, 4),
        (offset + 3, offset + 14, 6),
    ]


if __name__ == "__main__":
    build_suite()
