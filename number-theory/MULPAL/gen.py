#!/usr/bin/env python3
import array
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def eertree_best_ends(values):
    total = len(values)
    lengths = array.array("i", [0, -1])
    links = array.array("i", [1, 1])
    edges = [{}, {}]
    best_ends = array.array("i", [0]) * total
    last_node = 0
    node_count = 2
    for pos in range(total):
        cur_val = values[pos]
        state = last_node
        while True:
            pal_len = lengths[state]
            prev_pos = pos - pal_len - 1
            if prev_pos >= 0 and values[prev_pos] == cur_val:
                break
            state = links[state]
        nxt_map = edges[state]
        nxt_node = nxt_map.get(cur_val)
        if nxt_node is None:
            nxt_node = node_count
            node_count += 1
            nxt_map[cur_val] = nxt_node
            new_len = lengths[state] + 2
            lengths.append(new_len)
            edges.append({})
            if new_len == 1:
                links.append(0)
            else:
                suffix_state = links[state]
                while True:
                    suffix_len = lengths[suffix_state]
                    suffix_prev = pos - suffix_len - 1
                    if suffix_prev >= 0 and values[suffix_prev] == cur_val:
                        break
                    suffix_state = links[suffix_state]
                links.append(edges[suffix_state][cur_val])
        last_node = nxt_node
        best_ends[pos] = lengths[last_node]
    return best_ends


def oracle(text):
    tokens = text.split()
    total = int(tokens[0])
    if total < 2:
        return "0"
    values = [int(tok) for tok in tokens[1:total + 1]]
    if len(set(values)) == 1:
        half = total // 2
        return str(half * (total - half))
    prefix_ends = eertree_best_ends(values)
    running_best = 0
    for pos in range(total):
        if prefix_ends[pos] > running_best:
            running_best = prefix_ends[pos]
        else:
            prefix_ends[pos] = running_best
    reversed_values = values[::-1]
    suffix_starts = eertree_best_ends(reversed_values)
    running_best = 0
    for pos in range(total):
        if suffix_starts[pos] > running_best:
            running_best = suffix_starts[pos]
        else:
            suffix_starts[pos] = running_best
    best_product = 0
    last_split = total - 1
    for pos in range(last_split):
        candidate = prefix_ends[pos] * suffix_starts[total - 2 - pos]
        if candidate > best_product:
            best_product = candidate
    return str(best_product)


def brute_oracle(values):
    total = len(values)
    if total < 2:
        return 0
    best_end = [1] * total
    best_start = [1] * total
    for left in range(total):
        for right in range(left, total):
            segment = values[left:right + 1]
            if segment == segment[::-1]:
                length = right - left + 1
                if length > best_end[right]:
                    best_end[right] = length
                if length > best_start[left]:
                    best_start[left] = length
    for pos in range(1, total):
        if best_end[pos - 1] > best_end[pos]:
            best_end[pos] = best_end[pos - 1]
    for pos in range(total - 2, -1, -1):
        if best_start[pos + 1] > best_start[pos]:
            best_start[pos] = best_start[pos + 1]
    best_product = 0
    for split in range(total - 1):
        candidate = best_end[split] * best_start[split + 1]
        if candidate > best_product:
            best_product = candidate
    return best_product


def verify_oracle():
    assert oracle("2\n1 1\n") == "1"
    assert oracle("4\n1 1 2 2\n") == "4"
    assert oracle("6\n10 11 12 12 11 10\n") == "4"
    assert oracle("6\n0 1 0 1 0 1\n") == "9"
    rng = random.Random(42)
    for trial in range(40):
        size = rng.randint(1, 22)
        alpha = rng.choice([2, 3, 4, 10])
        values = [rng.randint(0, alpha - 1) for _ in range(size)]
        text = f"{size}\n" + " ".join(str(item) for item in values) + "\n"
        assert int(oracle(text)) == brute_oracle(values)


def format_case(values):
    return f"{len(values)}\n" + " ".join(str(item) for item in values)


