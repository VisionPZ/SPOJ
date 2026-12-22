#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

BOB_ALLOWED_MASK = (0, 0b011, 0b110, 0b101)
MAX_CASES = 50
MAX_ROUNDS = 10000
MAX_RULES = 10000
MAX_INPUT_BYTES = 8000603
MAX_OUTPUT_BYTES = 691


def solve_case_dsu_eis(round_count, bob_choices, rules):
    parent = list(range(round_count))
    size = [1] * round_count
    diff_rules = []

    def find_root(node):
        root = node
        while parent[root] != root:
            root = parent[root]
        while parent[node] != root:
            nxt = parent[node]
            parent[node] = root
            node = nxt
        return root

    for round_a, round_b, rule_kind in rules:
        if rule_kind == 0:
            root_a = find_root(round_a)
            root_b = find_root(round_b)
            if root_a != root_b:
                if size[root_a] < size[root_b]:
                    root_a, root_b = root_b, root_a
                parent[root_b] = root_a
                size[root_a] += size[root_b]
        else:
            diff_rules.append((round_a, round_b))

    domain = [7] * round_count
    for idx in range(round_count):
        root = find_root(idx)
        domain[root] &= BOB_ALLOWED_MASK[bob_choices[idx]]
        if domain[root] == 0:
            return False

    adj = [[] for _ in range(round_count)]
    for round_a, round_b in diff_rules:
        root_a = find_root(round_a)
        root_b = find_root(round_b)
        if root_a == root_b:
            return False
        if domain[root_a] & domain[root_b]:
            adj[root_a].append(root_b)
            adj[root_b].append(root_a)

    assigned = [0] * round_count
    unit_queue = []
    roots = []
    for idx in range(round_count):
        if parent[idx] == idx:
            roots.append(idx)
            mask = domain[idx]
            if mask & (mask - 1) == 0:
                assigned[idx] = mask
                unit_queue.append(idx)

    q_head = 0
    while q_head < len(unit_queue):
        curr = unit_queue[q_head]
        q_head += 1
        curr_bit = assigned[curr]
        for nxt in adj[curr]:
            if assigned[nxt]:
                if assigned[nxt] == curr_bit:
                    return False
            else:
                rem = domain[nxt] & (~curr_bit)
                if rem == 0:
                    return False
                domain[nxt] = rem
                if rem & (rem - 1) == 0:
                    assigned[nxt] = rem
                    unit_queue.append(nxt)

    def make_side(start_node, start_bit):
        return {
            "trial": {start_node: start_bit},
            "queue": [start_node],
            "q_idx": 0,
            "edge_idx": 0,
            "failed": False,
            "done": False,
        }

    def step_side(side):
        if side["failed"] or side["done"]:
            return
        queue = side["queue"]
        while side["q_idx"] < len(queue):
            curr = queue[side["q_idx"]]
            neighbors = adj[curr]
            if side["edge_idx"] >= len(neighbors):
                side["q_idx"] += 1
                side["edge_idx"] = 0
                continue
            nxt = neighbors[side["edge_idx"]]
            side["edge_idx"] += 1
            if assigned[nxt]:
                continue
            curr_bit = side["trial"][curr]
            if nxt in side["trial"]:
                if side["trial"][nxt] == curr_bit:
                    side["failed"] = True
                return
            rem = domain[nxt] & (~curr_bit)
            if rem == 0:
                side["failed"] = True
                return
            if rem & (rem - 1) == 0:
                side["trial"][nxt] = rem
                queue.append(nxt)
            return
        side["done"] = True

    for start in roots:
        if assigned[start]:
            continue
        mask = domain[start]
        bit_a = mask & -mask
        bit_b = mask ^ bit_a
        side_a = make_side(start, bit_a)
        side_b = make_side(start, bit_b)
        while True:
            if not side_a["failed"] and not side_a["done"]:
                step_side(side_a)
                if side_a["done"]:
                    for node, bit in side_a["trial"].items():
                        assigned[node] = bit
                        domain[node] = bit
                    break
            if not side_b["failed"] and not side_b["done"]:
                step_side(side_b)
                if side_b["done"]:
                    for node, bit in side_b["trial"].items():
                        assigned[node] = bit
                        domain[node] = bit
                    break
            if side_a["failed"] and side_b["failed"]:
                return False

    return True


