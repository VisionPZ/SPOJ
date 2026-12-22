#!/usr/bin/env python3
from itertools import combinations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

ROOT = Path(__file__).resolve().parent

SAMPLE_INPUT = """3

5 3 3 5
0 1
1 2
2 3
3 4
4 0

6 3 3 6
0 1
1 2
2 3
3 4
4 5
5 0

8 3 4 7
0 1
0 2
0 3
0 4
1 2
1 3
2 3
"""

MAX_INPUT_BYTES = 2814104
MAX_OUTPUT_BYTES = 9492


def brute_clique_count(adj_masks, vertex_count, target):
    if target > vertex_count:
        return 0
    total = 0
    for chosen in combinations(range(vertex_count), target):
        ok = True
        for left_pos in range(target):
            left_node = chosen[left_pos]
            left_adj = adj_masks[left_node]
            for right_pos in range(left_pos + 1, target):
                if not ((left_adj >> chosen[right_pos]) & 1):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            total += 1
    return total


def path_indep_closed(length, size):
    if size < 0 or size > (length + 1) // 2:
        return 0
    return math.comb(length - size + 1, size)


def cycle_indep_closed(length, size):
    if size == 0:
        return 1
    if size < 0 or 2 * size > length:
        return 0
    return (length * math.comb(length - size, size)) // (length - size)


def multiply_poly(left_poly, right_poly, max_deg):
    product = [0] * (max_deg + 1)
    for left_idx, left_val in enumerate(left_poly):
        if left_val == 0:
            continue
        limit = max_deg - left_idx
        for right_idx in range(limit + 1):
            product[left_idx + right_idx] += left_val * right_poly[right_idx]
    return product


def component_mask(adj_masks, full_mask, complement):
    unseen = full_mask
    start = unseen & -unseen
    seen = start
    queue = [start.bit_length() - 1]
    unseen ^= start
    while queue:
        node = queue.pop()
        if complement:
            neighbors = unseen & ~adj_masks[node]
        else:
            neighbors = unseen & adj_masks[node]
        while neighbors:
            low_bit = neighbors & -neighbors
            nxt = low_bit.bit_length() - 1
            neighbors ^= low_bit
            unseen ^= low_bit
            seen |= low_bit
            queue.append(nxt)
    return seen


def iter_bits(mask):
    cursor = mask
    while cursor:
        low_bit = cursor & -cursor
        yield low_bit.bit_length() - 1
        cursor ^= low_bit


def oracle_backtrack(adj_masks, cand_mask, need):
    cand_count = cand_mask.bit_count()
    if cand_count < need:
        return 0
    if need == 0:
        return 1
    if need == 1:
        return cand_count
    total = 0
    rem = cand_mask
    while rem and rem.bit_count() >= need:
        low_bit = rem & -rem
        node = low_bit.bit_length() - 1
        rem ^= low_bit
        next_mask = rem & adj_masks[node]
        if next_mask.bit_count() >= need - 1:
            total += oracle_backtrack(adj_masks, next_mask, need - 1)
    return total


