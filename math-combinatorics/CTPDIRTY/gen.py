#!/usr/bin/env python3
from __future__ import annotations

import random
import sys
from collections import deque
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 25000
MAX_INPUT_BYTES = len(f"{MAX_N}\n") + MAX_N * len("100 100 100\n")
MAX_OUTPUT_BYTES = sum(len(f"Scenario #{i}: 151\n") for i in range(1, MAX_N + 1))

SAMPLE_INPUT = """4
1 0 0
2 0 0
1 1 3
2 2 2
"""


@lru_cache(None)
def literal_stack_transitions(table_dirty: int, clean_both: int, clean_one: int, dirty_both: int):
    outcomes = set()
    initial = (clean_both, clean_one, dirty_both, table_dirty, -1, table_dirty, 0, 0, 0)
    visited = {initial}
    queue = deque([initial])
    while queue:
        rem_c, rem_s, rem_d, prev_orig_top, prev_new_bot, next_td, nc, ns, nd = queue.popleft()
        if rem_c == 0 and rem_s == 0 and rem_d == 0:
            if prev_new_bot != -1 and prev_orig_top == 0:
                if prev_new_bot == 0:
                    outcomes.add((next_td, nc, ns + 1, nd))
                else:
                    outcomes.add((next_td, nc, ns, nd + 1))
            continue
        if rem_c > 0:
            if prev_new_bot == -1:
                nxt = (rem_c - 1, rem_s, rem_d, 0, table_dirty, table_dirty, 0, 0, 0)
            else:
                prev_sum = prev_new_bot + prev_orig_top
                nxt = (
                    rem_c - 1, rem_s, rem_d, 0, prev_orig_top, next_td,
                    nc + (prev_sum == 0), ns + (prev_sum == 1), nd + (prev_sum == 2),
                )
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
        if rem_s > 0:
            for orig_bot, orig_top in ((0, 1), (1, 0)):
                if prev_new_bot == -1:
                    nxt = (rem_c, rem_s - 1, rem_d, orig_top, orig_bot | table_dirty, table_dirty | orig_bot, 0, 0, 0)
                else:
                    prev_sum = prev_new_bot + (prev_orig_top | orig_bot)
                    nxt = (
                        rem_c, rem_s - 1, rem_d, orig_top, orig_bot | prev_orig_top, next_td,
                        nc + (prev_sum == 0), ns + (prev_sum == 1), nd + (prev_sum == 2),
                    )
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        if rem_d > 0:
            if prev_new_bot == -1:
                nxt = (rem_c, rem_s, rem_d - 1, 1, 1, 1, 0, 0, 0)
            else:
                prev_sum = prev_new_bot + 1
                nxt = (
                    rem_c, rem_s, rem_d - 1, 1, 1, next_td,
                    nc + (prev_sum == 0), ns + (prev_sum == 1), nd + (prev_sum == 2),
                )
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return frozenset(outcomes)


@lru_cache(None)
def literal_stack_dp(table_dirty: int, clean_both: int, clean_one: int, dirty_both: int) -> int:
    best = 0
    for nxt in literal_stack_transitions(table_dirty, clean_both, clean_one, dirty_both):
        candidate = 1 + literal_stack_dp(*nxt)
        if candidate > best:
            best = candidate
    return best


@lru_cache(None)
def graph_state_dp(table_dirty: int, clean_both: int, clean_one: int, dirty_both: int) -> int:
    if clean_both == 0 and clean_one == 0:
        return 0
    best = 0
    if table_dirty == 1:
        if clean_one % 2 == 1:
            candidate = 1 + graph_state_dp(1, clean_both, clean_one - 1, dirty_both + 1)
            if candidate > best:
                best = candidate
        if clean_both > 0:
            candidate = 1 + graph_state_dp(1, clean_both - 1, clean_one, dirty_both + 1)
            if candidate > best:
                best = candidate
        if clean_one >= 2:
            candidate = 1 + graph_state_dp(1, clean_both, clean_one - 2, dirty_both + 2)
            if candidate > best:
                best = candidate
        return best

    if clean_one == 0:
        if dirty_both == 0:
            candidate = 1 + graph_state_dp(0, clean_both - 1, 1, 0)
            if candidate > best:
                best = candidate
        else:
            candidate = 1 + graph_state_dp(1, clean_both - 1, 0, dirty_both + 1)
            if candidate > best:
                best = candidate
        return best

    if clean_one % 2 == 1:
        candidate = 1 + graph_state_dp(1, clean_both, clean_one - 1, dirty_both + 1)
        if candidate > best:
            best = candidate
        if clean_both > 0:
            candidate = 1 + graph_state_dp(0, clean_both - 1, clean_one, dirty_both + 1)
            if candidate > best:
                best = candidate
        if clean_one >= 2:
            candidate = 1 + graph_state_dp(0, clean_both, clean_one - 2, dirty_both + 2)
            if candidate > best:
                best = candidate
    else:
        candidate = 1 + graph_state_dp(0, clean_both, clean_one - 1, dirty_both + 1)
        if candidate > best:
            best = candidate
    return best