def make_thue_morse(size, first_val=0, second_val=1):
    return [first_val if (pos.bit_count() & 1) == 0 else second_val for pos in range(size)]


def build_suite():
    verify_oracle()
    max_input_target = 8 + 1000000 * 11
    max_output_target = 13
    suite = Suite(
        "MULPAL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    suite.add("01_sample", "s1", "2\n1 1")
    suite.add("01_sample", "s2", "4\n1 1 2 2")
    suite.add("01_sample", "s3", "6\n10 11 12 12 11 10")
    suite.add("01_sample", "s4", "6\n0 1 0 1 0 1")

    suite.add("02_tiny", "len1_zero", format_case([0]))
    suite.add("02_tiny", "len1_max", format_case([2000000000]))
    suite.add("02_tiny", "len2_diff", format_case([0, 1]))
    suite.add("02_tiny", "len3_all_same", format_case([7, 7, 7]))
    suite.add("02_tiny", "len3_aba", format_case([5, 9, 5]))
    suite.add("02_tiny", "len3_aab", format_case([5, 5, 9]))
    suite.add("02_tiny", "len3_abb", format_case([9, 5, 5]))
    suite.add("02_tiny", "len3_distinct", format_case([1, 2, 3]))

    suite.add("03_boundary", "len4_same", format_case([2000000000, 2000000000, 2000000000, 2000000000]))
    suite.add("03_boundary", "len5_same", format_case([2000000000] * 5))
    suite.add("03_boundary", "split_1_99", format_case([1] + [2, 3] * 49 + [2]))
    suite.add("03_boundary", "split_50_50", format_case([0] * 50 + [1] * 50))
    suite.add("03_boundary", "split_50_51", format_case([0] * 50 + [1] * 51))
    suite.add("03_boundary", "split_edges", format_case([9] * 40 + [1, 2, 3, 4] + [8] * 41))
    suite.add("03_boundary", "max_min_alt", format_case([0, 2000000000] * 250))

    suite.add("04_structured", "inc_500", format_case(list(range(500))))
    suite.add("04_structured", "dec_500", format_case(list(range(500, 0, -1))))
    suite.add("04_structured", "alt_odd_501", format_case([pos & 1 for pos in range(501)]))
    suite.add("04_structured", "two_pals", format_case(list(range(30)) + list(range(29, -1, -1)) + list(range(100, 140)) + list(range(139, 99, -1))))
    suite.add("04_structured", "nested_even", format_case(list(range(120)) + list(range(119, -1, -1))))
    suite.add("04_structured", "nested_odd", format_case(list(range(120)) + [999] + list(range(119, -1, -1))))
    suite.add("04_structured", "period3", format_case([pos % 3 for pos in range(600)]))
    suite.add("04_structured", "period4", format_case([pos % 4 for pos in range(600)]))
    suite.add("04_structured", "mountain", format_case(list(range(250)) + list(range(248, -1, -1))))

    suite.add("05_adversarial", "amb_center", format_case([1] * 500 + [2] + [1] * 500))
    suite.add("05_adversarial", "overlap_even_odd", format_case([0, 0, 1, 0, 0] * 100))
    suite.add("05_adversarial", "dense_alt_200k", format_case([pos & 1 for pos in range(200000)]))
    suite.add("05_adversarial", "thue_morse_4096", format_case(make_thue_morse(4096)))
    suite.add("05_adversarial", "mirror_shift", format_case([1] * 300 + [2] * 300 + [1] * 300))
    suite.add("05_adversarial", "single_break_left", format_case([7] * 800 + [8] + [7] * 200))
    suite.add("05_adversarial", "single_break_right", format_case([7] * 200 + [8] + [7] * 800))

    def make_random_block(rng, per_seed):
        mode = rng.randrange(6)
        if mode == 0:
            size = rng.randint(50, 2000)
            values = [rng.randint(0, 1) for _ in range(size)]
        elif mode == 1:
            size = rng.randint(100, 1500)
            values = [rng.randint(0, 3) for _ in range(size)]
        elif mode == 2:
            size = rng.randint(100, 1200)
            values = [rng.randint(0, 10) for _ in range(size)]
        elif mode == 3:
            size = rng.randint(50, 1000)
            values = [rng.randint(0, 2000000000) for _ in range(size)]
        elif mode == 4:
            size = rng.randint(40, 600)
            values = [rng.randint(0, 2) for _ in range(size)]
            mid = rng.randint(5, size - 5)
            half = rng.randint(3, min(mid, size - mid))
            for offset in range(half):
                values[mid - 1 - offset] = values[mid + offset]
        else:
            size = rng.randint(20, 400)
            half = rng.randint(1, size // 2)
            left_part = [rng.randint(0, 5) for _ in range(half)]
            right_part = [rng.randint(0, 5) for _ in range(size - half)]
            values = left_part + right_part
        return format_case(values)

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    exhaustive_items = []
    for bits in itertools.product((0, 1), repeat=4):
        label = "b4_" + "".join(str(item) for item in bits)
        exhaustive_items.append((label, format_case(list(bits))))
    suite.exhaustive_cases(lambda: exhaustive_items)

    max_in_values = [1000000000 + (pos * 1009) % 1000000001 for pos in range(1000000)]
    suite.add("08_max_input", "one_million_10digit", format_case(max_in_values))

    suite.add("09_max_output", "one_million_zeros", "1000000\n" + " ".join(["0"] * 1000000))

    suite.add(
        "10_format",
        "multiline_spaces",
        "\n  8\n\n   3   4   4   3\n\n   5\t6\t6\t5   \n\n",
    )

    suite.add(
        "11_state",
        "two_blocks_1000",
        format_case(list(range(250)) + list(range(249, -1, -1)) + list(range(1000, 1250)) + list(range(1249, 999, -1))),
    )

    suite.add("12_numeric", "extremes_mix", format_case([0, 2000000000, 1999999999, 1000000000, 999999999, 1, 1, 999999999, 1000000000, 1999999999, 2000000000, 0]))
    suite.add("12_numeric", "over_int32", "100000\n" + " ".join(["2000000000"] * 100000))
    suite.add("12_numeric", "over_uint32", "140000\n" + " ".join(["2000000000"] * 140000))

    suite.add("13_long_run", "one_million_alt", "1000000\n" + " ".join(["0" if (pos & 1) == 0 else "1" for pos in range(1000000)]))

    suite.add("14_extreme", "one_million_maxval", "1000000\n" + " ".join(["2000000000"] * 1000000))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros",
        "  00006\r\n00\t001\t00\t001   00\t001  ",
        expected="9\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "MULPAL has no graph, tree, or nested expression input; it is a flat integer sequence of length N <= 10^6 solved iteratively.",
    )

    rng_mem = random.Random(9001)
    mem_values = [rng_mem.randint(0, 7) for _ in range(1000000)]
    suite.add("17_memory", "one_million_small_alpha", format_case(mem_values))

    suite.skip(
        "18_precision",
        "MULPAL uses exact integer equality and integer multiplication up to 2.5e11 for N <= 10^6 with no floating-point or division math.",
    )

    suite.add("19_collision", "thue_morse_200k", format_case(make_thue_morse(200000, 1000000007, 1000000009)))
    suite.add("19_collision", "pow2_cluster", format_case([(1 << (pos % 30)) for pos in range(100000)]))

    suite.add("20_heuristic_trap", "small_long_mid", format_case([1] * 5 + [0] + [1] * 5 + [2]))
    suite.add("20_heuristic_trap", "asym_long_mid", format_case([0] * 8 + [1] + [0] * 8 + [2] * 3))
    suite.add("20_heuristic_trap", "large_long_mid", format_case([0] * 4999 + [1] + [0] * 4999 + [2]))
    suite.add("20_heuristic_trap", "triple_overlap", format_case([1] * 20 + [0] + [1] * 20 + [0] + [1] * 20))

    report = suite.write()
    print(f"generated {report['case_count']} cases total_in={report['total_input_bytes']}B total_out={report['total_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
