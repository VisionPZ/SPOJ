#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """2 10 6 1
2 3
2 1
6 1
2 4
1 1
2 0
3 1
1 3
5 4
3 0
0 1
3 2
6 1
"""


def point_on_segment(px, py, x1, y1, x2, y2):
    cross = (px - x1) * (y2 - y1) - (py - y1) * (x2 - x1)
    if cross != 0:
        return False
    return min(x1, x2) <= px <= max(x1, x2) and min(y1, y2) <= py <= max(y1, y2)


def ray_oracle(text):
    tokens = [int(tok) for tok in text.split()]
    post_count = tokens[0]
    segment_count = tokens[1]
    start_x = tokens[2]
    start_y = tokens[3]
    offset = 4
    fence_x = tokens[offset]
    posts_y = []
    for _ in range(post_count):
        post_x = tokens[offset]
        post_y = tokens[offset + 1]
        assert post_x == fence_x
        posts_y.append(post_y)
        offset += 2
    assert start_x > fence_x
    points = []
    for _ in range(segment_count + 1):
        points.append((tokens[offset], tokens[offset + 1]))
        offset += 2
    assert offset == len(tokens)
    assert points[0] == (start_x, start_y)
    assert points[-1] == (start_x, start_y)

    indexed_posts = sorted((py, idx) for idx, py in enumerate(posts_y))
    asc_posts = indexed_posts
    desc_posts = list(reversed(indexed_posts))

    ray_tokens = []
    for seg_idx in range(segment_count):
        x1, y1 = points[seg_idx]
        x2, y2 = points[seg_idx + 1]
        for py in posts_y:
            assert not point_on_segment(fence_x, py, x1, y1, x2, y2)
        if y1 < y2:
            dy = y2 - y1
            dx = x2 - x1
            rhs_base = (fence_x - x1) * dy
            for py, post_idx in asc_posts:
                if y1 < py <= y2:
                    if dx * (py - y1) < rhs_base:
                        token = post_idx + 1
                        if ray_tokens and ray_tokens[-1] == -token:
                            ray_tokens.pop()
                        else:
                            ray_tokens.append(token)
        elif y2 < y1:
            dy = y1 - y2
            dx = x1 - x2
            rhs_base = (fence_x - x2) * dy
            for py, post_idx in desc_posts:
                if y2 < py <= y1:
                    if dx * (py - y2) < rhs_base:
                        token = -(post_idx + 1)
                        if ray_tokens and ray_tokens[-1] == -token:
                            ray_tokens.pop()
                        else:
                            ray_tokens.append(token)

    if not ray_tokens:
        return "0\n"

    for keep_count in range(post_count - 1, 0, -1):
        for kept_tuple in itertools.combinations(range(post_count), keep_count):
            keep_mask = 0
            for idx in kept_tuple:
                keep_mask |= 1 << idx
            stack = []
            for tok in ray_tokens:
                gen = tok - 1 if tok > 0 else -tok - 1
                if (keep_mask >> gen) & 1:
                    if stack and stack[-1] == -tok:
                        stack.pop()
                    else:
                        stack.append(tok)
            if not stack:
                return f"{post_count - keep_count}\n"

    return f"{post_count}\n"


def format_instance(fence_x, posts_y, start_x, start_y, points):
    assert 1 <= len(posts_y) <= 10
    assert 3 <= len(points) - 1 <= 10000
    assert start_x > fence_x
    assert points[0] == (start_x, start_y) and points[-1] == (start_x, start_y)
    lines = [f"{len(posts_y)} {len(points) - 1} {start_x} {start_y}"]
    for py in posts_y:
        lines.append(f"{fence_x} {py}")
    for px, py in points:
        lines.append(f"{px} {py}")
    return "\n".join(lines) + "\n"


def build_from_generators(fence_x, left_x, start_x, start_y, posts_y, gen_seq,
                          pad_segments=0, pad_point=None):
    sorted_y = sorted(posts_y)
    min_y = sorted_y[0]
    max_y = sorted_y[-1]
    gap_y = []
    gap_y.append(max(0, min_y - 1))
    for idx in range(len(sorted_y) - 1):
        gap_y.append((sorted_y[idx] + sorted_y[idx + 1]) // 2)
    gap_y.append(min(10000, max_y + 1))

    right_x = fence_x + 1
    points = [(start_x, start_y)]
    for tok in gen_seq:
        post_idx = abs(tok) - 1
        y_low = gap_y[post_idx]
        y_high = gap_y[post_idx + 1]
        if tok > 0:
            points.append((right_x, y_low))
            points.append((left_x, y_low))
            points.append((left_x, y_high))
            points.append((right_x, y_high))
        else:
            points.append((right_x, y_high))
            points.append((left_x, y_high))
            points.append((left_x, y_low))
            points.append((right_x, y_low))

    if pad_point is None:
        pad_point = (start_x, max(0, start_y - 1) if start_y > 0 else min(10000, start_y + 1))
    while len(points) - 1 < pad_segments:
        if len(points) - 1 == pad_segments - 1:
            points.append((start_x, start_y))
        else:
            points.append(pad_point)
            if len(points) - 1 < pad_segments - 1:
                points.append((start_x, start_y))
    if points[-1] != (start_x, start_y):
        points.append((start_x, start_y))
    while len(points) - 1 < 3:
        points.insert(-1, pad_point)
    return format_instance(fence_x, posts_y, start_x, start_y, points)


def build_from_gaps(fence_x, left_x, start_x, start_y, posts_y, gap_seq,
                    target_segments=0, extra_right_point=None):
    assert len(gap_seq) % 2 == 0
    points = [(start_x, start_y)]
    for idx in range(0, len(gap_seq), 2):
        enter_y = gap_seq[idx]
        exit_y = gap_seq[idx + 1]
        points.append((left_x, enter_y))
        if exit_y != enter_y:
            points.append((left_x, exit_y))
        points.append((start_x, exit_y))
    if extra_right_point is None:
        extra_right_point = (start_x, min(10000, start_y + 1) if start_y < 10000 else start_y - 1)
    while len(points) < target_segments:
        points.append(extra_right_point)
        if len(points) < target_segments:
            points.append((start_x, start_y))
    if points[-1] != (start_x, start_y):
        points.append((start_x, start_y))
    while len(points) - 1 < 3:
        points.insert(-1, extra_right_point)
    return format_instance(fence_x, posts_y, start_x, start_y, points)


def commutator(first, second):
    return [first, second, -first, -second]


def build_compact_loops(fence_x, left_x, start_x, start_y, posts_y, gap_y_seq,
                        pad_to_segments=0):
    points = [(start_x, start_y)]
    for idx in range(0, len(gap_y_seq), 2):
        y_in = gap_y_seq[idx]
        y_out = gap_y_seq[idx + 1]
        points.append((left_x, y_in))
        if idx + 1 == len(gap_y_seq) - 1 and pad_to_segments <= len(points) + 1:
            points.append((start_x, start_y) if y_out == start_y else (left_x, y_out))
        else:
            points.append((start_x, y_out))
    if points[-1] != (start_x, start_y):
        points.append((start_x, start_y))
    alt_y = start_y - 1 if start_y > 0 else start_y + 1
    while len(points) - 1 < pad_to_segments:
        if pad_to_segments - (len(points) - 1) == 1:
            points.append((start_x, start_y))
        else:
            points.append((start_x, alt_y))
            if pad_to_segments - (len(points) - 1) > 1:
                points.append((start_x, start_y))
    if points[-1] != (start_x, start_y):
        points.append((start_x, start_y))
    while len(points) - 1 < 3:
        points.insert(-1, (start_x, alt_y))
    return format_instance(fence_x, posts_y, start_x, start_y, points)


def build_alternating_max_case(fence_x, left_x, start_x, start_y, posts_y, total_segments):
    sorted_y = sorted(posts_y)
    gap_y = [max(0, sorted_y[0] - 1)]
    for idx in range(len(sorted_y) - 1):
        gap_y.append((sorted_y[idx] + sorted_y[idx + 1]) // 2)
    gap_y.append(min(10000, sorted_y[-1] + 1))

    points = [(start_x, start_y)]
    post_count = len(sorted_y)
    step = 0
    while len(points) < total_segments - 1:
        post_idx = step % post_count
        if (step // post_count) % 2 == 0:
            enter_y = gap_y[post_idx]
            exit_y = gap_y[post_idx + 1]
        else:
            enter_y = gap_y[post_idx + 1]
            exit_y = gap_y[post_idx]
        if len(points) < total_segments - 2:
            points.append((start_x, enter_y))
        if len(points) < total_segments - 1:
            points.append((left_x, enter_y))
        if len(points) < total_segments - 1:
            points.append((left_x, exit_y))
        if len(points) < total_segments - 1:
            points.append((start_x, exit_y))
        step += 1
    while len(points) < total_segments:
        points.append((start_x - 1, start_y))
    points.append((start_x, start_y))
    return format_instance(fence_x, posts_y, start_x, start_y, points)


def verify_oracle():
    assert ray_oracle(SAMPLE_INPUT) == "1\n"
    free_one = format_instance(5, [5], 10, 5, [(10, 5), (10, 8), (2, 8), (10, 5)])
    assert ray_oracle(free_one) == "0\n"
    trap_one = format_instance(5, [5], 10, 5, [(10, 5), (2, 2), (2, 8), (10, 5)])
    assert ray_oracle(trap_one) == "1\n"
    trap_two = build_from_generators(10, 2, 20, 5, [1, 3], [1, 2])
    assert ray_oracle(trap_two) == "2\n"


def make_random_instance(rng, target_segments):
    post_count = rng.randint(1, 10)
    fence_x = rng.randint(1, 9990)
    start_x = rng.randint(fence_x + 1, 10000)
    start_y = rng.randint(0, 10000)
    posts_y = sorted(rng.sample(range(0, 10001), post_count))
    post_set = set(posts_y)
    points = [(start_x, start_y)]
    mode = rng.randint(0, 2)
    while len(points) < target_segments:
        if mode == 0:
            if len(points) % 2 == 1:
                px = rng.randint(0, fence_x - 1)
            else:
                px = rng.randint(fence_x, 10000)
            py = rng.randint(0, 10000)
        elif mode == 1:
            px = rng.randint(0, 10000)
            py = rng.randint(0, 10000)
        else:
            px = rng.choice([0, fence_x - 1, fence_x, fence_x + 1, start_x, 10000])
            py = rng.randint(max(0, posts_y[0] - 5), min(10000, posts_y[-1] + 5))
        prev_x, prev_y = points[-1]
        if (px, py) == (prev_x, prev_y):
            continue
        if px == fence_x and py in post_set:
            continue
        valid = True
        for post_y in posts_y:
            if point_on_segment(fence_x, post_y, prev_x, prev_y, px, py):
                valid = False
                break
        if valid:
            points.append((px, py))
    while True:
        prev_x, prev_y = points[-1]
        valid = True
        for post_y in posts_y:
            if point_on_segment(fence_x, post_y, prev_x, prev_y, start_x, start_y):
                valid = False
                break
        if valid:
            break
        detour_x = rng.randint(fence_x + 1, 10000)
        detour_y = rng.randint(0, 10000)
        ok_detour = True
        for post_y in posts_y:
            if point_on_segment(fence_x, post_y, prev_x, prev_y, detour_x, detour_y):
                ok_detour = False
                break
        if ok_detour:
            points.append((detour_x, detour_y))
    points.append((start_x, start_y))
    return format_instance(fence_x, posts_y, start_x, start_y, points)


def main():
    verify_oracle()
    suite = Suite(
        "TDOWN",
        ray_oracle,
        ROOT,
        level=2,
        max_input_bytes=120143,
        max_output_bytes=3,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_post_free",
              format_instance(5, [5], 10, 5, [(10, 5), (2, 8), (2, 10), (10, 5)]))
    suite.add("02_tiny", "single_post_trapped",
              format_instance(5, [5], 10, 5, [(10, 5), (2, 2), (2, 8), (10, 5)]))
    suite.add("02_tiny", "single_post_canceling",
              format_instance(5, [5], 10, 5, [(10, 5), (2, 2), (2, 8), (6, 8), (2, 8), (2, 2), (10, 5)]))
    suite.add("02_tiny", "two_posts_free",
              format_instance(5, [2, 8], 10, 5, [(10, 5), (2, 5), (1, 5), (10, 5)]))
    suite.add("02_tiny", "two_posts_one_trapped",
              format_instance(5, [2, 8], 10, 5, [(10, 5), (2, 0), (2, 5), (10, 5)]))

    suite.add("03_boundary", "zero_fence_x_max_bx",
              format_instance(0, [100, 5000, 9900], 10000, 5000,
                              [(10000, 5000), (5000, 10000), (0, 10000), (10000, 5000)]))
    suite.add("03_boundary", "adjacent_fence_and_bx",
              format_instance(9999, [0, 2, 4, 6, 8, 10, 12, 14, 16, 18], 10000, 1,
                              [(10000, 1), (0, 1), (0, 3), (10000, 1)]))
    suite.add("03_boundary", "posts_at_y_extremes",
              format_instance(5000, [0, 10000], 10000, 0,
                              [(10000, 0), (4000, 1), (4000, 9999), (10000, 0)]))
    suite.add("03_boundary", "vertical_seg_on_fence_line",
              format_instance(5, [2, 8], 10, 5,
                              [(10, 5), (5, 4), (5, 6), (2, 6), (2, 9), (10, 5)]))
    suite.add("03_boundary", "endpoint_on_ray_line",
              format_instance(5, [3, 7], 10, 3,
                              [(10, 3), (10, 1), (4, 3), (3, 7), (2, 1), (10, 3)]))
    suite.add("03_boundary", "ten_posts_three_segs",
              format_instance(5, [1, 3, 5, 7, 9, 11, 13, 15, 17, 19], 10, 10,
                              [(10, 10), (2, 0), (2, 20), (10, 10)]))
    suite.add("03_boundary", "horizontal_seg_along_ray",
              format_instance(10, [5], 20, 5,
                              [(20, 5), (20, 2), (2, 5), (6, 5), (2, 8), (20, 5)]))

    posts_ten = [10 * idx + 1 for idx in range(10)]
    suite.add("04_structured", "posts_ascending",
              build_from_generators(50, 10, 100, 50, posts_ten, [1, 3, 5, 7, 9]))
    suite.add("04_structured", "posts_descending",
              build_from_generators(50, 10, 100, 50, list(reversed(posts_ten)), [1, 3, 5, 7, 9]))
    shuffled_ten = [posts_ten[idx] for idx in [7, 2, 9, 0, 5, 3, 8, 1, 6, 4]]
    suite.add("04_structured", "posts_shuffled",
              build_from_generators(50, 10, 100, 50, shuffled_ten, [1, 2, 3, 4, 5]))
    suite.add("04_structured", "consecutive_posts_tight",
              build_from_generators(50, 10, 100, 5, [1, 3, 5, 7, 9, 11, 13, 15, 17, 19],
                                    [1, -1, 2, -2, 3, -3]))
    suite.add("04_structured", "deeply_nested_cancel",
              build_from_generators(50, 10, 100, 50, posts_ten,
                                    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                                     -10, -9, -8, -7, -6, -5, -4, -3, -2, -1]))
    suite.add("04_structured", "figure_eight_double",
              build_from_generators(50, 10, 100, 50, [10, 20, 30], [1, -2, 1, -2]))

    suite.add("05_adversarial", "all_ten_independent_loops",
              build_from_generators(50, 10, 100, 50, posts_ten, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))
    suite.add("05_adversarial", "nested_commutator_chain",
              build_from_generators(50, 10, 100, 50, posts_ten,
                                    commutator(1, 2) + commutator(2, 3) + commutator(3, 4) +
                                    commutator(4, 5) + commutator(5, 6) + commutator(6, 7) +
                                    commutator(7, 8) + commutator(8, 9) + commutator(9, 10)))
    suite.add("05_adversarial", "deep_stack_cancel_5000",
              build_compact_loops(50, 10, 100, 50, posts_ten,
                                  [10 * (idx % 10) for idx in range(1000)] +
                                  [10 * ((999 - idx) % 10) for idx in range(1000)]))
    suite.add("05_adversarial", "worst_non_cancel_1000",
              build_alternating_max_case(50, 10, 100, 50, posts_ten, 1000))
    suite.add("05_adversarial", "borromean_five_posts",
              build_from_generators(50, 10, 100, 50, [10, 20, 30, 40, 50],
                                    commutator(1, 2) + commutator(2, 3) + commutator(3, 4) +
                                    commutator(4, 5) + commutator(5, 1)))

    suite.random_cases(make_random_instance, seeds=32, per_seed=200)

    def make_exhaustive():
        cases = []
        base_posts = [10, 20]
        ex_id = 0
        for g1 in [1, -1, 2, -2]:
            for g2 in [1, -1, 2, -2]:
                label = f"n2_w_{ex_id:02d}"
                cases.append((label, build_from_generators(20, 5, 40, 15, base_posts, [g1, g2])))
                ex_id += 1
        return cases

    suite.exhaustive_cases(make_exhaustive)

    max_posts = [9001 + idx * 100 for idx in range(10)]
    max_input_points = [(10000, 10000)]
    for step_idx in range(1, 10000):
        if step_idx % 2 == 1:
            max_input_points.append((10000, 9999))
        else:
            max_input_points.append((10000, 10000))
    max_input_points.append((10000, 10000))
    max_input_case = format_instance(9999, max_posts, 10000, 10000, max_input_points)
    suite.add("08_max_input", "full_10000_five_digit", max_input_case)

    suite.add("09_max_output", "answer_ten",
              build_from_generators(9999, 1000, 10000, 5000,
                                    [100 + idx * 500 for idx in range(10)],
                                    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))

    spaced_lines = SAMPLE_INPUT.strip().splitlines()
    fmt_blank = "\n\n" + "\n\n".join("   " + "   ".join(line.split()) + "   " for line in spaced_lines) + "\n\n"
    suite.add("10_format", "blank_lines_and_spaces", fmt_blank)
    fmt_crlf = "\r\n".join(spaced_lines) + "\r\n"
    suite.add("10_format", "crlf_sample", fmt_crlf, raw=True, expected="1\n")

    suite.add("11_state", "translated_sample",
              format_instance(1002, [1003, 1001], 1006, 1001,
                              [(1006, 1001), (1002, 1004), (1001, 1001), (1002, 1000),
                               (1003, 1001), (1001, 1003), (1005, 1004), (1003, 1000),
                               (1000, 1001), (1003, 1002), (1006, 1001)]))
    suite.add("11_state", "reversed_rope_sample",
              format_instance(2, [3, 1], 6, 1,
                              list(reversed([(6, 1), (2, 4), (1, 1), (2, 0), (3, 1),
                                             (1, 3), (5, 4), (3, 0), (0, 1), (3, 2), (6, 1)]))))

    suite.add("12_numeric", "near_miss_above",
              format_instance(9999, [9998], 10000, 9999,
                              [(10000, 9999), (0, 0), (0, 10000), (10000, 9999)]))
    suite.add("12_numeric", "near_miss_below",
              format_instance(1, [2], 10000, 1,
                              [(10000, 1), (0, 0), (0, 10000), (10000, 1)]))
    suite.add("12_numeric", "steep_slope_full_span",
              format_instance(5000, [5000], 10000, 10000,
                              [(10000, 10000), (4999, 4996), (5001, 5003), (0, 1), (10000, 10000)]))

    long_posts = [100 + idx * 100 for idx in range(10)]
    suite.add("13_long_run", "worst_10k_all_ten_posts",
              build_alternating_max_case(5000, 1000, 10000, 500, long_posts, 10000))

    extreme_posts = [9001 + idx * 100 for idx in range(10)]
    suite.add("14_extreme", "max_all_combined",
              build_alternating_max_case(9999, 1000, 10000, 9500, extreme_posts, 10000))

    env_no_nl = SAMPLE_INPUT.rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, raw=True, expected="1\n")
    env_zeros = "\n".join(
        " ".join(f"{int(tok):05d}" for tok in line.split())
        for line in spaced_lines
    ) + "\n"
    suite.add("15_envelope", "leading_zeros", env_zeros)
    env_tabs = "\n".join("\t".join(line.split()) for line in spaced_lines) + "\r\n"
    suite.add("15_envelope", "tabs_and_crlf", env_tabs, raw=True, expected="1\n")
    env_trailing = "\n".join(line + "   \t  " for line in spaced_lines) + "\n   \n"
    suite.add("15_envelope", "trailing_spaces_and_blank_end", env_trailing)

    suite.skip(
        "16_recursion",
        "Solution uses flat iterative stack reduction with N<=10 posts and M<=10000 segments, so no recursion occurs."
    )

    suite.add("17_memory", "max_alloc_10k_crossings",
              build_alternating_max_case(100, 10, 200, 50, posts_ten, 10000))

    suite.add("18_precision", "slope_one_above_post",
              format_instance(9999, [1, 9998], 10000, 9999,
                              [(10000, 9999), (0, 0), (0, 10000), (10000, 9999)]))
    suite.add("18_precision", "slope_micro_delta",
              format_instance(5000, [4999, 5001], 10000, 10000,
                              [(10000, 10000), (1, 0), (9999, 10000), (1, 10000), (10000, 10000)]))

    suite.skip(
        "19_collision",
        "Solution uses flat arrays indexed by gap ID 0..10 and integer bitmasks 0..1023 with no hash container."
    )

    trap_word = (
        commutator(1, 2) + commutator(1, 3) + commutator(1, 4) +
        commutator(2, 5) + commutator(3, 6) + commutator(4, 7)
    )
    trap_posts_seven = [10, 20, 30, 40, 50, 60, 70]
    suite.add("20_heuristic_trap", "vertex_cover_greedy_trap",
              build_from_generators(50, 10, 100, 50, trap_posts_seven, trap_word))
    noise_word = [1, 2, -1, -2, 1, 3, -1, -3] + [2, -2] * 30
    suite.add("20_heuristic_trap", "raw_crossing_noise_trap",
              build_from_generators(50, 10, 100, 50, [10, 20, 30], noise_word))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
