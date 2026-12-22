#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INF = 10**9
MAX_INPUT_BYTES = 3 + 10 * (10 + 10000 * 16)
MAX_OUTPUT_BYTES = 10 * 11

SAMPLE = """2
3 3
1 2 1
2 3 1
1 3 1
4 6
1 2 2
2 3 2
3 4 2
4 1 2
1 4 1
3 2 1
"""


def solve_case(n, roads):
    if n == 0:
        return "0"
    if n == 1:
        return "Impossible"
    matrix = np.full((n, n), INF, dtype=np.int64)
    for src, dst, dist in roads:
        if dist < matrix[src - 1, dst - 1]:
            matrix[src - 1, dst - 1] = dist
    row_ind, col_ind = linear_sum_assignment(matrix)
    selected = matrix[row_ind, col_ind]
    if np.any(selected >= INF):
        return "Impossible"
    return str(int(selected.sum()))


def brute_case(n, roads):
    if n == 0:
        return "0"
    adj = {}
    for src, dst, dist in roads:
        prev = adj.get((src, dst))
        if prev is None or dist < prev:
            adj[(src, dst)] = dist
    best = None
    for perm in itertools.permutations(range(1, n + 1)):
        total = 0
        valid = True
        for i in range(n):
            nxt = perm[i]
            if nxt == i + 1:
                valid = False
                break
            weight = adj.get((i + 1, nxt))
            if weight is None:
                valid = False
                break
            total += weight
        if valid and (best is None or total < best):
            best = total
    return "Impossible" if best is None else str(best)


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    results = []
    for _ in range(case_count):
        n = int(tokens[pos])
        r = int(tokens[pos + 1])
        pos += 2
        roads = []
        for _ in range(r):
            src = int(tokens[pos])
            dst = int(tokens[pos + 1])
            dist = int(tokens[pos + 2])
            pos += 3
            roads.append((src, dst, dist))
        results.append(solve_case(n, roads))
    return "\n".join(results) + ("\n" if results else "")


def format_cases(cases):
    lines = [str(len(cases))]
    for n, roads in cases:
        lines.append(f"{n} {len(roads)}")
        for src, dst, dist in roads:
            lines.append(f"{src} {dst} {dist}")
    return "\n".join(lines) + "\n"


def sample_edges_with_cover(rng, n, target_r, weight_fn, perm=None):
    if perm is None:
        perm = list(range(1, n + 1))
        rng.shuffle(perm)
    while any(perm[i] == i + 1 for i in range(n)):
        bad = [i for i in range(n) if perm[i] == i + 1]
        for idx in bad:
            swap_idx = rng.randrange(n)
            while swap_idx == idx:
                swap_idx = rng.randrange(n)
            perm[idx], perm[swap_idx] = perm[swap_idx], perm[idx]
    edges = {}
    for i in range(n):
        src = i + 1
        dst = perm[i]
        edges[(src, dst)] = weight_fn(rng, src, dst)
    if target_r < len(edges):
        target_r = len(edges)
    if n * (n - 1) <= 45000 and target_r * 2 > n * (n - 1):
        pool = [(i, j) for i in range(1, n + 1) for j in range(1, n + 1) if i != j and (i, j) not in edges]
        rng.shuffle(pool)
        for src, dst in pool[: target_r - len(edges)]:
            edges[(src, dst)] = weight_fn(rng, src, dst)
    else:
        while len(edges) < target_r:
            src = rng.randint(1, n)
            dst = rng.randint(1, n)
            if src != dst and (src, dst) not in edges:
                edges[(src, dst)] = weight_fn(rng, src, dst)
    items = [(src, dst, dist) for (src, dst), dist in edges.items()]
    rng.shuffle(items)
    return items


def sample_random_edges(rng, n, target_r, weight_fn):
    max_r = n * (n - 1)
    r = min(target_r, max_r)
    edges = {}
    if max_r <= 45000 and r * 2 > max_r:
        pool = [(i, j) for i in range(1, n + 1) for j in range(1, n + 1) if i != j]
        rng.shuffle(pool)
        for src, dst in pool[:r]:
            edges[(src, dst)] = weight_fn(rng, src, dst)
    else:
        while len(edges) < r:
            src = rng.randint(1, n)
            dst = rng.randint(1, n)
            if src != dst and (src, dst) not in edges:
                edges[(src, dst)] = weight_fn(rng, src, dst)
    items = [(src, dst, dist) for (src, dst), dist in edges.items()]
    rng.shuffle(items)
    return items


