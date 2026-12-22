#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_T = 1_000_000
MAX_N = 1_000_000_000
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_N}\n")
MAX_OUTPUT_BYTES = MAX_T * len(f"{MAX_N // 3}\n")


def comb_triangulation_guards(vertex_count):
    prong_count, remainder = divmod(vertex_count, 3)
    triangles = [(0, 1, 2)]
    for prong in range(1, prong_count):
        base = prong * 3
        triangles.append((0, base - 1, base))
        triangles.append((0, base, base + 2))
        triangles.append((base, base + 1, base + 2))
    last_right = prong_count * 3 - 1
    for extra in range(remainder):
        triangles.append((0, last_right + extra, last_right + extra + 1))
    assert len(triangles) == vertex_count - 2
    colors = [-1] * vertex_count
    colors[0] = 0
    colors[1] = 1
    colors[2] = 2
    changed = True
    while changed:
        changed = False
        for vertex_a, vertex_b, vertex_c in triangles:
            tri = (vertex_a, vertex_b, vertex_c)
            uncolored = [v for v in tri if colors[v] == -1]
            if len(uncolored) == 1:
                used = {colors[v] for v in tri if colors[v] != -1}
                for color in (0, 1, 2):
                    if color not in used:
                        colors[uncolored[0]] = color
                        changed = True
                        break
    assert all(color != -1 for color in colors)
    for vertex_a, vertex_b, vertex_c in triangles:
        assert len({colors[vertex_a], colors[vertex_b], colors[vertex_c]}) == 3
    counts = [0, 0, 0]
    for color in colors:
        counts[color] += 1
    return min(counts)


def pigeonhole_guard_bound(vertex_count):
    low = 0
    high = vertex_count
    while low < high:
        mid = (low + high + 1) // 2
        if mid + mid + mid <= vertex_count:
            low = mid
        else:
            high = mid - 1
    return low


def verify_oracle_constants():
    for sample_n in (3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 29, 30, 31, 99, 100):
        assert pigeonhole_guard_bound(sample_n) == comb_triangulation_guards(sample_n)
    assert pigeonhole_guard_bound(4) == 1
    assert pigeonhole_guard_bound(1_000_000_000) == 333_333_333


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    values = tokens[1:1 + case_count]
    cache = {}
    output_lines = []
    for token in values:
        cached = cache.get(token)
        if cached is None:
            parsed = int(token)
            cached = str(pigeonhole_guard_bound(parsed))
            cache[token] = cached
        output_lines.append(cached)
    return "\n".join(output_lines) + ("\n" if output_lines else "")


def format_case(values):
    lines = [str(len(values))]
    lines.extend(str(value) for value in values)
    return "\n".join(lines) + "\n"


def make_repeated_block(lines, total_count):
    full_reps, rem = divmod(total_count, len(lines))
    parts = [f"{total_count}\n"]
    block = "".join(f"{value}\n" for value in lines)
    if full_reps:
        parts.append(block * full_reps)
    if rem:
        parts.append("".join(f"{value}\n" for value in lines[:rem]))
    return "".join(parts)


def make_random_block(rng, count):
    mode = rng.randrange(4)
    values = []
    for _ in range(count):
        if mode == 0:
            values.append(rng.randint(3, MAX_N))
        elif mode == 1:
            values.append(rng.randint(3, 120))
        elif mode == 2:
            base = 10 ** rng.randint(1, 9)
            offset = rng.randint(-5, 5)
            candidate = base + offset
            values.append(max(3, min(MAX_N, candidate)))
        else:
            if rng.randrange(2) == 0:
                values.append(rng.randint(3, 10_000))
            else:
                values.append(rng.randint(MAX_N - 10_000, MAX_N))
    return format_case(values)


