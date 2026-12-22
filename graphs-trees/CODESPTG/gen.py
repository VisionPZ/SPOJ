#!/usr/bin/env python3
from __future__ import annotations

import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def turan_edges(node_count: int, part_count: int) -> int:
    quotient, remainder = divmod(node_count, part_count)
    large_missing = remainder * (quotient + 1) * quotient // 2
    small_missing = (part_count - remainder) * quotient * (quotient - 1) // 2
    return node_count * (node_count - 1) // 2 - (large_missing + small_missing)


def oracle_case(node_count: int, edge_count: int) -> int:
    max_edges = node_count * (node_count - 1) // 2
    assert 2 <= node_count <= 10000, f"invalid node_count {node_count}"
    assert 1 <= edge_count <= max_edges, f"invalid edge_count {edge_count} for n={node_count}"
    low = 2
    high = node_count
    while low < high:
        mid = (low + high) // 2
        if turan_edges(node_count, mid) >= edge_count:
            high = mid
        else:
            low = mid + 1
    return low


def verify_oracle_by_bruteforce() -> None:
    node_count = 4
    pairs = list(itertools.combinations(range(node_count), 2))
    best_by_edges: dict[int, int] = {}
    for mask in range(1 << len(pairs)):
        edge_count = mask.bit_count()
        adj = [0] * node_count
        for bit_idx, (left_node, right_node) in enumerate(pairs):
            if (mask >> bit_idx) & 1:
                adj[left_node] |= 1 << right_node
                adj[right_node] |= 1 << left_node
        max_clique = 1
        for subset in range(1, 1 << node_count):
            size = subset.bit_count()
            if size <= max_clique:
                continue
            ok = True
            for u in range(node_count):
                if (subset >> u) & 1:
                    if (adj[u] & (subset ^ (1 << u))) != (subset ^ (1 << u)):
                        ok = False
                        break
            if ok:
                max_clique = size
        prev = best_by_edges.get(edge_count)
        if prev is None or max_clique < prev:
            best_by_edges[edge_count] = max_clique
    for edge_count in range(1, node_count * (node_count - 1) // 2 + 1):
        assert oracle_case(node_count, edge_count) == best_by_edges[edge_count]


def oracle(text: str) -> str:
    tokens = text.split()
    case_count = int(tokens[0])
    out_lines: list[str] = []
    pos = 1
    for _ in range(case_count):
        node_count = int(tokens[pos])
        edge_count = int(tokens[pos + 1])
        pos += 2
        out_lines.append(str(oracle_case(node_count, edge_count)))
    return "\n".join(out_lines) + "\n"


def format_cases(pairs: list[tuple[int, int]]) -> str:
    lines = [str(len(pairs))]
    lines.extend(f"{node_count} {edge_count}" for node_count, edge_count in pairs)
    return "\n".join(lines) + "\n"


def continuous_guess(node_count: int, edge_count: int) -> int:
    denom = node_count * node_count - 2 * edge_count
    return (node_count * node_count + denom - 1) // denom


def check_known_constants() -> None:
    assert oracle_case(3, 2) == 2
    assert oracle_case(4, 6) == 4
    assert oracle_case(5, 7) == 3
    assert turan_edges(4, 2) == 4
    assert turan_edges(5, 3) == 8
    assert turan_edges(6, 3) == 12
    assert turan_edges(7, 3) == 16
    assert turan_edges(10000, 10000) == 49995000
    verify_oracle_by_bruteforce()


def main() -> None:
    check_known_constants()

    max_input_bytes = 7 + 100000 * 15
    max_output_bytes = 100000 * 6
    suite = Suite(
        "CODESPTG",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("3\n3 2\n4 6\n5 7\n")

    suite.add("02_tiny", "n2_m1", format_cases([(2, 1)]))
    suite.add("02_tiny", "n3_all", format_cases([(3, m) for m in range(1, 4)]))
    suite.add("02_tiny", "n4_all", format_cases([(4, m) for m in range(1, 7)]))
    suite.add("02_tiny", "n5_all", format_cases([(5, m) for m in range(1, 11)]))

    boundary_pairs: list[tuple[int, int]] = []
    for n in (2, 3, 4, 5, 6, 7, 10, 15, 16, 17, 100, 999, 1000, 9999, 10000):
        max_m = n * (n - 1) // 2
        boundary_pairs.append((n, 1))
        if max_m >= 2:
            boundary_pairs.append((n, max_m - 1))
        boundary_pairs.append((n, max_m))
        ks = {2, 3, max(2, n // 2 - 1), max(2, n // 2), min(n, n // 2 + 1), max(2, n - 2), max(2, n - 1)}
        for k in sorted(ks):
            if 2 <= k <= n:
                e = turan_edges(n, k)
                for delta in (-1, 0, 1):
                    m = e + delta
                    if 1 <= m <= max_m:
                        boundary_pairs.append((n, m))
    suite.add("03_boundary", "min_max_and_transitions", format_cases(boundary_pairs))

    div_pairs: list[tuple[int, int]] = []
    for n in (12, 60, 120, 9996, 9997, 9998, 9999, 10000):
        max_m = n * (n - 1) // 2
        for k in (2, 3, 4, 5, 6, 7, 10, 11, 12, n // 3, n // 2):
            if 2 <= k <= n:
                e = turan_edges(n, k)
                for delta in (-1, 0, 1):
                    m = e + delta
                    if 1 <= m <= max_m:
                        div_pairs.append((n, m))
    suite.add("03_boundary", "divisibility_edges", format_cases(div_pairs))

    suite.add("04_structured", "n_sweep_m1", format_cases([(n, 1) for n in range(2, 502)]))
    suite.add(
        "04_structured",
        "n_sweep_max",
        format_cases([(n, n * (n - 1) // 2) for n in range(2, 502)]),
    )
    half_pairs: list[tuple[int, int]] = []
    for n in range(4, 250):
        max_m = n * (n - 1) // 2
        for k in (n // 2 - 1, n // 2, n // 2 + 1):
            if 2 <= k <= n:
                e = turan_edges(n, k)
                for delta in (-1, 0, 1):
                    m = e + delta
                    if 1 <= m <= max_m:
                        half_pairs.append((n, m))
    suite.add("04_structured", "half_transition", format_cases(half_pairs))
    alt_pairs = [(2, 1) if i % 2 == 0 else (10000, 49995000) for i in range(400)]
    suite.add("04_structured", "alternating_extremes", format_cases(alt_pairs))
    suite.add(
        "04_structured",
        "descending_m_n500",
        format_cases([(500, 500 * 499 // 2 - i * 100) for i in range(1200) if 500 * 499 // 2 - i * 100 >= 1]),
    )

    adv_q_pairs: list[tuple[int, int]] = []
    for n in (997, 999, 1000, 7919, 9999, 10000):
        max_m = n * (n - 1) // 2
        for q in range(1, min(n, 400)):
            if (q * n) % 2 == 0:
                d_exact = q * n // 2
                for d in (d_exact - 1, d_exact, d_exact + 1):
                    m = max_m - d
                    if 1 <= m <= max_m:
                        adv_q_pairs.append((n, m))
            else:
                d_low = q * n // 2
                for d in (d_low, d_low + 1):
                    m = max_m - d
                    if 1 <= m <= max_m:
                        adv_q_pairs.append((n, m))
    suite.add("05_adversarial", "q_boundary_transitions", format_cases(adv_q_pairs))

    adv_turan_pairs: list[tuple[int, int]] = []
    for n in (9973, 9999, 10000):
        max_m = n * (n - 1) // 2
        k = 2
        while k <= n:
            e = turan_edges(n, k)
            for delta in (-1, 0, 1):
                m = e + delta
                if 1 <= m <= max_m:
                    adv_turan_pairs.append((n, m))
            if k < 200:
                k += 1
            elif k < 1000:
                k += 17
            else:
                k += 97
    suite.add("05_adversarial", "turan_steps_large_n", format_cases(adv_turan_pairs))

    def make_random_block(rng, per_seed: int) -> str:
        pairs: list[tuple[int, int]] = []
        for idx in range(per_seed):
            bucket = idx % 4
            if bucket == 0:
                n = rng.randint(2, 50)
                m = rng.randint(1, n * (n - 1) // 2)
            elif bucket == 1:
                n = rng.randint(2, 10000)
                m = rng.randint(1, n * (n - 1) // 2)
            elif bucket == 2:
                n = rng.randint(50, 10000)
                k = rng.randint(2, n)
                e = turan_edges(n, k)
                delta = rng.randint(-3, 3)
                m = max(1, min(n * (n - 1) // 2, e + delta))
            else:
                n = rng.randint(5000, 10000)
                max_m = n * (n - 1) // 2
                m = max(1, max_m - rng.randint(0, n * 3))
            pairs.append((n, m))
        return format_cases(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        pairs_small = [
            (n, m) for n in range(2, 41) for m in range(1, n * (n - 1) // 2 + 1)
        ]
        yield ("all_n2_to_n40", format_cases(pairs_small))
        pairs_mid = [
            (n, m) for n in range(41, 51) for m in range(1, n * (n - 1) // 2 + 1)
        ]
        yield ("all_n41_to_n50", format_cases(pairs_mid))

    suite.exhaustive_cases(make_exhaustive)

    max_in_lines = ["100000"]
    for i in range(100000):
        m = 10000000 + (i * 399) % 39995001
        max_in_lines.append(f"10000 {m}")
    suite.add("08_max_input", "max_t_eight_digit_m", "\n".join(max_in_lines) + "\n")

    max_out_lines = ["100000"]
    for i in range(99999):
        max_out_lines.append("10000 49995000")
    max_out_lines.append("10000 49994999")
    suite.add("09_max_output", "max_t_max_clique_10000", "\n".join(max_out_lines) + "\n")

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  3  \n\n   3    2   \n\n4  6\n   5   7\n\n",
        raw=True,
        expected="2\n4\n3\n",
    )
    suite.add(
        "10_format",
        "crlf_sample",
        "3\r\n3 2\r\n4 6\r\n5 7\r\n",
        raw=True,
        expected="2\n4\n3\n",
    )

    state_block = [(2, 1), (10000, 49995000), (5, 7), (10000, 1), (100, 4925), (4, 6), (9999, 49985001)]
    suite.add("11_state", "repeated_mixed_blocks", format_cases(state_block * 60))
    suite.add("11_state", "max_then_min_alternation", format_cases([(10000, 49995000), (2, 1)] * 100))

    numeric_pairs: list[tuple[int, int]] = []
    for root in range(2, 101):
        n = root * root
        max_m = n * (n - 1) // 2
        for k in (root - 1, root, root + 1, root * root - 1, root * root):
            if 2 <= k <= n:
                e = turan_edges(n, k)
                for delta in (-1, 0, 1):
                    m = e + delta
                    if 1 <= m <= max_m:
                        numeric_pairs.append((n, m))
    for n in (9973, 9998, 9999, 10000):
        max_m = n * (n - 1) // 2
        for m in (1, 2, n - 1, n, n + 1, max_m // 2, max_m // 2 + 1, max_m - n, max_m - 1, max_m):
            numeric_pairs.append((n, m))
    suite.add("12_numeric", "squares_and_large_products", format_cases(numeric_pairs))

    long_run_pairs: list[tuple[int, int]] = []
    for i in range(100000):
        n = 2 + (i * 97) % 9999
        max_m = n * (n - 1) // 2
        mode = i % 5
        if mode == 0:
            m = 1 + (i * 1000033) % max_m
        elif mode == 1:
            k = 2 + (i * 31) % (n - 1)
            m = max(1, min(max_m, turan_edges(n, k) + (i % 3) - 1))
        elif mode == 2:
            m = max(1, max_m - (i % (n * 2 + 1)))
        elif mode == 3:
            m = max(1, min(max_m, max_m // 2 + (i % 101) - 50))
        else:
            m = max_m - (i % 7) if max_m > 7 else max_m
        long_run_pairs.append((n, m))
    suite.add("13_long_run", "max_t_mixed_all_regimes", format_cases(long_run_pairs))

    extreme_pairs: list[tuple[int, int]] = []
    n = 10000
    max_m = n * (n - 1) // 2
    for i in range(100000):
        if i < 20000:
            m = max_m - i
        elif i < 40000:
            m = 1 + i
        elif i < 70000:
            k = 2 + (i % (n - 1))
            m = max(1, min(max_m, turan_edges(n, k)))
        else:
            m = max(1, min(max_m, max_m - (i % 9999) * 5))
        extreme_pairs.append((n, m))
    suite.add("14_extreme", "max_t_max_n_combined", format_cases(extreme_pairs))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n3 2\n4 6\n5 7",
        raw=True,
        expected="2\n4\n3\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "0003\n0003 0002\n0004 0006\n0005 0007\n",
    )
    suite.add(
        "15_envelope",
        "tabs_crlf_trailing_spaces",
        "\t 3 \t\r\n  \t \r\n003\t002  \r\n4   6\t\r\n\t5\t7   ",
        raw=True,
        expected="2\n4\n3\n",
    )

    suite.skip(
        "16_recursion",
        "Each query evaluates a closed-form Turan theorem bound on integers N and M without trees, graphs, or recursive calls.",
    )
    suite.skip(
        "17_memory",
        "The statement gives T <= 100000 independent N and M queries solved in constant memory without storing any graph or table.",
    )
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers computed with integer division only, with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "The problem has no keys, strings, or hash containers; each test case evaluates an arithmetic formula on two integers N and M.",
    )

    trap_pairs: list[tuple[int, int]] = []
    for n in (10, 50, 100, 500, 1000, 10000):
        max_m = n * (n - 1) // 2
        for frac_num, frac_den in ((1, 2), (3, 5), (2, 3), (3, 4), (4, 5), (9, 10)):
            k = max(2, min(n, (n * frac_num) // frac_den))
            e = turan_edges(n, k)
            if 1 <= e <= max_m:
                guess = continuous_guess(n, e)
                ans = oracle_case(n, e)
                if guess != ans:
                    trap_pairs.append((n, e))
                if e + 1 <= max_m:
                    trap_pairs.append((n, e + 1))
    assert any(continuous_guess(n, m) != oracle_case(n, m) for n, m in trap_pairs)
    suite.add("20_heuristic_trap", "continuous_turan_bound_fails", format_cases(trap_pairs))

    suite.write()
    print(f"generated {len(suite.cases)} cases")


if __name__ == "__main__":
    main()