def make_random_block(rng, _per_seed):
    mode = rng.randrange(5)
    case_count = rng.randint(1, 10)
    cases = []
    for _ in range(case_count):
        if mode == 0:
            n = rng.randint(2, 12)
            r = rng.randint(0, n * (n - 1))
            roads = sample_random_edges(rng, n, r, lambda g, s, d: g.randint(1, 1000))
        elif mode == 1:
            n = rng.randint(10, 60)
            r = rng.randint(n, min(n * (n - 1), 1500))
            roads = sample_edges_with_cover(rng, n, r, lambda g, s, d: g.randint(1, 1000000))
        elif mode == 2:
            n = rng.randint(3, 25)
            r = rng.randint(n, min(n * (n - 1), 400))
            roads = sample_random_edges(rng, n, r, lambda g, s, d: 10 ** g.randint(0, 6) - g.randint(0, 1) if g.randrange(3) else g.randint(1, 1000000))
        elif mode == 3:
            n = rng.randint(40, 120)
            r = rng.randint(n, min(n * (n - 1), 2500))
            if rng.randrange(2):
                roads = sample_edges_with_cover(rng, n, r, lambda g, s, d: g.randint(1, 20))
            else:
                roads = sample_random_edges(rng, n, r, lambda g, s, d: g.randint(1, 1000000))
        else:
            n = rng.randint(2, 10)
            r = rng.randint(1, min(n * (n - 1), 30))
            roads = sample_random_edges(rng, n, r, lambda g, s, d: g.choice([1, 2, 3, 999999, 1000000]))
        cases.append((n, roads))
    return format_cases(cases)


def verify_oracle():
    assert oracle(SAMPLE) == "Impossible\n6\n"
    assert brute_case(3, [(1, 2, 1), (2, 3, 1), (1, 3, 1)]) == solve_case(3, [(1, 2, 1), (2, 3, 1), (1, 3, 1)])
    assert brute_case(4, [(1, 2, 2), (2, 3, 2), (3, 4, 2), (4, 1, 2), (1, 4, 1), (3, 2, 1)]) == "6"
    import random
    rng = random.Random(42)
    for n in range(1, 7):
        for _ in range(15):
            r = rng.randint(0, n * (n - 1))
            roads = sample_random_edges(rng, n, r, lambda g, s, d: g.randint(1, 15))
            assert solve_case(n, roads) == brute_case(n, roads)


def make_exhaustive():
    possible_3 = [(i, j) for i in range(1, 4) for j in range(1, 4) if i != j]
    all_cases = []
    for mask in range(1 << len(possible_3)):
        roads = []
        for idx, (src, dst) in enumerate(possible_3):
            if (mask >> idx) & 1:
                roads.append((src, dst, 1 + (idx % 3)))
        all_cases.append((3, roads))
    chunks = []
    for start in range(0, len(all_cases), 10):
        chunks.append((f"n3_batch_{start // 10:02d}", format_cases(all_cases[start:start + 10])))
    possible_2 = [(1, 2), (2, 1)]
    two_cases = []
    for mask in range(4):
        roads = [(possible_2[idx][0], possible_2[idx][1], 5) for idx in range(2) if (mask >> idx) & 1]
        two_cases.append((2, roads))
    chunks.append(("n2_all", format_cases(two_cases)))
    return chunks


def make_max_input_case(case_idx):
    import random
    rng = random.Random(9000 + case_idx)
    nodes = list(range(100, 201))
    edges = []
    for src in nodes:
        for dst in nodes:
            if src != dst:
                edges.append((src, dst, 1000000))
    rng.shuffle(edges)
    return (200, edges[:10000])


def make_dense_feasible(seed, n, target_r, weight_fn):
    import random
    rng = random.Random(seed)
    return sample_edges_with_cover(rng, n, target_r, weight_fn)


