#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def build_grundy_table(max_sides):
    table = [0] * (max_sides + 1)
    for sides in range(3, max_sides + 1):
        split_sum = sides + 2
        reachable = set()
        for first_sides in range(3, split_sum // 2 + 1):
            second_sides = split_sum - first_sides
            if math.gcd(first_sides, second_sides) == 1:
                reachable.add(table[first_sides] ^ table[second_sides])
        mex_value = 0
        while mex_value in reachable:
            mex_value += 1
        table[sides] = mex_value
    return table


GRUNDY_TABLE = build_grundy_table(1000)
assert GRUNDY_TABLE[3] == 0
assert GRUNDY_TABLE[5] == 1
assert GRUNDY_TABLE[9] == 2
assert GRUNDY_TABLE[12] == 0


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    values = [int(token) for token in tokens]
    case_count = values[0]
    cursor = 1
    lines = []
    for _ in range(case_count):
        polygon_count = values[cursor]
        cursor += 1
        nim_sum = 0
        for _ in range(polygon_count):
            nim_sum ^= GRUNDY_TABLE[values[cursor]]
            cursor += 1
        lines.append("Aang" if nim_sum != 0 else "Korra")
    return "\n".join(lines) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for polygons in cases:
        lines.append(f"{len(polygons)} " + " ".join(str(sides) for sides in polygons))
    return "\n".join(lines) + "\n"


def main():
    suite = Suite(
        "SPWORLD",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=558,
        max_output_bytes=90,
    )

    suite.sample("2\n3 5 6 7\n2 6 7\n")

    suite.add("02_tiny", "single_triangle", format_cases([[3]]))
    suite.add("02_tiny", "single_square", format_cases([[4]]))
    suite.add("02_tiny", "single_pentagon", format_cases([[5]]))
    suite.add("02_tiny", "pair_triangles", format_cases([[3, 3]]))
    suite.add("02_tiny", "empty_polygons_zero", "1\n0\n")

    suite.add("03_boundary", "small_values_each", format_cases([[sides] for sides in range(3, 18)]))
    suite.add("03_boundary", "max_value_single", format_cases([[1000]]))
    suite.add("03_boundary", "max_n_min_sides", format_cases([[3] * 7]))
    suite.add("03_boundary", "max_n_near_max_sides", format_cases([[997, 998, 999, 1000, 996, 995, 994]]))
    suite.add("03_boundary", "threshold_11_12_13", format_cases([[11], [12], [13], [11, 12], [12, 13], [11, 13], [11, 12, 13]]))

    suite.add("04_structured", "all_equal_fives", format_cases([[5] * count for count in range(1, 8)]))
    suite.add("04_structured", "all_equal_nines", format_cases([[9] * count for count in range(1, 8)]))
    suite.add("04_structured", "ascending_runs", format_cases([list(range(start, start + 7)) for start in range(3, 18)]))
    suite.add("04_structured", "descending_runs", format_cases([list(range(start + 6, start - 1, -1)) for start in range(3, 18)]))
    suite.add("04_structured", "alternating_winners", format_cases([[5], [6], [8], [7], [9], [10], [11], [12], [14], [13], [15], [16], [17], [19], [18]]))
    suite.add("04_structured", "multiples_of_three", format_cases([[3 * factor] for factor in range(1, 16)]))

    suite.add("05_adversarial", "exception_cluster", format_cases([
        [3, 6, 12],
        [3, 6, 12, 9],
        [3, 6, 12, 15],
        [3, 6, 12, 5, 9],
        [12, 12, 12, 12, 12, 12, 12],
        [6, 12, 18],
        [3, 9, 12, 15, 18],
    ]))
    suite.add("05_adversarial", "xor_cancellation_3", format_cases([
        [5, 9, 13],
        [5, 9, 14],
        [5, 9, 15],
        [8, 15, 11, 18],
        [5, 8, 9, 15, 11, 18, 14],
    ]))
    suite.add("05_adversarial", "large_multiples_of_three", format_cases([
        [990, 993, 996, 999],
        [981, 984, 987, 990, 993, 996, 999],
        [999, 999],
        [999, 999, 999],
        [999, 996, 993, 12, 6, 3],
    ]))
    suite.add("05_adversarial", "single_flip_from_zero", format_cases([
        [1000, 1000, 1000, 1000, 1000, 1000, 1000],
        [1000, 1000, 1000, 1000, 1000, 1000, 999],
        [1000, 1000, 1000, 1000, 1000, 1000, 998],
        [1000, 1000, 1000, 1000, 1000, 1000, 12],
        [999, 999, 998, 998, 997, 997, 12],
    ]))

    def make_random_block(rng, per_seed):
        draws = [rng.randint(3, 1000) for _ in range(per_seed)]
        seed_bucket = draws[0] % 4
        case_count = 15
        cases = []
        cursor = 0
        for _ in range(case_count):
            polygon_count = rng.randint(1, 7)
            polygons = []
            for _ in range(polygon_count):
                if seed_bucket == 0:
                    polygons.append(rng.randint(3, 20))
                elif seed_bucket == 1:
                    polygons.append(rng.choice([3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 997, 998, 999, 1000]))
                else:
                    polygons.append(draws[cursor % len(draws)])
                    cursor += 1
            cases.append(polygons)
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        all_pairs = []
        for first_sides in range(3, 14):
            for second_sides in range(first_sides, 14):
                all_pairs.append([first_sides, second_sides])
        chunk_size = 15
        chunk_index = 0
        for start in range(0, len(all_pairs), chunk_size):
            yield f"pairs_{chunk_index:02d}", format_cases(all_pairs[start:start + chunk_size])
            chunk_index += 1
        triples = []
        for first_sides in (3, 6, 9, 12):
            for second_sides in (5, 7, 11):
                triples.append([first_sides, second_sides, first_sides + 2])
        yield "triples_exceptions", format_cases(triples[:15])

    suite.exhaustive_cases(make_exhaustive)

    near_max_cases = [[1000] * 7 for _ in range(14)] + [[1000] * 6 + [999]]
    suite.add("08_max_input", "near_max_557b", format_cases(near_max_cases))
    alt_max_cases = [[1000, 999, 998, 997, 996, 995, 994] for _ in range(15)]
    suite.add("08_max_input", "max_distinct_high", format_cases(alt_max_cases))

    suite.add("09_max_output", "all_korra_90b", format_cases([[1000] * 7 for _ in range(15)]))
    suite.add("09_max_output", "all_korra_mixed_90b", format_cases([[1000, 997, 994, 991, 988, 985, 982] for _ in range(15)]))

    suite.add("10_format", "blank_lines", "3\n\n3 5 6 7\n\n2 6 7\n\n1 12\n")
    suite.add("10_format", "extra_spaces", "  2  \n   3   5   6   7   \n  2    6    7  \n")
    suite.add("10_format", "split_across_lines", "2\n3\n5\n6\n7\n2\n6\n7\n")

    suite.add("11_state", "repeated_identical", format_cases([[5, 6, 7] for _ in range(15)]))
    suite.add("11_state", "mixed_sizes_sequence", format_cases([[3 + (idx % 12)] * ((idx % 7) + 1) for idx in range(15)]))
    suite.add("11_state", "alternating_state_reset", format_cases([[9] if idx % 2 == 0 else [12] for idx in range(15)]))

    suite.add("12_numeric", "residue_classes_high", format_cases([
        [994, 997, 1000],
        [995, 998],
        [996, 999],
        [990, 993, 996, 999],
        [991, 994, 997, 1000],
        [992, 995, 998],
    ]))
    suite.add("12_numeric", "sum_to_1000_pairs", format_cases([[sides, 1000 - sides] for sides in range(3, 18)]))
    suite.add("12_numeric", "near_1000_boundary", format_cases([[999] * 7, [998] * 7, [997] * 7, [1000, 999, 998, 997, 996, 995, 994]]))

    suite.add("13_long_run", "max_15x7_high_a", format_cases([[900 + idx * 6 + pos for pos in range(7)] for idx in range(15)]))
    suite.add("13_long_run", "max_15x7_high_b", format_cases([[1000 - (idx * 5 + pos) for pos in range(7)] for idx in range(15)]))

    suite.add("14_extreme", "max_all_dimensions_a", format_cases([[1000, 1000, 1000, 1000, 1000, 1000, 997] for _ in range(15)]))
    suite.add("14_extreme", "max_all_dimensions_b", format_cases([[997, 997, 997, 997, 997, 997, 1000] for _ in range(15)]))

    no_newline_text = "2\n3 5 6 7\n2 12 7"
    suite.add("15_envelope", "no_trailing_newline", no_newline_text, expected=oracle(no_newline_text), raw=True)
    crlf_text = "2\r\n3 5 6 7\r\n2 6 12\r\n"
    suite.add("15_envelope", "crlf_endings", crlf_text, expected=oracle(crlf_text), raw=True)
    tab_text = "2\n3\t5\t6\t7\n2\t12\t15\n"
    suite.add("15_envelope", "tab_separated", tab_text)
    leading_zero_text = "3\n003 0005 0006 0007\n002 0012 0009\n001 01000\n"
    suite.add("15_envelope", "leading_zeros", leading_zero_text)

    suite.skip(
        "16_recursion",
        "No recursion or graph traversal exists because each polygon reduces in constant time via its closed-form Grundy value.",
    )
    suite.skip(
        "17_memory",
        "Statement caps are T<=15, N<=7, and sides<=1000, so the largest input is 558 bytes and the solution uses O(1) extra memory.",
    )
    suite.skip(
        "18_precision",
        "All polygon side counts and Sprague-Grundy values are exact integers with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "Input contains only integer polygon side counts from 3 to 1000 and the algorithm uses no hash container or key lookup.",
    )

    suite.add("20_heuristic_trap", "naive_mod3_fails_on_12", format_cases([
        [12],
        [12, 9],
        [12, 15],
        [12, 5, 9],
        [3, 12],
        [6, 12],
        [12, 12],
    ]))
    suite.add("20_heuristic_trap", "naive_mod3_fails_on_3_6", format_cases([
        [3],
        [6],
        [3, 6],
        [3, 9],
        [6, 9],
        [3, 5, 9],
        [6, 5, 9],
    ]))
    suite.add("20_heuristic_trap", "largest_polygon_greedy_trap", format_cases([
        [1000, 12, 5],
        [999, 12, 6, 3],
        [998, 998, 12],
        [999, 9, 12],
        [999, 999, 12, 12, 12, 12, 12],
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"level={report['suite_level']}, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    main()
