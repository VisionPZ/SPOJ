#!/usr/bin/env python3
from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def region_min_cost(m: int, t: int, T: int, x: int, c: int) -> int:
    if m <= 0:
        return c
    d = T - t
    single_bus = c + m * x
    if d <= 0:
        return single_bus
    cool_buses = (m + d - 1) // d
    cool_total = cool_buses * c
    return cool_total if cool_total < single_bus else single_bus


def brute_region_cost(m: int, t: int, T: int, x: int, c: int) -> int:
    if m == 0:
        return c
    best = None

    def rec(rem: int, buses: int, ref_people: int) -> None:
        nonlocal best
        cost = buses * c + ref_people * x
        if best is not None and cost >= best:
            return
        if rem == 0:
            if buses >= 1:
                best = cost
            return
        for k in range(1, rem + 1):
            extra = k if t + k > T else 0
            rec(rem - k, buses + 1, ref_people + extra)

    rec(m, 0, 0)
    assert best is not None
    return best


def oracle(text: str) -> str:
    tokens = list(map(int, text.split()))
    idx = 0
    tc = tokens[idx]
    idx += 1
    answers = []
    for _ in range(tc):
        n = tokens[idx]
        m = tokens[idx + 1]
        idx += 2
        total = 0
        for _ in range(n):
            t = tokens[idx]
            T = tokens[idx + 1]
            x = tokens[idx + 2]
            c = tokens[idx + 3]
            idx += 4
            total += region_min_cost(m, t, T, x, c)
        answers.append(str(total))
    return "\n".join(answers) + "\n"


def format_case(blocks: list[tuple[int, list[tuple[int, int, int, int]]]]) -> str:
    lines = [str(len(blocks))]
    for m, regions in blocks:
        lines.append(f"{len(regions)} {m}")
        for t, T, x, c in regions:
            lines.append(f"{t} {T} {x} {c}")
    return "\n".join(lines) + "\n"


def format_fast_uniform(n: int, m: int, t: int, T: int, x: int, c: int) -> str:
    row = f"{t} {T} {x} {c}\n"
    return f"1\n{n} {m}\n" + row * n


def make_random_block(rng: random.Random, per_seed: int) -> str:
    blocks = []
    tc = rng.randint(1, 20)
    for _ in range(tc):
        mode = rng.randrange(5)
        if mode == 0:
            n = rng.randint(1, 40)
            m = rng.randint(1, 200)
            regions = []
            for _ in range(n):
                t = rng.randint(1, 200)
                T = rng.randint(1, 250)
                x = rng.randint(1, 100)
                c = rng.randint(1, 5000)
                regions.append((t, T, x, c))
        elif mode == 1:
            n = rng.randint(1, 30)
            m = rng.randint(1, 1000000)
            regions = []
            for _ in range(n):
                d = rng.randint(1, max(1, min(m, 500)))
                t = rng.randint(1, 1000000 - d)
                T = t + d
                x = rng.randint(1, 1000)
                b_full = (m + d - 1) // d
                if b_full >= 2:
                    crit = (m * x) // (b_full - 1)
                    c = max(1, min(1000000, crit + rng.randint(-5, 5)))
                else:
                    c = rng.randint(1, 1000000)
                regions.append((t, T, x, c))
        elif mode == 2:
            n = rng.randint(1, 25)
            m = rng.randint(1, 1000000)
            regions = []
            for _ in range(n):
                t = rng.randint(1, 1000000)
                T = rng.randint(1, t)
                x = rng.randint(1, 1000000)
                c = rng.randint(1, 1000000)
                regions.append((t, T, x, c))
        elif mode == 3:
            n = rng.randint(1, 25)
            m = rng.randint(1, 500000)
            regions = []
            for _ in range(n):
                t = rng.randint(1, 1000000 - m)
                T = rng.randint(t + m, 1000000)
                x = rng.randint(1, 1000000)
                c = rng.randint(1, 1000000)
                regions.append((t, T, x, c))
        else:
            n = rng.randint(1, per_seed)
            m = rng.randint(1, 1000000)
            regions = []
            for _ in range(n):
                t = rng.randint(1, 1000000)
                T = rng.randint(1, 1000000)
                x = rng.randint(1, 1000000)
                c = rng.randint(1, 1000000)
                regions.append((t, T, x, c))
        blocks.append((m, regions))
    return format_case(blocks)


def make_exhaustive():
    for m in range(1, 6):
        regions = []
        for t in range(1, 4):
            for T in range(1, 7):
                for x in range(1, 4):
                    for c in range(1, 8):
                        fast = region_min_cost(m, t, T, x, c)
                        slow = brute_region_cost(m, t, T, x, c)
                        if fast != slow:
                            raise AssertionError(
                                f"mismatch m={m} t={t} T={T} x={x} c={c}: "
                                f"fast={fast} brute={slow}"
                            )
                        regions.append((t, T, x, c))
        yield f"m{m}", format_case([(m, regions)])


