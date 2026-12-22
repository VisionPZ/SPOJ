#!/usr/bin/env python3
from __future__ import annotations

import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite


def parse_rects(text: str) -> list[tuple[int, int]]:
    tokens = text.split()
    assert len(tokens) == 8, f"expected 8 tokens, got {len(tokens)}"
    vals = [int(tok) for tok in tokens]
    return [(vals[i], vals[i + 1]) for i in range(0, 8, 2)]


def can_pack_exact(rects: list[tuple[int, int]], box_w: int, box_h: int) -> bool:
    orients: list[list[tuple[int, int]]] = []
    for rw, rh in rects:
        opts = []
        if rw <= box_w and rh <= box_h:
            opts.append((rw, rh))
        if rw != rh and rh <= box_w and rw <= box_h:
            opts.append((rh, rw))
        if not opts:
            return False
        orients.append(opts)
    order = sorted(range(4), key=lambda idx: -(rects[idx][0] * rects[idx][1]))
    orients = [orients[idx] for idx in order]

    def dfs(used: int, placed: list[tuple[int, int, int, int]]) -> bool:
        if used == 15:
            return True
        xs = sorted({0} | {box[2] for box in placed})
        ys = sorted({0} | {box[3] for box in placed})
        for idx in range(4):
            if (used >> idx) & 1:
                continue
            for w, h in orients[idx]:
                for x in xs:
                    if x + w > box_w:
                        break
                    for y in ys:
                        if y + h > box_h:
                            break
                        x2 = x + w
                        y2 = y + h
                        overlap = False
                        for px, py, px2, py2 in placed:
                            if x < px2 and x2 > px and y < py2 and y2 > py:
                                overlap = True
                                break
                        if not overlap:
                            placed.append((x, y, x2, y2))
                            if dfs(used | (1 << idx), placed):
                                return True
                            placed.pop()
        return False

    return dfs(0, [])