def verify_oracles() -> None:
    assert literal_stack_dp(0, 1, 0, 0) == 2
    assert literal_stack_dp(0, 2, 0, 0) == 3
    assert literal_stack_dp(0, 1, 1, 3) == 2
    assert literal_stack_dp(0, 2, 2, 2) == 4
    for total in range(6):
        for clean_both in range(total + 1):
            for clean_one in range(total - clean_both + 1):
                dirty_both = total - clean_both - clean_one
                for table_dirty in (0, 1):
                    exact = literal_stack_dp(table_dirty, clean_both, clean_one, dirty_both)
                    model = graph_state_dp(table_dirty, clean_both, clean_one, dirty_both)
                    assert exact == model, (table_dirty, clean_both, clean_one, dirty_both, exact, model)


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    scenario_count = int(tokens[0])
    out_lines = []
    pos = 1
    for scenario_num in range(1, scenario_count + 1):
        clean_both = int(tokens[pos])
        clean_one = int(tokens[pos + 1])
        dirty_both = int(tokens[pos + 2])
        pos += 3
        meals = graph_state_dp(0, clean_both, clean_one, dirty_both)
        out_lines.append(f"Scenario #{scenario_num}: {meals}\n")
    return "".join(out_lines)


def format_case(triples: list[tuple[int, int, int]]) -> str:
    lines = [str(len(triples))]
    for clean_both, clean_one, dirty_both in triples:
        lines.append(f"{clean_both} {clean_one} {dirty_both}")
    return "\n".join(lines) + "\n"


def make_random_block(rng: random.Random, per_seed: int) -> str:
    triples: list[tuple[int, int, int]] = []
    for idx in range(per_seed):
        if idx % 4 == 0:
            triples.append((rng.randint(0, 5), rng.randint(0, 5), rng.randint(0, 5)))
        elif idx % 4 == 1:
            triples.append((rng.randint(0, 100), rng.choice((0, 1, 2, 99, 100)), rng.choice((0, 1, 100))))
        else:
            triples.append((rng.randint(0, 100), rng.randint(0, 100), rng.randint(0, 100)))
    return format_case(triples)


