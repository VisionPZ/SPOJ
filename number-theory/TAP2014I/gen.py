#!/usr/bin/env python3
import bisect
import math
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 10_000_000
MAX_P = 1000
MAX_INPUT_BYTES = 5 + MAX_P * 18
MAX_OUTPUT_BYTES = MAX_P * 5


def is_stapled_literal(a, b):
    if a >= b:
        return False
    for x in range(a, b + 1):
        linked = False
        for y in range(a, b + 1):
            if x != y and math.gcd(x, y) > 1:
                linked = True
                break
        if not linked:
            return False
    return True


def build_all_intervals(limit):
    is_prime = bytearray(b"\x01") * (limit + 1)
    is_prime[0] = 0
    is_prime[1] = 0
    top = math.isqrt(limit)
    for num in range(2, top + 1):
        if is_prime[num]:
            start = num * num
            count = (limit - start) // num + 1
            is_prime[start : limit + 1 : num] = b"\x00" * count

    primes = [p for p in range(2, top + 1) if is_prime[p]]
    max_gap = 0
    intervals = []

    def exact_spf(val):
        if val % 2 == 0:
            return 2
        lim = math.isqrt(val)
        for p in primes:
            if p > lim:
                break
            if val % p == 0:
                return p
        return val

    pos = 2
    while pos <= limit:
        nxt = is_prime.find(1, pos + 1)
        if nxt == -1:
            run_end = limit
            pos_next = limit + 1
        else:
            run_end = nxt - 1
            pos_next = nxt
        run_start = pos + 1
        run_len = run_end - run_start + 1
        if run_len > max_gap:
            max_gap = run_len
        if run_len >= 17:
            spfs = [exact_spf(x) for x in range(run_start, run_end + 1)]
            for i in range(run_len - 1):
                req = i + spfs[i]
                if req >= run_len:
                    continue
                for j in range(i + 1, run_len):
                    s = spfs[j]
                    if j - i < s:
                        need = j + s
                        if need > req:
                            req = need
                            if req >= run_len:
                                break
                    if j >= req:
                        intervals.append((run_start + i, run_start + j))
        pos = pos_next

    return intervals, max_gap


INTERVALS, MAX_GAP = build_all_intervals(MAX_N)
LEFTS = [item[0] for item in INTERVALS]
RIGHTS = [item[1] for item in INTERVALS]
MAX_SPAN = max(r - l for l, r in INTERVALS)


def count_in_range(a, b):
    if a >= b:
        return 0
    lo = bisect.bisect_left(LEFTS, a)
    hi = bisect.bisect_left(LEFTS, b + 1)
    safe_end = b - MAX_SPAN
    mid = lo
    if safe_end >= a:
        mid = bisect.bisect_left(LEFTS, safe_end + 1)
        if mid > hi:
            mid = hi
    total = mid - lo
    for idx in range(mid, hi):
        if RIGHTS[idx] <= b:
            total += 1
    return total


def oracle(text):
    tokens = text.split()
    p = int(tokens[0])
    out = []
    pos = 1
    for _ in range(p):
        a = int(tokens[pos])
        b = int(tokens[pos + 1])
        pos += 2
        out.append(str(count_in_range(a, b)))
    return "\n".join(out) + ("\n" if out else "")


def format_case(pairs):
    lines = [str(len(pairs))]
    for a, b in pairs:
        lines.append(f"{a} {b}")
    return "\n".join(lines) + "\n"


def verify_self_checks():
    assert is_stapled_literal(2184, 2200)
    assert not is_stapled_literal(2185, 2200)
    assert not is_stapled_literal(2184, 2199)
    assert not is_stapled_literal(2183, 2200)
    assert not is_stapled_literal(2184, 2201)
    assert count_in_range(2184, 2200) == 1
    assert count_in_range(2185, 2200) == 0
    assert count_in_range(2184, 2199) == 0
    assert count_in_range(1, 100000) == 13
    assert len(INTERVALS) == 2190
    assert INTERVALS[0] == (2184, 2200)
    assert INTERVALS[-1] == (9997790, 9997806)
    assert MAX_GAP < 252
    for a, b in INTERVALS:
        assert is_stapled_literal(a, b), f"false positive {(a, b)}"
        assert not is_stapled_literal(a, a)
    for a in range(2180, 2205):
        for b in range(a, 2205):
            expected = 1 if (a <= 2184 and 2200 <= b) else 0
            assert count_in_range(a, b) == expected


