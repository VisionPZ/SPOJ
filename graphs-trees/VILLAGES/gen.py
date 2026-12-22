#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 1000
MAX_INPUT_BYTES = 7786013
MAX_OUTPUT_BYTES = 13


def comb2(value: int) -> int:
    return value * (value - 1) // 2 if value >= 2 else 0


def closed_form_complete(size: int) -> int:
    pairs = comb2(size)
    return pairs * pairs


def closed_form_minus_matching(size: int, removed: int) -> int:
    kept = size - removed
    return (
        comb2(removed) * comb2(size - 2)
        + removed * kept * comb2(size - 1)
        + comb2(kept) * comb2(size)
    )


def closed_form_minus_star(size: int, removed: int) -> int:
    return (size - 1) * comb2(size - removed) + comb2(size - 1) * comb2(size)


def closed_form_checkerboard(size: int) -> int:
    even_count = (size + 1) // 2
    odd_count = size // 2
    return closed_form_complete(even_count) + closed_form_complete(odd_count)


def brute_force_count(village_count: int, edges: list[tuple[int, int]]) -> int:
    edge_set = {(u - 1, v - 1) for u, v in edges if 1 <= u <= village_count and 1 <= v <= village_count}
    total = 0
    for u1 in range(village_count):
        for u2 in range(u1 + 1, village_count):
            common = 0
            for v in range(village_count):
                if (u1, v) in edge_set and (u2, v) in edge_set:
                    common += 1
            total += comb2(common)
    return total


def count_k22_sparse(village_count: int, right_adj: list[list[int]]) -> int:
    pair_counts = [0] * (village_count * village_count)
    for neighbors in right_adj:
        deg = len(neighbors)
        for i in range(deg):
            base = neighbors[i] * village_count
            for j in range(i + 1, deg):
                pair_counts[base + neighbors[j]] += 1
    total = 0
    for u1 in range(village_count):
        base = u1 * village_count
        for u2 in range(u1 + 1, village_count):
            common = pair_counts[base + u2]
            if common >= 2:
                total += comb2(common)
    return total


def count_k22_complement(village_count: int, right_missing: list[list[int]], left_missing_deg: list[int]) -> int:
    missing_pair_counts = [0] * (village_count * village_count)
    for missing_neighbors in right_missing:
        deg = len(missing_neighbors)
        for i in range(deg):
            base = missing_neighbors[i] * village_count
            for j in range(i + 1, deg):
                missing_pair_counts[base + missing_neighbors[j]] += 1
    total = 0
    for u1 in range(village_count):
        base = u1 * village_count
        miss1 = left_missing_deg[u1]
        for u2 in range(u1 + 1, village_count):
            common = village_count - miss1 - left_missing_deg[u2] + missing_pair_counts[base + u2]
            if common >= 2:
                total += comb2(common)
    return total


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return "0\n"
    village_count = int(tokens[0])
    ship_count = int(tokens[1])
    if village_count < 2 or ship_count < 4:
        return "0\n"

    edge_set: set[tuple[int, int]] = set()
    right_adj: list[list[int]] = [[] for _ in range(village_count)]
    pos = 2
    for _ in range(ship_count):
        u = int(tokens[pos]) - 1
        v = int(tokens[pos + 1]) - 1
        pos += 2
        if 0 <= u < village_count and 0 <= v < village_count and (u, v) not in edge_set:
            edge_set.add((u, v))
            right_adj[v].append(u)

    if len(edge_set) < 4:
        return "0\n"

    sparse_work = sum(comb2(len(adj)) for adj in right_adj)
    dense_work = sum(comb2(village_count - len(adj)) for adj in right_adj)
    if sparse_work <= dense_work:
        for adj in right_adj:
            adj.sort()
        answer = count_k22_sparse(village_count, right_adj)
    else:
        present = [set(adj) for adj in right_adj]
        left_missing_deg = [0] * village_count
        right_missing: list[list[int]] = []
        for v in range(village_count):
            miss = [u for u in range(village_count) if u not in present[v]]
            for u in miss:
                left_missing_deg[u] += 1
            right_missing.append(miss)
        answer = count_k22_complement(village_count, right_missing, left_missing_deg)
    return f"{answer}\n"


