#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_COORD = 10000
BIT_SIZE = MAX_COORD + 1


def bit_lds_oracle(points):
    ordered = sorted(set(points))
    tree = [0] * (BIT_SIZE + 1)
    best_all = 0
    for _, north in ordered:
        idx = BIT_SIZE - north
        cur = 0
        q = idx - 1
        while q > 0:
            if tree[q] > cur:
                cur = tree[q]
            q -= q & -q
        val = cur + 1
        if val > best_all:
            best_all = val
        u = idx
        while u <= BIT_SIZE:
            if val > tree[u]:
                tree[u] = val
            u += u & -u
    return best_all


def kuhn_path_cover(points):
    pts = list(set(points))
    count = len(pts)
    adj = [[] for _ in range(count)]
    for i in range(count):
        ei, ni = pts[i]
        for j in range(count):
            if i != j and ei <= pts[j][0] and ni <= pts[j][1]:
                adj[i].append(j)
    match_r = [-1] * count

    def dfs(u, seen):
        for v in adj[u]:
            if seen[v]:
                continue
            seen[v] = True
            if match_r[v] == -1 or dfs(match_r[v], seen):
                match_r[v] = u
                return True
        return False

    matched = 0
    for u in range(count):
        seen = [False] * count
        if dfs(u, seen):
            matched += 1
    return count - matched


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    pos = 0
    lines = []
    while pos < len(tokens):
        n = tokens[pos]
        pos += 1
        if n == 0:
            break
        pts = []
        for _ in range(n):
            e = tokens[pos]
            north = tokens[pos + 1]
            pos += 2
            pts.append((e, north))
        lines.append(str(bit_lds_oracle(pts)))
    return "\n".join(lines) + "\n" if lines else ""


def fmt_case(pts):
    return f"{len(pts)}\n" + "\n".join(f"{e} {n}" for e, n in pts) + "\n"


def fmt_cases(cases):
    return "".join(fmt_case(pts) for pts in cases) + "0\n"


def run_asserts():
    sample_chain = [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5)]
    sample_anti = [(1, 5), (2, 4), (3, 3), (4, 2), (5, 1)]
    sample_stair = [(0, 1), (1, 1), (1, 2), (2, 2), (2, 3)]
    tie_trap = [(1, 2), (1, 1), (2, 3)]
    assert bit_lds_oracle(sample_chain) == 1 == kuhn_path_cover(sample_chain)
    assert bit_lds_oracle(sample_anti) == 5 == kuhn_path_cover(sample_anti)
    assert bit_lds_oracle(sample_stair) == 1 == kuhn_path_cover(sample_stair)
    assert bit_lds_oracle(tie_trap) == 1 == kuhn_path_cover(tie_trap)
    mixed = [(1, 5), (1, 1), (2, 4), (2, 2), (3, 3), (3, 0), (4, 4)]
    assert bit_lds_oracle(mixed) == kuhn_path_cover(mixed)


