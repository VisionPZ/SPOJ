#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

BIT_WIDTH = 16
FULL_MASK = (1 << BIT_WIDTH) - 1
MAX_CASES = 1099
MAX_OUTPUT_TARGET = 18675
MAX_INPUT_TARGET = 1100000


def parse_tokens(text):
    return [int(tok) for tok in text.split()]


def build_poset(values):
    common_ones = FULL_MASK
    union_bits = 0
    sup_bits = [FULL_MASK] * BIT_WIDTH
    for val in values:
        common_ones &= val
        union_bits |= val
        for b in range(BIT_WIDTH):
            if (val >> b) & 1:
                sup_bits[b] &= val
    varying = union_bits ^ common_ones
    classes = []
    class_of = {}
    for b in range(BIT_WIDTH):
        if (varying >> b) & 1:
            sig = sup_bits[b] & varying
            if sig not in class_of:
                class_of[sig] = len(classes)
                classes.append(sig)
    count = len(classes)
    up = [0] * count
    down = [0] * count
    bit_to_cls = {}
    for b in range(BIT_WIDTH):
        if (varying >> b) & 1:
            bit_to_cls[b] = class_of[sup_bits[b] & varying]
    for src in range(count):
        sig = classes[src]
        for b in range(BIT_WIDTH):
            if (sig >> b) & 1:
                dst = bit_to_cls[b]
                up[src] |= 1 << dst
                down[dst] |= 1 << src
    return count, up, down


def closure_size_literal(values):
    seen = set(values)
    queue = deque(values)
    elements = list(values)
    while queue:
        cur = queue.popleft()
        new_items = []
        for other in elements:
            a_val = cur & other
            if a_val not in seen:
                seen.add(a_val)
                new_items.append(a_val)
            o_val = cur | other
            if o_val not in seen:
                seen.add(o_val)
                new_items.append(o_val)
        for item in new_items:
            elements.append(item)
            queue.append(item)
    return len(seen)


def count_upper_sets_memo(count, up, down):
    if count == 0:
        return 1
    iso = 0
    active_orig = []
    orig_to_active = [-1] * count
    for idx in range(count):
        self_bit = 1 << idx
        if up[idx] == self_bit and down[idx] == self_bit:
            iso += 1
        else:
            orig_to_active[idx] = len(active_orig)
            active_orig.append(idx)
    m = len(active_orig)
    if m == 0:
        return 1 << iso
    a_up = [0] * m
    a_down = [0] * m
    for ai in range(m):
        oi = active_orig[ai]
        for dst in range(count):
            da = orig_to_active[dst]
            if da != -1:
                if (up[oi] >> dst) & 1:
                    a_up[ai] |= 1 << da
                if (down[oi] >> dst) & 1:
                    a_down[ai] |= 1 << da
    memo = {0: 1}

    def rec(mask):
        if mask in memo:
            return memo[mask]
        low = mask & -mask
        v = low.bit_length() - 1
        ans = rec(mask & ~a_down[v]) + rec(mask & ~a_up[v])
        memo[mask] = ans
        return ans

    return rec((1 << m) - 1) << iso


def solve_single(values):
    count, up, down = build_poset(values)
    if count <= 6 and len(values) <= 64:
        total = closure_size_literal(values)
    else:
        total = count_upper_sets_memo(count, up, down)
    return total - len(values)


def oracle(text):
    tokens = parse_tokens(text)
    pos = 0
    case_count = tokens[pos]
    pos += 1
    lines = []
    for case_index in range(1, case_count + 1):
        n = tokens[pos]
        pos += 1
        values = tokens[pos:pos + n]
        pos += n
        ans = solve_single(values)
        lines.append(f"Case #{case_index}: {ans}")
    return "\n".join(lines) + "\n"


def format_cases(case_list):
    parts = [str(len(case_list))]
    for values in case_list:
        parts.append(str(len(values)))
        parts.append(" ".join(str(v) for v in values))
    return "\n".join(parts)


def make_bipartite_set(left_size, right_size):
    right_mask = ((1 << right_size) - 1) << left_size
    values = [right_mask | (1 << i) for i in range(left_size)]
    for j in range(right_size):
        values.append(1 << (left_size + j))
    return values


def make_chain_set(length):
    return [(1 << k) - 1 for k in range(length + 1)]