def build_suite() -> Suite:
    verify_oracles()
    suite = Suite(
        "CTPDIRTY",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    tiny_cases = [
        ("all_zero", [(0, 0, 0)]),
        ("one_dirty", [(0, 0, 1)]),
        ("one_single", [(0, 1, 0)]),
        ("one_each", [(1, 1, 1)]),
        ("clean_and_dirty", [(1, 0, 1)]),
        ("pair_single_and_zero", [(0, 2, 0), (0, 3, 0), (0, 1, 1), (1, 1, 0)]),
    ]
    for label, triples in tiny_cases:
        suite.add("02_tiny", label, format_case(triples))

    corners = [(c, s, d) for c in (0, 100) for s in (0, 100) for d in (0, 100)]
    suite.add("03_boundary", "corners", format_case(corners))
    near_zero = [(c, s, d) for c in (0, 1, 2) for s in (0, 1, 2) for d in (0, 1, 2)]
    suite.add("03_boundary", "near_zero", format_case(near_zero))
    near_max = [(c, s, d) for c in (98, 99, 100) for s in (98, 99, 100) for d in (98, 99, 100)]
    suite.add("03_boundary", "near_max", format_case(near_max))
    edge_mix = [(c, s, d) for c in (0, 1, 99, 100) for s in (0, 1, 2, 99, 100) for d in (0, 1, 100)]
    suite.add("03_boundary", "edge_mix", format_case(edge_mix))

    suite.add("04_structured", "ascending", format_case([(i, i, i) for i in range(101)]))
    suite.add("04_structured", "descending", format_case([(i, i, i) for i in range(100, -1, -1)]))
    suite.add("04_structured", "all_equal", format_case([(50, 50, 50)] * 200))
    suite.add(
        "04_structured",
        "alternating",
        format_case([(100, 0, 0) if i % 2 == 0 else (100, 0, 1) for i in range(200)]),
    )

    suite.add(
        "05_adversarial",
        "dirty_toggle",
        format_case([(c, 0, d) for c in range(101) for d in (0, 1, 2, 100)]),
    )
    suite.add(
        "05_adversarial",
        "no_clean_both",
        format_case([(0, s, d) for s in range(101) for d in (0, 1, 50, 100)]),
    )
    suite.add(
        "05_adversarial",
        "single_parity",
        format_case([(c, s, d) for c in (0, 1, 50, 100) for s in range(101) for d in (0, 1)]),
    )
    suite.add(
        "05_adversarial",
        "zero_clean_dirty_sweep",
        format_case([(0, 0, d) for d in range(101)]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    for dirty_both in range(6):
        triples = [(c, s, dirty_both) for c in range(6) for s in range(6)]
        suite.add("07_exhaustive", f"d{dirty_both}", format_case(triples))

    suite.add("08_max_input", "max_25k", format_case([(100, 100, 100)] * MAX_N))
    suite.add(
        "09_max_output",
        "max_out_25k",
        format_case([(100, 100, 100) if i % 2 == 0 else (100, 100, 99) for i in range(MAX_N)]),
    )

    suite.add("10_format", "extra_spaces", "4\n  1   0\t0  \n2  0  0\n  1 1 3\n2\t2\t2  \n")
    suite.add("10_format", "blank_lines", "4\n\n1 0 0\n\n\n2 0 0\n\n1 1 3\n2 2 2\n\n")
    suite.add("10_format", "crlf", "4\r\n1 0 0\r\n2 0 0\r\n1 1 3\r\n2 2 2\r\n", raw=True)

    state_pattern = [(0, 0, 0), (100, 0, 0), (100, 0, 1), (0, 1, 0), (0, 100, 100), (100, 100, 100), (0, 0, 100)]
    suite.add("11_state", "repeated_blocks", format_case(state_pattern * 50))
    suite.add("11_state", "reverse_blocks", format_case(list(reversed(state_pattern)) * 50))

    numeric_max = [(100, 100, 100), (100, 99, 100), (99, 100, 100), (100, 0, 0), (100, 0, 100), (0, 100, 0)]
    suite.add("12_numeric", "max_edges", format_case(numeric_max * 200))
    suite.add("12_numeric", "parity_edges", format_case([(c, s, d) for c in (0, 50, 100) for s in (0, 1, 2, 3, 97, 98, 99, 100) for d in (0, 1, 100)]))

    long_cycle = [(c, s, d) for c in (0, 1, 50, 99, 100) for s in (0, 1, 2, 99, 100) for d in (0, 1, 100)]
    long_triples = [long_cycle[i % len(long_cycle)] for i in range(MAX_N)]
    suite.add("13_long_run", "cycle_25k", format_case(long_triples))

    extreme_cycle = [(100, 100, 100), (100, 99, 100), (100, 0, 100), (100, 0, 0), (0, 100, 100), (0, 0, 100)]
    extreme_triples = [extreme_cycle[i % len(extreme_cycle)] for i in range(MAX_N)]
    suite.add("14_extreme", "combined_25k", format_case(extreme_triples))

    env_no_nl = "005\r\n001\t000\t000\r\n  002  000 001  \r\n\r\n000 000 010\r\n010 003 000\r\n100\t099\t100"
    suite.add("15_envelope", "no_eof_nl_zeros_crlf", env_no_nl, expected=oracle(env_no_nl), raw=True)
    env_ws = "\n\t \n  0004  \n  \t 000 000 000   \n\t001\t001\t000\n\n  002 002 002 \t \n003\t000\t001"
    suite.add("15_envelope", "leading_ws_tabs_eof", env_ws, expected=oracle(env_ws), raw=True)

    suite.skip(
        "16_recursion",
        "Plate counts c, s, d are independent 0..100 triples with no graph, tree, or recursive structure in the statement.",
    )
    suite.skip(
        "17_memory",
        "Each scenario consists of three integers 0..100 with no array, string, or graph size bound that drives allocation pressure.",
    )
    suite.skip(
        "18_precision",
        "All plate counts and meal totals are exact non-negative integers with no floating-point input, rounding, or tolerance.",
    )
    suite.skip(
        "19_collision",
        "Scenarios are solved directly from three integer counts 0..100 with no string or key lookup requiring a hash container.",
    )

    traps = [
        (1, 0, 1),
        (2, 0, 1),
        (100, 0, 1),
        (100, 0, 0),
        (1, 2, 1),
        (0, 0, 100),
        (0, 2, 0),
        (0, 3, 0),
        (5, 1, 1),
        (5, 2, 100),
        (0, 1, 0),
        (1, 1, 0),
    ]
    suite.add("20_heuristic_trap", "formula_traps", format_case(traps))
    more_traps = [
        (0, 0, 1),
        (0, 1, 100),
        (1, 0, 100),
        (2, 0, 100),
        (1, 1, 100),
        (1, 2, 100),
        (10, 0, 1),
        (10, 1, 1),
        (10, 2, 1),
        (10, 3, 1),
    ]
    suite.add("20_heuristic_trap", "dirty_and_parity_traps", format_case(more_traps))

    return suite


def main() -> None:
    suite = build_suite()
    report = suite.write()
    print(f"generated {report['case_count']} cases across {len(report['classes'])} classes")


if __name__ == "__main__":
    main()