def build_suite():
    run_asserts()
    suite = Suite(
        "SNIPE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=240000,
        max_output_bytes=2000,
    )

    suite.sample(
        "5\n1 1\n2 2\n3 3\n4 4\n5 5\n"
        "5\n1 5\n2 4\n3 3\n4 2\n5 1\n"
        "5\n0 1\n1 1\n1 2\n2 2\n2 3\n"
        "0\n"
    )

    suite.add("02_tiny", "single_origin", fmt_cases([[(0, 0)]]))
    suite.add("02_tiny", "single_max", fmt_cases([[(10000, 10000)]]))
    suite.add("02_tiny", "single_axes", fmt_cases([[(0, 10000)], [(10000, 0)], [(0, 1)], [(1, 0)]]))
    suite.add("02_tiny", "pairs_all_shapes", fmt_cases([
        [(0, 0), (0, 0)],
        [(0, 0), (0, 1)],
        [(0, 1), (0, 0)],
        [(0, 0), (1, 0)],
        [(1, 0), (0, 0)],
        [(0, 0), (1, 1)],
        [(1, 1), (0, 0)],
        [(0, 1), (1, 0)],
        [(1, 0), (0, 1)],
    ]))

    suite.add("03_boundary", "all_zeros_1000", fmt_cases([[(0, 0)] * 1000]))
    suite.add("03_boundary", "all_max_1000", fmt_cases([[(10000, 10000)] * 1000]))
    suite.add("03_boundary", "coord_extremes", fmt_cases([
        [(0, 0), (0, 10000), (10000, 0), (10000, 10000)],
        [(0, 10000), (1, 9999), (9999, 1), (10000, 0)],
        [(0, 9999), (1, 9999), (9999, 1), (10000, 1)],
    ]))

    suite.add("04_structured", "sorted_chain", fmt_cases([[(i, i) for i in range(1000)]]))
    suite.add("04_structured", "reverse_chain", fmt_cases([[(999 - i, 999 - i) for i in range(1000)]]))
    suite.add("04_structured", "same_east_col", fmt_cases([[(500, i) for i in range(1000)]]))
    suite.add("04_structured", "same_north_row", fmt_cases([[(i, 500) for i in range(1000)]]))
    suite.add("04_structured", "sawtooth", fmt_cases([[(i, (i * 17) % 50) for i in range(1000)]]))
    suite.add("04_structured", "grid_31x32", fmt_cases([[(x, y) for x in range(31) for y in range(32)]]))
    suite.add("04_structured", "alternating_diags", fmt_cases([
        [(i, 1000 - i) if i % 2 == 0 else (i, i) for i in range(1000)]
    ]))

    suite.add("05_adversarial", "full_antichain_1000", fmt_cases([[(i, 1000 - i) for i in range(1000)]]))
    suite.add("05_adversarial", "reversed_antichain_1000", fmt_cases([[(999 - i, i) for i in range(1000)]]))
    suite.add("05_adversarial", "dup_plus_antichain", fmt_cases([
        [(500, 500)] * 500 + [(i, 1000 - i) for i in range(500)]
    ]))
    suite.add("05_adversarial", "layered_equal_east", fmt_cases([
        [(e, n) for e in range(20) for n in range(50 - 1, -1, -1)]
    ]))
    suite.add("05_adversarial", "layered_equal_north", fmt_cases([
        [(e, n) for n in range(20) for e in range(50)]
    ]))
    suite.add("05_adversarial", "sparse_extreme_antichain", fmt_cases([
        [(i * 10, 10000 - i * 10) for i in range(1000)]
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            mode = idx % 4
            if mode == 0:
                n = rng.randint(1, 20)
                hi = 5
            elif mode == 1:
                n = rng.randint(1, 40)
                hi = 10000
            elif mode == 2:
                n = rng.randint(1, 15)
                hi = 10
            else:
                n = rng.randint(1, 60)
                hi = rng.choice([2, 10, 100, 10000])
            pts = [(rng.randint(0, hi), rng.randint(0, hi)) for _ in range(n)]
            cases.append(pts)
        if rng.random() < 1.0:
            small_pts = [(rng.randint(0, 6), rng.randint(0, 6)) for _ in range(rng.randint(1, 18))]
            assert bit_lds_oracle(small_pts) == kuhn_path_cover(small_pts)
        return fmt_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        coords_2 = [(0, 0), (0, 1), (1, 0), (1, 1)]
        subset_cases = []
        for mask in range(1, 1 << len(coords_2)):
            subset_cases.append([coords_2[b] for b in range(len(coords_2)) if (mask >> b) & 1])
        yield ("all_subsets_2x2", fmt_cases(subset_cases))
        for pts in subset_cases:
            assert bit_lds_oracle(pts) == kuhn_path_cover(pts)

        coords_3 = [(e, n) for e in range(3) for n in range(3)]
        pairs = []
        for i in range(len(coords_3)):
            for j in range(i, len(coords_3)):
                pairs.append([coords_3[i], coords_3[j]])
                pairs.append([coords_3[j], coords_3[i]])
        yield ("all_pairs_3x3", fmt_cases(pairs))

        triples = []
        for i in range(len(coords_2)):
            for j in range(len(coords_2)):
                for k in range(len(coords_2)):
                    triples.append([coords_2[i], coords_2[j], coords_2[k]])
        yield ("all_ordered_triples_2x2", fmt_cases(triples))

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    for c in range(25):
        pts = [(10000 - ((i + c * 37) % 1001), 10000 - ((i * 7 + c) % 1001)) for i in range(1000)]
        max_in_cases.append(pts)
    suite.add("08_max_input", "twenty_five_max_cases", fmt_cases(max_in_cases))

    suite.add("09_max_output", "thousand_single_cases", fmt_cases([[(i % 10001, (i * 3) % 10001)] for i in range(1000)]))
    suite.add("09_max_output", "forty_max_answer_cases", fmt_cases([[(i, 1000 - i) for i in range(1000)] for _ in range(40)]))

    suite.add("10_format", "blank_lines_and_spaces", (
        "\n  3  \n  1   5 \n\n  2  4\n  3    3\n\n"
        "  2\n   0    0\n   10000   10000\n\n  0  \n"
    ), raw=True)
    suite.add("10_format", "crlf_cases", (
        "4\r\n1 4\r\n2 3\r\n3 2\r\n4 1\r\n"
        "3\r\n1 1\r\n2 2\r\n3 3\r\n0\r\n"
    ), raw=True)

    suite.add("11_state", "mixed_sizes_repeat", fmt_cases([
        [(i, 1000 - i) for i in range(1000)],
        [(0, 0)],
        [(i, i) for i in range(1000)],
        [(10000, 0)],
        [(i, 1000 - i) for i in range(1000)],
        [(i, 1000 - i) for i in range(500)],
        [(i, i) for i in range(500)],
        [(5, 5)],
    ]))

    suite.add("12_numeric", "pack_boundaries", fmt_cases([
        [(0, 0), (0, 10000), (1, 0), (1, 10000), (9999, 0), (9999, 10000), (10000, 0), (10000, 10000)],
        [(i, 10000 - i) for i in range(0, 10000, 10)],
        [(9000 + i, 10000 - i) for i in range(1000)],
        [(i, 9000 + i) for i in range(1000)],
    ]))

    long_cases = []
    for c in range(40):
        if c % 3 == 0:
            long_cases.append([(i, 1000 - i) for i in range(1000)])
        elif c % 3 == 1:
            long_cases.append([(i * 10, (i * 997) % 10001) for i in range(1000)])
        else:
            long_cases.append([((i * 13 + c) % 1000, (1000 - (i * 17 + c) % 1000)) for i in range(1000)])
    suite.add("13_long_run", "forty_full_size_mixed", fmt_cases(long_cases))

    extreme_cases = []
    for c in range(20):
        extreme_cases.append([(9000 + i, 10000 - i) for i in range(1000)])
    suite.add("14_extreme", "twenty_max_coord_antichains", fmt_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "3\n1 3\n2 2\n3 1\n0", raw=True, expected="3\n")
    suite.add("15_envelope", "leading_zeros", "00004\n00001 00004\n00002 00003\n00002 00003\n00005 00000\n00000\n", raw=True, expected="3\n")
    suite.add("15_envelope", "tabs_and_trailing_spaces", "3\t \n1\t5 \t\n2\t4   \n3\t6\t\n \t \n0\t ", raw=True, expected="2\n")
    suite.add("15_envelope", "crlf_blank_separators", "\r\n2\r\n0 10000\r\n10000 0\r\n \r\n\t\r\n1\r\n5 5\r\n\r\n0\r\n", raw=True, expected="2\n1\n")

    suite.skip(
        "16_recursion",
        "Input is a flat list of 2D coordinates (N <= 1000) with no tree or graph structure requiring recursion.",
    )

    suite.add("17_memory", "max_n_distinct_full_range", fmt_cases([
        [(i * 10, (i * 7919) % 10001) for i in range(1000)] for _ in range(15)
    ]))

    suite.skip(
        "18_precision",
        "All input coordinates (0 <= ei, ni <= 10000) and output snipe counts are exact integers with no floating point.",
    )

    suite.add("19_collision", "clustered_and_equal_keys", fmt_cases([
        [(42, 42)] * 1000,
        [(100, 100)] * 250 + [(100, 200)] * 250 + [(200, 100)] * 250 + [(200, 200)] * 250,
        [(i % 2, 1000 - i) for i in range(1000)],
        [(i, i % 2) for i in range(1000)],
        [(i % 5, (i // 5) % 5) for i in range(1000)],
    ]))

    suite.add("20_heuristic_trap", "traps_for_wrong_sorts_and_greedies", fmt_cases([
        [(1, 2), (1, 1), (2, 3)],
        [(1, 5), (1, 1), (2, 2), (2, 6)],
        [(2, 2), (1, 1), (3, 1)],
        [(1, 1), (2, 1), (3, 1)],
        [(1, 5), (1, 4), (1, 3), (1, 2), (1, 1)],
        [(1, 1), (2, 2), (3, 3), (4, 4)],
        [(3, 3), (2, 2), (1, 1), (4, 1), (1, 4)],
        [(1, 10), (2, 5), (3, 8), (4, 4), (5, 7), (6, 2), (7, 6)],
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