def make_exhaustive_cases():
    cases = [
        ("all_n_3_to_300", format_case(list(range(3, 301)))),
    ]
    triple_values = []
    for r1 in range(3):
        for r2 in range(3):
            for r3 in range(3):
                triple_values.extend([
                    3 + r1,
                    99 + r2,
                    999_999_996 + r3,
                ])
    cases.append(("all_rem_triples", format_case(triple_values)))
    pair_values = []
    for left in range(3, 13):
        for right in range(3, 13):
            pair_values.extend([left, right])
    cases.append(("all_pairs_3_to_12", format_case(pair_values)))
    return cases


def build_suite():
    verify_oracle_constants()
    suite = Suite(
        "INS14D",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n4\n")

    suite.add("02_tiny", "t1_n3", format_case([3]))
    suite.add("02_tiny", "t1_n5", format_case([5]))
    suite.add("02_tiny", "t1_n6", format_case([6]))
    suite.add("02_tiny", "t3_small", format_case([3, 4, 5]))

    suite.add("03_boundary", "mod3_edges", format_case(list(range(3, 16))))
    pow10_edges = []
    for exp in range(1, 10):
        base = 10 ** exp
        for delta in (-1, 0, 1):
            candidate = base + delta
            if 3 <= candidate <= MAX_N:
                pow10_edges.append(candidate)
    suite.add("03_boundary", "pow10_edges", format_case(pow10_edges))
    suite.add("03_boundary", "high_edges", format_case(list(range(MAX_N - 15, MAX_N + 1))))
    suite.add("03_boundary", "single_max", format_case([MAX_N]))
    suite.add("03_boundary", "single_max_minus_1", format_case([MAX_N - 1]))

    suite.add("04_structured", "ascending", format_case(list(range(3, 2003))))
    suite.add("04_structured", "descending", format_case(list(range(2002, 2, -1))))
    suite.add("04_structured", "all_equal_min", format_case([3] * 1000))
    suite.add("04_structured", "all_equal_max", format_case([MAX_N] * 1000))
    suite.add("04_structured", "alternating_min_max", format_case([3 if i % 2 == 0 else MAX_N for i in range(1000)]))
    suite.add("04_structured", "multiples_of_3", format_case([3 * k for k in range(1, 501)]))
    suite.add("04_structured", "plus_one", format_case([3 * k + 1 for k in range(1, 501)]))
    suite.add("04_structured", "plus_two", format_case([3 * k + 2 for k in range(1, 501)]))

    transitions = []
    for exp in range(1, 9):
        pivot = 3 * (10 ** exp)
        transitions.extend([pivot - 2, pivot - 1, pivot, pivot + 1, pivot + 2])
    suite.add("05_adversarial", "digit_transitions", format_case(transitions))
    buffer_cross_values = [MAX_N - (i % 10) for i in range(100_000)]
    suite.add("05_adversarial", "buffer_boundary", format_case(buffer_cross_values))
    suite.add("05_adversarial", "high_mod3_cluster", make_repeated_block([999_999_996, 999_999_997, 999_999_998, 999_999_999, 1_000_000_000], 5000))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_cases)

    max_input_text = f"{MAX_T}\n" + (f"{MAX_N}\n" * MAX_T)
    max_input_out = f"{MAX_N // 3}\n" * MAX_T
    suite.add("08_max_input", "max_1e6_1e9", max_input_text, expected=max_input_out, raw=True)

    out_count = 920_000
    out_cycle = [999_999_999, 999_999_998, 999_999_996]
    out_text = make_repeated_block(out_cycle, out_count)
    out_expected = "".join(f"{value // 3}\n" for value in out_cycle) * (out_count // len(out_cycle))
    out_expected += "".join(f"{value // 3}\n" for value in out_cycle[:out_count % len(out_cycle)])
    suite.add("09_max_output", "max_920k_9digits", out_text, expected=out_expected, raw=True)

    suite.add("10_format", "blank_lines", "3\n\n3\n\n\n4\n\n1000000000\n\n")
    suite.add("10_format", "leading_trailing_spaces", "  3  \n   6   \n  999999999 \n  1000000000  \n")
    suite.add("10_format", "crlf_lines", "3\r\n3\r\n5\r\n999999999\r\n", expected="1\n1\n333333333\n", raw=True)
    suite.add("10_format", "single_line_spaces", "4   3   4   6   1000000000\n")

    suite.add("11_state", "repeated_blocks", make_repeated_block([3, 4, 5, 6, 9, 1000000000], 600))
    suite.add("11_state", "mixed_scales", format_case([3, MAX_N, 4, MAX_N - 1, 5, 300_000_000, 6, 299_999_999, 7, 300_000_001]))

    pow2_values = []
    for exp in range(2, 30):
        base = 1 << exp
        for delta in (-1, 0, 1):
            candidate = base + delta
            if 3 <= candidate <= MAX_N:
                pow2_values.append(candidate)
    suite.add("12_numeric", "powers_of_two", format_case(pow2_values))
    suite.add("12_numeric", "thirds_boundaries", format_case([
        333_333_332, 333_333_333, 333_333_334,
        666_666_665, 666_666_666, 666_666_667,
        999_999_998, 999_999_999, 1_000_000_000,
    ]))

    long_cycle = [3, 4, 5, 6, 7, 8, 9]
    long_text = make_repeated_block(long_cycle, MAX_T)
    long_expected = "".join(f"{value // 3}\n" for value in long_cycle) * (MAX_T // len(long_cycle))
    long_expected += "".join(f"{value // 3}\n" for value in long_cycle[:MAX_T % len(long_cycle)])
    suite.add("13_long_run", "max_t_1e6_small", long_text, expected=long_expected, raw=True)

    extreme_count = 920_000
    extreme_cycle = [1_000_000_000, 999_999_999, 999_999_998, 999_999_997, 999_999_996]
    extreme_text = make_repeated_block(extreme_cycle, extreme_count)
    extreme_expected = "".join(f"{value // 3}\n" for value in extreme_cycle) * (extreme_count // len(extreme_cycle))
    extreme_expected += "".join(f"{value // 3}\n" for value in extreme_cycle[:extreme_count % len(extreme_cycle)])
    suite.add("14_extreme", "combined_920k_max", extreme_text, expected=extreme_expected, raw=True)

    suite.add("15_envelope", "no_trailing_newline", "3\n3\n4\n1000000000", expected="1\n1\n333333333\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "0003\n00003\n0000000000000000000000000004\n0000000001000000000\n")
    suite.add("15_envelope", "tabs_and_crlf", "\t2\r\n\t 6 \t\r\n  1000000000\t\r\n", expected="2\n333333333\n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n\n3\n\n\n3\n\n\n4\n\n\n9\n\n", expected="1\n1\n3\n", raw=True)
    suite.add("15_envelope", "trailing_spaces_eof", "2 \t\n  5   \n  1000000000  ", expected="1\n333333333\n", raw=True)
    suite.add("15_envelope", "huge_leading_zero_token", f"1\n{'0' * 200}1000000000\n")

    suite.skip(
        "16_recursion",
        "Each test case is a single integer n in [3, 10^9] solved iteratively with floor(n / 3), so there is no graph, tree, or recursive structure.",
    )
    suite.skip(
        "17_memory",
        "The algorithm processes each integer n in streaming constant space using fixed 1 MiB input and 256 KiB output buffers, with no n-sized allocation.",
    )
    suite.skip(
        "18_precision",
        "Both input n and output floor(n / 3) are exact integers with no floating-point arithmetic, division remainders, or rounding tolerances in the statement.",
    )
    suite.skip(
        "19_collision",
        "No hash map, hash set, or key-based lookup container is used because each input n maps directly to floor(n / 3) in constant arithmetic time.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every simple polygon count n admits an exact closed-form worst-case guard bound floor(n / 3) with no greedy choice, approximation, or search heuristic.",
    )

    report = suite.write()
    print(
        f"INS14D suite level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} max_in={report['max_input_bytes']} "
        f"max_out={report['max_output_bytes']} total={report['total_input_bytes'] + report['total_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