def make_hall_violation(n, deficit_count):
    left = list(range(1, n // 2 + deficit_count + 1))
    right = list(range(n // 2 + deficit_count + 1, n + 1))
    seen = set()
    roads = []
    for i, u in enumerate(left):
        v = right[i % len(right)]
        seen.add((u, v))
        roads.append((u, v, 10))
    for i, u in enumerate(right):
        v = left[i % len(left)]
        seen.add((u, v))
        roads.append((u, v, 10))
    for i in range(len(right), len(left)):
        v = left[i]
        u = right[i % len(right)]
        if (u, v) not in seen:
            seen.add((u, v))
            roads.append((u, v, 10))
    for u in left:
        for v in right:
            if len(roads) >= 10000:
                return roads
            if (u, v) not in seen:
                seen.add((u, v))
                roads.append((u, v, 10))
    return roads


def make_hungarian_adversarial(seed, n, target_r):
    import random
    rng = random.Random(seed)
    def w(g, s, d):
        return ((s * 997 + d * 991 + (s * d) * 37) % 1000000) + 1
    return sample_edges_with_cover(rng, n, target_r, w)


def main():
    verify_oracle()
    suite = Suite(
        "MILPATR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "n1_empty", format_cases([(1, [])]))
    suite.add("02_tiny", "n2_empty", format_cases([(2, [])]))
    suite.add("02_tiny", "n2_one_edge", format_cases([(2, [(1, 2, 7)])]))
    suite.add("02_tiny", "n2_cycle", format_cases([(2, [(1, 2, 3), (2, 1, 9)])]))
    suite.add("02_tiny", "n3_triangle", format_cases([(3, [(1, 2, 1), (2, 3, 2), (3, 1, 4)])]))
    suite.add("02_tiny", "n3_two_cycle_plus_one", format_cases([(3, [(1, 2, 1), (2, 1, 1), (3, 1, 1), (1, 3, 1)])]))

    ham_200 = [(i, (i % 200) + 1, 1000000) for i in range(1, 201)]
    ham_200_min = [(i, (i % 200) + 1, 1) for i in range(1, 201)]
    pairs_200 = []
    for i in range(1, 200, 2):
        pairs_200.append((i, i + 1, 5))
        pairs_200.append((i + 1, i, 7))
    path_200 = [(i, i + 1, 1) for i in range(1, 200)]
    suite.add("03_boundary", "n200_empty", format_cases([(200, [])]))
    suite.add("03_boundary", "n200_path", format_cases([(200, path_200)]))
    suite.add("03_boundary", "n200_ham_max", format_cases([(200, ham_200)]))
    suite.add("03_boundary", "n200_ham_min", format_cases([(200, ham_200_min)]))
    suite.add("03_boundary", "n200_hundred_pairs", format_cases([(200, pairs_200)]))
    ham_199 = [(i, (i % 199) + 1, 1000) for i in range(1, 200)]
    suite.add("03_boundary", "n199_odd_cycle", format_cases([(199, ham_199)]))
    bidir_path_199 = []
    for i in range(1, 199):
        bidir_path_199.append((i, i + 1, 1))
        bidir_path_199.append((i + 1, i, 1))
    suite.add("03_boundary", "n199_bidir_path_odd", format_cases([(199, bidir_path_199)]))

    disjoint_cycles = []
    cur = 1
    for sz in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 40]:
        for k in range(sz):
            disjoint_cycles.append((cur + k, cur + (k + 1) % sz, sz * 10 + k))
        cur += sz
    suite.add("04_structured", "prime_cycle_partition", format_cases([(cur - 1, disjoint_cycles)]))
    suite.add("04_structured", "all_equal_dense", format_cases([(100, [(i, j, 42) for i in range(1, 101) for j in range(1, 101) if i != j][:10000])]))
    rev_cycle = [(i, i - 1 if i > 1 else 200, 201 - i) for i in range(200, 0, -1)]
    suite.add("04_structured", "reverse_cycle", format_cases([(200, rev_cycle)]))
    hall_roads = make_hall_violation(200, 1)
    suite.add("04_structured", "hall_deficit_one", format_cases([(200, hall_roads)]))
    alt_edges = []
    for i in range(1, 201):
        alt_edges.append((i, (i % 200) + 1, 1 if i % 2 == 0 else 1000000))
        alt_edges.append(((i % 200) + 1, i, 1000000 if i % 2 == 0 else 1))
    suite.add("04_structured", "alternating_bidir", format_cases([(200, alt_edges)]))

    adv_cases = []
    for idx in range(5):
        adv_cases.append((200, make_hungarian_adversarial(3000 + idx, 200, 10000)))
    suite.add("05_adversarial", "hungarian_products", format_cases(adv_cases))
    nearly_tied = make_dense_feasible(3100, 200, 10000, lambda g, s, d: 500000 + g.randint(-2, 2))
    suite.add("05_adversarial", "nearly_tied_dense", format_cases([(200, nearly_tied)]))
    hall_big = []
    hall_seen = set()
    for idx in range(1, 102):
        dst = 102 + (idx % 99)
        hall_seen.add((idx, dst))
        hall_big.append((idx, dst, idx * 1000 + dst))
    for jdx in range(102, 201):
        dst = jdx - 101
        hall_seen.add((jdx, dst))
        hall_big.append((jdx, dst, 1))
    hall_big.append((102, 100, 1))
    hall_seen.add((102, 100))
    hall_big.append((103, 101, 1))
    hall_seen.add((103, 101))
    for idx in range(1, 102):
        for jdx in range(102, 201):
            if len(hall_big) >= 10000:
                break
            if (idx, jdx) not in hall_seen:
                hall_seen.add((idx, jdx))
                hall_big.append((idx, jdx, idx * 1000 + jdx))
        if len(hall_big) >= 10000:
            break
    suite.add("05_adversarial", "infeasible_all_deg_pos", format_cases([(200, hall_big)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=1)
    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = [make_max_input_case(i) for i in range(10)]
    suite.add("08_max_input", "t10_n200_r10000_maxbytes", format_cases(max_in_cases))

    max_out_cases = [(200, [(i, i + 1, 1000000) for i in range(1, 200)]) for _ in range(10)]
    suite.add("09_max_output", "t10_all_impossible", format_cases(max_out_cases))

    fmt_text = (
        "3\n\n"
        "  3   3  \n"
        " 1 2 1\n\n"
        "2  3  1\n"
        "1 3  1\n\n"
        "4 6\n"
        "1 2 2\n2 3 2\n3 4 2\n4 1 2\n1 4 1\n3 2 1\n\n"
        "2 2\n  1   2   4\n  2   1   8\n"
    )
    suite.add("10_format", "blank_lines_spaces", fmt_text, raw=True)

    state_cases = [
        (3, [(1, 2, 1), (2, 3, 1)]),
        (2, [(1, 2, 5), (2, 1, 6)]),
        (200, []),
        (200, ham_200_min),
        (1, []),
        (4, [(1, 2, 2), (2, 3, 2), (3, 4, 2), (4, 1, 2), (1, 4, 1), (3, 2, 1)]),
        (200, path_200),
        (200, pairs_200),
        (2, [(1, 2, 1)]),
        (3, [(1, 2, 10), (2, 3, 20), (3, 1, 30)]),
    ]
    suite.add("11_state", "mixed_reset", format_cases(state_cases))

    ham_max_minus_one = [(i, (i % 200) + 1, 1000000 if i < 200 else 999999) for i in range(1, 201)]
    sentinel_mix = [(i, (i % 200) + 1, 1000000 if i < 200 else 1) for i in range(1, 201)]
    suite.add("12_numeric", "max_sum_boundaries", format_cases([(200, ham_200), (200, ham_max_minus_one), (200, sentinel_mix), (200, ham_200_min)]))

    long_cases = [(200, make_hungarian_adversarial(5000 + i, 200, 10000)) for i in range(10)]
    suite.add("13_long_run", "t10_full_hungarian", format_cases(long_cases))

    extreme_cases = []
    for idx in range(10):
        roads = make_dense_feasible(6000 + idx, 200, 10000, lambda g, s, d: 1000000)
        extreme_cases.append((200, roads))
    suite.add("14_extreme", "t10_max_all_dims", format_cases(extreme_cases))

    env_text = (
        "002\r\n"
        "003\t003  \r\n"
        "01\t02\t0000001 \r\n"
        "02 03 0000001\r\n"
        "01 03 0000001\r\n"
        "004\t006\r\n"
        "1 2 2\r\n"
        "2 3 2\r\n"
        "3 4 2\r\n"
        "4 1 2\r\n"
        "1 4 1\r\n"
        "3 2 1"
    )
    suite.add("15_envelope", "leading_zeros_tabs_crlf_eof", env_text, expected="Impossible\n6\n", raw=True)

    suite.skip("16_recursion", "Statement caps N <= 200 and the Hungarian assignment solver is purely iterative with no recursive call chain.")
    suite.skip("17_memory", "Statement caps N <= 200, R <= 10000, and T <= 10 (1.6 MB max input), well below the 1536 MB judge limit.")
    suite.skip("18_precision", "All road lengths D and answers are exact integers up to 200000000 with no floating-point rounding.")
    suite.skip("19_collision", "Edges index directly into a fixed 201x201 dense matrix by city id 1..N with no hash table.")

    trap_greedy_out = [
        (1, 2, 1), (2, 1, 100), (1, 3, 2), (3, 1, 2), (2, 3, 2), (3, 2, 2),
    ]
    trap_greedy_edge = [
        (1, 2, 1), (2, 1, 1), (2, 3, 2), (3, 4, 2), (4, 1, 2), (3, 1, 50), (1, 3, 50), (4, 2, 50), (2, 4, 50),
    ]
    trap_greedy_deadend = [
        (1, 2, 1), (2, 1, 1), (1, 3, 10), (3, 2, 10), (2, 3, 10), (3, 1, 10),
    ]
    trap_four_beats_two = [
        (1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 1, 1), (2, 1, 5), (1, 4, 5), (4, 3, 5), (3, 2, 5),
    ]
    suite.add("20_heuristic_trap", "greedy_traps", format_cases([
        (3, trap_greedy_out),
        (4, trap_greedy_edge),
        (3, trap_greedy_deadend),
        (4, trap_four_beats_two),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