def verify_oracle() -> None:
    sample = "3 5\n1 1\n1 2\n1 3\n2 2\n2 3\n"
    assert oracle(sample) == "1\n"
    assert oracle("2 4\n1 1\n1 2\n2 1\n2 2\n") == f"{closed_form_complete(2)}\n"
    assert oracle("6 36\n" + "\n".join(f"{u} {v}" for u in range(1, 7) for v in range(1, 7))) == f"{closed_form_complete(6)}\n"
    for size in (4, 5, 6):
        all_edges = [(u, v) for u in range(1, size + 1) for v in range(1, size + 1)]
        assert brute_force_count(size, all_edges) == closed_form_complete(size)
        for rem in range(size + 1):
            edges = [(u, v) for u, v in all_edges if not (u == v and u <= rem)]
            text = f"{size} {len(edges)}\n" + "\n".join(f"{u} {v}" for u, v in edges) + "\n"
            expected = closed_form_minus_matching(size, rem)
            assert brute_force_count(size, edges) == expected
            assert oracle(text) == f"{expected}\n"
            star_edges = [(u, v) for u, v in all_edges if not (u == 1 and v <= rem)]
            star_text = f"{size} {len(star_edges)}\n" + "\n".join(f"{u} {v}" for u, v in star_edges) + "\n"
            star_expected = closed_form_minus_star(size, rem)
            assert brute_force_count(size, star_edges) == star_expected
            assert oracle(star_text) == f"{star_expected}\n"
        chk_edges = [(u, v) for u, v in all_edges if (u + v) % 2 == 0]
        assert brute_force_count(size, chk_edges) == closed_form_checkerboard(size)
    rng = random.Random(42)
    for _ in range(15):
        size = rng.randint(2, 8)
        count = rng.randint(0, size * size)
        chosen = [(rng.randint(1, size), rng.randint(1, size)) for _ in range(count)]
        text = f"{size} {len(chosen)}\n" + "\n".join(f"{u} {v}" for u, v in chosen) + "\n"
        assert oracle(text) == f"{brute_force_count(size, chosen)}\n"


def format_graph(village_count: int, edges: list[tuple[int, int]], sep: str = "\n", trailing: str = "\n") -> str:
    if not edges:
        return f"{village_count} 0{trailing}"
    body = sep.join(f"{u} {v}" for u, v in edges)
    return f"{village_count} {len(edges)}{sep}{body}{trailing}"


def build_complete_row_major(size: int) -> str:
    right_labels = [str(v) for v in range(1, size + 1)]
    chunks = [f"{size} {size * size}"]
    for u in range(1, size + 1):
        prefix = f"{u} "
        chunks.append("\n".join(prefix + r for r in right_labels))
    return "\n".join(chunks) + "\n"


def build_complete_reverse(size: int) -> str:
    right_labels = [str(v) for v in range(size, 0, -1)]
    chunks = [f"{size} {size * size}"]
    for u in range(size, 0, -1):
        prefix = f"{u} "
        chunks.append("\n".join(prefix + r for r in right_labels))
    return "\n".join(chunks) + "\n"


def build_complete_column_major(size: int, sep: str = "\n") -> str:
    left_labels = [str(u) for u in range(1, size + 1)]
    chunks = [f"{size} {size * size}"]
    for v in range(1, size + 1):
        suffix = f" {v}"
        chunks.append(sep.join(l + suffix for l in left_labels))
    return sep.join(chunks) + sep


def build_complete_striped(size: int) -> str:
    chunks = [f"{size} {size * size}"]
    for shift in range(size):
        chunks.append("\n".join(f"{u} {((u - 1 + shift) % size) + 1}" for u in range(1, size + 1)))
    return "\n".join(chunks) + "\n"


def build_complete_minus_matching(size: int, removed: int) -> str:
    chunks = [f"{size} {size * size - removed}"]
    for u in range(1, size + 1):
        if u <= removed:
            chunks.append("\n".join(f"{u} {v}" for v in range(1, size + 1) if v != u))
        else:
            chunks.append("\n".join(f"{u} {v}" for v in range(1, size + 1)))
    return "\n".join(chunks) + "\n"


def build_complete_minus_star(size: int, removed: int) -> str:
    chunks = [f"{size} {size * size - removed}"]
    if removed < size:
        chunks.append("\n".join(f"1 {v}" for v in range(removed + 1, size + 1)))
    for u in range(2, size + 1):
        chunks.append("\n".join(f"{u} {v}" for v in range(1, size + 1)))
    return "\n".join(chunks) + "\n"


