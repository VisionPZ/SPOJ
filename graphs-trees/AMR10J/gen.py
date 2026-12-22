#!/usr/bin/env python3
from collections import deque
import itertools
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1_000_000_007


def count_cycle_colorings_dp(cycle_len, box_count):
    same_color = 1
    diff_color = 0
    for _ in range(1, cycle_len):
        next_same = diff_color
        next_diff = (same_color * (box_count - 1) + diff_color * (box_count - 2)) % MOD
        same_color = next_same
        diff_color = next_diff
    return (box_count * diff_color) % MOD


def oracle_case(chemical_count, box_count, conflict):
    adj = [set() for _ in range(chemical_count)]
    for i, target in enumerate(conflict):
        if i == target:
            return 0
        adj[i].add(target)
        adj[target].add(i)
    visited = [False] * chemical_count
    total_ways = 1
    for start in range(chemical_count):
        if visited[start]:
            continue
        comp = []
        queue = deque([start])
        visited[start] = True
        while queue:
            node = queue.popleft()
            comp.append(node)
            for nxt in adj[node]:
                if not visited[nxt]:
                    visited[nxt] = True
                    queue.append(nxt)
        edge_count = sum(len(adj[node]) for node in comp) // 2
        vert_count = len(comp)
        if edge_count == vert_count - 1:
            ways = (box_count * pow(box_count - 1, vert_count - 1, MOD)) % MOD
        elif edge_count == vert_count:
            degree = {node: len(adj[node]) for node in comp}
            leaves = deque(node for node in comp if degree[node] == 1)
            removed = set()
            while leaves:
                leaf = leaves.popleft()
                removed.add(leaf)
                for nxt in adj[leaf]:
                    if nxt in removed:
                        continue
                    degree[nxt] -= 1
                    if degree[nxt] == 1:
                        leaves.append(nxt)
            cycle_len = vert_count - len(removed)
            ways = (count_cycle_colorings_dp(cycle_len, box_count) * pow(box_count - 1, len(removed), MOD)) % MOD
        else:
            raise ValueError(f"unexpected component shape V={vert_count} E={edge_count}")
        total_ways = (total_ways * ways) % MOD
    return total_ways


def brute_case(chemical_count, box_count, conflict):
    total = 0
    for assign in itertools.product(range(box_count), repeat=chemical_count):
        ok = True
        for i, target in enumerate(conflict):
            if assign[i] == assign[target]:
                ok = False
                break
        if ok:
            total += 1
    return total % MOD


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0])
    pos = 1
    answers = []
    for _ in range(test_count):
        chemical_count = int(tokens[pos])
        box_count = int(tokens[pos + 1])
        pos += 2
        conflict = [int(tokens[pos + i]) for i in range(chemical_count)]
        pos += chemical_count
        answers.append(str(oracle_case(chemical_count, box_count, conflict)))
    return "\n".join(answers) + ("\n" if answers else "")


def format_cases(cases, sep="\n"):
    lines = [str(len(cases))]
    for box_count, conflict in cases:
        lines.append(f"{len(conflict)} {box_count}")
        lines.append(" ".join(str(x) for x in conflict))
    return sep.join(lines) + "\n"


def make_cycle(size, reverse=False):
    if reverse:
        return [(i - 1) % size for i in range(size)]
    return [(i + 1) % size for i in range(size)]


def make_star_tree(size):
    conflict = [0] * size
    conflict[0] = 1
    return conflict


def make_pairs(size):
    conflict = [0] * size
    i = 0
    while i + 1 < size:
        conflict[i] = i + 1
        conflict[i + 1] = i
        i += 2
    if size % 2 == 1:
        conflict[size - 1] = 0
    return conflict


def make_lollipop(size, cycle_len):
    conflict = [(i + 1) % cycle_len for i in range(cycle_len)]
    for i in range(cycle_len, size):
        conflict.append(i - 1)
    return conflict


def make_two_digit_cycle_graph(size, rng):
    high = list(range(10, size))
    conflict = [0] * size
    for i in range(10):
        conflict[i] = rng.choice(high)
    for i in range(10, size):
        choice = rng.choice(high)
        while choice == i:
            choice = rng.choice(high)
        conflict[i] = choice
    return conflict


