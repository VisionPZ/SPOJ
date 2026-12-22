#!/usr/bin/env python3
from collections import deque
from itertools import permutations
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_VALUE = 10_000_000
MAX_CASES = 100
MAX_INPUT_TARGET = 1_500_000
MAX_OUTPUT_TARGET = 500
_BFS_CACHE = {}


def bfs_table(length):
    if length in _BFS_CACHE:
        return _BFS_CACHE[length]
    target = tuple(range(1, length + 1))
    center = length // 2
    dist = {target: 0}
    queue = deque([target])
    while queue:
        state = queue.popleft()
        next_dist = dist[state] + 1
        moved = state[center]
        rest = state[:center] + state[center + 1:]
        for pos in range(length):
            if pos == center:
                continue
            prev_state = rest[:pos] + (moved,) + rest[pos:]
            if prev_state not in dist:
                dist[prev_state] = next_dist
                queue.append(prev_state)
    _BFS_CACHE[length] = dist
    return dist


def rank_compress(values):
    order = sorted(values)
    rank_of = {val: idx + 1 for idx, val in enumerate(order)}
    return [rank_of[val] for val in values]


def solve_shelf_strict(values):
    length = len(values)
    if length <= 1:
        return 0
    if all(values[i] < values[i + 1] for i in range(length - 1)):
        return 0
    if length <= 6:
        ranks = tuple(rank_compress(values))
        return bfs_table(length)[ranks]
    ranks = rank_compress(values)
    pos_of = [0] * (length + 1)
    for idx, r in enumerate(ranks, 1):
        pos_of[r] = idx
    center = length // 2 + 1
    left = 0
    while left < length:
        nxt = pos_of[left + 1]
        if nxt > center:
            break
        if left > 0 and nxt < pos_of[left]:
            break
        left += 1
    right = length + 1
    while right > 1:
        prv = pos_of[right - 1]
        if prv < center:
            break
        if right <= length and prv > pos_of[right]:
            break
        right -= 1
    base = right - left - 1
    extra = 0
    if left >= 1 and pos_of[left] == center:
        if pos_of[right - 1] > center:
            extra = 1
    elif right <= length and pos_of[right] == center:
        if pos_of[left + 1] < center:
            extra = 1
    elif pos_of[left + 1] < center and pos_of[right - 1] > center:
        extra = 1
    return base + extra


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    total_cases = int(tokens[0])
    cursor = 1
    out_lines = []
    for _ in range(total_cases):
        if cursor >= len(tokens):
            break
        length = int(tokens[cursor])
        cursor += 1
        values = [int(tokens[cursor + i]) for i in range(length)]
        cursor += length
        out_lines.append(str(solve_shelf_strict(values)))
    return "\n".join(out_lines) + "\n" if out_lines else ""


def format_cases(shelves):
    parts = [str(len(shelves))]
    for shelf in shelves:
        parts.append(str(len(shelf)))
        parts.append(" ".join(str(val) for val in shelf))
    return "\n".join(parts) + "\n"


def distinct_values(rng, count, low=0, high=MAX_VALUE):
    if high - low + 1 <= count * 4:
        pool = list(range(low, high + 1))
        rng.shuffle(pool)
        return pool[:count]
    chosen = set()
    while len(chosen) < count:
        chosen.add(rng.randint(low, high))
    out = list(chosen)
    rng.shuffle(out)
    return out


def make_left_center_case(length, extra):
    center = length // 2 + 1
    left_len = max(1, center - 2)
    right_len = length - max(center + 1, left_len + 2) + 1
    right_start = length - right_len + 1
    arr = [0] * (length + 1)
    for idx in range(1, left_len):
        arr[idx] = idx
    arr[center] = left_len
    for offset in range(right_len):
        arr[center + 1 + offset] = right_start + offset
    if extra:
        arr[left_len] = left_len + 1
        rem_vals = list(range(left_len + 2, right_start))
        rem_slots = [idx for idx in range(1, length + 1) if arr[idx] == 0]
        arr[rem_slots[-1]] = rem_vals[-1]
        for val, slot in zip(rem_vals[:-1], rem_slots[:-1]):
            arr[slot] = val
    else:
        rem_vals = list(range(left_len + 1, right_start))
        rem_slots = [idx for idx in range(1, length + 1) if arr[idx] == 0]
        for val, slot in zip(rem_vals, rem_slots):
            arr[slot] = val
    return arr[1:]