def solve_case_bruteforce(round_count, bob_choices, rules):
    choices = [(bob_val, (bob_val % 3) + 1) for bob_val in bob_choices]
    for mask in range(1 << round_count):
        picks = [choices[i][(mask >> i) & 1] for i in range(round_count)]
        ok = True
        for round_a, round_b, rule_kind in rules:
            if rule_kind == 0:
                if picks[round_a] != picks[round_b]:
                    ok = False
                    break
            else:
                if picks[round_a] == picks[round_b]:
                    ok = False
                    break
        if ok:
            return True
    return False


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    lines = []
    for case_idx in range(1, case_count + 1):
        round_count = int(tokens[pos])
        rule_count = int(tokens[pos + 1])
        pos += 2
        bob_choices = [int(tokens[pos + i]) for i in range(round_count)]
        pos += round_count
        rules = []
        for _ in range(rule_count):
            round_a = int(tokens[pos]) - 1
            round_b = int(tokens[pos + 1]) - 1
            rule_kind = int(tokens[pos + 2])
            pos += 3
            rules.append((round_a, round_b, rule_kind))
        ans = "yes" if solve_case_dsu_eis(round_count, bob_choices, rules) else "no"
        lines.append(f"Case #{case_idx}: {ans}")
    return "\n".join(lines) + "\n"


def format_case(round_count, bob_choices, rules):
    lines = [f"{round_count} {len(rules)}", " ".join(str(v) for v in bob_choices)]
    for round_a, round_b, rule_kind in rules:
        lines.append(f"{round_a + 1} {round_b + 1} {rule_kind}")
    return "\n".join(lines)


def format_suite_input(cases):
    return str(len(cases)) + "\n" + "\n".join(
        format_case(round_count, bob_choices, rules)
        for round_count, bob_choices, rules in cases
    )


def verify_oracle():
    assert oracle(
        "2\n3 3\n1 1 1\n1 2 1\n1 3 1\n2 3 1\n"
        "5 5\n1 2 3 2 1\n1 2 1\n1 3 1\n1 4 1\n1 5 1\n2 3 0\n"
    ) == "Case #1: no\nCase #2: yes\n"
    assert solve_case_dsu_eis(1, [1], [(0, 0, 0)]) is True
    assert solve_case_dsu_eis(1, [2], [(0, 0, 1)]) is False
    assert solve_case_dsu_eis(3, [1, 2, 3], [(0, 1, 0), (1, 2, 0)]) is False
    rng = random.Random(12345)
    for _ in range(200):
        round_count = rng.randint(1, 6)
        bob_choices = [rng.randint(1, 3) for _ in range(round_count)]
        rule_count = rng.randint(1, 10)
        rules = [
            (rng.randrange(round_count), rng.randrange(round_count), rng.randint(0, 1))
            for _ in range(rule_count)
        ]
        assert solve_case_dsu_eis(round_count, bob_choices, rules) == solve_case_bruteforce(
            round_count, bob_choices, rules
        )


