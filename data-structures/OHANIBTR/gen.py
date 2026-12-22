import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def lis_fenwick(values):
    size = len(values)
    bit = [0] * (size + 1)
    best = 0
    for val in values:
        query_idx = val - 1
        prefix_max = 0
        while query_idx > 0:
            candidate = bit[query_idx]
            if candidate > prefix_max:
                prefix_max = candidate
            query_idx -= query_idx & -query_idx
        current = prefix_max + 1
        if current > best:
            best = current
        update_idx = val
        while update_idx <= size:
            if current > bit[update_idx]:
                bit[update_idx] = current
            update_idx += update_idx & -update_idx
    return best


def lis_quadratic(values):
    dp = [1] * len(values)
    for i in range(len(values)):
        for j in range(i):
            if values[j] < values[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
    return max(dp) if dp else 0


def cbst_parents_closed_form(node_count):
    parents = [0] * (node_count + 1)

    def fill(low, high, parent_val):
        if low > high:
            return
        size = high - low + 1
        if size == 1:
            parents[low] = parent_val
            return
        height = size.bit_length() - 1
        full_level = 1 << height
        half_level = full_level >> 1
        last_count = size - (full_level - 1)
        left_last = last_count if last_count < half_level else half_level
        left_size = (half_level - 1) + left_last
        root_val = low + left_size
        parents[root_val] = parent_val
        fill(low, root_val - 1, root_val)
        fill(root_val + 1, high, root_val)

    fill(1, node_count, -1)
    return parents[1:]


_PARENT_CACHE = {}


def get_parents_line(node_count):
    line = _PARENT_CACHE.get(node_count)
    if line is None:
        line = " ".join(str(x) for x in cbst_parents_closed_form(node_count))
        _PARENT_CACHE[node_count] = line
    return line


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0])
    pos = 1
    lines = []
    for case_num in range(1, test_count + 1):
        node_count = int(tokens[pos])
        pos += 1
        values = [int(tokens[pos + idx]) for idx in range(node_count)]
        pos += node_count
        moves = node_count - lis_fenwick(values)
        lines.append(f"Case {case_num}:")
        lines.append(f"Minimum Move: {moves}")
        lines.append(get_parents_line(node_count))
    return "\n".join(lines) + "\n"


def format_cases(cases):
    parts = [str(len(cases))]
    for values in cases:
        parts.append(str(len(values)))
        parts.append(" ".join(str(v) for v in values))
    return "\n".join(parts) + "\n"


def sawtooth_perm(node_count, block_size):
    seq = []
    start = 1
    while start <= node_count:
        end = min(node_count, start + block_size - 1)
        seq.extend(range(end, start - 1, -1))
        start = end + 1
    return seq


def interleaved_high_low(node_count):
    seq = []
    left = 1
    right = node_count
    while left <= right:
        if left < right:
            seq.append(right)
            seq.append(left)
        else:
            seq.append(left)
        left += 1
        right -= 1
    return seq


def swapped_pairs(node_count):
    seq = list(range(1, node_count + 1))
    for idx in range(0, node_count - 1, 2):
        seq[idx], seq[idx + 1] = seq[idx + 1], seq[idx]
    return seq


def two_halves_interleaved(node_count):
    half = (node_count + 1) // 2
    seq = []
    for idx in range(half):
        seq.append(idx + 1)
        second = half + idx + 1
        if second <= node_count:
            seq.append(second)
    return seq


def make_reverse_swapped(node_count, swap_offset):
    seq = list(range(node_count, 0, -1))
    idx = swap_offset % (node_count - 1)
    seq[idx], seq[idx + 1] = seq[idx + 1], seq[idx]
    return seq


def make_rotated(node_count, shift):
    step = shift % node_count
    return list(range(step + 1, node_count + 1)) + list(range(1, step + 1))


def verify_oracle():
    assert lis_fenwick([1, 4, 2, 3]) == 3
    assert cbst_parents_closed_form(4) == [2, 3, -1, 3]
    assert cbst_parents_closed_form(5) == [2, 4, 2, -1, 4]
    assert cbst_parents_closed_form(1) == [-1]
    for sample_perm in ([1, 2, 3, 4], [4, 3, 2, 1], [2, 5, 1, 6, 3, 4], [3, 1, 4, 2, 5]):
        assert lis_fenwick(sample_perm) == lis_quadratic(sample_perm)