def main():
    verify_self_checks()
    suite = Suite(
        "TAP2014I",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("4\n2184 2200\n2185 2200\n2184 2199\n1 100000\n")

    suite.add("02_tiny", "single_min", format_case([(1, 1)]))
    suite.add("02_tiny", "single_two", format_case([(1, 2)]))
    suite.add("02_tiny", "small_mix", format_case([(1, 1), (1, 2), (2, 2), (2, 10), (1, 100)]))
    suite.add("02_tiny", "single_first_interval", format_case([(2184, 2200)]))

    boundary_pairs = [
        (1, 1), (1, 2), (1, 250), (1, 251), (1, 252), (1, 253),
        (251, 252), (252, 252), (252, 253), (252, 2199), (252, 2200),
        (2183, 2199), (2183, 2200), (2183, 2201),
        (2184, 2199), (2184, 2200), (2184, 2201),
        (2185, 2199), (2185, 2200), (2185, 2201),
        (27827, 27846), (27828, 27846), (27828, 27845), (27829, 27846),
        (27830, 27846), (27831, 27846), (27828, 27847),
        (87889, 87910), (87890, 87906), (87890, 87907), (87890, 87908),
        (87890, 87909), (87890, 87910), (87890, 87911), (87891, 87910),
        (7567741, 7567782), (7567742, 7567781), (7567742, 7567782),
        (7567743, 7567782), (7567742, 7567783),
        (9997789, 9997806), (9997790, 9997805), (9997790, 9997806),
        (9997791, 9997806), (9997790, 9997807),
        (9997790, MAX_N), (9997791, MAX_N), (MAX_N - 1, MAX_N), (MAX_N, MAX_N),
        (1, MAX_N),
    ]
    suite.add("03_boundary", "interval_and_domain_edges", format_case(boundary_pairs))
    suite.add("03_boundary", "max_n_only", format_case([(MAX_N, MAX_N)]))
    suite.add("03_boundary", "below_scan_start", format_case([(1, 251), (100, 251), (250, 251)]))

    seg_edges = []
    for k in range(1, 77):
        pos = 252 + k * 131072
        if pos + 200 <= MAX_N:
            seg_edges.append((pos - 200, pos + 200))
    suite.add("03_boundary", "segment_boundaries", format_case(seg_edges))

    suite.add("04_structured", "all_equal_sample", format_case([(2184, 2200)] * 200))
    suite.add("04_structured", "all_equal_full", format_case([(1, MAX_N)] * 100))
    suite.add("04_structured", "sorted_prefixes", format_case([(1, 10000 * k) for k in range(1, 1001)]))
    suite.add("04_structured", "reverse_prefixes", format_case([(1, 10000 * k) for k in range(1000, 0, -1)]))
    suite.add("04_structured", "disjoint_blocks", format_case([(10000 * k + 1, 10000 * (k + 1)) for k in range(1000)]))
    concentric = []
    for d in range(250):
        concentric.append((87890 - d, 87910 + d))
        concentric.append((7567742 - d, 7567782 + d))
    suite.add("04_structured", "concentric_nested", format_case(concentric))

    cluster_pairs = []
    for a in range(771302, 771332):
        for b in range(a + 16, 771349):
            cluster_pairs.append((a, b))
    suite.add("05_adversarial", "dense_cluster_771302", format_case(cluster_pairs[:MAX_P]))
    longest_trims = []
    for da in range(-5, 20):
        for db in range(-19, 6):
            a = 7567742 + da
            b = 7567782 + db
            if a <= b:
                longest_trims.append((a, b))
    suite.add("05_adversarial", "longest_interval_trims", format_case(longest_trims[:MAX_P]))
    gap_pairs = [
        (4652353, 4652507),
        (4652354, 4652506),
        (4652300, 4652600),
        (1, 4652507),
        (4652353, MAX_N),
        (4652354, 4652507),
        (4652353, 4652506),
    ]
    suite.add("05_adversarial", "largest_prime_gap", format_case(gap_pairs))
    cross_seg = []
    for a, b in INTERVALS:
        rem = (a - 252) % 131072
        if rem > 131000 or rem < 200:
            cross_seg.append((a - 5, b + 5))
    if not cross_seg:
        for k in range(1, 10):
            s = 252 + k * 131072
            cross_seg.append((s - 100, s + 100))
    suite.add("05_adversarial", "near_segment_cuts", format_case(cross_seg[:MAX_P]))
    suite.add("05_adversarial", "off_by_one_all_sample_starts", format_case([(a, b - 1) for a, b in INTERVALS[:300]] + [(a + 1, b) for a, b in INTERVALS[:300]] + [(a, b) for a, b in INTERVALS[:400]]))
    suite.add("05_adversarial", "max_b_below_first", format_case([(i, 2199) for i in range(1, 1001)]))

    def make_random_block(rng, count):
        pairs = []
        for idx in range(count):
            kind = idx % 7
            if kind == 0:
                a = rng.randint(1, MAX_N)
                b = rng.randint(a, MAX_N)
                pairs.append((a, b))
            elif kind == 1:
                a, b = INTERVALS[rng.randrange(len(INTERVALS))]
                da = rng.randint(-3, 3)
                db = rng.randint(-3, 3)
                na = max(1, min(MAX_N, a + da))
                nb = max(na, min(MAX_N, b + db))
                pairs.append((na, nb))
            elif kind == 2:
                a = rng.randint(1, 100000)
                b = rng.randint(a, 100000)
                pairs.append((a, b))
            elif kind == 3:
                start = rng.randint(1, MAX_N - 200)
                span = rng.randint(0, 200)
                pairs.append((start, start + span))
            elif kind == 4:
                start = rng.randint(1, MAX_N - 50000)
                span = rng.randint(1, 50000)
                pairs.append((start, start + span))
            elif kind == 5:
                a = rng.randint(1, 1000)
                b = rng.randint(MAX_N - 1000, MAX_N)
                pairs.append((a, b))
            else:
                a = rng.randint(MAX_N - 5000, MAX_N)
                b = rng.randint(a, MAX_N)
                pairs.append((a, b))
        return format_case(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    ex1 = [(a, b) for a in range(2183, 2202) for b in range(a, 2202)]
    ex2 = [(a, b) for a in range(27827, 27848) for b in range(a, 27848)]
    suite.exhaustive_cases(lambda: [
        ("all_pairs_2183_2201", format_case(ex1)),
        ("all_pairs_27827_27847", format_case(ex2)),
    ])

    suite.add("08_max_input", "thousand_eight_digit_pairs", format_case([(MAX_N, MAX_N)] * MAX_P))
    suite.add("08_max_input", "thousand_seven_digit_ranges", format_case([(1000000 + i, 9000000 + i) for i in range(MAX_P)]))

    suite.add("09_max_output", "thousand_full_ranges", format_case([(1, MAX_N)] * MAX_P))
    suite.add("09_max_output", "thousand_near_full_ranges", format_case([(1 + i, MAX_N - i) for i in range(MAX_P)]))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "   4   \n\n  2184    2200  \n\n   2185\t\t2200 \n   1     100000   \n\n  1   10000000\n",
        raw=True,
    )

    state_block = [
        (1, 1),
        (2184, 2200),
        (2185, 2200),
        (1, 100000),
        (1, MAX_N),
        (9997790, 9997806),
        (9997791, 9997806),
        (7567742, 7567782),
        (7567743, 7567782),
        (250, 251),
    ]
    suite.add("11_state", "repeated_mixed_blocks", format_case(state_block * 100))

    numeric_pairs = [
        (1, 15), (1, 16), (1, 17), (1, 40), (1, 41), (1, 42),
        (1, 153), (1, 154), (1, 251), (1, 252),
        (1, 2183), (1, 2199), (1, 2200), (1, 2201),
        (2184, 2200), (2184, 2224), (2184, 2225),
        (1, 65536), (1, 131072), (1, 131324),
        (1, (1 << 20)), (1, (1 << 22)), (1, (1 << 23)),
        (1, MAX_N - 1), (1, MAX_N), (2, MAX_N), (2184, MAX_N),
        (9997790, 9997806), (MAX_N - 40, MAX_N), (MAX_N - 41, MAX_N),
        (MAX_N, MAX_N),
    ]
    suite.add("12_numeric", "span_and_power_boundaries", format_case(numeric_pairs))

    suite.add("13_long_run", "full_range_1000", format_case([(1 + (k % 2), MAX_N - (k % 2)) for k in range(MAX_P)]))
    suite.add("13_long_run", "shifted_full_1000", format_case([(1 + 2 * k, MAX_N - 2 * k) for k in range(MAX_P)]))
    suite.add("13_long_run", "wide_windows_1000", format_case([(1 + 1000 * k, MAX_N - 1000 * k) for k in range(MAX_P)]))
    suite.add("13_long_run", "sliding_last_1000", format_case([(MAX_N - 3000 - k, MAX_N - k) for k in range(MAX_P)]))

    extreme_pairs = []
    for k in range(250):
        extreme_pairs.append((1, MAX_N))
        a, b = INTERVALS[(k * 7) % len(INTERVALS)]
        extreme_pairs.append((a, b))
        extreme_pairs.append((a, MAX_N))
        extreme_pairs.append((1, b))
    suite.add("14_extreme", "combined_maxima_1000", format_case(extreme_pairs))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n2184 2200\n1 100000\n1 10000000",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros",
        "0004\r\n\t0002184\t\t0002200   \r\n\r\n0002185 0002200\r\n  0000001\t000100000   \r\n0000001 10000000",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "the solver uses only iterative segmented sieving, loops, and iterative binary search with zero recursion",
    )
    suite.skip(
        "17_memory",
        "the solver allocates only a fixed 128 KB segment buffer, a 512-entry run buffer, and the discovered intervals under 25 KB",
    )
    suite.skip(
        "18_precision",
        "all computations use exact 32-bit integer arithmetic with zero floating point operations or rounding boundaries",
    )
    suite.skip(
        "19_collision",
        "no hash table or dictionary is used; query answering relies solely on sorted-array binary search",
    )
    suite.skip(
        "20_heuristic_trap",
        "the spf inequality is an exact logical equivalence for stapled intervals with no greedy choice or heuristic",
    )

    suite.write()


if __name__ == "__main__":
    main()
