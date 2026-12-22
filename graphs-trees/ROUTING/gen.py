#!/usr/bin/env python3
from collections import deque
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

SAMPLE_INPUT = """2
3 2 1 0
3
3 7 4 0 2 6 1 5
0
"""

SAMPLE_OUTPUT = """00
11
11

0011
0000
0110
1111
1101
"""

MAX_CASE_BATCH = 10
MAX_INPUT_BYTES = 398500
MAX_OUTPUT_BYTES = 1024259


def bfs_two_color(size_exp, perm):
    computer_count = 1 << size_exp
    half = computer_count >> 1
    top_adj = [[] for _ in range(half)]
    bot_adj = [[] for _ in range(half)]
    for bot_node, top_node in enumerate(perm):
        top_idx = top_node >> 1
        bot_idx = bot_node >> 1
        parity = (top_node & 1) ^ (bot_node & 1)
        top_adj[top_idx].append((bot_idx, parity))
        bot_adj[bot_idx].append((top_idx, parity))
    top_sw = [-1] * half
    bot_sw = [-1] * half
    queue = deque()
    for start in range(half):
        if top_sw[start] != -1:
            continue
        top_sw[start] = 0
        queue.append((0, start))
        while queue:
            side, idx = queue.popleft()
            if side == 0:
                cur_val = top_sw[idx]
                for nxt_idx, parity in top_adj[idx]:
                    needed = cur_val ^ parity
                    if bot_sw[nxt_idx] == -1:
                        bot_sw[nxt_idx] = needed
                        queue.append((1, nxt_idx))
                    elif bot_sw[nxt_idx] != needed:
                        raise ValueError("conflict in bipartite coloring")
            else:
                cur_val = bot_sw[idx]
                for nxt_idx, parity in bot_adj[idx]:
                    needed = cur_val ^ parity
                    if top_sw[nxt_idx] == -1:
                        top_sw[nxt_idx] = needed
                        queue.append((0, nxt_idx))
                    elif top_sw[nxt_idx] != needed:
                        raise ValueError("conflict in bipartite coloring")
    return top_sw, bot_sw


def oracle_case(bit_count, perm):
    total_rows = (bit_count << 1) - 1
    half_total = 1 << (bit_count - 1)
    rows = [["0"] * half_total for _ in range(total_rows)]

    def solve_sub(depth, size_exp, sub_perm, col_offset):
        if size_exp == 1:
            rows[depth][col_offset] = "1" if sub_perm[0] == 1 else "0"
            return
        sub_size = 1 << size_exp
        sub_half = sub_size >> 1
        top_sw, bot_sw = bfs_two_color(size_exp, sub_perm)
        bot_row = total_rows - 1 - depth
        for idx in range(sub_half):
            rows[depth][col_offset + idx] = "1" if top_sw[idx] else "0"
            rows[bot_row][col_offset + idx] = "1" if bot_sw[idx] else "0"
        left_perm = [0] * sub_half
        right_perm = [0] * sub_half
        for bot_node in range(sub_size):
            top_node = sub_perm[bot_node]
            branch = (bot_node & 1) ^ bot_sw[bot_node >> 1]
            if branch == 0:
                left_perm[bot_node >> 1] = top_node >> 1
            else:
                right_perm[bot_node >> 1] = top_node >> 1
        solve_sub(depth + 1, size_exp - 1, left_perm, col_offset)
        solve_sub(depth + 1, size_exp - 1, right_perm, col_offset + (sub_half >> 1))

    solve_sub(0, bit_count, perm, 0)
    return "\n".join("".join(row) for row in rows)


def simulate_benes(bit_count, row_strings):
    computer_count = 1 << bit_count

    def walk(depth, size_exp, wires, col_offset):
        if size_exp == 1:
            if row_strings[depth][col_offset] == "1":
                return [wires[1], wires[0]]
            return wires[:]
        sub_size = 1 << size_exp
        sub_half = sub_size >> 1
        after_bot = wires[:]
        bot_row = (bit_count << 1) - 2 - depth
        for idx in range(sub_half):
            if row_strings[bot_row][col_offset + idx] == "1":
                left_wire = idx << 1
                after_bot[left_wire], after_bot[left_wire + 1] = after_bot[left_wire + 1], after_bot[left_wire]
        shuffled = [0] * sub_size
        for wire_idx in range(sub_size):
            target = (wire_idx >> 1) | ((wire_idx & 1) << (size_exp - 1))
            shuffled[target] = after_bot[wire_idx]
        left_out = walk(depth + 1, size_exp - 1, shuffled[:sub_half], col_offset)
        right_out = walk(depth + 1, size_exp - 1, shuffled[sub_half:], col_offset + (sub_half >> 1))
        merged = left_out + right_out
        unshuffled = [0] * sub_size
        mask = sub_size - 1
        for wire_idx in range(sub_size):
            target = ((wire_idx << 1) & mask) | (wire_idx >> (size_exp - 1))
            unshuffled[target] = merged[wire_idx]
        for idx in range(sub_half):
            if row_strings[depth][col_offset + idx] == "1":
                left_wire = idx << 1
                unshuffled[left_wire], unshuffled[left_wire + 1] = unshuffled[left_wire + 1], unshuffled[left_wire]
        return unshuffled

    top_wires = walk(0, bit_count, list(range(computer_count)), 0)
    bot_to_top = [0] * computer_count
    for top_idx, bot_idx in enumerate(top_wires):
        bot_to_top[bot_idx] = top_idx
    return bot_to_top