def oracle_poly(adj_masks, sub_mask, max_deg):
    sub_size = sub_mask.bit_count()
    if sub_size == 0 or max_deg == 0:
        poly = [0] * (max_deg + 1)
        poly[0] = 1
        return poly
    if sub_size == 1:
        poly = [0] * (max_deg + 1)
        poly[0] = 1
        poly[1] = 1
        return poly
    first_comp = component_mask(adj_masks, sub_mask, True)
    if first_comp != sub_mask:
        poly = [0] * (max_deg + 1)
        poly[0] = 1
        rem = sub_mask
        univ_count = 0
        while rem:
            part = component_mask(adj_masks, rem, True)
            rem ^= part
            part_size = part.bit_count()
            if part_size == 1:
                univ_count += 1
            else:
                part_poly = oracle_poly(adj_masks, part, max_deg)
                poly = multiply_poly(poly, part_poly, max_deg)
        if univ_count > 0:
            univ_poly = [math.comb(univ_count, deg) if deg <= univ_count else 0 for deg in range(max_deg + 1)]
            poly = multiply_poly(poly, univ_poly, max_deg)
        return poly
    first_comp = component_mask(adj_masks, sub_mask, False)
    if first_comp != sub_mask:
        poly = [0] * (max_deg + 1)
        poly[0] = 1
        rem = sub_mask
        while rem:
            part = component_mask(adj_masks, rem, False)
            rem ^= part
            part_poly = oracle_poly(adj_masks, part, max_deg)
            for deg in range(1, max_deg + 1):
                poly[deg] += part_poly[deg]
        return poly
    non_degs = []
    degs = []
    pivot = -1
    max_non_deg = -1
    for node in iter_bits(sub_mask):
        deg = (adj_masks[node] & sub_mask).bit_count()
        non_deg = sub_size - 1 - deg
        degs.append(deg)
        non_degs.append(non_deg)
        if non_deg > max_non_deg:
            max_non_deg = non_deg
            pivot = node
    max_deg_val = max(degs)
    if max_deg_val == 0:
        poly = [0] * (max_deg + 1)
        poly[0] = 1
        poly[1] = sub_size
        return poly
    if max_deg_val <= 2:
        poly = [0] * (max_deg + 1)
        poly[0] = 1
        poly[1] = sub_size
        edge_count = sum(degs) // 2
        if max_deg >= 2:
            poly[2] = edge_count
        if max_deg >= 3 and sub_size == 3 and edge_count == 3:
            poly[3] = 1
        return poly
    if max_non_deg <= 2:
        if 1 in non_degs:
            return [path_indep_closed(sub_size, deg) for deg in range(max_deg + 1)]
        return [cycle_indep_closed(sub_size, deg) for deg in range(max_deg + 1)]
    non_edge_count = (sub_size * (sub_size - 1) - sum(degs)) // 2
    if non_edge_count <= 3 * sub_size:
        without_mask = sub_mask ^ (1 << pivot)
        with_mask = sub_mask & adj_masks[pivot]
        without_poly = oracle_poly(adj_masks, without_mask, max_deg)
        with_poly = oracle_poly(adj_masks, with_mask, max_deg - 1)
        out_poly = [without_poly[0]]
        for deg in range(1, max_deg + 1):
            out_poly.append(without_poly[deg] + with_poly[deg - 1])
        return out_poly
    return [oracle_backtrack(adj_masks, sub_mask, deg) for deg in range(max_deg + 1)]


def oracle_clique_count(adj_masks, vertex_count, target):
    if target > vertex_count:
        return 0
    full_mask = (1 << vertex_count) - 1
    edge_count = sum((adj_masks[node] & full_mask).bit_count() for node in range(vertex_count)) // 2
    if edge_count < target * (target - 1) // 2:
        return 0
    if vertex_count <= 14 and target <= 6 and edge_count * 2 <= vertex_count * (vertex_count - 1):
        return brute_clique_count(adj_masks, vertex_count, target)
    if component_mask(adj_masks, full_mask, True) != full_mask:
        return oracle_poly(adj_masks, full_mask, target)[target]
    if component_mask(adj_masks, full_mask, False) != full_mask:
        return oracle_poly(adj_masks, full_mask, target)[target]
    non_edges = vertex_count * (vertex_count - 1) // 2 - edge_count
    if non_edges <= 3 * vertex_count:
        return oracle_poly(adj_masks, full_mask, target)[target]
    return oracle_backtrack(adj_masks, full_mask, target)


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    lines = []
    for case_idx in range(1, case_count + 1):
        vertex_count = int(tokens[cursor])
        blue_target = int(tokens[cursor + 1])
        red_target = int(tokens[cursor + 2])
        red_edge_count = int(tokens[cursor + 3])
        cursor += 4
        red_adj = [0] * vertex_count
        for _ in range(red_edge_count):
            x = int(tokens[cursor])
            y = int(tokens[cursor + 1])
            cursor += 2
            if x != y:
                red_adj[x] |= 1 << y
                red_adj[y] |= 1 << x
        full_mask = (1 << vertex_count) - 1
        blue_adj = [full_mask & ~red_adj[node] & ~(1 << node) for node in range(vertex_count)]
        blue_count = oracle_clique_count(blue_adj, vertex_count, blue_target)
        red_count = oracle_clique_count(red_adj, vertex_count, red_target)
        lines.append(f"Case #{case_idx}:")
        lines.append(
            f"The number of blue K({blue_target}) is {blue_count} "
            f"and the number of red K({red_target}) is {red_count}."
        )
    return "\n".join(lines) + "\n"