def make_disjoint_cycles(lengths):
    conflict = []
    offset = 0
    for length in lengths:
        for i in range(length):
            conflict.append(offset + (i + 1) % length)
        offset += length
    return conflict


def make_random_conflict(size, rng):
    conflict = []
    for i in range(size):
        target = rng.randrange(size - 1)
        if target >= i:
            target += 1
        conflict.append(target)
    return conflict


def self_check():
    assert oracle_case(3, 3, [1, 2, 0]) == brute_case(3, 3, [1, 2, 0]) == 6
    assert oracle_case(4, 3, [1, 2, 0, 0]) == brute_case(4, 3, [1, 2, 0, 0]) == 12
    assert oracle_case(3, 2, [1, 2, 0]) == brute_case(3, 2, [1, 2, 0]) == 0
    assert oracle_case(4, 3, [1, 0, 3, 2]) == brute_case(4, 3, [1, 0, 3, 2]) == 36


def find_ten_digit_cases(needed):
    found = []
    rng = random.Random(9001001)
    for k in range(1000, 1, -1):
        conflict = make_cycle(100)
        if oracle_case(100, k, conflict) >= 1_000_000_000:
            found.append((k, conflict))
            if len(found) >= needed:
                return found
    for _ in range(50000):
        size = rng.randint(50, 100)
        k = rng.randint(2, 1000)
        conflict = make_random_conflict(size, rng)
        if oracle_case(size, k, conflict) >= 1_000_000_000:
            found.append((k, conflict))
            if len(found) >= needed:
                return found
    return found


