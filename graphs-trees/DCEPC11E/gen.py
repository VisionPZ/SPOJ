#!/usr/bin/env python3
from collections import deque
from itertools import permutations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def find_root(node_count, children):
    has_parent = [False] * node_count
    for left_child, right_child in children:
        if 0 <= left_child < node_count:
            has_parent[left_child] = True
        if 0 <= right_child < node_count:
            has_parent[right_child] = True
    for idx in range(node_count):
        if not has_parent[idx]:
            return idx
    return 0


def collect_paths(values, children):
    if not values:
        return {}
    root = find_root(len(values), children)
    path_to_value = {}
    stack = [(root, "")]
    while stack:
        node, path = stack.pop()
        path_to_value[path] = values[node]
        left_child, right_child = children[node]
        if 0 <= right_child < len(values):
            stack.append((right_child, path + "R"))
        if 0 <= left_child < len(values):
            stack.append((left_child, path + "L"))
    return path_to_value


def level_order_digits_and_forbidden(old_values, old_children, res_values, res_children):
    res_map = collect_paths(res_values, res_children)
    root = find_root(len(old_values), old_children)
    old_digits = []
    forbidden = []
    queue = deque([(root, "")])
    while queue:
        node, path = queue.popleft()
        old_digits.append(old_values[node])
        forbidden.append(res_map.get(path, -1))
        left_child, right_child = old_children[node]
        if 0 <= left_child < len(old_values):
            queue.append((left_child, path + "L"))
        if 0 <= right_child < len(old_values):
            queue.append((right_child, path + "R"))
    return old_digits, forbidden


def kuhn_feasible(remaining_digits, remaining_forbidden):
    slot_count = len(remaining_forbidden)
    token_count = len(remaining_digits)
    if slot_count != token_count:
        return False
    if slot_count == 0:
        return True
    match_token = [-1] * token_count

    def augment(slot, visited):
        forb = remaining_forbidden[slot]
        for token_idx in range(token_count):
            if visited[token_idx]:
                continue
            if remaining_digits[token_idx] == forb:
                continue
            visited[token_idx] = True
            if match_token[token_idx] == -1 or augment(match_token[token_idx], visited):
                match_token[token_idx] = slot
                return True
        return False

    for slot in range(slot_count):
        visited = [False] * token_count
        if not augment(slot, visited):
            return False
    return True


def build_extreme_matching(old_digits, forbidden, want_higher):
    total = len(old_digits)
    max_prefix = 0
    while max_prefix < total and old_digits[max_prefix] != forbidden[max_prefix]:
        max_prefix += 1
    for prefix_len in range(max_prefix, -1, -1):
        if prefix_len == total:
            continue
        rem_counts = [0] * 10
        for idx in range(prefix_len, total):
            rem_counts[old_digits[idx]] += 1
        step = 1 if want_higher else -1
        chosen = None
        digit = old_digits[prefix_len] + step
        while 0 <= digit <= 9:
            if digit != forbidden[prefix_len] and rem_counts[digit] > 0:
                rem_counts[digit] -= 1
                token_list = []
                for val in range(10):
                    token_list.extend([val] * rem_counts[val])
                if kuhn_feasible(token_list, forbidden[prefix_len + 1:]):
                    chosen = digit
                    break
                rem_counts[digit] += 1
            digit += step
        if chosen is None:
            continue
        result = old_digits[:prefix_len] + [chosen]
        for pos in range(prefix_len + 1, total):
            fill_digit = 0 if want_higher else 9
            while 0 <= fill_digit <= 9:
                if fill_digit != forbidden[pos] and rem_counts[fill_digit] > 0:
                    rem_counts[fill_digit] -= 1
                    token_list = []
                    for val in range(10):
                        token_list.extend([val] * rem_counts[val])
                    if kuhn_feasible(token_list, forbidden[pos + 1:]):
                        result.append(fill_digit)
                        break
                    rem_counts[fill_digit] += 1
                fill_digit += step
        return int("".join(str(x) for x in result))
    return None


def solve_single(old_values, old_children, res_values, res_children):
    old_digits, forbidden = level_order_digits_and_forbidden(
        old_values, old_children, res_values, res_children
    )
    if not kuhn_feasible(sorted(old_digits), forbidden):
        return -1
    if all(old_digits[i] != forbidden[i] for i in range(len(old_digits))):
        return 0
    old_num = int("".join(str(x) for x in old_digits))
    best = None
    higher = build_extreme_matching(old_digits, forbidden, True)
    if higher is not None:
        best = abs(higher - old_num)
    lower = build_extreme_matching(old_digits, forbidden, False)
    if lower is not None:
        diff = abs(old_num - lower)
        best = diff if best is None else min(best, diff)
    return best