def oracle(text):
    tokens = text.split()
    pos = 0
    blocks = []
    while pos < len(tokens):
        bit_count = int(tokens[pos])
        pos += 1
        if bit_count == 0:
            break
        computer_count = 1 << bit_count
        perm = [int(tokens[pos + idx]) for idx in range(computer_count)]
        pos += computer_count
        blocks.append(oracle_case(bit_count, perm))
    return "\n\n".join(blocks) + "\n"


def check_oracle_constants():
    assert oracle("1\n0 1\n0\n") == "0\n"
    assert oracle("1\n1 0\n0\n") == "1\n"
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    for perm in itertools.permutations(range(4)):
        best = None
        for mask in range(64):
            bits = [(mask >> (5 - shift)) & 1 for shift in range(6)]
            cand = [
                f"{bits[0]}{bits[1]}",
                f"{bits[2]}{bits[3]}",
                f"{bits[4]}{bits[5]}",
            ]
            if simulate_benes(2, cand) == list(perm):
                best = "\n".join(cand)
                break
        got = oracle_case(2, list(perm))
        assert got == best, (perm, got, best)
    sample_check = oracle_case(3, [3, 7, 4, 0, 2, 6, 1, 5]).splitlines()
    assert simulate_benes(3, sample_check) == [3, 7, 4, 0, 2, 6, 1, 5]


def format_cases(cases, sep="\n", end="\n", trailing_zero=True):
    lines = []
    for bit_count, perm in cases:
        lines.append(str(bit_count))
        lines.append(" ".join(str(val) for val in perm))
    if trailing_zero:
        lines.append("0")
    return sep.join(lines) + end


def make_identity(bit_count):
    return list(range(1 << bit_count))


def make_reverse(bit_count):
    size = 1 << bit_count
    return [size - 1 - idx for idx in range(size)]


def make_pair_swap(bit_count):
    size = 1 << bit_count
    return [idx ^ 1 for idx in range(size)]


def make_cyclic_shift(bit_count, shift):
    size = 1 << bit_count
    mask = size - 1
    return [(idx + shift) & mask for idx in range(size)]


def make_bit_reverse(bit_count):
    size = 1 << bit_count
    out_perm = [0] * size
    for idx in range(size):
        rev = 0
        val = idx
        for _ in range(bit_count):
            rev = (rev << 1) | (val & 1)
            val >>= 1
        out_perm[idx] = rev
    return out_perm


def make_shuffle_perm(bit_count):
    size = 1 << bit_count
    mask = size - 1
    return [((idx << 1) & mask) | (idx >> (bit_count - 1)) for idx in range(size)]


def make_single_cycle(bit_count, seed=0):
    size = 1 << bit_count
    half = size >> 1
    top_order = list(range(half))
    bot_order = list(range(half))
    if seed != 0:
        rng = random.Random(seed)
        rng.shuffle(top_order)
        rng.shuffle(bot_order)
    perm = [0] * size
    for step in range(half):
        cur_bot_sw = bot_order[step]
        cur_top_sw = top_order[step]
        nxt_top_sw = top_order[(step + 1) % half]
        perm[cur_bot_sw << 1] = cur_top_sw << 1
        perm[(cur_bot_sw << 1) + 1] = (nxt_top_sw << 1) + 1
    return perm


def make_xor_perm(bit_count, mask_val):
    size = 1 << bit_count
    return [idx ^ mask_val for idx in range(size)]


def make_nested_cross(bit_count):
    size = 1 << bit_count

    def build(lo, hi, level):
        if hi - lo == 2:
            if level & 1:
                return [lo + 1, lo]
            return [lo, lo + 1]
        mid = (lo + hi) >> 1
        left = build(lo, mid, level + 1)
        right = build(mid, hi, level + 1)
        if level & 1:
            return right + left
        return left + right

    return build(0, size, 0)