def make_both_sides_extra(length):
    center = length // 2 + 1
    left_len = max(1, center - 2)
    right_start = min(length, center + 2)
    arr = [0] * (length + 1)
    arr[1] = left_len + 1
    for idx in range(1, left_len + 1):
        arr[idx + 1] = idx
    arr[length] = right_start - 1
    right_count = length - right_start + 1
    for offset in range(right_count):
        arr[center + 1 + offset] = right_start + offset
    rem_vals = list(range(left_len + 2, right_start - 1))
    rem_slots = [idx for idx in range(1, length + 1) if arr[idx] == 0]
    for val, slot in zip(rem_vals, rem_slots):
        arr[slot] = val
    res = arr[1:]
    assert sorted(res) == list(range(1, length + 1))
    return res


def make_right_center_case(length, extra):
    flipped = make_left_center_case(length, extra)
    return [length + 1 - val for val in reversed(flipped)]


def make_random_block(rng, per_seed):
    shelves = []
    for idx in range(per_seed):
        if idx % 10 == 0:
            length = rng.randint(0, 6)
        elif idx % 5 == 0:
            length = rng.randint(7, 25)
        else:
            length = rng.randint(1, 80)
        if length == 0:
            shelves.append([])
        elif idx % 3 == 0:
            shelves.append(distinct_values(rng, length, 0, length + 5))
        elif idx % 3 == 1:
            base = rng.randint(0, MAX_VALUE - length - 10)
            shelves.append(distinct_values(rng, length, base, base + length + 10))
        else:
            shelves.append(distinct_values(rng, length, 0, MAX_VALUE))
    return format_cases(shelves)


def make_exhaustive():
    yield "n1_n2_n3", format_cases(
        [list(p) for p in permutations(range(1, 2))]
        + [list(p) for p in permutations(range(1, 3))]
        + [list(p) for p in permutations(range(1, 4))]
    )
    yield "n4_all24", format_cases([list(p) for p in permutations(range(1, 5))])
    n5_all = [list(p) for p in permutations(range(1, 6))]
    yield "n5_first60", format_cases(n5_all[:60])
    yield "n5_last60", format_cases(n5_all[60:])


def verify_asserts():
    assert solve_shelf_strict([1, 2, 3, 4, 5, 6]) == 0
    assert solve_shelf_strict([2, 1, 3, 4, 5, 6]) == 3
    assert solve_shelf_strict([6, 5, 4, 3, 2, 1]) == 6
    assert solve_shelf_strict([2, 1, 3, 5, 4]) == 4
    assert solve_shelf_strict([1, 2, 3, 5, 4]) == 2
    assert solve_shelf_strict([0, 10_000_000]) == 0
    assert solve_shelf_strict([10_000_000, 0]) == 1
    assert solve_shelf_strict([]) == 0


