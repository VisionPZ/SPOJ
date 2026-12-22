#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """3
5 4 8
27 10 10
100 32 523
3
1 2 1
2 1 1
1 1 2
4
1 1 1
2 3 2
3 2 2
4 4 4
0
"""

MAX_INPUT_TARGET = 360000
MAX_OUTPUT_TARGET = 10000


def fits_strictly(inner, outer):
    return inner[0] < outer[0] and inner[1] < outer[1] and inner[2] < outer[2]


def solve_oracle_edmonds_karp(dolls):
    count = len(dolls)
    if count <= 1:
        return count
    ordered = sorted(dolls)
    out_masks = [0] * count
    for left_idx in range(count):
        lw, ll, lh = ordered[left_idx]
        mask = 0
        for right_idx in range(left_idx + 1, count):
            rw, rl, rh = ordered[right_idx]
            if lw < rw and ll < rl and lh < rh:
                mask |= 1 << right_idx
        out_masks[left_idx] = mask
    full_mask = (1 << count) - 1
    in_masks = [0] * count
    for left_idx in range(count):
        bits = out_masks[left_idx]
        while bits:
            lsb = bits & -bits
            right_idx = lsb.bit_length() - 1
            in_masks[right_idx] |= 1 << left_idx
            bits ^= lsb
    match_left = [-1] * count
    match_right = [-1] * count
    free_right = full_mask
    matched = 0
    for left_idx in range(count):
        candidates = out_masks[left_idx] & free_right
        if candidates:
            lsb = candidates & -candidates
            right_idx = lsb.bit_length() - 1
            match_left[left_idx] = right_idx
            match_right[right_idx] = left_idx
            free_right ^= lsb
            matched += 1
    while True:
        prev_left = [-1] * count
        prev_right = [-1] * count
        unvisited_right = full_mask
        queue = deque()
        for left_idx in range(count):
            if match_left[left_idx] == -1:
                queue.append(left_idx)
        target_right = -1
        while queue and target_right == -1:
            cur_left = queue.popleft()
            candidates = out_masks[cur_left] & unvisited_right
            while candidates:
                lsb = candidates & -candidates
                candidates ^= lsb
                unvisited_right ^= lsb
                next_right = lsb.bit_length() - 1
                prev_left[next_right] = cur_left
                paired_left = match_right[next_right]
                if paired_left == -1:
                    target_right = next_right
                    break
                prev_right[paired_left] = next_right
                queue.append(paired_left)
        if target_right == -1:
            break
        cur_right = target_right
        while cur_right != -1:
            cur_left = prev_left[cur_right]
            next_right = prev_right[cur_left]
            match_left[cur_left] = cur_right
            match_right[cur_right] = cur_left
            cur_right = next_right
        matched += 1
    return count - matched


def solve_oracle_dp_cover(dolls):
    count = len(dolls)
    if count <= 1:
        return count
    ordered = sorted(dolls)
    is_chain = [False] * (1 << count)
    adj = [0] * count
    for first_idx in range(count):
        for second_idx in range(first_idx + 1, count):
            if fits_strictly(ordered[first_idx], ordered[second_idx]):
                adj[first_idx] |= 1 << second_idx
    chain_end = [[False] * count for _ in range(1 << count)]
    for idx in range(count):
        chain_end[1 << idx][idx] = True
        is_chain[1 << idx] = True
    for mask in range(1, 1 << count):
        ends = chain_end[mask]
        for last_idx in range(count):
            if not ends[last_idx]:
                continue
            is_chain[mask] = True
            nxt_bits = adj[last_idx] & ~mask
            while nxt_bits:
                lsb = nxt_bits & -nxt_bits
                nxt_idx = lsb.bit_length() - 1
                chain_end[mask | lsb][nxt_idx] = True
                nxt_bits ^= lsb
    full_mask = (1 << count) - 1
    dp = [count + 1] * (1 << count)
    dp[0] = 0
    for mask in range(1, full_mask + 1):
        anchor = mask & -mask
        sub = mask
        while sub:
            if (sub & anchor) and is_chain[sub]:
                cand = dp[mask ^ sub] + 1
                if cand < dp[mask]:
                    dp[mask] = cand
            sub = (sub - 1) & mask
    return dp[full_mask]


def greedy_sum_chain_count(dolls):
    remaining = sorted(dolls, key=lambda d: (d[0] + d[1] + d[2], d[0], d[1], d[2]))
    used = [False] * len(remaining)
    chains = 0
    for start_idx in range(len(remaining)):
        if used[start_idx]:
            continue
        used[start_idx] = True
        chains += 1
        current = remaining[start_idx]
        for cand_idx in range(start_idx + 1, len(remaining)):
            if not used[cand_idx] and fits_strictly(current, remaining[cand_idx]):
                used[cand_idx] = True
                current = remaining[cand_idx]
    return chains


def greedy_first_matching_count(dolls):
    ordered = sorted(dolls)
    count = len(ordered)
    used_right = [False] * count
    matched = 0
    for left_idx in range(count):
        for right_idx in range(left_idx + 1, count):
            if not used_right[right_idx] and fits_strictly(ordered[left_idx], ordered[right_idx]):
                used_right[right_idx] = True
                matched += 1
                break
    return count - matched


def solve_oracle_stream(text):
    tokens = text.split()
    pos = 0
    outputs = []
    total = len(tokens)
    while pos < total:
        count = int(tokens[pos])
        pos += 1
        if count == 0:
            break
        dolls = []
        for _ in range(count):
            w = int(tokens[pos])
            l = int(tokens[pos + 1])
            h = int(tokens[pos + 2])
            pos += 3
            dolls.append((w, l, h))
        ans = solve_oracle_edmonds_karp(dolls)
        if count <= 8:
            assert ans == solve_oracle_dp_cover(dolls)
        outputs.append(str(ans))
    return "\n".join(outputs) + ("\n" if outputs else "")


def format_cases(cases):
    lines = []
    for dolls in cases:
        lines.append(str(len(dolls)))
        for w, l, h in dolls:
            lines.append(f"{w} {l} {h}")
    lines.append("0")
    return "\n".join(lines) + "\n"


def format_case(dolls):
    return format_cases([dolls])


def make_chain(count, start=1, step=1):
    return [(start + i * step, start + i * step, start + i * step) for i in range(count)]


def make_antichain_2d(count, height=1):
    return [(i + 1, count - i, height) for i in range(count)]


def make_layered(layers, width, step=1, base=1):
    dolls = []
    for layer_idx in range(layers):
        val = base + layer_idx * step
        for w_idx in range(width):
            dolls.append((val, val, val + (0 if w_idx == 0 else 0)))
    return dolls


def make_layered_distinct(layers, width, base=1):
    dolls = []
    for layer_idx in range(layers):
        off = base + layer_idx * (width + 1)
        for item_idx in range(width):
            dolls.append((off + item_idx, off + width - 1 - item_idx, off))
    return dolls


def make_shuffled_chain(count, rng, base=1, step=1):
    dolls = make_chain(count, base, step)
    rng.shuffle(dolls)
    return dolls


def make_random_dolls(count, rng, lo, hi):
    return [(rng.randint(lo, hi), rng.randint(lo, hi), rng.randint(lo, hi))
            for _ in range(count)]


def make_bipartite_trap(pair_count):
    dolls = []
    for i in range(pair_count):
        dolls.append((1, 1 + i, 1 + i))
    for j in range(pair_count):
        dolls.append((2 + j, 5000, 5000))
    return dolls


def make_ladder_trap(steps):
    dolls = []
    for i in range(steps):
        dolls.append((1 + i * 3, 1 + i * 3, 1 + i * 3))
        dolls.append((2 + i * 3, 2 + i * 3, 1 + i * 3))
    return dolls


def make_greedy_trap_case():
    return [
        (2, 5, 1),
        (2, 8, 3),
        (3, 9, 5),
        (7, 7, 8),
        (8, 9, 1),
        (9, 7, 10),
    ]


def make_random_matching_trap():
    return [
        (3, 2, 3),
        (3, 4, 4),
        (5, 3, 7),
        (6, 7, 4),
        (8, 7, 9),
        (9, 5, 7),
    ]


def make_seed_block(rng, per_seed):
    cases = []
    generated = 0
    mode = rng.randrange(4)
    while generated < per_seed:
        remaining = per_seed - generated
        size = min(remaining, rng.choice([1, 2, 3, 5, 8, 12, 20, 35, 50]))
        if mode == 0:
            dolls = make_random_dolls(size, rng, 1, 10000)
        elif mode == 1:
            hi = rng.choice([2, 3, 5, 10, 25])
            dolls = make_random_dolls(size, rng, 1, hi)
        elif mode == 2:
            dolls = make_random_dolls(size, rng, 9990, 10000)
        else:
            if rng.random() < 0.5:
                layers = max(1, size // 3)
                width = max(1, size // layers)
                dolls = make_layered_distinct(layers, width, base=rng.randint(1, 5000))
                rng.shuffle(dolls)
            else:
                dolls = make_random_dolls(size, rng, 1, 50)
        cases.append(dolls)
        generated += len(dolls)
    return format_cases(cases)


def verify_oracle_asserts():
    assert solve_oracle_stream(SAMPLE_INPUT) == "1\n3\n2\n"
    assert solve_oracle_edmonds_karp([(1, 1, 1)]) == 1
    assert solve_oracle_edmonds_karp(make_chain(5)) == 1
    assert solve_oracle_edmonds_karp(make_antichain_2d(5)) == 5
    assert solve_oracle_edmonds_karp(make_layered_distinct(4, 3)) == 3
    trap_sum = make_greedy_trap_case()
    opt_sum = solve_oracle_edmonds_karp(trap_sum)
    assert opt_sum == solve_oracle_dp_cover(trap_sum)
    assert opt_sum < greedy_sum_chain_count(trap_sum)
    trap_match = make_random_matching_trap()
    opt_match = solve_oracle_edmonds_karp(trap_match)
    assert opt_match == solve_oracle_dp_cover(trap_match)
    assert opt_match < greedy_first_matching_count(trap_match)
    rng = random.Random(12345)
    for _ in range(40):
        size = rng.randint(1, 8)
        dolls = make_random_dolls(size, rng, 1, 4)
        assert solve_oracle_edmonds_karp(dolls) == solve_oracle_dp_cover(dolls)


def main():
    verify_oracle_asserts()
    suite = Suite(
        "SCPC11H",
        solve_oracle_stream,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_min", format_case([(1, 1, 1)]))
    suite.add("02_tiny", "n1_max", format_case([(10000, 10000, 10000)]))
    suite.add("02_tiny", "n2_variants", format_cases([
        [(1, 1, 1), (2, 2, 2)],
        [(2, 2, 2), (1, 1, 1)],
        [(1, 1, 1), (1, 1, 1)],
        [(1, 1, 1), (1, 2, 2)],
        [(1, 1, 1), (2, 1, 2)],
        [(1, 1, 1), (2, 2, 1)],
        [(1, 2, 3), (3, 2, 1)],
    ]))

    suite.add("03_boundary", "word_edges", format_cases([
        make_chain(63),
        make_chain(64),
        make_chain(65),
        make_chain(127),
        make_chain(128),
        make_chain(129),
        make_chain(499),
        make_chain(500),
    ]))
    suite.add("03_boundary", "coord_edges", format_cases([
        [(1, 1, 1), (1, 10000, 10000), (10000, 1, 10000), (10000, 10000, 1), (10000, 10000, 10000)],
        [(1, 1, 1), (2, 2, 2), (9999, 9999, 9999), (10000, 10000, 10000)],
        [(1, 1, 1)] * 500,
        [(10000, 10000, 10000)] * 500,
        [(1, 1, 1)] * 250 + [(2, 2, 2)] * 250,
    ]))

    rng_struct = random.Random(20261111)
    suite.add("04_structured", "chain_500_sorted", format_case(make_chain(500)))
    suite.add("04_structured", "chain_500_reverse", format_case(list(reversed(make_chain(500)))))
    suite.add("04_structured", "antichain_500", format_case(make_antichain_2d(500)))
    suite.add("04_structured", "layered_50x10", format_case(make_layered_distinct(50, 10)))
    plane_dolls = []
    for i in range(25):
        for j in range(20):
            plane_dolls.append((i + 1, j + 1, 100 - i - j))
    suite.add("04_structured", "plane_antichain_500", format_case(plane_dolls))
    alt_dolls = []
    for i in range(250):
        alt_dolls.append((1 + i * 2, 1 + i * 2, 1 + i * 2))
        alt_dolls.append((5000 - i * 2, 5000 + i * 2, 1000))
    suite.add("04_structured", "alternating_500", format_case(alt_dolls))
    dup_clusters = []
    for c in range(10):
        val = 100 + c * 100
        dup_clusters.extend([(val, val, val)] * 50)
    suite.add("04_structured", "clustered_dups_500", format_case(dup_clusters))

    rng_adv = random.Random(20262222)
    suite.add("05_adversarial", "shuffled_chain_500", format_case(make_shuffled_chain(500, rng_adv, 1, 19)))
    crown_like = []
    for i in range(250):
        crown_like.append((1 + i, 500 - i, 1 + i))
    for i in range(250):
        crown_like.append((1000 + i, 1500 - i, 1000 + i))
    rng_adv.shuffle(crown_like)
    suite.add("05_adversarial", "two_layer_antichains", format_case(crown_like))
    deep_layered = make_layered_distinct(100, 5, base=10)
    rng_adv.shuffle(deep_layered)
    suite.add("05_adversarial", "layered_100x5_shuffled", format_case(deep_layered))
    suite.add("05_adversarial", "bipartite_skew_500", format_case(make_bipartite_trap(250)))
    narrow_bottleneck = []
    for i in range(200):
        narrow_bottleneck.append((1 + i, 300 - i, 1))
    for i in range(100):
        narrow_bottleneck.append((500 + i, 500 + i, 500 + i))
    for i in range(200):
        narrow_bottleneck.append((1000 + i, 1300 - i, 1000))
    rng_adv.shuffle(narrow_bottleneck)
    suite.add("05_adversarial", "hourglass_500", format_case(narrow_bottleneck))
    staircase = []
    for i in range(250):
        staircase.append((1 + i * 2, 1 + i * 2, 1 + i * 2))
        staircase.append((1 + i * 2, 2 + i * 2, 2 + i * 2))
    rng_adv.shuffle(staircase)
    suite.add("05_adversarial", "staircase_500", format_case(staircase))

    suite.random_cases(make_seed_block, seeds=32, per_seed=200)

    pts_2 = list(itertools.product((1, 2), repeat=3))
    pairs_cases = [[a, b] for a in pts_2 for b in pts_2]
    suite.add("07_exhaustive", "all_n2_pairs_1_2", format_cases(pairs_cases))
    pts_small = [(1, 1, 1), (1, 1, 2), (1, 2, 1), (2, 1, 1), (2, 2, 2)]
    triples_cases = [list(combo) for combo in itertools.product(pts_small, repeat=3)]
    suite.add("07_exhaustive", "all_n3_triples_5pts", format_cases(triples_cases))
    chain_perms = [list(perm) for perm in itertools.permutations([(1, 1, 1), (2, 2, 2), (3, 3, 3), (4, 4, 4)])]
    suite.add("07_exhaustive", "all_chain4_perms", format_cases(chain_perms))

    rng_max = random.Random(20263333)
    max_in_cases = []
    for idx in range(42):
        kind = idx % 4
        if kind == 0:
            max_in_cases.append(make_random_dolls(500, rng_max, 1000, 9999))
        elif kind == 1:
            dolls = make_shuffled_chain(500, rng_max, 1000, 17)
            max_in_cases.append(dolls)
        elif kind == 2:
            dolls = make_layered_distinct(50, 10, base=1000)
            rng_max.shuffle(dolls)
            max_in_cases.append(dolls)
        else:
            max_in_cases.append(make_random_dolls(500, rng_max, 5000, 9999))
    suite.add("08_max_input", "full_42x500", format_cases(max_in_cases))

    max_out_cases = [[(1 + (i % 10000), 1 + ((i * 7) % 10000), 1 + ((i * 13) % 10000))] for i in range(5000)]
    suite.add("09_max_output", "many_5000x1", format_cases(max_out_cases))

    fmt_text = (
        "\n\n  3  \n"
        "  5   4    8  \n"
        "\t27\t10\t10\n"
        "100  32  523   \n\n"
        "  4\n\n"
        "1 1 1\n"
        "  2 3 2  \n"
        "3   2   2\n"
        "4\t4\t4\n\n"
        "  0  \n\n"
    )
    suite.add("10_format", "blanks_spaces_tabs", fmt_text, raw=True, expected="1\n2\n")
    crlf_text = SAMPLE_INPUT.replace("\n", "\r\n")
    suite.add("10_format", "crlf_sample", crlf_text, raw=True, expected="1\n3\n2\n")

    state_cases = []
    for _ in range(4):
        state_cases.append(make_chain(500))
        state_cases.append(make_antichain_2d(500))
        state_cases.append([(1, 1, 1)])
        state_cases.append(make_layered_distinct(25, 20, base=10))
    suite.add("11_state", "repeated_mixed_500", format_cases(state_cases))

    suite.add("12_numeric", "max_coord_bounds", format_cases([
        [(9999, 9999, 9999), (10000, 10000, 10000)],
        [(i + 9501, i + 9501, i + 9501) for i in range(500)],
        [(i + 9501, 10000 - i, 10000) for i in range(500)],
        [(i + 9501, i + 9501, 10000) for i in range(500)],
    ]))

    rng_long = random.Random(20264444)
    long_cases = []
    for idx in range(50):
        if idx % 3 == 0:
            long_cases.append(make_shuffled_chain(500, rng_long, 1, 19))
        elif idx % 3 == 1:
            long_cases.append(make_random_dolls(500, rng_long, 1, 10000))
        else:
            dolls = make_layered_distinct(25, 20, base=100)
            rng_long.shuffle(dolls)
            long_cases.append(dolls)
    suite.add("13_long_run", "heavy_50x500", format_cases(long_cases))

    rng_ext = random.Random(20265555)
    ext_cases = []
    for idx in range(40):
        if idx % 4 == 0:
            ext_cases.append([(9501 + i, 10000 - i, 10000) for i in range(500)])
        elif idx % 4 == 1:
            dolls = [(9501 + i, 9501 + i, 9501 + i) for i in range(500)]
            rng_ext.shuffle(dolls)
            ext_cases.append(dolls)
        elif idx % 4 == 2:
            ext_cases.append(make_random_dolls(500, rng_ext, 9980, 10000))
        else:
            ext_cases.append(make_bipartite_trap(250))
    suite.add("14_extreme", "max_n_max_val_40x500", format_cases(ext_cases))

    env_text = (
        "0003\r\n"
        "00005\t00004   00008\r\n"
        "00027 00010 00010\r\n"
        "00100 00032 00523\r\n"
        "\r\n"
        "0000\t  "
    )
    suite.add("15_envelope", "no_eof_nl_leading_zeros_crlf", env_text, raw=True, expected="1\n")
    env_after_zero = "2\n1 1 1\n2 2 2\n0\n2\n1 2 1\n2 1 1\n0\n"
    suite.add("15_envelope", "trailing_after_zero", env_after_zero, raw=True, expected="1\n")

    suite.add("16_recursion", "deepest_chain_500", format_case(make_shuffled_chain(500, random.Random(20266666), 1, 19)))
    suite.add("17_memory", "full_dense_500x500", format_cases([make_chain(500) for _ in range(5)]))
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers (N up to 500, dimensions 1 to 10000); no floating-point arithmetic, rounding, or tolerance appears in the statement.",
    )
    collision_cases = [
        [(500, 500, 500)] * 500,
        [(500, i + 1, i + 1) for i in range(500)],
        [(i + 1, 500, i + 1) for i in range(500)],
        [(i + 1, i + 1, 500) for i in range(500)],
    ]
    suite.add("19_collision", "identical_axis_clusters", format_cases(collision_cases))

    trap_cases = [
        make_greedy_trap_case(),
        make_random_matching_trap(),
        make_ladder_trap(100),
    ]
    assert solve_oracle_edmonds_karp(trap_cases[0]) < greedy_sum_chain_count(trap_cases[0])
    assert solve_oracle_edmonds_karp(trap_cases[1]) < greedy_first_matching_count(trap_cases[1])
    scaled_match_trap = [
        (w * 100 + offset, l * 100 + offset, h * 100 + offset)
        for offset in (0, 1500, 3000)
        for w, l, h in make_random_matching_trap()
    ]
    assert solve_oracle_edmonds_karp(scaled_match_trap) < greedy_first_matching_count(scaled_match_trap)
    trap_cases.append(scaled_match_trap)
    suite.add("20_heuristic_trap", "greedy_failures", format_cases(trap_cases))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, {report['random_seed_count']} seeds, "
        f"max input {report['max_input_bytes']}, max output {report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