def build_suite() -> Suite:
    sample_input = (
        "2\n"
        "2 10\n"
        "30 35 1 100\n"
        "20 35 10 10\n"
        "3 100\n"
        "10 30 1000 1\n"
        "5 10 1000 3\n"
        "10 40 1000 100000\n"
    )
    max_input_target = 3200000
    max_output_target = 140000
    suite = Suite(
        "OPCTRIP",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )
    suite.sample(sample_input)

    tiny_cases = [
        ("one_cool", [(1, [(1, 2, 1, 1)])]),
        ("one_exact", [(1, [(5, 6, 100, 1)])]),
        ("one_equal_t", [(1, [(5, 5, 100, 1)])]),
        ("one_hot", [(1, [(10, 5, 100, 1)])]),
        ("one_prefer_ref", [(1, [(10, 5, 1, 100)])]),
        ("two_split", [(2, [(10, 11, 50, 10)])]),
        ("two_stay", [(2, [(10, 11, 5, 100)])]),
        ("two_tie", [(2, [(10, 11, 10, 10)])]),
    ]
    for label, blocks in tiny_cases:
        suite.add("02_tiny", label, format_case(blocks))

    boundary_blocks = []
    for m in (1, 2, 3, 5, 10, 999999, 1000000):
        regions = [
            (1, 1, 1, 1),
            (1000000, 1, 1000000, 1000000),
            (1000000, 1000000, 1000000, 1),
            (1, 2, 1, 1),
            (1, 2, 1000000, 1000000),
            (1, min(1000000, m), 1000, 1000),
            (1, min(1000000, m + 1), 1000, 1000),
            (1, min(1000000, m + 2), 1000, 1000),
        ]
        boundary_blocks.append((m, regions))
    suite.add("03_boundary", "all_edges", format_case(boundary_blocks))

    d_sweep_regions = []
    for m in (10, 11, 12, 13, 17):
        for d in range(-1, m + 2):
            t = 100
            T = t + d
            for x in (1, 10, 100):
                for c in (
                    max(1, d * x - 1),
                    max(1, d * x),
                    max(1, d * x + 1),
                    max(1, (d + 1) * x),
                    max(1, 2 * d * x),
                ):
                    d_sweep_regions.append((t, T, x, c))
        boundary_case = format_case([(m, d_sweep_regions)])
        d_sweep_regions = []
        suite.add("03_boundary", f"sweep_m{m}", boundary_case)

    suite.add(
        "04_structured",
        "equal_regions",
        format_case([(1000, [(50, 60, 100, 999)] * 500)]),
    )
    suite.add(
        "04_structured",
        "inc_dec_alt",
        format_case([
            (100, [(i, i + (i % 25), i * 10 + 1, i * 100 + 1) for i in range(1, 501)]),
            (100, [(501 - i, 501 - i + (i % 30), (501 - i) * 5, i * 50 + 1) for i in range(1, 501)]),
            (100, [(1000, 500, 10, 500) if i % 2 == 0 else (1, 1000, 1000, 1000) for i in range(500)]),
        ]),
    )
    suite.add(
        "04_structured",
        "powers_of_two",
        format_case([
            (1 << k, [(1, 1 + (1 << j), 1 << (j % 18), 1 << (k % 18)) for j in range(19)])
            for k in range(20)
        ]),
    )

    adv_regions = []
    for m, d in [(999983, 997), (999983, 1), (1000000, 3), (1000000, 999999), (1000000, 500001)]:
        b_full = (m + d - 1) // d
        for x in (1, 7, 100, 999983):
            if b_full >= 2:
                crit = (m * x) // (b_full - 1)
                for delta in (-2, -1, 0, 1, 2):
                    c = crit + delta
                    if 1 <= c <= 1000000:
                        adv_regions.append((1, 1 + d, x, c))
        if adv_regions:
            suite.add("05_adversarial", f"crit_m{m}_d{d}", format_case([(m, adv_regions)]))
            adv_regions = []

    suite.add(
        "05_adversarial",
        "all_hot_overflow",
        format_case([(1000000, [(1000000, 1000000, 1000000, 1000000)] * 5000)]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=60)
    suite.exhaustive_cases(make_exhaustive)

    suite.add(
        "08_max_input",
        "n100000_max_digits",
        format_fast_uniform(100000, 1000000, 1000000, 1000000, 1000000, 1000000),
    )

    max_out_lines = ["10000"]
    for _ in range(10000):
        max_out_lines.append("1 1000000")
        max_out_lines.append("1000000 1 1000000 1000000")
    suite.add("09_max_output", "tc10000_max_val", "\n".join(max_out_lines) + "\n")

    suite.add(
        "10_format",
        "blank_lines_spaces",
        "\n  3  \n\n  2   10  \n   30\t35   1\t100  \n\n  20  35  10   10 \n\n\n"
        "  3   100  \n  10  30  1000   1\n  5 10 1000 3 \n  10 40 1000 100000\n\n"
        "  1   1 \n  10   10   1000000   1000000  \n",
    )

    state_blocks = [
        (1000000, [(1000000, 1, 1000000, 1000000)] * 20),
        (1, [(1, 2, 1, 1)]),
        (500000, [(1, 2, 100, 1)] * 10),
        (1, [(1000000, 1, 1, 1)]),
        (100, [(10, 10, 5, 7), (1, 1000, 999, 3), (50, 75, 100, 200)]),
        (10, [(30, 35, 1, 100), (20, 35, 10, 10)]),
        (1000000, [(1, 1000000, 1000000, 1000000)]),
    ]
    suite.add("11_state", "mixed_sizes", format_case(state_blocks))

    suite.add(
        "12_numeric",
        "overflow_32_64",
        format_case([
            (1000000, [(1000000, 1, 1000000, 1000000)] * 100),
            (1000000, [(1, 2, 1000000, 1000000)] * 100),
            (1000000, [(1, 2, 2, 1)] * 100),
            (1000000, [(1, 3, 1000000, 1000000)] * 100),
            (65536, [(1, 65537, 1000000, 1000000)] * 10),
            (65537, [(1, 65537, 65537, 65537)] * 10),
            (100000, [(5, 5, 100000, 100000)]),
        ]),
    )

    long_blocks = []
    rng_long = random.Random(20269999)
    for tc_idx in range(100):
        m = 1000000 if tc_idx % 2 == 0 else rng_long.randint(1, 1000000)
        base_t = 1000000 if tc_idx % 3 == 0 else 1
        base_T = 1 if tc_idx % 3 == 0 else 100
        long_blocks.append((m, [(base_t, base_T, 1000000, 1000000)] * 1000))
    suite.add("13_long_run", "tc100_n1000", format_case(long_blocks))

    suite.add(
        "14_extreme",
        "all_max_hot",
        format_fast_uniform(100000, 1000000, 1000000, 1, 1000000, 1000000),
    )
    suite.add(
        "14_extreme",
        "all_max_cool_d1",
        format_fast_uniform(100000, 1000000, 1, 2, 1000000, 1000000),
    )

    envelope_raw = (
        "\r\n0002\r\n"
        "0002\t0010  \r\n"
        "0030 0035\t0001 0100\r\n"
        "0020 0035 0010 0010  \r\n"
        "\r\n"
        "0003 0100\r\n"
        "0010\t0030\t1000\t0001\r\n"
        "0005 0010 1000 0003\r\n"
        "0010 0040 1000 100000"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_eof", envelope_raw, expected="120\n200065\n", raw=True)

    suite.skip(
        "16_recursion",
        "Each region is an independent closed-form calculation with no recursion or graph traversal.",
    )
    suite.skip(
        "17_memory",
        "Streaming constant-memory accumulation over regions stores no arrays proportional to n or m.",
    )

    suite.add(
        "18_precision",
        "exact_div_boundaries",
        format_case([(999999, [(1, 1 + d, 1000000, 1000000) for d in range(1, 2000)])]),
    )
    suite.add(
        "18_precision",
        "exact_multiples",
        format_case([(k * 997 + delta, [(1, 998, 100000, 100000)]) for k in range(1, 100) for delta in (-1, 0, 1)]),
    )

    suite.skip(
        "19_collision",
        "No hash table, map, or keyed lookup is used because each region reduces directly to a scalar cost.",
    )

    trap_blocks = [
        (10, [(1, 6, 10, 55)]),
        (10, [(1, 6, 10, 50), (1, 6, 10, 51), (1, 6, 10, 100), (1, 6, 10, 101)]),
        (15, [(1, 6, 10, 52), (1, 6, 10, 74), (1, 6, 10, 75), (1, 6, 10, 76)]),
        (5, [(10, 15, 1000, 10)]),
        (5, [(10, 10, 1000, 10)]),
        (100, [(1, 31, 100, 3001), (1, 31, 100, 3333), (1, 31, 100, 3334)]),
        (11, [(1, 4, 100, 366), (1, 4, 100, 367), (1, 4, 100, 301)]),
        (1000000, [(1, 500002, 1000, 999999), (1, 500001, 1000, 999999), (1, 500000, 1000, 999999)]),
    ]
    suite.add("20_heuristic_trap", "greedy_and_off_by_one", format_case(trap_blocks))

    return suite


def main() -> int:
    suite = build_suite()
    report = suite.write()
    print(
        f"generated level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