def format_case(vertex_count, blue_target, red_target, edges):
    header = f"{vertex_count} {blue_target} {red_target} {len(edges)}"
    if not edges:
        return header
    return header + "\n" + "\n".join(f"{x} {y}" for x, y in edges)


def format_suite_block(cases):
    parts = [str(len(cases))]
    for vertex_count, blue_target, red_target, edges in cases:
        parts.append(format_case(vertex_count, blue_target, red_target, edges))
    return "\n\n".join(parts) + "\n"


def random_graph_edges(rng, vertex_count, prob):
    edges = []
    for x in range(vertex_count):
        for y in range(x + 1, vertex_count):
            if rng.random() < prob:
                edges.append((x, y))
    return edges


def complete_edges(vertex_count):
    return [(x, y) for x in range(vertex_count) for y in range(x + 1, vertex_count)]


def split_k50_edges():
    return [(x, y) for x in range(50) for y in range(x + 1, 50)]


def verify_oracle_constants():
    expected_sample = (
        "Case #1:\n"
        "The number of blue K(3) is 0 and the number of red K(3) is 0.\n"
        "Case #2:\n"
        "The number of blue K(3) is 2 and the number of red K(3) is 0.\n"
        "Case #3:\n"
        "The number of blue K(3) is 25 and the number of red K(4) is 1.\n"
    )
    assert oracle(SAMPLE_INPUT) == expected_sample
    assert path_indep_closed(5, 3) == 1
    assert cycle_indep_closed(5, 2) == 5
    assert math.comb(99, 10) == 15579278510796