def make_random_perm(bit_count, rng):
    perm = list(range(1 << bit_count))
    rng.shuffle(perm)
    return perm


def make_random_block(rng, per_seed):
    cases = []
    covered = 0
    sizes = (1, 2, 3, 4, 5, 6, 7)
    while covered < per_seed or len(cases) < 6:
        bit_count = rng.choice(sizes)
        cases.append((bit_count, make_random_perm(bit_count, rng)))
        covered += 1 << bit_count
    return format_cases(cases)


def main():
    check_oracle_constants()
    suite = Suite(
        "ROUTING",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_identity", format_cases([(1, [0, 1])]))
    suite.add("02_tiny", "n1_swap", format_cases([(1, [1, 0])]))
    suite.add("02_tiny", "n1_swap_then_id", format_cases([(1, [1, 0]), (1, [0, 1])]))
    suite.add("02_tiny", "n2_identity", format_cases([(2, make_identity(2))]))
    suite.add("02_tiny", "n2_one_swap", format_cases([(2, [1, 0, 2, 3])]))

    suite.add("03_boundary", "n1_min", format_cases([(1, [1, 0]), (1, [0, 1]), (2, make_reverse(2))]))
    suite.add("03_boundary", "n12_id_rev", format_cases([(12, make_identity(12)), (12, make_reverse(12))]))
    suite.add("03_boundary", "n13_identity", format_cases([(13, make_identity(13))]))
    suite.add("03_boundary", "n13_reverse", format_cases([(13, make_reverse(13))]))

    suite.add("04_structured", "sorted_mix", format_cases([(bit, make_identity(bit)) for bit in range(1, 9)]))
    suite.add("04_structured", "reverse_mix", format_cases([(bit, make_reverse(bit)) for bit in range(1, 9)]))
    suite.add("04_structured", "pair_swap", format_cases([(bit, make_pair_swap(bit)) for bit in range(1, 10)]))
    suite.add("04_structured", "cyclic_one", format_cases([(bit, make_cyclic_shift(bit, 1)) for bit in range(2, 10)]))
    suite.add("04_structured", "cyclic_half", format_cases([(bit, make_cyclic_shift(bit, 1 << (bit - 1))) for bit in range(2, 10)]))
    suite.add("04_structured", "bit_reverse", format_cases([(bit, make_bit_reverse(bit)) for bit in range(2, 10)]))
    suite.add("04_structured", "perfect_shuffle", format_cases([(bit, make_shuffle_perm(bit)) for bit in range(2, 10)]))

    suite.add("05_adversarial", "single_cycle_n8", format_cases([(8, make_single_cycle(8, 0))]))
    suite.add("05_adversarial", "single_cycle_n10", format_cases([(10, make_single_cycle(10, 17))]))
    suite.add("05_adversarial", "single_cycle_n12", format_cases([(12, make_single_cycle(12, 23))]))
    suite.add("05_adversarial", "single_cycle_n13", format_cases([(13, make_single_cycle(13, 31))]))
    suite.add("05_adversarial", "xor_patterns", format_cases([
        (10, make_xor_perm(10, 0x2AA)),
        (10, make_xor_perm(10, 0x155)),
        (10, make_xor_perm(10, 0x3FF)),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    n1_all = [(1, list(perm)) for perm in itertools.permutations(range(2))]
    n2_all = [(2, list(perm)) for perm in itertools.permutations(range(4))]
    suite.add("07_exhaustive", "all_n1", format_cases(n1_all))
    suite.add("07_exhaustive", "all_n2", format_cases(n2_all))

    rng_max_in = random.Random(9001)
    max_in_cases = [(13, make_random_perm(13, rng_max_in)) for _ in range(MAX_CASE_BATCH)]
    suite.add("08_max_input", "ten_n13_random", format_cases(max_in_cases))

    max_out_cases = [
        (13, make_identity(13)),
        (13, make_reverse(13)),
        (13, make_pair_swap(13)),
        (13, make_cyclic_shift(13, 1)),
        (13, make_cyclic_shift(13, 4096)),
        (13, make_bit_reverse(13)),
        (13, make_shuffle_perm(13)),
        (13, make_single_cycle(13, 77)),
        (13, make_xor_perm(13, 0x1555)),
        (13, make_xor_perm(13, 0x1AAA)),
    ]
    suite.add("09_max_output", "ten_n13_shapes", format_cases(max_out_cases))

    suite.add(
        "10_format",
        "blank_lines_spaces",
        "\n\n  2  \n\n  3   2   1   0  \n\n  1 \n  1   0 \n\n  0  \n\n",
        raw=True,
        expected="00\n11\n11\n\n1\n",
    )
    suite.add(
        "10_format",
        "single_line_stream",
        "2 3 2 1 0 3 3 7 4 0 2 6 1 5 1 0 1 0\n",
        raw=True,
        expected="00\n11\n11\n\n0011\n0000\n0110\n1111\n1101\n\n0\n",
    )
    suite.add(
        "10_format",
        "crlf_lines",
        "2\r\n3 2 1 0\r\n1\r\n1 0\r\n0\r\n",
        raw=True,
        expected="00\n11\n11\n\n1\n",
    )

    suite.add(
        "11_state",
        "repeated_identical",
        format_cases([(4, make_single_cycle(4, 5))] * 12),
    )
    suite.add(
        "11_state",
        "alternating_sizes",
        format_cases([
            (13, make_xor_perm(13, 0x0F0F)),
            (1, [1, 0]),
            (13, make_xor_perm(13, 0x1234)),
            (2, [2, 3, 0, 1]),
            (1, [0, 1]),
        ]),
    )
    suite.add(
        "11_state",
        "trailing_after_zero",
        "2\n3 2 1 0\n0\n3\n7 6 5 4 3 2 1 0\n0\n",
        raw=True,
        expected="00\n11\n11\n",
    )

    suite.add(
        "12_numeric",
        "max_value_8191",
        format_cases([
            (13, make_cyclic_shift(13, 8191)),
            (13, make_cyclic_shift(13, 137)),
        ]),
    )
    suite.add(
        "12_numeric",
        "powers_of_two",
        format_cases([
            (11, make_cyclic_shift(11, 1024)),
            (12, make_cyclic_shift(12, 2048)),
            (13, make_cyclic_shift(13, 4096)),
        ]),
    )
    suite.add(
        "12_numeric",
        "zero_terminator_only",
        "0\n",
        raw=True,
        expected="",
    )

    long_run_cases = [(13, make_single_cycle(13, 500 + idx)) for idx in range(MAX_CASE_BATCH)]
    suite.add("13_long_run", "ten_n13_single_cycles", format_cases(long_run_cases))

    rng_ext = random.Random(2026)
    extreme_cases = [
        (13, make_single_cycle(13, 999)),
        (13, make_reverse(13)),
        (13, make_bit_reverse(13)),
        (13, make_shuffle_perm(13)),
        (13, make_nested_cross(13)),
        (13, make_cyclic_shift(13, 4095)),
        (13, make_xor_perm(13, 0x1FFF)),
        (13, make_random_perm(13, rng_ext)),
        (13, make_random_perm(13, rng_ext)),
        (13, make_random_perm(13, rng_ext)),
    ]
    suite.add("14_extreme", "ten_n13_combined", format_cases(extreme_cases))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n3 2 1 0\n1\n1 0\n0",
        raw=True,
        expected="00\n11\n11\n\n1\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs",
        "0002\t003\t002\t001\t000\t0001\t001\t000\t0000",
        raw=True,
        expected="00\n11\n11\n\n1\n",
    )
    suite.add(
        "15_envelope",
        "trailing_spaces_crlf_blanks",
        " \t \r\n03   \r\n  3\t7 4\t0 2 6 1 5  \r\n\t \r\n00   \r\n",
        raw=True,
        expected="0011\n0000\n0110\n1111\n1101\n",
    )
    suite.add(
        "15_envelope",
        "zero_after_spaces",
        "   \t\n  000  \n1\n1 0\n",
        raw=True,
        expected="",
    )

    suite.add(
        "16_recursion",
        "max_depth_nested_cross",
        format_cases([(13, make_nested_cross(13))]),
    )

    suite.add(
        "17_memory",
        "n13_xor_grid",
        format_cases([(13, make_xor_perm(13, 0x1655))]),
    )

    suite.skip(
        "18_precision",
        "Problem uses only exact non-negative integers 0..2^13-1 and binary switch bits with zero floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "Problem inputs are dense permutations on 0..2^n-1 indexed directly in arrays with zero hash tables or key hashing.",
    )

    suite.add(
        "20_heuristic_trap",
        "bottom_greedy_conflicts_top",
        format_cases([
            (3, [1, 2, 3, 4, 5, 6, 7, 0]),
            (4, [15, 0, 14, 1, 13, 2, 12, 3, 11, 4, 10, 5, 9, 6, 8, 7]),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "coupled_cycle_choice",
        format_cases([
            (4, [3, 6, 9, 12, 15, 2, 5, 8, 11, 14, 1, 4, 7, 10, 13, 0]),
            (5, make_single_cycle(5, 11)),
        ]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