def make_crown_set(half_size):
    values = []
    for b in range(half_size):
        top_a = 1 << (half_size + b)
        top_b = 1 << (half_size + ((b + 1) % half_size))
        values.append((1 << b) | top_a | top_b)
    for t in range(half_size):
        values.append(1 << (half_size + t))
    return values


def make_fence_set(length):
    values = []
    for i in range(length):
        if i % 2 == 0:
            mask = 1 << i
            if i > 0:
                mask |= 1 << (i - 1)
            if i + 1 < length:
                mask |= 1 << (i + 1)
            values.append(mask)
        else:
            values.append(1 << i)
    return values


def make_grid_poset(rows, cols):
    def idx(r, c):
        return r * cols + c

    values = []
    for r in range(rows):
        for c in range(cols):
            mask = 0
            for rr in range(r, rows):
                for cc in range(c, cols):
                    mask |= 1 << idx(rr, cc)
            values.append(mask)
    return values


def make_poset_generators(rng, target_bits):
    edges_up = [1 << i for i in range(target_bits)]
    for i in range(target_bits):
        for j in range(i + 1, target_bits):
            if rng.random() < 0.22:
                edges_up[i] |= 1 << j
    for k in range(target_bits):
        for i in range(target_bits):
            if (edges_up[i] >> k) & 1:
                edges_up[i] |= edges_up[k]
    vals = list(dict.fromkeys(edges_up))
    if len(vals) < 2:
        vals = [0, (1 << target_bits) - 1]
    return vals


def self_check():
    sample_in = (
        "4\n"
        "5\n0 1 3 5 7\n"
        "2\n2 4\n"
        "3\n3 7 11\n"
        "3\n1 2 4\n"
    )
    sample_out = (
        "Case #1: 0\n"
        "Case #2: 2\n"
        "Case #3: 1\n"
        "Case #4: 5\n"
    )
    assert oracle(sample_in) == sample_out
    single_bits_16 = [1 << b for b in range(16)]
    assert solve_single(single_bits_16) == (1 << 16) - 16
    assert solve_single(make_chain_set(16)) == 0
    k22 = make_bipartite_set(2, 2)
    assert solve_single(k22) == 7 - len(k22)
    k33 = make_bipartite_set(3, 3)
    assert solve_single(k33) == 15 - len(k33)
    k88 = make_bipartite_set(8, 8)
    assert solve_single(k88) == ((1 << 8) - 1 + (1 << 8)) - len(k88)
    check_rng = random.Random(12345)
    for _ in range(40):
        bits = check_rng.randint(2, 7)
        size = check_rng.randint(2, min(12, 1 << bits))
        subset = check_rng.sample(range(1 << bits), size)
        c, u, d = build_poset(subset)
        assert closure_size_literal(subset) == count_upper_sets_memo(c, u, d)