def build():
    verify_asserts()
    suite = Suite(
        "LUCISORT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(
        "3\n"
        "6\n1 2 3 4 5 6\n"
        "6\n2 1 3 4 5 6\n"
        "6\n6 5 4 3 2 1\n"
    )

    suite.add(
        "02_tiny",
        "zeros_ones_twos",
        format_cases([
            [],
            [0],
            [MAX_VALUE],
            [0, 1],
            [1, 0],
            [0, MAX_VALUE],
            [MAX_VALUE, 0],
            [1, 2, 3],
            [3, 2, 1],
            [2, 1, 3],
            [1, 3, 2],
            [2, 3, 1],
            [3, 1, 2],
        ]),
    )
    suite.add("02_tiny", "single_empty_shelf", "1\n0\n\n")
    suite.add("02_tiny", "single_zero_book", "1\n1\n0\n")

    suite.add(
        "03_boundary",
        "center_and_extremes",
        format_cases([
            [0, 1, 2, 3],
            [3, 0, 1, 2],
            [0, 1, 3, 2],
            [2, 1, 0, 3],
            [1, 0, 2, 3],
            [1, 0, 3, 2],
            [1, 2, 3, 4, 5],
            [2, 1, 3, 4, 5],
            [1, 2, 3, 5, 4],
            [2, 1, 3, 5, 4],
            [1, 2, 4, 3, 5],
            [3, 1, 2, 5, 4],
            [2, 1, 4, 3, 5],
            [MAX_VALUE - 5, MAX_VALUE - 4, MAX_VALUE - 3, MAX_VALUE - 2, MAX_VALUE - 1, MAX_VALUE],
            [MAX_VALUE, MAX_VALUE - 1, MAX_VALUE - 2, MAX_VALUE - 3, MAX_VALUE - 4, MAX_VALUE - 5],
            [0, 1, 2, 3, 4, 5, 6, 7],
            [7, 6, 5, 4, 3, 2, 1, 0],
        ]),
    )
    suite.add(
        "03_boundary",
        "insertion_threshold_edges",
        format_cases([
            list(range(127, -1, -1)),
            list(range(128, -1, -1)),
            list(range(129, -1, -1)),
            make_both_sides_extra(128),
            make_both_sides_extra(129),
            make_both_sides_extra(130),
        ]),
    )
    suite.add(
        "03_boundary",
        "left_and_right_center_ties",
        format_cases([
            make_left_center_case(7, False),
            make_left_center_case(7, True),
            make_right_center_case(7, False),
            make_right_center_case(7, True),
            make_left_center_case(8, False),
            make_left_center_case(8, True),
            make_right_center_case(8, False),
            make_right_center_case(8, True),
        ]),
    )

    rng_struct = random.Random(314159)
    structured = [
        list(range(0, 128)),
        list(range(127, -1, -1)),
        list(range(0, 129)),
        list(range(128, -1, -1)),
        [i for i in range(1, 100)] + [0],
        [99] + [i for i in range(0, 99)],
        [i ^ 1 for i in range(128)],
        [i for i in range(0, 128, 2)] + [i for i in range(1, 128, 2)],
        [i for i in range(126, -1, -2)] + [i for i in range(127, 0, -2)],
        [i * 75_000 for i in range(130)],
        [MAX_VALUE - i * 75_000 for i in range(130)],
        list(range(100, 229)),
    ]
    base_perm = list(range(1, 129))
    for k in (1, 2, 5, 63, 64, 65, 127):
        structured.append(base_perm[k:] + base_perm[:k])
    structured.append(distinct_values(rng_struct, 200, 0, 500))
    suite.add("04_structured", "shapes_and_rotations", format_cases(structured))
    suite.add(
        "04_structured",
        "already_sorted_large",
        format_cases([
            list(range(0, 5000)),
            list(range(MAX_VALUE - 5000, MAX_VALUE + 1)),
            [i * 1000 for i in range(5000)],
        ]),
    )

    adv_shelves = [
        make_both_sides_extra(6),
        make_both_sides_extra(7),
        make_both_sides_extra(10),
        make_both_sides_extra(11),
        make_both_sides_extra(150),
        make_both_sides_extra(151),
        make_left_center_case(10, True),
        make_left_center_case(11, True),
        make_left_center_case(150, True),
        make_left_center_case(151, False),
        make_left_center_case(150, False),
        [2, 1] + list(range(3, 150)) + [151, 150],
        [1, 3, 2, 4, 6, 5],
        [3, 1, 2, 4, 6, 5],
        [2, 4, 1, 3, 6, 5],
        [4, 2, 1, 3, 6, 5],
        [2, 3, 1, 4, 6, 5],
        [3, 2, 1, 4, 6, 5],
        [2, 1, 3, 4, 6, 5],
        [2, 1, 4, 3, 6, 5],
        [i * 4096 + 17 for i in range(250, 0, -1)],
        [i * 4096 + 17 for i in range(1, 251)],
        [1000 * 4096 + (250 - i) for i in range(250)],
        [i for i in range(1000, 1256)],
    ]
    suite.add("05_adversarial", "extra_move_and_radix", format_cases(adv_shelves))
    suite.add(
        "05_adversarial",
        "right_center_and_swaps",
        format_cases([
            make_right_center_case(20, True),
            make_right_center_case(21, True),
            make_right_center_case(200, True),
            make_right_center_case(201, False),
            [1] + list(range(199, 1, -1)) + [200],
            [2, 1] + list(range(3, 200)) + [201, 200],
        ]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=100)
    suite.exhaustive_cases(make_exhaustive)

    rng_big = random.Random(20261222)
    big_n = 200_000
    big_vals = list(range(1_000_000, 1_000_000 + big_n))
    rng_big.shuffle(big_vals)
    suite.add("08_max_input", "single_200k_7digit", format_cases([big_vals]))

    max_out_shelves = [list(range(1000, 0, -1)) for _ in range(MAX_CASES)]
    suite.add("09_max_output", "hundred_1k_reversed", format_cases(max_out_shelves))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "4\n\n  6  \n 1   2   3   4   5   6 \n\n\n"
        "6\n  2  1 3 4  5  6\n\n"
        "0\n\n"
        "5\n  2 1 3 5 4  \n",
    )
    suite.add(
        "10_format",
        "multiline_book_rows",
        "2\n6\n2 1\n3 4\n5 6\n5\n2\n1\n3\n5\n4\n",
    )

    suite.add(
        "11_state",
        "repeated_mixed_sizes",
        format_cases([
            list(range(500, 0, -1)),
            [5],
            [],
            list(range(500, 0, -1)),
            list(range(0, 500)),
            [2, 1, 3, 5, 4],
            [2, 1, 3, 5, 4],
            list(range(1, 200)),
            list(range(200, 0, -1)),
            [0, 10_000_000],
            [10_000_000, 0],
            [1, 2, 3, 4, 5, 6],
            [2, 1, 3, 4, 5, 6],
            [6, 5, 4, 3, 2, 1],
        ]),
    )

    radix_edge = [
        [0, 4095, 4096, 8191, 8192, 16383, 16384, MAX_VALUE],
        [MAX_VALUE, 16384, 16383, 8192, 8191, 4096, 4095, 0],
        [4096, 4095, 0, 1, 4097, 8191, 8192, MAX_VALUE],
        [MAX_VALUE - i for i in range(150)],
        [0] + [MAX_VALUE - i for i in range(149)],
        [i for i in range(4090, 4105)] + [i for i in range(8185, 8200)],
        [i for i in range(8200, 8185, -1)] + [i for i in range(4105, 4090, -1)],
    ]
    suite.add("12_numeric", "range_and_radix_edges", format_cases(radix_edge))

    rng_long = random.Random(77777)
    long_shelves = []
    for idx in range(MAX_CASES):
        length = 1500
        if idx % 3 == 0:
            shelf = make_both_sides_extra(length)
        elif idx % 3 == 1:
            shelf = list(range(length, 0, -1))
        else:
            shelf = distinct_values(rng_long, length, 0, MAX_VALUE)
        long_shelves.append(shelf)
    suite.add("13_long_run", "hundred_1500_unsorted", format_cases(long_shelves))

    rng_ext = random.Random(88888)
    ext_shelves = []
    for idx in range(MAX_CASES):
        length = 1200 + (idx % 17)
        base = (idx * 90_000) % (MAX_VALUE - length - 5000)
        if idx % 2 == 0:
            shelf = [base + v for v in make_both_sides_extra(length)]
        else:
            shelf = distinct_values(rng_ext, length, 0, MAX_VALUE)
        ext_shelves.append(shelf)
    suite.add("14_extreme", "hundred_mixed_max_values", format_cases(ext_shelves))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_nl",
        "4\r\n"
        "  00006\t\r\n"
        "00001\t00002\t00003\t00004\t00005\t00006   \r\n"
        "\r\n"
        "0006\r\n"
        "0002 0001 0003 0004 0005 0006\r\n"
        "0000\r\n"
        "5\r\n"
        "00002\t00001\t00003\t00005\t00004",
        expected="0\n3\n0\n4\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_and_blank_tabs",
        "3\r\n\t \r\n0000002\r\n0000001000 0000000000\r\n\r\n"
        "0000001\r\n0010000000\r\n"
        "0000003\r\n00000003 00000002 00000001\t\t\r\n",
        expected="1\n0\n3\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "LUCISORT processes each flat shelf permutation iteratively with zero recursion or tree input",
    )

    rng_mem = random.Random(54321)
    mem_n = 150_000
    mem_vals = list(range(0, mem_n * 60, 60))
    rng_mem.shuffle(mem_vals)
    suite.add("17_memory", "single_150k_sparse", format_cases([mem_vals]))

    suite.skip(
        "18_precision",
        "LUCISORT uses only exact non-negative integers in [0, 10^7] with no floating-point values",
    )

    same_low = [k * 4096 + 2047 for k in range(1, 2000)]
    same_low_rev = list(reversed(same_low))
    same_low_shuf = same_low[:]
    random.Random(1919).shuffle(same_low_shuf)
    same_high = [1234 * 4096 + k for k in range(0, 2000)]
    same_high_rev = list(reversed(same_high))
    clustered = [k * 4096 + (k % 3) for k in range(1, 1500)]
    random.Random(2020).shuffle(clustered)
    suite.add(
        "19_collision",
        "radix_bucket_collisions",
        format_cases([same_low_rev, same_low_shuf, same_high_rev, clustered]),
    )
    suite.add(
        "19_collision",
        "exact_radix_boundaries",
        format_cases([
            [k * 4096 for k in range(200, 0, -1)],
            [k * 4096 + 4095 for k in range(200, 0, -1)],
            [k for k in range(4095, 3895, -1)],
            [k for k in range(4096, 4296)],
        ]),
    )

    suite.add(
        "20_heuristic_trap",
        "lis_and_extra_move_traps",
        format_cases([
            [2, 1, 3, 4, 5, 6],
            [1, 2, 3, 4, 6, 5],
            [2, 1, 3, 5, 4],
            [1, 2, 3, 5, 4],
            [2, 1, 3, 4, 5],
            [3, 1, 2, 4, 6, 5],
            [1, 3, 2, 4, 6, 5],
            [2, 4, 1, 3, 6, 5],
            [2, 1, 3, 4, 6, 5],
            [2, 1, 4, 3, 6, 5],
            [1, 2, 4, 3, 5, 7, 6, 8, 9],
            [1, 2, 7, 5, 6, 4, 3, 8, 9],
            make_both_sides_extra(20),
            make_left_center_case(20, True),
            make_left_center_case(21, True),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "double_move_and_middle_traps",
        format_cases([
            [1, 2, 3, 4, 7, 6, 5],
            [3, 2, 1, 4, 5, 6, 7],
            [2, 1, 3, 4, 5, 7, 6],
            [1, 3, 2, 4, 5, 7, 6],
            [1, 2, 4, 3, 5, 7, 6],
            [1, 2, 4, 3, 6, 5, 7],
            make_right_center_case(19, True),
            make_right_center_case(18, True),
        ]),
    )

    report = suite.write()
    print(
        f"LUCISORT suite: level={report['suite_level']} "
        f"cases={report['case_count']} unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build()