def make_random_block(rng, per_seed):
    case_count = 40
    cases = []
    for idx in range(case_count):
        if idx < 10:
            round_count = rng.randint(1, 8)
            rule_count = rng.randint(1, 16)
        elif idx < 25:
            round_count = rng.randint(5, 40)
            rule_count = rng.randint(5, max(10, per_seed // 2))
        else:
            round_count = rng.randint(20, 120)
            rule_count = rng.randint(20, per_seed)
        bob_choices = [rng.randint(1, 3) for _ in range(round_count)]
        rules = [
            (rng.randrange(round_count), rng.randrange(round_count), rng.randint(0, 1))
            for _ in range(rule_count)
        ]
        cases.append((round_count, bob_choices, rules))
    return format_suite_input(cases)


def make_exhaustive_cases():
    items = []
    for bob_a in (1, 2, 3):
        for bob_b in (1, 2, 3):
            for kind in (0, 1):
                if bob_a == 1 and bob_b == 1:
                    continue
                items.append((
                    f"pair_{bob_a}_{bob_b}_{kind}",
                    format_suite_input([(2, [bob_a, bob_b], [(0, 1, kind)])]),
                ))
    cases_tri = []
    for kind1 in (0, 1):
        for kind2 in (0, 1):
            for kind3 in (0, 1):
                cases_tri.append((3, [1, 2, 3], [(0, 1, kind1), (1, 2, kind2), (0, 2, kind3)]))
    items.append(("tri_123_all_kinds", format_suite_input(cases_tri)))
    return items


def build_max_input_case():
    bob_line = " ".join("1" for _ in range(MAX_ROUNDS))
    rules_block = "\n".join(["10000 10000 0"] * MAX_RULES)
    case_block = f"{MAX_ROUNDS} {MAX_RULES}\n{bob_line}\n{rules_block}"
    return str(MAX_CASES) + "\n" + "\n".join([case_block] * MAX_CASES)


def build_long_run_case():
    cases_text = [str(MAX_CASES)]
    for case_idx in range(MAX_CASES):
        bob_vals = [(case_idx + i) % 3 + 1 for i in range(MAX_ROUNDS)]
        bob_line = " ".join(str(v) for v in bob_vals)
        lines = [f"{MAX_ROUNDS} {MAX_RULES}", bob_line]
        step = 1 + (case_idx % 7)
        for edge_idx in range(MAX_RULES):
            u = (edge_idx * step) % MAX_ROUNDS + 1
            v = (u + step) % MAX_ROUNDS + 1
            k = 1 if (edge_idx + case_idx) % 2 == 0 else 0
            lines.append(f"{u} {v} {k}")
        cases_text.append("\n".join(lines))
    return "\n".join(cases_text)


def build_extreme_case():
    cases_text = [str(MAX_CASES)]
    for case_idx in range(MAX_CASES):
        bob_vals = [1 if case_idx % 2 == 0 else ((i % 3) + 1) for i in range(MAX_ROUNDS)]
        bob_line = " ".join(str(v) for v in bob_vals)
        lines = [f"{MAX_ROUNDS} {MAX_RULES}", bob_line]
        for edge_idx in range(MAX_RULES - 1):
            u = edge_idx + 1
            v = edge_idx + 2
            lines.append(f"{u} {v} 1")
        if case_idx % 2 == 0:
            lines.append(f"{MAX_ROUNDS} 1 1")
        else:
            lines.append(f"{MAX_ROUNDS} 1 0")
        cases_text.append("\n".join(lines))
    return "\n".join(cases_text)


def build_memory_case():
    cases_text = [str(MAX_CASES)]
    for case_idx in range(MAX_CASES):
        bob_vals = [1] * MAX_ROUNDS
        bob_line = " ".join(str(v) for v in bob_vals)
        lines = [f"{MAX_ROUNDS} {MAX_RULES}", bob_line]
        for edge_idx in range(MAX_RULES):
            u = (edge_idx % (MAX_ROUNDS - 1)) + 1
            v = (u % MAX_ROUNDS) + 1
            k = 0 if case_idx % 3 == 0 else 1
            lines.append(f"{u} {v} {k}")
        cases_text.append("\n".join(lines))
    return "\n".join(cases_text)


def main():
    verify_oracle()
    suite = Suite(
        "EC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(
        "2\n3 3\n1 1 1\n1 2 1\n1 3 1\n2 3 1\n"
        "5 5\n1 2 3 2 1\n1 2 1\n1 3 1\n1 4 1\n1 5 1\n2 3 0\n"
    )

    suite.add("02_tiny", "single_same", format_suite_input([(1, [1], [(0, 0, 0)])]))
    suite.add("02_tiny", "single_diff", format_suite_input([(1, [1], [(0, 0, 1)])]))
    suite.add(
        "02_tiny",
        "two_all_same",
        format_suite_input([
            (2, [1, 1], [(0, 1, 0)]),
            (2, [1, 1], [(0, 1, 1)]),
            (2, [1, 2], [(0, 1, 0)]),
            (2, [1, 2], [(0, 1, 1)]),
            (2, [2, 1], [(0, 1, 0)]),
            (2, [2, 1], [(0, 1, 1)]),
        ]),
    )

    suite.add(
        "03_boundary",
        "self_loops_and_dup",
        format_suite_input([
            (1, [3], [(0, 0, 0), (0, 0, 0)]),
            (1, [3], [(0, 0, 0), (0, 0, 1)]),
            (2, [2, 2], [(0, 1, 0), (0, 1, 1)]),
            (2, [3, 1], [(0, 1, 0), (1, 0, 0)]),
            (2, [3, 1], [(0, 1, 0), (1, 0, 1)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "max_n_min_m",
        format_suite_input([(MAX_ROUNDS, [(i % 3) + 1 for i in range(MAX_ROUNDS)], [(0, MAX_ROUNDS - 1, 1)])]),
    )
    suite.add(
        "03_boundary",
        "min_n_max_m",
        format_suite_input([(1, [2], [(0, 0, 0)] * MAX_RULES)]),
    )

    suite.add(
        "04_structured",
        "even_odd_bipartite_cycles",
        format_suite_input([
            (6, [1] * 6, [(i, (i + 1) % 6, 1) for i in range(6)]),
            (5, [2] * 5, [(i, (i + 1) % 5, 1) for i in range(5)]),
            (6, [3] * 6, [(i, (i + 1) % 6, 0) for i in range(6)]),
            (6, [1, 2, 3, 1, 2, 3], [(i, (i + 1) % 6, 0) for i in range(6)]),
            (6, [1, 2, 3, 1, 2, 3], [(i, (i + 1) % 6, 1) for i in range(6)]),
        ]),
    )
    suite.add(
        "04_structured",
        "star_and_forced_chain",
        format_suite_input([
            (8, [1] * 8, [(0, i, 1) for i in range(1, 8)]),
            (8, [1] * 8, [(0, i, 1) for i in range(1, 8)] + [(1, 2, 1)]),
            (9, [(i % 3) + 1 for i in range(9)], [(i, i + 1, 0) for i in range(8)]),
            (6, [1, 2, 1, 2, 1, 2], [(i, i + 1, 1) for i in range(5)] + [(0, 5, 0)]),
        ]),
    )

    suite.add(
        "05_adversarial",
        "unit_conflict_after_long_chain",
        format_suite_input([
            (
                MAX_ROUNDS,
                [1] * MAX_ROUNDS,
                [(i, i + 1, 1) for i in range(MAX_ROUNDS - 2)]
                + [(0, MAX_ROUNDS - 1, 0), (MAX_ROUNDS - 2, MAX_ROUNDS - 1, 0)],
            ),
            (
                MAX_ROUNDS,
                [1] * (MAX_ROUNDS - 1) + [2],
                [(i, i + 1, 1) for i in range(MAX_ROUNDS - 2)]
                + [(0, MAX_ROUNDS - 1, 0), (MAX_ROUNDS - 2, MAX_ROUNDS - 1, 1)],
            ),
        ]),
    )
    suite.add(
        "05_adversarial",
        "two_sat_forced_both_ways",
        format_suite_input([
            (
                4,
                [1, 2, 1, 2],
                [(0, 1, 0), (2, 3, 0), (0, 2, 1)],
            ),
            (
                4,
                [1, 2, 2, 1],
                [(0, 1, 0), (2, 3, 0), (0, 3, 0), (1, 2, 1)],
            ),
            (
                6,
                [1, 2, 3, 3, 2, 1],
                [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 5, 1), (5, 0, 1), (0, 1, 0)],
            ),
        ]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "fifty_full_cases", build_max_input_case())
    suite.add(
        "09_max_output",
        "fifty_yes_cases",
        format_suite_input([(1, [1], [(0, 0, 0)]) for _ in range(MAX_CASES)]),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "2\n\n  3   3  \n 1\t1\t1 \n\n1 2 1\n1 3 1\n2 3 1\n\n\n2  1\n  1   2  \n1  2  0\n",
        raw=True,
        expected="Case #1: no\nCase #2: yes\n",
    )
    suite.add(
        "11_state",
        "alternating_yes_no_reset",
        format_suite_input(
            [
                (3, [1, 1, 1], [(0, 1, 1), (1, 2, 1), (0, 2, 1)]),
                (3, [1, 1, 1], [(0, 1, 1), (1, 2, 1)]),
                (4, [1, 2, 3, 1], [(0, 1, 0), (1, 2, 0)]),
                (4, [1, 2, 3, 1], [(0, 1, 0), (2, 3, 0)]),
                (2, [1, 1], [(0, 0, 1)]),
                (2, [1, 1], [(0, 1, 0)]),
            ] * 8
        ),
    )
    suite.add(
        "12_numeric",
        "max_index_endpoints",
        format_suite_input([
            (
                MAX_ROUNDS,
                [1] + [2] * (MAX_ROUNDS - 2) + [3],
                [(0, MAX_ROUNDS - 1, 0), (0, MAX_ROUNDS - 1, 1)],
            ),
            (
                MAX_ROUNDS,
                [1] + [2] * (MAX_ROUNDS - 2) + [1],
                [(0, MAX_ROUNDS - 1, 0), (0, MAX_ROUNDS - 1, 1)],
            ),
        ]),
    )

    suite.add("13_long_run", "fifty_max_mixed_graphs", build_long_run_case())
    suite.add("14_extreme", "fifty_max_cycles", build_extreme_case())

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n2 1\n1 1\n1 2 1\n2 1\n1 2\n1 2 0",
        raw=True,
        expected="Case #1: yes\nCase #2: yes\n",
    )
    suite.add(
        "15_envelope",
        "crlf_and_leading_zeros",
        "02\r\n03 03\r\n01 01 01\r\n01 02 01\r\n01 03 01\r\n02 03 01\r\n\r\n02\t01\r\n01\t02\r\n01\t02\t00\r\n",
        raw=True,
        expected="Case #1: no\nCase #2: yes\n",
    )

    suite.add(
        "16_recursion",
        "deep_implication_chain",
        format_suite_input([
            (
                MAX_ROUNDS,
                [1 if i % 2 == 0 else 2 for i in range(MAX_ROUNDS)],
                [(i, i + 1, 1) for i in range(MAX_ROUNDS - 1)],
            ),
            (
                MAX_ROUNDS,
                [1] * MAX_ROUNDS,
                [(i, i + 1, 0) for i in range(MAX_ROUNDS - 1)] + [(0, MAX_ROUNDS - 1, 1)],
            ),
        ]),
    )
    suite.add("17_memory", "fifty_max_allocations", build_memory_case())
    suite.skip(
        "18_precision",
        "The statement uses only integer round items 1, 2, 3 and yes/no answers with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "Round indices are dense integers 1..N stored in flat arrays with no hash tables or string keys that can collide.",
    )
    suite.add(
        "20_heuristic_trap",
        "greedy_first_choice_fails",
        format_suite_input([
            (
                5,
                [1, 1, 1, 2, 2],
                [(0, 1, 1), (1, 2, 1), (0, 3, 0), (2, 4, 0), (3, 4, 1)],
            ),
            (
                5,
                [1, 2, 2, 1, 3],
                [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 0)],
            ),
            (
                4,
                [1, 1, 2, 3],
                [(0, 2, 1), (1, 2, 1), (0, 1, 0), (2, 3, 0)],
            ),
        ]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}, seeds={report['random_seed_count']}"
    )


if __name__ == "__main__":
    main()