def main():
    self_check()
    suite = Suite(
        "COMPLETE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    sample_text = (
        "4\n"
        "5\n0 1 3 5 7\n"
        "2\n2 4\n"
        "3\n3 7 11\n"
        "3\n1 2 4\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "min_pairs", format_cases([
        [0, 1],
        [0, 2],
        [1, 2],
        [1, 3],
        [0, 65535],
        [65534, 65535],
    ]))
    suite.add("02_tiny", "triples", format_cases([
        [0, 1, 2],
        [0, 1, 3],
        [1, 2, 3],
        [0, 1, 7],
        [3, 5, 6],
        [7, 11, 13],
    ]))

    single_bits_16 = [1 << b for b in range(16)]
    comp_bits_16 = [FULL_MASK ^ (1 << b) for b in range(16)]
    suite.add("03_boundary", "bit_extremes", format_cases([
        [0, 1 << 15],
        [1 << 14, 1 << 15],
        [32767, 32768],
        [32767, 65535],
        [0, 32768, 65535],
        single_bits_16,
        comp_bits_16,
        [0] + single_bits_16,
        [FULL_MASK] + single_bits_16,
        [0, FULL_MASK] + single_bits_16,
    ]))
    suite.add("03_boundary", "common_prefix_suffix", format_cases([
        [0xFF00 | (1 << b) for b in range(8)],
        [0x00FF | (1 << b) for b in range(8, 16)],
        [0xAAAA, 0x5555],
        [0xAAAA, 0x5555, 0],
        [0xAAAA, 0x5555, FULL_MASK],
        [0x1111, 0x2222, 0x4444, 0x8888],
    ]))

    suite.add("04_structured", "chains_and_equiv", format_cases([
        make_chain_set(16),
        list(reversed(make_chain_set(16))),
        [v for i, v in enumerate(make_chain_set(16)) if i % 2 == 0],
        [0x0003, 0x000C, 0x0030, 0x00C0, 0x0300, 0x0C00, 0x3000, 0xC000],
        [0x000F, 0x00F0, 0x0F00, 0xF000],
        [0x00FF, 0xFF00],
        list(range(16)),
        list(range(15, -1, -1)),
        [v << 12 for v in range(16)],
    ]))
    suite.add("04_structured", "bipartite_and_grids", format_cases([
        make_bipartite_set(1, 1),
        make_bipartite_set(2, 2),
        make_bipartite_set(3, 3),
        make_bipartite_set(4, 4),
        make_bipartite_set(5, 5),
        make_bipartite_set(6, 6),
        make_bipartite_set(7, 7),
        make_bipartite_set(8, 8),
        make_grid_poset(4, 4),
        make_grid_poset(2, 8),
    ]))

    rng_adv = random.Random(9001001)
    adv_cases = [
        make_bipartite_set(8, 8),
        make_bipartite_set(7, 9),
        make_bipartite_set(6, 10),
        make_bipartite_set(9, 7),
        make_crown_set(8),
        make_crown_set(7),
        make_crown_set(6),
        make_fence_set(16),
        make_fence_set(15),
        make_grid_poset(4, 4),
        make_grid_poset(3, 5),
    ]
    for _ in range(40):
        adv_cases.append(make_poset_generators(rng_adv, 16))
    suite.add("05_adversarial", "hard_posets_16", format_cases(adv_cases))
    adv_two_comp = []
    for _ in range(25):
        comp_a = make_bipartite_set(4, 4)
        comp_b = [v << 8 for v in make_bipartite_set(4, 4)]
        adv_two_comp.append(comp_a + comp_b)
    suite.add("05_adversarial", "split_bipartite", format_cases(adv_two_comp))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            mode = idx % 5
            if mode == 0:
                bits = rng.randint(2, 16)
                max_n = min(30, 1 << bits)
                n = rng.randint(2, max_n)
                vals = rng.sample(range(1 << bits), n)
            elif mode == 1:
                bits = rng.randint(4, 16)
                vals = make_poset_generators(rng, bits)
                if rng.random() < 0.5 and len(vals) < 40:
                    extra = rng.randint(1, 5)
                    for _ in range(extra):
                        a = rng.choice(vals)
                        b = rng.choice(vals)
                        op = a & b if rng.random() < 0.5 else a | b
                        if op not in vals:
                            vals.append(op)
            elif mode == 2:
                n = rng.randint(2, 16)
                base = rng.randint(0, FULL_MASK)
                vals = sorted({base ^ rng.randint(0, 255) for _ in range(n * 2)})[:n]
                if len(vals) < 2:
                    vals = [base, base ^ 1]
            elif mode == 3:
                n = rng.randint(2, 24)
                vals = rng.sample(range(FULL_MASK + 1), n)
            else:
                k = rng.randint(2, 16)
                subset_bits = rng.sample(range(16), k)
                n = rng.randint(2, min(18, 1 << k))
                picked = rng.sample(range(1 << k), n)
                base_mask = 0
                for b in range(16):
                    if b not in subset_bits and rng.random() < 0.5:
                        base_mask |= 1 << b
                vals = []
                for p in picked:
                    v = base_mask
                    for bi, bit in enumerate(subset_bits):
                        if (p >> bi) & 1:
                            v |= 1 << bit
                    vals.append(v)
            rng.shuffle(vals)
            cases.append(vals)
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive_small():
        items = [0, 1, 2, 3]
        subsets = []
        for mask in range(1 << len(items)):
            sub = [items[i] for i in range(len(items)) if (mask >> i) & 1]
            if len(sub) >= 2:
                subsets.append(sub)
        for idx, sub in enumerate(subsets):
            yield f"sub{idx:02d}", format_cases([sub])

    suite.exhaustive_cases(make_exhaustive_small)

    rng_max = random.Random(20261111)
    max_input_cases = []
    all_values_shuffled = list(range(FULL_MASK + 1))
    rng_max.shuffle(all_values_shuffled)
    max_input_cases.append(all_values_shuffled)
    for _ in range(MAX_CASES - 1):
        vals = rng_max.sample(range(FULL_MASK + 1), 130)
        max_input_cases.append(vals)
    suite.add("08_max_input", "full_1099_large", format_cases(max_input_cases))

    max_output_cases = [list(single_bits_16) for _ in range(MAX_CASES)]
    suite.add("09_max_output", "max_65520_x1099", format_cases(max_output_cases))

    suite.add(
        "10_format",
        "whitespace_layout",
        "3\n\n  5\n  0   1   3   5   7  \n\n\n2\n  2\n  4\n\n3\n3  7  11  \n",
    )

    state_cases = [
        list(single_bits_16),
        make_bipartite_set(8, 8),
        make_chain_set(16),
        [0, 1],
        make_crown_set(8),
        list(single_bits_16),
        [0xFF00 | 1, 0xFF00 | 2, 0xFF00 | 4],
        make_bipartite_set(8, 8),
        [0, 1, 3, 5, 7],
        make_fence_set(16),
        list(comp_bits_16),
        [0, 65535],
    ]
    suite.add("11_state", "mixed_repeats", format_cases(state_cases))

    all_except_zero = list(range(1, FULL_MASK + 1))
    all_except_max = list(range(0, FULL_MASK))
    all_except_both = list(range(1, FULL_MASK))
    suite.add("12_numeric", "full_range_edges", format_cases([
        single_bits_16,
        comp_bits_16,
        [0, 65535],
        [32767, 32768],
        all_except_zero,
        all_except_max,
        all_except_both,
    ]))

    rng_long = random.Random(20263333)
    long_cases = []
    for idx in range(MAX_CASES):
        kind = idx % 6
        if kind == 0:
            long_cases.append(make_bipartite_set(8, 8))
        elif kind == 1:
            long_cases.append(make_crown_set(8))
        elif kind == 2:
            long_cases.append(make_fence_set(16))
        elif kind == 3:
            long_cases.append(make_grid_poset(4, 4))
        elif kind == 4:
            long_cases.append(make_poset_generators(rng_long, 16))
        else:
            long_cases.append(make_bipartite_set(7, 9))
    suite.add("13_long_run", "hard_1099_posets", format_cases(long_cases))

    extreme_cases = [all_values_shuffled] + [
        list(single_bits_16) if i % 2 == 0 else list(comp_bits_16)
        for i in range(MAX_CASES - 1)
    ]
    suite.add("14_extreme", "max_n_and_max_out", format_cases(extreme_cases))

    no_nl_in = "3\n5\n0 1 3 5 7\n2\n2 4\n3\n1 2 4"
    suite.add("15_envelope", "no_trailing_nl", no_nl_in, expected=oracle(no_nl_in), raw=True)

    crlf_in = "4\r\n5\r\n0 1 3 5 7\r\n2\r\n2 4\r\n3\r\n3 7 11\r\n3\r\n1 2 4\r\n"
    suite.add("15_envelope", "crlf", crlf_in, expected=oracle(crlf_in), raw=True)

    leading_zeros_in = (
        "0003\n"
        "0005\n00000 00001 00003 00005 00007\n"
        "0002\n00000\t065535   \n"
        "0003\n\t00001\t\t00002\t00004  \n   \n"
    )
    suite.add("15_envelope", "leading_zeros_tabs", leading_zeros_in)

    suite.skip(
        "16_recursion",
        "Fixed 16-bit universe bounds any poset height to at most 16 so no deep recursion or chain exists.",
    )

    all_values_desc = list(range(FULL_MASK, -1, -1))
    suite.add("17_memory", "max_single_set_65536", format_cases([all_values_desc]))

    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers under 65537 with no floating point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "Solution uses fixed 16-entry arrays and 256-bit masks with no hash table or hash key container.",
    )

    suite.add("20_heuristic_trap", "naive_formula_traps", format_cases([
        [0, 1, 2, 7],
        [0, 3, 5, 7],
        [1, 3, 5, 7],
        [3, 7, 11, 15],
        [0, 1, 3, 6, 7],
        [0, 1, 2, 4, 8, 15],
        [0, 7, 11, 13, 14, 15],
        [0x0001, 0x0003, 0x0007, 0x000F, 0x001F, 0x003F, 0x007F, 0x00FF],
        [0x0003, 0x0005, 0x0009, 0x0011, 0x0021],
        [0x00FF, 0x0F0F, 0x3333, 0x5555],
    ]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