def build_suite():
    self_check()
    max_input_target = 3 + 50 * (9 + 300)
    max_output_target = 50 * 11
    suite = Suite(
        "AMR10J",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    sample_text = (
        "3\n"
        "3 3\n"
        "1 2 0\n"
        "4 3\n"
        "1 2 0 0\n"
        "3 2\n"
        "1 2 0\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "min_two_k2", format_cases([(2, [1, 0])]))
    suite.add("02_tiny", "min_two_k3_k1000", format_cases([(3, [1, 0]), (1000, [1, 0])]))
    suite.add("02_tiny", "three_shapes", format_cases([
        (2, [1, 0, 0]),
        (3, [1, 0, 1]),
        (2, [1, 2, 0]),
        (4, [1, 2, 0]),
    ]))
    suite.add("02_tiny", "four_shapes", format_cases([
        (2, [1, 0, 3, 2]),
        (3, [1, 0, 3, 2]),
        (2, [1, 2, 3, 0]),
        (3, [1, 2, 3, 0]),
        (3, [1, 2, 0, 1]),
    ]))

    suite.add("03_boundary", "extremes", format_cases([
        (2, [1, 0]),
        (1000, [1, 0]),
        (2, make_cycle(100)),
        (2, make_lollipop(100, 99)),
        (1000, make_cycle(100)),
        (999, make_cycle(99)),
        (2, make_cycle(99)),
        (3, make_cycle(100)),
    ]))
    suite.add("03_boundary", "near_limits", format_cases([
        (2, make_cycle(98)),
        (1000, make_pairs(100)),
        (1000, make_pairs(99)),
        (3, make_disjoint_cycles([3] * 33) + [0]),
        (2, make_disjoint_cycles([2] * 48 + [3]) + [0]),
        (998, make_star_tree(100)),
    ]))

    suite.add("04_structured", "cycles_and_trees", format_cases([
        (7, make_cycle(100, reverse=False)),
        (7, make_cycle(100, reverse=True)),
        (7, make_star_tree(100)),
        (7, make_pairs(100)),
        (7, make_pairs(99)),
        (7, make_lollipop(100, 2)),
        (7, make_lollipop(100, 3)),
        (7, make_lollipop(100, 4)),
        (7, make_lollipop(100, 5)),
    ]))
    suite.add("04_structured", "mixed_components", format_cases([
        (5, make_disjoint_cycles([2, 3, 4, 5, 6])),
        (2, make_disjoint_cycles([2, 4, 6, 8, 10])),
        (2, make_disjoint_cycles([2, 4, 6, 8, 11])),
        (10, make_disjoint_cycles([10] * 10)),
        (10, make_disjoint_cycles([20] * 5)),
        (10, make_disjoint_cycles([25] * 4)),
    ]))

    adv_cases = []
    for length in range(2, 52):
        adv_cases.append((2 if length % 2 == 0 else 3, make_cycle(length)))
    suite.add("05_adversarial", "cycles_2_to_51", format_cases(adv_cases))

    adv_cases_two = []
    for idx in range(50):
        if idx % 5 == 0:
            adv_cases_two.append((2, make_disjoint_cycles([2] * 48 + [3]) + [0]))
        elif idx % 5 == 1:
            adv_cases_two.append((2, make_disjoint_cycles([4] * 25)))
        elif idx % 5 == 2:
            adv_cases_two.append((1000, make_disjoint_cycles([3] * 33) + [0]))
        elif idx % 5 == 3:
            adv_cases_two.append((1000, make_lollipop(100, 2)))
        else:
            adv_cases_two.append((1000, make_cycle(99) + [50]))
    suite.add("05_adversarial", "mixed_traps_50", format_cases(adv_cases_two))
    suite.add("05_adversarial", "cycles_52_to_100", format_cases([
        (2 if length % 2 == 0 else 3, make_cycle(length)) for length in range(52, 101)
    ]))
    suite.add("05_adversarial", "single_odd_cycle_k2_many", format_cases([
        (2, make_disjoint_cycles([2] * (48 - idx) + [3 + 2 * (idx % 3)]) + [0] * max(0, 100 - 2 * (48 - idx) - (3 + 2 * (idx % 3))))
        for idx in range(10)
    ]))
    suite.add("04_structured", "reverse_lollipops", format_cases([
        (6, make_lollipop(80, cycle_len)) for cycle_len in range(2, 22)
    ]))
    suite.add("03_boundary", "k2_all_even_and_odd_sizes", format_cases([
        (2, make_cycle(size)) for size in range(2, 52)
    ]))
    suite.add("02_tiny", "five_shapes", format_cases([
        (2, [1, 2, 3, 4, 0]),
        (3, [1, 2, 3, 4, 0]),
        (2, [1, 0, 3, 2, 2]),
        (3, [1, 2, 0, 4, 3]),
        (4, [1, 0, 0, 1, 2]),
    ]))
    suite.add("12_numeric", "all_k_near_1000", format_cases([
        (box_count, make_pairs(100)) for box_count in range(951, 1001)
    ]))

    def make_random_block(rng, per_seed):
        count = rng.randint(15, 50)
        cases = []
        for _ in range(count):
            size = rng.choice([2, 3, 4, 5, rng.randint(6, 100), 100])
            box_count = rng.choice([2, 3, rng.randint(2, 1000), 999, 1000])
            cases.append((box_count, make_random_conflict(size, rng)))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=30)

    n3_graphs = [
        list(seq)
        for seq in itertools.product(range(3), repeat=3)
        if all(seq[i] != i for i in range(3))
    ]
    suite.add("07_exhaustive", "n3_all_k2_k3_k4", format_cases(
        [(k, graph) for k in (2, 3, 4) for graph in n3_graphs]
    ))
    n4_graphs = [
        list(seq)
        for seq in itertools.product(range(4), repeat=4)
        if all(seq[i] != i for i in range(4))
    ]
    suite.add("07_exhaustive", "n4_all_k3_part1", format_cases([(3, g) for g in n4_graphs[:50]]))
    suite.add("07_exhaustive", "n4_all_k3_part2", format_cases([(3, g) for g in n4_graphs[50:]]))

    max_in_rng = random.Random(20261222)
    max_in_cases = [(1000, make_two_digit_cycle_graph(100, max_in_rng)) for _ in range(50)]
    suite.add("08_max_input", "t50_n100_k1000_all_2digit", format_cases(max_in_cases))

    ten_digit_cases = find_ten_digit_cases(50)
    while len(ten_digit_cases) < 50:
        size = 100
        k = 1000 - len(ten_digit_cases)
        ten_digit_cases.append((k, make_cycle(size)))
    suite.add("09_max_output", "t50_max_digits", format_cases(ten_digit_cases))

    formatted_cases = [
        (3, [1, 2, 0]),
        (3, [1, 2, 0, 0]),
        (2, [1, 2, 0]),
        (1000, [1, 0, 3, 2]),
    ]
    chunks = ["\n  4  \n\n"]
    for box_count, conflict in formatted_cases:
        chunks.append(f"  {len(conflict)}    {box_count}  \n")
        chunks.append("   " + "   ".join(str(x) for x in conflict) + "   \n\n")
    suite.add("10_format", "blank_lines_and_spaces", "".join(chunks))

    state_cases = []
    patterns = [
        (2, [1, 2, 0]),
        (1000, [1, 0]),
        (2, make_cycle(100)),
        (2, make_cycle(99)),
        (1000, make_star_tree(100)),
        (999, make_disjoint_cycles([3] * 33) + [0]),
        (3, make_pairs(99)),
        (2, [1, 0]),
        (4, make_lollipop(50, 7)),
        (5, make_lollipop(50, 8)),
    ]
    for idx in range(50):
        state_cases.append(patterns[idx % len(patterns)])
    suite.add("11_state", "alternating_50", format_cases(state_cases))

    numeric_cases = [
        (1000, make_cycle(100)),
        (999, make_cycle(100)),
        (998, make_cycle(99)),
        (1000, make_pairs(100)),
        (1000, make_disjoint_cycles([3] * 33) + [0]),
        (1000, make_star_tree(100)),
        (2, make_cycle(99)),
        (2, make_cycle(100)),
        (3, make_cycle(100)),
        (1000, make_lollipop(100, 99)),
    ] + ten_digit_cases[:5]
    suite.add("12_numeric", "mod_and_power_boundaries", format_cases(numeric_cases))

    long_rng = random.Random(77777)
    long_cases = [(1000, make_random_conflict(100, long_rng)) for _ in range(50)]
    suite.add("13_long_run", "t50_n100_k1000_varied", format_cases(long_cases))

    ext_rng = random.Random(88888)
    ext_cases = [(1000, make_two_digit_cycle_graph(100, ext_rng)) for _ in range(50)]
    suite.add("14_extreme", "t50_n100_k1000_combined_max", format_cases(ext_cases))

    env_text = (
        "003\r\n"
        "03\t003\r\n"
        "01  02\t00  \r\n"
        "004\t0003\r\n"
        "1\t2\t00\t0\r\n"
        "03 2  \r\n"
        "1 2 0"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_text, raw=True)

    rec_cases = []
    for idx in range(50):
        if idx % 2 == 0:
            rec_cases.append((1000 - idx, make_lollipop(100, 2)))
        else:
            rec_cases.append((1000 - idx, make_cycle(100)))
    suite.add("16_recursion", "deep_chains_and_100_cycles", format_cases(rec_cases))

    suite.skip(
        "17_memory",
        "Statement caps N <= 100 and T <= 50, so every legal test case fits in a few hundred bytes.",
    )
    suite.skip(
        "18_precision",
        "All answers are exact integers modulo 1000000007 with no floating-point or rounding operations.",
    )
    suite.skip(
        "19_collision",
        "Chemical IDs are dense integers in 0..N-1 with N <= 100, so direct arrays replace hash tables.",
    )

    trap_cases = [
        (2, [1, 0]),
        (3, [1, 0]),
        (2, [1, 0, 0, 0]),
        (2, [1, 2, 0]),
        (2, [1, 2, 3, 0]),
        (2, [1, 2, 3, 4, 0]),
        (2, [1, 0, 3, 2, 5, 4]),
        (2, [1, 0, 3, 4, 2]),
        (3, [1, 0, 3, 2]),
        (4, [1, 2, 0, 4, 5, 3]),
        (5, make_lollipop(10, 3)),
        (5, make_lollipop(10, 4)),
        (2, make_disjoint_cycles([2] * 48 + [3]) + [0]),
    ]
    suite.add("20_heuristic_trap", "cycle_parity_and_dedup_traps", format_cases(trap_cases))

    suite.write()


if __name__ == "__main__":
    build_suite()