def solve_bruteforce(old_values, old_children, res_values, res_children):
    old_digits, forbidden = level_order_digits_and_forbidden(
        old_values, old_children, res_values, res_children
    )
    old_num = int("".join(str(x) for x in old_digits))
    best = None
    for perm in set(permutations(old_digits)):
        if any(perm[i] == forbidden[i] for i in range(len(perm))):
            continue
        cand_num = int("".join(str(x) for x in perm))
        diff = abs(old_num - cand_num)
        if best is None or diff < best:
            best = diff
    return -1 if best is None else best


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    out = []
    for _ in range(case_count):
        old_n = int(tokens[pos])
        res_m = int(tokens[pos + 1])
        pos += 2
        old_values = [int(tokens[pos + i]) for i in range(old_n)]
        pos += old_n
        old_children = []
        for _ in range(old_n):
            old_children.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        res_values = [int(tokens[pos + i]) for i in range(res_m)]
        pos += res_m
        res_children = []
        for _ in range(res_m):
            res_children.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        out.append(str(solve_single(old_values, old_children, res_values, res_children)))
    return "\n".join(out) + "\n"


def format_case(old_values, old_children, res_values, res_children):
    lines = [f"{len(old_values)} {len(res_values)}"]
    lines.append(" ".join(str(v) for v in old_values))
    for left_child, right_child in old_children:
        lines.append(f"{left_child} {right_child}")
    if res_values:
        lines.append(" ".join(str(v) for v in res_values))
    for left_child, right_child in res_children:
        lines.append(f"{left_child} {right_child}")
    return "\n".join(lines)


def format_bundle(cases):
    return str(len(cases)) + "\n" + "\n".join(format_case(*case) for case in cases)


def complete_children(n):
    children = []
    for idx in range(n):
        left_child = 2 * idx + 1 if 2 * idx + 1 < n else -1
        right_child = 2 * idx + 2 if 2 * idx + 2 < n else -1
        children.append((left_child, right_child))
    return children


def left_chain_children(n):
    return [(idx + 1 if idx + 1 < n else -1, -1) for idx in range(n)]


def right_chain_children(n):
    return [(-1, idx + 1 if idx + 1 < n else -1) for idx in range(n)]


def permute_tree_indices(values, children, perm):
    inv = [0] * len(values)
    for new_idx, old_idx in enumerate(perm):
        inv[old_idx] = new_idx
    new_values = [0] * len(values)
    new_children = [(-1, -1)] * len(values)
    for old_idx in range(len(values)):
        new_idx = inv[old_idx]
        left_child, right_child = children[old_idx]
        new_values[new_idx] = values[old_idx]
        new_children[new_idx] = (
            inv[left_child] if left_child >= 0 else -1,
            inv[right_child] if right_child >= 0 else -1,
        )
    return new_values, new_children


def random_tree(rng, n):
    if n == 0:
        return []
    children = [[-1, -1] for _ in range(n)]
    open_slots = [(0, 0), (0, 1)]
    for node in range(1, n):
        slot_idx = rng.randrange(len(open_slots))
        parent, side = open_slots.pop(slot_idx)
        children[parent][side] = node
        open_slots.append((node, 0))
        open_slots.append((node, 1))
    return [(pair[0], pair[1]) for pair in children]


def self_check():
    sample_old = ([5, 4, 8], [(1, 2), (-1, -1), (-1, -1)])
    sample_res = ([5, 1, 8], [(1, 2), (-1, -1), (-1, -1)])
    assert solve_single(sample_old[0], sample_old[1], sample_res[0], sample_res[1]) == 63
    assert solve_bruteforce(sample_old[0], sample_old[1], sample_res[0], sample_res[1]) == 63
    assert solve_single([5], [(-1, -1)], [5], [(-1, -1)]) == -1
    assert solve_single([5], [(-1, -1)], [4], [(-1, -1)]) == 0
    assert solve_single([9, 9, 0, 0], complete_children(4), [9, 9, 0, 0], complete_children(4)) == 9801
    assert solve_bruteforce([9, 9, 0, 0], complete_children(4), [9, 9, 0, 0], complete_children(4)) == 9801
    small_cases = [
        ([5, 4, 8], complete_children(3), [5, 1, 8], complete_children(3)),
        ([1, 1, 2, 3], complete_children(4), [1, 1, 2, 3], complete_children(4)),
        ([2, 0, 1, 3, 2], complete_children(5), [2, 0, 1, 9, 2], complete_children(5)),
        ([0, 9, 0, 9, 0, 9], left_chain_children(6), [0, 9, 0, 9, 0, 9], left_chain_children(6)),
    ]
    for case in small_cases:
        assert solve_single(*case) == solve_bruteforce(*case)