def oracle_solve(rects: list[tuple[int, int]]) -> tuple[int, list[tuple[int, int]]]:
    sum_area = sum(w * h for w, h in rects)
    max_min = max(min(w, h) for w, h in rects)
    max_max = max(max(w, h) for w, h in rects)
    best_area = sum(max(w, h) for w, h in rects) * max_max
    solutions: set[tuple[int, int]] = set()
    p = max_min
    while p * p <= best_area:
        lo = max(p, max_max, (sum_area + p - 1) // p)
        hi = best_area // p
        if lo <= hi and can_pack_exact(rects, p, hi):
            while lo < hi:
                mid = (lo + hi) // 2
                if can_pack_exact(rects, p, mid):
                    hi = mid
                else:
                    lo = mid + 1
            area = p * lo
            if area < best_area:
                best_area = area
                solutions = {(p, lo)}
            elif area == best_area:
                solutions.add((p, lo))
        p += 1
    return best_area, sorted(solutions)


def oracle(text: str) -> str:
    area, pairs = oracle_solve(parse_rects(text))
    lines = [str(area)] + [f"{p} {q}" for p, q in pairs]
    return "\n".join(lines) + "\n"


def format_rects(rects: list[tuple[int, int]]) -> str:
    return "\n".join(f"{w} {h}" for w, h in rects) + "\n"


def sanity_check_oracle() -> None:
    assert oracle_solve([(1, 2), (2, 3), (3, 4), (4, 5)]) == (40, [(4, 10), (5, 8)])
    assert oracle_solve([(1, 1), (1, 1), (1, 1), (1, 1)]) == (4, [(1, 4), (2, 2)])
    assert oracle_solve([(50, 50), (50, 50), (50, 50), (50, 50)]) == (10000, [(50, 200), (100, 100)])
    assert oracle_solve([(9, 9), (4, 6), (7, 2), (6, 10)]) == (195, [(13, 15)])


def main() -> None:
    sanity_check_oracle()
    suite = Suite(
        "PACKRECT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=24,
        max_output_bytes=26,
    )

    suite.sample("1 2\n2 3\n3 4\n4 5\n")

    suite.add("02_tiny", "all_unit", "1 1\n1 1\n1 1\n1 1\n")
    suite.add("02_tiny", "one_domino", "1 1\n1 1\n1 1\n1 2\n")
    suite.add("02_tiny", "two_domino", "1 1\n1 1\n1 2\n2 1\n")
    suite.add("02_tiny", "all_domino", "1 2\n1 2\n1 2\n1 2\n")
    suite.add("02_tiny", "chain_1x", "1 1\n1 2\n1 3\n1 4\n")

    suite.add("03_boundary", "all_1x50", "1 50\n1 50\n1 50\n1 50\n")
    suite.add("03_boundary", "corners_1_50", "1 1\n1 50\n50 1\n50 50\n")
    suite.add("03_boundary", "near_max_squares", "49 49\n49 50\n50 49\n50 50\n")
    suite.add("03_boundary", "thin_and_max", "1 49\n2 50\n49 1\n50 2\n")
    suite.add("03_boundary", "one_below_max", "49 49\n49 49\n49 49\n49 49\n")

    suite.add("04_structured", "ascending_pairs", "10 10\n10 20\n10 30\n10 40\n")
    suite.add("04_structured", "descending_pairs", "40 10\n30 10\n20 10\n10 10\n")
    suite.add("04_structured", "all_equal_rect", "12 30\n12 30\n12 30\n12 30\n")
    suite.add("04_structured", "two_identical_pairs", "10 40\n20 20\n20 20\n40 10\n")
    suite.add("04_structured", "alternating_rot", "5 20\n20 5\n5 20\n20 5\n")
    suite.add("04_structured", "same_area_divs", "2 48\n3 32\n4 24\n6 16\n")

    suite.add("05_adversarial", "pinwheel_1", "35 28\n50 21\n30 38\n30 24\n")
    suite.add("05_adversarial", "pinwheel_2", "30 41\n24 11\n24 23\n14 43\n")
    suite.add("05_adversarial", "pinwheel_3", "47 32\n5 49\n35 50\n9 9\n")
    suite.add("05_adversarial", "pinwheel_4", "50 18\n23 42\n33 26\n44 35\n")

    def make_random(rng, per_seed: int) -> str:
        chosen = []
        for _ in range(per_seed):
            chosen = [(rng.randint(1, 50), rng.randint(1, 50)) for _ in range(4)]
        return format_rects(chosen)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        shapes = [(1, 1), (1, 2), (2, 2)]
        skip_set = {
            ((1, 1), (1, 1), (1, 1), (1, 1)),
            ((1, 1), (1, 1), (1, 1), (1, 2)),
            ((1, 2), (1, 2), (1, 2), (1, 2)),
        }
        for idx, combo in enumerate(itertools.combinations_with_replacement(shapes, 4)):
            if combo in skip_set:
                continue
            yield f"e{idx:02d}", format_rects(list(combo))

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_50_50", "50 50\n50 50\n50 50\n50 50\n")
    suite.add("08_max_input", "distinct_50_row", "49 50\n48 50\n47 50\n46 50\n")

    suite.add("09_max_output", "three_sols_49_50", "49 50\n49 50\n49 50\n49 50\n")
    suite.add("09_max_output", "three_sols_48_50", "48 50\n48 50\n48 50\n48 50\n")

    suite.add("10_format", "extra_spaces", "  1   2  \n  2   3  \n  3   4  \n  4   5  \n")
    suite.add("10_format", "blank_lines", "\n1 2\n\n2 3\n\n3 4\n\n4 5\n\n")
    suite.add("10_format", "single_line_ws", "1 2 2 3 3 4 4 5\n")

    suite.add("11_state", "sample_reversed", "4 5\n3 4\n2 3\n1 2\n")
    suite.add("11_state", "sample_rotated", "2 1\n3 2\n4 3\n5 4\n")

    suite.add("12_numeric", "prime_sides", "47 43\n41 37\n31 29\n23 19\n")
    suite.add("12_numeric", "area_10000_mix", "50 50\n50 50\n25 50\n50 25\n")
    suite.add("12_numeric", "max_ratio_mix", "1 50\n50 50\n1 50\n50 50\n")

    suite.add("13_long_run", "distinct_nonsq_1", "47 49\n43 46\n39 44\n37 41\n")
    suite.add("13_long_run", "distinct_nonsq_2", "45 50\n42 49\n40 48\n38 47\n")

    suite.add("14_extreme", "max_distinct_high", "49 50\n48 47\n46 45\n44 43\n")
    suite.add("14_extreme", "max_col_50", "50 49\n50 48\n50 47\n50 46\n")

    suite.add("15_envelope", "no_trailing_nl", "1 2\n2 3\n3 4\n4 5", raw=True, expected=oracle("1 2\n2 3\n3 4\n4 5\n"))
    suite.add("15_envelope", "leading_zeros", "01 02\n02 03\n03 04\n04 05\n")
    suite.add("15_envelope", "tabs", "1\t2\n2\t3\n3\t4\n4\t5\n")
    suite.add("15_envelope", "crlf", "1 2\r\n2 3\r\n3 4\r\n4 5\r\n", raw=True, expected=oracle("1 2\n2 3\n3 4\n4 5\n"))
    suite.add("15_envelope", "trailing_ws_blanks", "  \n1  2  \n\n2  3\t\n3   4\n4  5  ", raw=True, expected=oracle("1 2\n2 3\n3 4\n4 5\n"))

    suite.skip(
        "16_recursion",
        "The input always contains exactly four rectangles, so packing enumerates fixed permutations and rotations iteratively without recursion.",
    )
    suite.skip(
        "17_memory",
        "The statement fixes the input at four rectangles with sides from 1 to 50, requiring only constant stack memory and no dynamic tables.",
    )
    suite.skip(
        "18_precision",
        "All rectangle side lengths and enclosing areas are positive integers between 1 and 10000, so no floating-point arithmetic is used.",
    )
    suite.skip(
        "19_collision",
        "At most a handful of candidate enclosing dimensions exist per input, so deduplication uses a tiny fixed sorted array with no hash container.",
    )

    suite.add("20_heuristic_trap", "small_pinwheel_trap", "9 9\n4 6\n7 2\n6 10\n")
    suite.add("20_heuristic_trap", "medium_pinwheel_trap", "31 33\n34 11\n4 33\n6 12\n")
    suite.add("20_heuristic_trap", "large_pinwheel_trap", "43 31\n36 11\n17 34\n39 28\n")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