def build_suite():
    verify_oracle()
    max_n = 100000
    max_t = 5
    max_input_bytes = len(format_cases([list(range(1, max_n + 1))] * max_t).encode("utf-8"))
    max_output_case = oracle(format_cases([list(range(max_n, 0, -1))] * max_t))
    max_output_bytes = len(max_output_case.encode("utf-8"))

    suite = Suite(
        "OHANIBTR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("1\n4\n1 4 2 3\n")

    suite.add("02_tiny", "n1", format_cases([[1]]))
    suite.add("02_tiny", "n2_sorted", format_cases([[1, 2]]))
    suite.add("02_tiny", "n2_rev", format_cases([[2, 1]]))
    suite.add("02_tiny", "n3_mix", format_cases([[1, 2, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]))
    suite.add("02_tiny", "n5_sample_tree", format_cases([[1, 2, 3, 4, 5], [5, 4, 3, 2, 1]]))

    suite.add("03_boundary", "t5_n1", format_cases([[1], [1], [1], [1], [1]]))
    suite.add("03_boundary", "cbt_levels_small", format_cases([
        list(range(1, 8)),
        list(range(1, 9)),
        list(range(1, 10)),
        list(range(1, 16)),
        list(range(1, 17)),
    ]))
    suite.add("03_boundary", "cbt_levels_mid", format_cases([
        list(range(1, 18)),
        list(range(1, 32)),
        list(range(1, 33)),
        list(range(1, 64)),
        list(range(1, 65)),
    ]))
    suite.add("03_boundary", "t1_nmax", format_cases([list(range(1, max_n + 1))]))

    suite.add("04_structured", "sorted_rev", format_cases([
        list(range(1, 101)),
        list(range(100, 0, -1)),
        list(range(1, 256)),
        list(range(256, 0, -1)),
    ]))
    suite.add("04_structured", "rotated", format_cases([
        make_rotated(100, 1),
        make_rotated(100, 99),
        make_rotated(500, 250),
        make_rotated(500, 3),
    ]))
    suite.add("04_structured", "swapped_pairs", format_cases([
        swapped_pairs(10),
        swapped_pairs(99),
        swapped_pairs(500),
    ]))
    suite.add("04_structured", "alternating", format_cases([
        interleaved_high_low(15),
        interleaved_high_low(100),
        interleaved_high_low(1001),
    ]))
    suite.add("04_structured", "two_halves", format_cases([
        two_halves_interleaved(20),
        two_halves_interleaved(101),
        two_halves_interleaved(1000),
    ]))
    suite.add("04_structured", "sawtooth", format_cases([
        sawtooth_perm(64, 8),
        sawtooth_perm(200, 13),
        sawtooth_perm(1000, 31),
    ]))

    suite.add("05_adversarial", "sawtooth_large", format_cases([
        sawtooth_perm(5000, 71),
        sawtooth_perm(5000, 250),
        sawtooth_perm(10000, 100),
    ]))
    suite.add("05_adversarial", "interleaved_large", format_cases([
        interleaved_high_low(10000),
        two_halves_interleaved(10000),
    ]))
    suite.add("05_adversarial", "power_two_edges", format_cases([
        list(range(65535, 0, -1)),
        list(range(65536, 0, -1)),
        list(range(65537, 0, -1)),
    ]))
    suite.add("05_adversarial", "max_interleaved", format_cases([
        interleaved_high_low(max_n),
    ]))

    def make_random_block(rng, per_seed):
        count = rng.randint(1, 5)
        cases = []
        for idx in range(count):
            roll = rng.random()
            if roll < 0.25:
                size = rng.randint(1, 15)
            elif roll < 0.65:
                size = rng.randint(16, 200)
            else:
                size = rng.randint(201, 1500)
            perm = list(range(1, size + 1))
            rng.shuffle(perm)
            cases.append(perm)
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        perms_2 = [list(p) for p in itertools.permutations(range(1, 3))]
        items.append(("n2_all", format_cases(perms_2)))
        perms_3 = [list(p) for p in itertools.permutations(range(1, 4))]
        for chunk_idx in range(0, len(perms_3), 5):
            items.append((f"n3_g{chunk_idx // 5}", format_cases(perms_3[chunk_idx:chunk_idx + 5])))
        perms_4 = [list(p) for p in itertools.permutations(range(1, 5))]
        for chunk_idx in range(0, len(perms_4), 5):
            items.append((f"n4_g{chunk_idx // 5}", format_cases(perms_4[chunk_idx:chunk_idx + 5])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    import random
    rng_max = random.Random(20269991)
    max_shuffled = list(range(1, max_n + 1))
    rng_max.shuffle(max_shuffled)
    suite.add("08_max_input", "t5_nmax_mixed", format_cases([
        list(range(1, max_n + 1)),
        list(range(max_n, 0, -1)),
        make_rotated(max_n, 1),
        max_shuffled,
        sawtooth_perm(max_n, 316),
    ]))

    suite.add("09_max_output", "t5_nmax_rev", format_cases([
        list(range(max_n, 0, -1)),
        list(range(max_n, 0, -1)),
        list(range(max_n, 0, -1)),
        list(range(max_n, 0, -1)),
        list(range(max_n, 0, -1)),
    ]), expected=max_output_case)

    suite.add("10_format", "blank_lines", "\n1\n\n5\n\n2  4  1  5  3\n\n")
    suite.add("10_format", "multi_spaces", "2\n  4\n  1   4   2   3  \n\n  6  \n 6  5  4  3  2  1 \n")
    suite.add("10_format", "spaced_cases", "3\n\n1\n1\n\n3\n3 1 2\n\n2\n2 1\n")

    suite.add("11_state", "size_oscillation", format_cases([
        sawtooth_perm(5000, 50),
        [1],
        list(range(10000, 0, -1)),
        [2, 1],
        make_rotated(3000, 7),
    ]))
    suite.add("11_state", "repeated_blocks", format_cases([
        [5, 1, 4, 2, 3],
        [5, 1, 4, 2, 3],
        [5, 1, 4, 2, 3],
        [5, 1, 4, 2, 3],
        [5, 1, 4, 2, 3],
    ]))

    suite.add("12_numeric", "pow2_low", format_cases([
        list(range(1023, 0, -1)),
        list(range(1024, 0, -1)),
        list(range(1025, 0, -1)),
    ]))
    suite.add("12_numeric", "pow2_mid", format_cases([
        list(range(32767, 0, -1)),
        list(range(32768, 0, -1)),
        list(range(32769, 0, -1)),
    ]))
    suite.add("12_numeric", "zero_and_max_moves", format_cases([
        list(range(1, max_n + 1)),
        list(range(max_n, 0, -1)),
    ]))

    suite.add("13_long_run", "t5_nmax_hard_lis", format_cases([
        sawtooth_perm(max_n, 100),
        sawtooth_perm(max_n, 317),
        interleaved_high_low(max_n),
        two_halves_interleaved(max_n),
        make_rotated(max_n, 50000),
    ]))

    suite.add("14_extreme", "t5_nmax_near_max_moves", format_cases([
        make_reverse_swapped(max_n, 0),
        make_reverse_swapped(max_n, 1),
        make_reverse_swapped(max_n, 2),
        make_reverse_swapped(max_n, 3),
        make_reverse_swapped(max_n, 4),
    ]))

    raw_no_nl = "1\n4\n1 4 2 3"
    suite.add("15_envelope", "no_trailing_newline", raw_no_nl,
              expected=oracle(raw_no_nl), raw=True)
    raw_crlf = "2\r\n4\r\n1 4 2 3\r\n5\r\n5 1 2 3 4\r\n"
    suite.add("15_envelope", "crlf_endings", raw_crlf,
              expected=oracle(raw_crlf), raw=True)
    raw_tabs_zeros = "02\n004\n001\t004\t002\t003\n0005\n05\t04\t03\t02\t01\n"
    suite.add("15_envelope", "tabs_leading_zeros", raw_tabs_zeros,
              expected=oracle(raw_tabs_zeros), raw=True)
    raw_blank_only = "1\n   \n\t\n4\n \t \n1   4\t2   3\n   \n"
    suite.add("15_envelope", "blank_only_separators", raw_blank_only,
              expected=oracle(raw_blank_only), raw=True)
    raw_combo = "\r\n  01\t\r\n\t005 \r\n05  02\t04  01\t03  "
    suite.add("15_envelope", "combo_eof_crlf_tabs", raw_combo,
              expected=oracle(raw_combo), raw=True)

    suite.skip(
        "16_recursion",
        "Complete binary tree on N <= 100000 has fixed height floor(log2(N)) <= 16, so no deep chain or linear recursion exists in any legal input.",
    )

    rng_mem = random.Random(20267777)
    mem_cases = []
    for _ in range(max_t):
        perm = list(range(1, max_n + 1))
        rng_mem.shuffle(perm)
        mem_cases.append(perm)
    suite.add("17_memory", "t5_nmax_shuffled", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "All inputs are distinct integers in 1..N and outputs are exact integer move counts and parent values; no floating-point arithmetic occurs.",
    )
    suite.skip(
        "19_collision",
        "Keys are dense distinct integers in 1..N indexed directly in flat arrays; no hash table or unordered key lookup is needed.",
    )

    suite.add("20_heuristic_trap", "zero_fixed_one_move", format_cases([
        make_rotated(10, 1),
        make_rotated(100, 1),
        make_rotated(100, 99),
    ]))
    suite.add("20_heuristic_trap", "contiguous_vs_lis", format_cases([
        [1, 6, 2, 7, 3, 8, 4, 9, 5, 10],
        [5, 1, 6, 2, 7, 3, 8, 4],
        [1, 4, 2, 5, 3, 6],
    ]))
    suite.add("20_heuristic_trap", "cycle_and_inversion_trap", format_cases([
        [2, 3, 4, 5, 1],
        [5, 1, 2, 3, 4],
        [1, 3, 2, 5, 4, 7, 6],
        [3, 4, 5, 1, 2],
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