def build_checkerboard(size: int) -> tuple[str, int]:
    even_right = [str(v) for v in range(2, size + 1, 2)]
    odd_right = [str(v) for v in range(1, size + 1, 2)]
    edge_count = ((size + 1) // 2) ** 2 + (size // 2) ** 2
    chunks = [f"{size} {edge_count}"]
    for u in range(1, size + 1):
        rights = odd_right if u % 2 == 1 else even_right
        prefix = f"{u} "
        chunks.append("\n".join(prefix + r for r in rights))
    return "\n".join(chunks) + "\n", closed_form_checkerboard(size)


def make_random_case(rng: random.Random, per_seed: int, seed_index: int) -> str:
    if seed_index < 16:
        size = rng.randint(15, 45)
        all_pairs = [(u, v) for u in range(1, size + 1) for v in range(1, size + 1)]
        edges = rng.sample(all_pairs, per_seed)
        return format_graph(size, edges)
    if seed_index < 24:
        size = rng.randint(10, 30)
        edges = [(rng.randint(1, size), rng.randint(1, size)) for _ in range(per_seed)]
        return format_graph(size, edges)
    size = rng.randint(25, 65)
    hot_left = rng.sample(range(1, size + 1), max(4, size // 5))
    hot_right = rng.sample(range(1, size + 1), max(4, size // 5))
    edges_set: set[tuple[int, int]] = set()
    while len(edges_set) < per_seed:
        if rng.random() < 0.7:
            edges_set.add((rng.choice(hot_left), rng.choice(hot_right)))
        else:
            edges_set.add((rng.randint(1, size), rng.randint(1, size)))
    edges = list(edges_set)
    rng.shuffle(edges)
    return format_graph(size, edges)


def main() -> None:
    verify_oracle()
    suite = Suite(
        "VILLAGES",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3 5\n1 1\n1 2\n1 3\n2 2\n2 3\n")

    suite.add("02_tiny", "n1_m0", "1 0\n")
    suite.add("02_tiny", "n1_m1", "1 1\n1 1\n")
    suite.add("02_tiny", "n3_m0", "3 0\n")
    suite.add("02_tiny", "n3_m3_matching", "3 3\n1 1\n2 2\n3 3\n")
    suite.add("02_tiny", "n3_m4_single_c4", "3 4\n1 1\n1 2\n2 1\n2 2\n")
    suite.add("02_tiny", "n3_m6_cycle", "3 6\n1 1\n1 2\n2 2\n2 3\n3 3\n3 1\n")
    suite.add("02_tiny", "n4_m4_disjoint", "4 4\n1 1\n2 2\n3 3\n4 4\n")

    suite.add("03_boundary", "n1000_m0", "1000 0\n", expected="0\n")
    suite.add("03_boundary", "n1000_m3", "1000 3\n1 1\n1 1000\n1000 1\n", expected="0\n")
    suite.add("03_boundary", "n1000_single_k22_corners", "1000 4\n1 1\n1 1000\n1000 1\n1000 1000\n", expected="1\n")
    suite.add("03_boundary", "word_boundaries_64_65", format_graph(65, [(u, v) for u in (1, 64, 65) for v in (1, 64, 65)]), expected=f"{closed_form_complete(3)}\n")
    suite.add("03_boundary", "exact_n64_full", build_complete_row_major(64), expected=f"{closed_form_complete(64)}\n")
    suite.add("03_boundary", "exact_n65_full", build_complete_row_major(65), expected=f"{closed_form_complete(65)}\n")

    suite.add("04_structured", "star_left_1000", "\n".join(["1000 1000"] + [f"1 {v}" for v in range(1, 1001)]) + "\n", expected="0\n")
    suite.add("04_structured", "star_right_1000", "\n".join(["1000 1000"] + [f"{u} 1" for u in range(1, 1001)]) + "\n", expected="0\n")
    suite.add("04_structured", "cycle_c2000", "\n".join(["1000 2000"] + [f"{u} {u}" for u in range(1, 1001)] + [f"{u} {(u % 1000) + 1}" for u in range(1, 1001)]) + "\n", expected="0\n")
    disjoint_edges = []
    for block in range(50):
        base = block * 20 + 1
        for u in range(base, base + 20):
            for v in range(base, base + 20):
                disjoint_edges.append((u, v))
    suite.add("04_structured", "fifty_k20", format_graph(1000, disjoint_edges), expected=f"{50 * closed_form_complete(20)}\n")
    suite.add("04_structured", "duplicates_only_k22", "100 16\n" + "\n".join(["1 1", "1 2", "2 1", "2 2"] * 4) + "\n", expected="1\n")
    suite.add("04_structured", "tree_double_star", format_graph(50, [(1, v) for v in range(1, 26)] + [(u, 1) for u in range(2, 51)] + [(2, v) for v in range(26, 51)]), expected="0\n")
    suite.add("04_structured", "k10_20_embedded", format_graph(40, [(u, v) for u in range(5, 15) for v in range(10, 30)]), expected=f"{comb2(10) * comb2(20)}\n")

    suite.add("05_adversarial", "k1000_minus_diag", build_complete_minus_matching(1000, 1000), expected=f"{closed_form_minus_matching(1000, 1000)}\n")
    checker_text, checker_ans = build_checkerboard(1000)
    suite.add("05_adversarial", "checkerboard_1000", checker_text, expected=f"{checker_ans}\n")
    suite.add("05_adversarial", "k600_minus_star", build_complete_minus_star(600, 600), expected=f"{closed_form_minus_star(600, 600)}\n")
    suite.add("05_adversarial", "k300_minus_half_match", build_complete_minus_matching(300, 150), expected=f"{closed_form_minus_matching(300, 150)}\n")

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        suite.add("06_random", f"s{seed:02d}", make_random_case(rng, 200, seed), seed=seed)

    for mask in range(16):
        edges = []
        for idx, pair in enumerate(((1, 1), (1, 2), (2, 1), (2, 2))):
            if (mask >> idx) & 1:
                edges.append(pair)
        suite.add("07_exhaustive", f"n2_mask{mask:02d}", format_graph(2, edges))

    suite.add("08_max_input", "k1000_row_major", build_complete_row_major(MAX_N), expected=f"{closed_form_complete(MAX_N)}\n")

    suite.add("09_max_output", "k1000_reverse", build_complete_reverse(MAX_N), expected=f"{closed_form_complete(MAX_N)}\n")

    suite.add("10_format", "blank_lines_spaces", "\n  3   5  \n\n 1\t1 \n\n1 2\n  1  3\n\n2\t2\n2 3  \n\n", expected="1\n", raw=True)
    suite.add("10_format", "crlf_small", "4 16\r\n" + "\r\n".join(f"{u} {v}" for u in range(1, 5) for v in range(1, 5)) + "\r\n", expected=f"{closed_form_complete(4)}\n", raw=True)

    suite.add("11_state", "mixed_dup_and_clean", format_graph(8, [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (1, 1), (2, 2), (3, 1), (3, 2)]))
    suite.add("11_state", "repeated_edges_k5", format_graph(5, [(u, v) for u in range(1, 6) for v in range(1, 6)] * 3), expected=f"{closed_form_complete(5)}\n")

    suite.add("12_numeric", "max_answer_k1000_single_missing", build_complete_minus_matching(1000, 1), expected=f"{closed_form_minus_matching(1000, 1)}\n")
    suite.add("12_numeric", "k500_full_above_int32", build_complete_row_major(500), expected=f"{closed_form_complete(500)}\n")
    suite.add("12_numeric", "k100_full_above_int32", build_complete_row_major(100), expected=f"{closed_form_complete(100)}\n")

    suite.add("13_long_run", "k1000_striped_order", build_complete_striped(MAX_N), expected=f"{closed_form_complete(MAX_N)}\n")

    suite.add("14_extreme", "k1000_col_major_crlf", build_complete_column_major(MAX_N, sep="\r\n"), expected=f"{closed_form_complete(MAX_N)}\n", raw=True)

    suite.add("15_envelope", "no_trailing_newline", "3 5\n1 1\n1 2\n1 3\n2 2\n2 3", expected="1\n", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs_spaces", "0003\t0005  \n01\t001\n001   02\n01\t03\n02\t02\n002 003", expected="1\n", raw=True)
    suite.add("15_envelope", "single_line_spaces", "4 9 1 1 1 2 1 3 2 1 2 2 2 3 3 1 3 2 3 3", expected=f"{closed_form_complete(3)}\n", raw=True)

    suite.skip("16_recursion", "The problem counts K2,2 subgraphs in a fixed bipartite graph with N <= 1000 and requires no DFS, tree traversal, or recursion.")
    suite.add("17_memory", "k1000_col_major", build_complete_column_major(MAX_N), expected=f"{closed_form_complete(MAX_N)}\n")
    suite.skip("18_precision", "All village counts, ship counts, and output answers are exact non-negative integers with no floating-point arithmetic or rounding.")
    suite.skip("19_collision", "The algorithm indexes a flat fixed-size bitset by village number 1..N and uses no hash table, hash map, or hash function.")
    suite.skip("20_heuristic_trap", "The problem asks for an exact count of all valid K2,2 four-village choices rather than an optimization, greedy, or heuristic choice.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, total_in={report['total_input_bytes']}B, total_out={report['total_output_bytes']}B")


if __name__ == "__main__":
    main()