def build_suite():
    verify_oracle_constants()
    suite = Suite(
        "HS10RMSY",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_n3_empty", format_suite_block([(3, 3, 3, [])]))
    suite.add("02_tiny", "min_n3_full", format_suite_block([(3, 3, 3, [(0, 1), (1, 2), (0, 2)])]))
    suite.add("02_tiny", "min_n3_one_edge", format_suite_block([(3, 3, 3, [(0, 2)])]))
    suite.add("02_tiny", "n4_two_edges", format_suite_block([(4, 3, 3, [(0, 1), (2, 3)])]))
    suite.add("02_tiny", "n4_k3_red", format_suite_block([(4, 3, 3, [(0, 1), (1, 2), (0, 2)])]))
    suite.add("02_tiny", "n5_k4_blue", format_suite_block([(5, 4, 4, [(0, 1), (0, 2), (0, 3), (0, 4)])]))

    suite.add("03_boundary", "k3_l10_n10", format_suite_block([(10, 3, 10, complete_edges(10))]))
    suite.add("03_boundary", "k10_l10_n10_empty", format_suite_block([(10, 10, 10, [])]))
    suite.add("03_boundary", "k10_l10_n99_empty", format_suite_block([(99, 10, 10, [])]))
    suite.add("03_boundary", "k10_l10_n99_full", format_suite_block([(99, 10, 10, complete_edges(99))]))
    suite.add("03_boundary", "word_boundary_63_64", format_suite_block([(64, 3, 4, [(62, 63), (63, 0), (0, 62)])]))
    suite.add("03_boundary", "word_boundary_65_clique", format_suite_block([(65, 3, 5, [(x, y) for x in range(60, 65) for y in range(x + 1, 65)])]))
    suite.add("03_boundary", "dup_and_self_loops", format_suite_block([(6, 3, 3, [(0, 0), (1, 1), (0, 1), (1, 0), (0, 1), (1, 2), (2, 0)])]))

    suite.add("04_structured", "cycle_99", format_suite_block([(99, 10, 10, [(idx, (idx + 1) % 99) for idx in range(99)])]))
    suite.add("04_structured", "path_99", format_suite_block([(99, 10, 10, [(idx, idx + 1) for idx in range(98)])]))
    suite.add("04_structured", "matching_49", format_suite_block([(99, 10, 10, [(2 * idx, 2 * idx + 1) for idx in range(49)])]))
    suite.add("04_structured", "star_98", format_suite_block([(99, 10, 10, [(0, idx) for idx in range(1, 99)])]))
    suite.add("04_structured", "disjoint_k50_k49", format_suite_block([(99, 10, 10, [(x, y) for x in range(50) for y in range(x + 1, 50)] + [(x, y) for x in range(50, 99) for y in range(x + 1, 99)])]))
    suite.add("04_structured", "split_k50", format_suite_block([(99, 10, 10, split_k50_edges())]))
    suite.add("04_structured", "bipartite_49_50", format_suite_block([(99, 10, 10, [(x, y) for x in range(49) for y in range(49, 99)])]))
    suite.add("04_structured", "reverse_edges_n20", format_suite_block([(20, 4, 5, [(y, x) for x in range(19, -1, -1) for y in range(x - 1, -1, -1) if (x + y) % 3 == 0])]))

    rng_adv = random.Random(9001)
    all_edges_99 = complete_edges(99)
    suite.add("05_adversarial", "turan_99_10", format_suite_block([(99, 10, 10, [(x, y) for part in range(10) for x in range(part * 10, min(99, (part + 1) * 10)) for y in range(x + 1, min(99, (part + 1) * 10))])]))
    suite.add("05_adversarial", "k99_minus_80", format_suite_block([(99, 10, 10, rng_adv.sample(all_edges_99, 80))]))
    suite.add("05_adversarial", "k99_minus_120", format_suite_block([(99, 10, 10, rng_adv.sample(all_edges_99, 120))]))
    suite.add("05_adversarial", "k99_minus_150", format_suite_block([(99, 10, 10, rng_adv.sample(all_edges_99, 150))]))
    split_minus = [edge for edge in split_k50_edges() if not (edge[0] < 10 and edge[1] == edge[0] + 10)]
    suite.add("05_adversarial", "split_k50_minus_matching", format_suite_block([(99, 10, 10, split_minus)]))
    suite.add("05_adversarial", "rand_99_p55_k4_l5", format_suite_block([(99, 4, 5, random_graph_edges(rng_adv, 99, 0.55))]))
    suite.add("05_adversarial", "cycle_99_k3_l3", format_suite_block([(99, 3, 3, [(idx, (idx + 1) % 99) for idx in range(99)])]))

    for seed in range(36):
        rng = random.Random(20260000 + seed * 7919)
        cases = []
        if seed < 12:
            for _ in range(4):
                vertex_count = rng.randint(10, 22)
                blue_target = rng.randint(3, min(6, vertex_count))
                red_target = rng.randint(blue_target, min(7, vertex_count))
                prob = rng.uniform(0.35, 0.65)
                cases.append((vertex_count, blue_target, red_target, random_graph_edges(rng, vertex_count, prob)))
        elif seed < 24:
            for _ in range(3):
                vertex_count = rng.randint(25, 45)
                blue_target = rng.randint(3, 5)
                red_target = rng.randint(max(blue_target, 6), 10)
                cases.append((vertex_count, blue_target, red_target, random_graph_edges(rng, vertex_count, 0.5)))
        else:
            vertex_count = rng.randint(70, 99)
            blue_target = rng.randint(3, 4)
            red_target = rng.randint(8, 10)
            cases.append((vertex_count, blue_target, red_target, random_graph_edges(rng, vertex_count, 0.5)))
            vertex_count_two = 99
            cases.append((vertex_count_two, 9, 10, random_graph_edges(rng, vertex_count_two, 0.5)))
        suite.add("06_random", f"s{seed:02d}", format_suite_block(cases), seed=seed)

    exh_cases = []
    pairs_n4 = [(x, y) for x in range(4) for y in range(x + 1, 4)]
    for mask in range(1 << len(pairs_n4)):
        edges = [pairs_n4[bit] for bit in range(len(pairs_n4)) if (mask >> bit) & 1]
        exh_cases.append((4, 3, 3, edges))
    suite.add("07_exhaustive", "all_graphs_n4_k3_l3", format_suite_block(exh_cases))

    suite.add("08_max_input", "t100_n99_full_red", format_suite_block([(99, 10, 10, all_edges_99) for _ in range(100)]))

    suite.add("09_max_output", "t100_n99_split_k50", format_suite_block([(99, 10, 10, split_k50_edges()) for _ in range(100)]))

    spaced = "2\n\n\n   5   3   3   5  \n0   1\n\n1  2\n2 3\n3   4\n4 0\n\n\n\n6  3  3   6\n0 1\n1 2\n2 3\n3 4\n4 5\n5 0\n\n\n"
    suite.add("10_format", "extra_spaces_blank_lines", spaced, raw=True)

    state_cases = [
        (99, 10, 10, all_edges_99),
        (5, 3, 3, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
        (99, 10, 10, []),
        (6, 3, 3, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
        (99, 10, 10, split_k50_edges()),
        (8, 3, 4, [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (2, 3)]),
        (99, 3, 3, [(idx, (idx + 1) % 99) for idx in range(99)]),
    ]
    suite.add("11_state", "mixed_sizes_reset", format_suite_block(state_cases))

    suite.add("12_numeric", "max_c99_10_minus_one_edge", format_suite_block([(99, 10, 10, [(0, 1)])]))
    suite.add("12_numeric", "max_c99_10_red_and_c99_9", format_suite_block([(99, 9, 10, all_edges_99), (99, 10, 10, [(x, y) for x in range(98) for y in range(x + 1, 98)])]))
    suite.add("12_numeric", "c99_10_plus_c98_10", format_suite_block([(98, 10, 10, []), (97, 10, 10, complete_edges(97)), (96, 9, 10, [])]))

    rng_long = random.Random(77777)
    long_cases = []
    for idx in range(100):
        blue_target = 3 + (idx % 2)
        red_target = 9 + (idx % 2)
        long_cases.append((99, blue_target, red_target, random_graph_edges(rng_long, 99, 0.5)))
    suite.add("13_long_run", "t100_n99_rand_half", format_suite_block(long_cases))

    extreme_cases = []
    for idx in range(100):
        if idx % 3 == 0:
            extreme_cases.append((99, 10, 10, all_edges_99))
        elif idx % 3 == 1:
            extreme_cases.append((99, 10, 10, split_k50_edges()))
        else:
            extreme_cases.append((99, 10, 10, [(node, (node + 1) % 99) for node in range(99)]))
    suite.add("14_extreme", "t100_n99_combined", format_suite_block(extreme_cases))

    envelope = "02\r\n\r\n05\t03 03\t05 \r\n00 01\r\n01\t02\r\n02 03 \r\n03 04\r\n04 00\r\n\r\n06 03 03 06\r\n00 01\r\n01 02\r\n02 03\r\n03 04\r\n04 05\r\n05 00"
    suite.add("15_envelope", "crlf_tabs_leading_zeros_eof", envelope, expected=oracle(envelope), raw=True)

    path_long = [(idx, idx + 1) for idx in range(98)]
    suite.add("16_recursion", "n99_path_and_comp_path", format_suite_block([(99, 10, 10, path_long), (99, 3, 10, path_long)]))

    shuffled_edges = list(all_edges_99)
    random.Random(314159).shuffle(shuffled_edges)
    suite.add("17_memory", "t100_n99_shuffled_full", format_suite_block([(99, 9, 10, shuffled_edges) for _ in range(100)]))

    suite.skip(
        "18_precision",
        "Statement counts exact integer cliques bounded by C(99,10)=15579278510796 with zero floating-point or rounding arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Statement labels vertices as dense integers 0 <= x, y < n < 100 with no hashable strings or arbitrary keys.",
    )

    circulant = []
    for x in range(25):
        for step in (1, 2, 4, 8):
            y = (x + step) % 25
            if x < y:
                circulant.append((x, y))
    circulant_set = sorted(set(circulant))
    suite.add("20_heuristic_trap", "regular_circulant_25", format_suite_block([(25, 3, 4, circulant_set)]))
    petersen_edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (5, 7), (7, 9), (9, 6), (6, 8), (8, 5), (0, 5), (1, 6), (2, 7), (3, 8), (4, 9)]
    suite.add("20_heuristic_trap", "petersen_triangle_free", format_suite_block([(10, 3, 3, petersen_edges)]))

    suite.write()


if __name__ == "__main__":
    build_suite()