def build_max_diff_case():
    old_values = [9] * 9 + [0] * 9
    old_children = complete_children(18)
    res_values = [9] * 9 + [0] * 9
    res_children = complete_children(18)
    return (old_values, old_children, res_values, res_children)


def build_max_input_tree():
    children = [(-1, -1)] * 18
    order = list(range(17, -1, -1))
    for idx in range(17):
        parent = order[idx]
        child = order[idx + 1]
        if idx % 2 == 0:
            children[parent] = (child, -1)
        else:
            children[parent] = (-1, child)
    return children


def main():
    self_check()
    suite = Suite(
        "DCEPC11E",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=13000,
        max_output_bytes=950,
    )

    sample_text = (
        "1\n"
        "3 3\n"
        "5 4 8\n"
        "1 2\n"
        "-1 -1\n"
        "-1 -1\n"
        "5 1 8\n"
        "1 2\n"
        "-1 -1\n"
        "-1 -1\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "n1_same", format_bundle([([0], [(-1, -1)], [0], [(-1, -1)])]))
    suite.add("02_tiny", "n1_diff", format_bundle([([0], [(-1, -1)], [9], [(-1, -1)])]))
    suite.add("02_tiny", "n1_m0", format_bundle([([7], [(-1, -1)], [], [])]))
    suite.add("02_tiny", "n2_left", format_bundle([
        ([1, 2], [(1, -1), (-1, -1)], [1, 2], [(1, -1), (-1, -1)]),
        ([1, 2], [(1, -1), (-1, -1)], [1, 2], [(-1, 1), (-1, -1)]),
        ([5, 5], [(1, -1), (-1, -1)], [5, 0], [(1, -1), (-1, -1)]),
        ([5, 5], [(1, -1), (-1, -1)], [0, 5], [(1, -1), (-1, -1)]),
    ]))
    suite.add("02_tiny", "n2_right", format_bundle([
        ([3, 8], [(-1, 1), (-1, -1)], [3, 1], [(-1, 1), (-1, -1)]),
        ([0, 1], [(-1, 1), (-1, -1)], [0, 1], [(-1, 1), (-1, -1)]),
    ]))

    suite.add("03_boundary", "all_zeros_and_nines", format_bundle([
        ([0] * 18, complete_children(18), [0] * 18, complete_children(18)),
        ([0] * 18, complete_children(18), [9] * 18, complete_children(18)),
        ([9] * 18, complete_children(18), [9] * 18, complete_children(18)),
        ([9] * 18, complete_children(18), [0] * 18, complete_children(18)),
        ([9] * 18, complete_children(18), [9], [(-1, -1)]),
    ]))
    suite.add("03_boundary", "disjoint_shapes", format_bundle([
        ([1, 2, 3, 4, 5, 6], left_chain_children(6), [1, 2, 3, 4, 5, 6], right_chain_children(6)),
        ([1, 2, 3, 4, 5, 6], right_chain_children(6), [1, 9, 9, 9, 9, 9], left_chain_children(6)),
        ([4] * 10 + [5] * 8, left_chain_children(18), [4] * 10 + [5] * 8, right_chain_children(18)),
    ]))
    suite.add("03_boundary", "larger_restricted_tree", format_bundle([
        ([1, 2, 3, 4], complete_children(4), [1, 2, 3, 4] + [0] * 46, complete_children(50)),
    ]))

    suite.add("04_structured", "shapes_and_orders", format_bundle([
        (list(range(10)) + list(range(8)), complete_children(18),
         list(range(10)) + list(range(8)), complete_children(18)),
        (list(range(9, -1, -1)) + list(range(7, -1, -1)), complete_children(18),
         list(range(9, -1, -1)) + list(range(7, -1, -1)), complete_children(18)),
        ([0, 1] * 9, complete_children(18), [0, 1] * 9, complete_children(18)),
        ([1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 8, 7, 6, 5, 4, 3, 2, 1], complete_children(18),
         [1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 8, 7, 6, 5, 4, 3, 2, 1], complete_children(18)),
        ([2] * 17 + [3], left_chain_children(18), [2] * 17 + [3], left_chain_children(18)),
    ]))

    non_zero_root_old = permute_tree_indices([5, 4, 8, 2, 7], complete_children(5), [3, 0, 4, 1, 2])
    non_zero_root_res = permute_tree_indices([5, 4, 9, 2, 7], complete_children(5), [4, 2, 0, 3, 1])
    suite.add("05_adversarial", "non_zero_roots_and_tight_hall", format_bundle([
        (non_zero_root_old[0], non_zero_root_old[1], non_zero_root_res[0], non_zero_root_res[1]),
        ([1, 1, 2, 3, 4, 5, 6, 7, 8, 9], complete_children(10),
         [9, 9, 9, 1, 1, 1, 1, 1, 1, 1], complete_children(10)),
        ([1] * 9 + [2] * 9, complete_children(18),
         [9] * 9 + [1] * 9, complete_children(18)),
        ([1] * 10 + [2] * 8, complete_children(18),
         [9] * 9 + [1] * 9, complete_children(18)),
        ([1, 2, 3, 4, 5, 6, 7, 8, 9] * 2, left_chain_children(18),
         [1, 2, 3, 4, 5, 6, 7, 8, 9] * 2, left_chain_children(18)),
    ]))
    suite.add("05_adversarial", "ge_vs_le_ties", format_bundle([
        ([5, 0, 9], complete_children(3), [5, 8, 8], complete_children(3)),
        ([4, 8, 2, 7], complete_children(4), [4, 1, 9, 7], complete_children(4)),
        ([3, 1, 2, 5], complete_children(4), [3, 9, 9, 5], complete_children(4)),
    ]))

    def make_random_block(rng, _per_seed):
        cases = []
        for _ in range(50):
            n = rng.randint(1, 18)
            m = rng.randint(0, 22)
            alphabet = rng.randint(2, 10)
            old_vals = [rng.randrange(alphabet) for _ in range(n)]
            old_ch = random_tree(rng, n)
            res_vals = [rng.randrange(alphabet) for _ in range(m)]
            res_ch = random_tree(rng, m)
            if rng.random() < 0.25 and n > 1:
                perm = list(range(n))
                rng.shuffle(perm)
                old_vals, old_ch = permute_tree_indices(old_vals, old_ch, perm)
            if rng.random() < 0.25 and m > 1:
                perm = list(range(m))
                rng.shuffle(perm)
                res_vals, res_ch = permute_tree_indices(res_vals, res_ch, perm)
            cases.append((old_vals, old_ch, res_vals, res_ch))
        return format_bundle(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=50)

    exhaustive_list = []
    n3_shapes = [
        [(1, 2), (-1, -1), (-1, -1)],
        [(1, -1), (2, -1), (-1, -1)],
        [(1, -1), (-1, 2), (-1, -1)],
        [(-1, 1), (2, -1), (-1, -1)],
        [(-1, 1), (-1, 2), (-1, -1)],
    ]
    for shape_idx, shape in enumerate(n3_shapes):
        batch = []
        for v0 in (0, 5, 9):
            for v1 in (0, 5):
                batch.append(([v0, v1, 9 - v0], shape, [v0, 5, 9 - v0], shape))
        exhaustive_list.append((f"n3_shape{shape_idx}", format_bundle(batch)))
    n2_batch = []
    for a in range(5):
        for b in range(5):
            n2_batch.append(([a, b], [(1, -1), (-1, -1)], [a, (b + 1) % 5], [(1, -1), (-1, -1)]))
    exhaustive_list.append(("n2_grid", format_bundle(n2_batch)))
    suite.exhaustive_cases(lambda: exhaustive_list)

    max_tree = build_max_input_tree()
    max_input_cases = []
    for case_idx in range(50):
        vals = [(case_idx + i) % 10 for i in range(18)]
        rvals = [(case_idx + i + (0 if i % 2 == 0 else 1)) % 10 for i in range(18)]
        max_input_cases.append((vals, max_tree, rvals, max_tree))
    suite.add("08_max_input", "t50_n18_m18_high_indices", format_bundle(max_input_cases))

    suite.add("09_max_output", "t50_max_18digit_diff", format_bundle([build_max_diff_case() for _ in range(50)]))

    format_text = (
        "\n  2  \n\n"
        "  3   3  \n"
        " 5   4   8 \n"
        " 1   2 \n"
        " -1  -1 \n"
        " -1  -1 \n\n"
        " 5   1   8 \n"
        " 1   2 \n"
        " -1  -1 \n"
        " -1  -1 \n\n\n"
        " 2   2 \n"
        " 4   7 \n"
        " 1  -1 \n"
        " -1 -1 \n"
        " 4   7 \n"
        " 1  -1 \n"
        " -1 -1 \n\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", format_text, raw=True)

    state_block = build_max_diff_case()
    impossible_block = ([7] * 10 + [1] * 8, complete_children(18), [7] * 9 + [2] * 9, complete_children(18))
    zero_block = ([1, 2, 3, 4], complete_children(4), [5, 6, 7, 8], complete_children(4))
    suite.add("11_state", "mixed_and_repeated", format_bundle(
        [impossible_block, state_block, zero_block, state_block, impossible_block, zero_block] * 4
    ))

    suite.add("12_numeric", "base_1e9_borrow_edges", format_bundle([
        ([1, 0, 0, 0, 0, 0, 0, 0, 0, 0], complete_children(10),
         [1, 9, 9, 9, 9, 9, 9, 9, 9, 9], complete_children(10)),
        ([2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1], complete_children(11),
         [2, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9], complete_children(11)),
        ([9, 9, 9, 9, 9, 9, 9, 9, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0], complete_children(18),
         [9, 9, 9, 9, 9, 9, 9, 9, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0], complete_children(18)),
        ([1, 0, 0, 0, 0, 0, 0, 0, 0, 9, 9, 9, 9, 9, 9, 9, 9, 9], complete_children(18),
         [1, 0, 0, 0, 0, 0, 0, 0, 0, 9, 9, 9, 9, 9, 9, 9, 9, 9], complete_children(18)),
        ([5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4], complete_children(18),
         [5, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9], complete_children(18)),
    ]))

    long_run_cases = []
    for case_idx in range(50):
        old_vals = [(case_idx + i * 3) % 10 for i in range(18)]
        res_vals = [old_vals[i] if i % 3 != 2 else (old_vals[i] + 1) % 10 for i in range(18)]
        long_run_cases.append((old_vals, complete_children(18), res_vals, complete_children(18)))
    suite.add("13_long_run", "t50_n18_tight_repeated", format_bundle(long_run_cases))

    extreme_cases = [build_max_diff_case() if i % 2 == 0 else (
        [8] * 9 + [1] * 9, max_tree, [8] * 9 + [1] * 9, max_tree
    ) for i in range(50)]
    suite.add("14_extreme", "t50_n18_max_diff_and_depth", format_bundle(extreme_cases))

    envelope_no_nl = (
        "02\n"
        "03\t03\n"
        "05\t04\t08\n"
        "01\t02\n"
        "-1\t-1\n"
        "-1\t-1\n"
        "05\t01\t08\n"
        "01\t02\n"
        "-1\t-1\n"
        "-1\t-1\n"
        "01\t01\n"
        "09\n"
        "-1\t-1\n"
        "09\n"
        "-1\t-1"
    )
    suite.add("15_envelope", "no_trailing_nl_tabs_leading_zeros", envelope_no_nl, raw=True)
    envelope_crlf = sample_text.replace("\n", "\r\n")
    suite.add("15_envelope", "crlf_sample", envelope_crlf, raw=True)

    suite.add("16_recursion", "depth_18_left_and_right_chains", format_bundle([
        (list(range(10)) + list(range(8)), left_chain_children(18),
         list(range(10)) + list(range(8)), left_chain_children(18)),
        (list(range(10)) + list(range(8)), right_chain_children(18),
         list(range(10)) + list(range(8)), right_chain_children(18)),
    ]))

    suite.add("17_memory", "large_restricted_tree_m2000", format_bundle([
        ([9] * 9 + [0] * 9, complete_children(18),
         ([9] * 9 + [0] * 9 + [1] * 2000)[:2000], complete_children(2000)),
    ]))

    suite.skip(
        "18_precision",
        "All node values are integers 0..9 and the diff formula uses exact base-10 integer arithmetic with no floating point.",
    )
    suite.skip(
        "19_collision",
        "No hash container is used; digits lie in 0..9 and tree matching uses direct child arrays and counts.",
    )

    suite.add("20_heuristic_trap", "hall_backtrack_and_direction", format_bundle([
        ([1, 2, 3], complete_children(3), [9, 9, 1], complete_children(3)),
        ([2, 2, 1], complete_children(3), [9, 2, 2], complete_children(3)),
        ([5, 1, 9], complete_children(3), [5, 9, 9], complete_children(3)),
        ([5, 9, 0], complete_children(3), [5, 0, 9], complete_children(3)),
        ([1, 1, 1, 2, 3], complete_children(5), [9, 9, 1, 1, 1], complete_children(5)),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
