#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def oracle(text):
    tokens = text.split()
    pos = 0
    total = len(tokens)
    out_lines = []
    while pos + 1 < total:
        base_count = int(tokens[pos])
        bomber_count = int(tokens[pos + 1])
        pos += 2
        if base_count == 0 and bomber_count == 0:
            break
        bases = []
        for _ in range(base_count):
            bases.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        first_x = {}
        first_y = {}
        for idx in range(bomber_count):
            axis = int(tokens[pos])
            coord = int(tokens[pos + 1])
            pos += 2
            if axis == 0:
                if coord not in first_x:
                    first_x[coord] = idx
            else:
                if coord not in first_y:
                    first_y[coord] = idx
        counts = [0] * bomber_count
        if bomber_count > 0:
            for bx, by in bases:
                hx = first_x.get(bx, bomber_count)
                hy = first_y.get(by, bomber_count)
                hit = hx if hx < hy else hy
                if hit < bomber_count:
                    counts[hit] += 1
            out_lines.extend(str(c) for c in counts)
        out_lines.append("")
    if not out_lines:
        return ""
    return "\n".join(out_lines) + "\n"


def brute_force(text):
    tokens = text.split()
    pos = 0
    total = len(tokens)
    out_lines = []
    while pos + 1 < total:
        base_count = int(tokens[pos])
        bomber_count = int(tokens[pos + 1])
        pos += 2
        if base_count == 0 and bomber_count == 0:
            break
        bases = []
        for _ in range(base_count):
            bases.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        alive = [True] * base_count
        for _ in range(bomber_count):
            axis = int(tokens[pos])
            coord = int(tokens[pos + 1])
            pos += 2
            killed = 0
            for bi, (bx, by) in enumerate(bases):
                if alive[bi] and ((axis == 0 and bx == coord) or (axis == 1 and by == coord)):
                    alive[bi] = False
                    killed += 1
            out_lines.append(str(killed))
        out_lines.append("")
    if not out_lines:
        return ""
    return "\n".join(out_lines) + "\n"


def format_cases(case_list, end_marker=True):
    lines = []
    for bases, bombers in case_list:
        lines.append(f"{len(bases)} {len(bombers)}")
        for bx, by in bases:
            lines.append(f"{bx} {by}")
        for axis, coord in bombers:
            lines.append(f"{axis} {coord}")
    if end_marker:
        lines.append("0 0")
    return "\n".join(lines) + "\n"


def make_random_block(rng, per_seed):
    cases = []
    for _ in range(min(per_seed, 10)):
        kind = rng.randrange(5)
        if kind == 0:
            n = 0
            m = rng.randint(1, 20)
            bases = []
            bombers = [(rng.randint(0, 1), rng.randint(-5, 5)) for _ in range(m)]
        elif kind == 1:
            n = rng.randint(1, 20)
            m = 0
            bases = [(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(n)]
            bombers = []
        elif kind == 2:
            span = rng.randint(1, 6)
            n = rng.randint(1, 40)
            m = rng.randint(1, 40)
            bases = [(rng.randint(-span, span), rng.randint(-span, span)) for _ in range(n)]
            bombers = [(rng.randint(0, 1), rng.randint(-span, span)) for _ in range(m)]
        elif kind == 3:
            n = rng.randint(1, 80)
            m = rng.randint(1, 80)
            xs = [rng.randint(-10**9, 10**9) for _ in range(rng.randint(1, 12))]
            ys = [rng.randint(-10**9, 10**9) for _ in range(rng.randint(1, 12))]
            bases = [(rng.choice(xs), rng.choice(ys)) for _ in range(n)]
            bombers = [(rng.randint(0, 1), rng.choice(xs if rng.random() < 0.5 else ys)
                        if rng.random() < 0.85 else rng.randint(-10**9, 10**9))
                       for _ in range(m)]
        else:
            n = rng.randint(5, 120)
            m = rng.randint(5, 120)
            bases = [(rng.randint(-30, 30), rng.randint(-30, 30)) for _ in range(n)]
            bombers = [(rng.randint(0, 1), rng.randint(-35, 35)) for _ in range(m)]
        cases.append((bases, bombers))
    body = format_cases(cases)
    assert oracle(body) == brute_force(body)
    return body


def make_exhaustive_cases():
    items = []
    coords = [(0, 0), (0, 1), (1, 0), (1, 1)]
    bomber_pool = [(0, 0), (0, 1), (1, 0), (1, 1)]
    for mask in range(1, 1 << len(coords)):
        bases = [coords[i] for i in range(len(coords)) if (mask >> i) & 1]
        if mask in (1, 3, 6, 9, 15):
            lines = []
            for b1 in bomber_pool:
                for b2 in bomber_pool:
                    lines.append((bases, [b1, b2]))
            body = format_cases(lines)
            assert oracle(body) == brute_force(body)
            items.append((f"m{mask:02d}", body))
    return items


def build_max_input_case():
    rng = random.Random(20260808)
    n = 100000
    m = 100000
    base = -1000000000
    bases = [(base + rng.randint(0, 500000), base + rng.randint(0, 500000)) for _ in range(n)]
    bombers = [(rng.randint(0, 1), base + rng.randint(0, 500000)) for _ in range(m)]
    return format_cases([(bases, bombers)])


def build_max_output_case():
    n = 100000
    m = 100000
    bases = [(i, i) for i in range(n)]
    bombers = [(i & 1, i) for i in range(m)]
    return format_cases([(bases, bombers)])


def build_long_run_case():
    rng = random.Random(20261313)
    cases = []
    for rep in range(3):
        n = 100000
        m = 100000
        offset = (rep - 1) * 300000000
        bases = [(offset + rng.randint(-500000, 500000),
                  offset + rng.randint(-500000, 500000)) for _ in range(n)]
        bombers = [(rng.randint(0, 1), offset + rng.randint(-500000, 500000)) for _ in range(m)]
        cases.append((bases, bombers))
    return format_cases(cases)


def build_extreme_case():
    rng = random.Random(20261414)
    n = 100000
    m = 100000
    bases = []
    for i in range(n):
        if i < 20000:
            bases.append((-1000000000, 1000000000))
        elif i < 40000:
            bases.append((1000000000, -1000000000))
        elif i < 60000:
            bases.append((0, i - 40000))
        else:
            bases.append((rng.randint(-1000000000, 1000000000),
                          rng.randint(-1000000000, 1000000000)))
    bombers = [
        (0, -1000000000),
        (1, 1000000000),
        (1, -1000000000),
        (0, 1000000000),
        (0, 0),
    ]
    for i in range(5, m):
        if i < 20005:
            bombers.append((i & 1, 0))
        elif i < 40005:
            bombers.append((1, i - 20005))
        else:
            bombers.append((rng.randint(0, 1), rng.randint(-1000000000, 1000000000)))
    return format_cases([(bases, bombers)])


def build_collision_case():
    n = 50000
    m = 50000
    stride = 65536
    bases = [(((i * 7) % 10000) * stride - 500000000,
              ((i * 13) % 10000) * stride - 500000000) for i in range(n)]
    bombers = [(i & 1, ((i * 5) % 12000) * stride - 500000000) for i in range(m)]
    return format_cases([(bases, bombers)])


def build_trace():
    sample = "3 2\n1 2\n1 3\n2 3\n0 1\n1 3\n0 0\n"
    bases = [(1, 2), (1, 3), (2, 3)]
    bombers = [(0, 1), (1, 3)]
    first_x = {}
    first_y = {}
    for idx, (axis, coord) in enumerate(bombers):
        if axis == 0:
            first_x.setdefault(coord, idx)
        else:
            first_y.setdefault(coord, idx)
    lines = [
        f"firstX = {first_x}, firstY = {first_y}",
    ]
    counts = [0] * len(bombers)
    for bx, by in bases:
        hx = first_x.get(bx, len(bombers))
        hy = first_y.get(by, len(bombers))
        hit = min(hx, hy)
        counts[hit] += 1
        lines.append(f"base ({bx}, {by}): hx={hx}, hy={hy} -> bomber {hit}")
    lines.append(f"destroyed = {counts}")
    assert oracle(sample) == brute_force(sample)
    return "\n".join(lines)


def main():
    if "--trace" in sys.argv:
        print(build_trace())
        return

    max_in_text = build_max_input_case()
    max_out_text = build_max_output_case()

    suite = Suite(
        "BOMB2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=len(max_in_text.encode("utf-8")),
        max_output_bytes=len(oracle(max_out_text).encode("utf-8")),
    )

    sample = "3 2\n1 2\n1 3\n2 3\n0 1\n1 3\n0 0\n"
    assert oracle(sample) == brute_force(sample)
    suite.sample(sample)

    tiny_cases = [
        ("hit_x", format_cases([([(5, 7)], [(0, 5)])])),
        ("hit_y", format_cases([([(5, 7)], [(1, 7)])])),
        ("miss", format_cases([([(5, 7)], [(0, 6), (1, 8)])])),
        ("no_bases", format_cases([([], [(0, 0), (1, 0), (0, 5)])])),
        ("no_bombers", format_cases([([(1, 2), (3, 4)], [])])),
    ]
    for label, text in tiny_cases:
        assert oracle(text) == brute_force(text)
        suite.add("02_tiny", label, text)

    boundary_text = format_cases([
        (
            [
                (-1000000000, -1000000000),
                (-999999999, 1000000000),
                (1000000000, 999999999),
                (-1000000001, 0),
                (0, 1000000001),
                (-2147483648, 2147483647),
                (5000000000, -5000000000),
                (0, 0),
            ],
            [
                (0, -1000000000),
                (1, -1000000000),
                (0, 1000000000),
                (1, 1000000000),
                (0, 0),
                (1, 0),
                (0, -999999999),
                (1, 999999999),
            ],
        )
    ])
    assert oracle(boundary_text) == brute_force(boundary_text)
    suite.add("03_boundary", "limits_and_oob", boundary_text)

    structured_cases = [
        (
            "sorted_grid",
            format_cases([(
                [(x, y) for x in range(10) for y in range(10)],
                [(0, x) for x in range(10)] + [(1, y) for y in range(10)],
            )]),
        ),
        (
            "reverse_grid",
            format_cases([(
                [(x, y) for x in range(9, -1, -1) for y in range(9, -1, -1)],
                [(1, y) for y in range(9, -1, -1)] + [(0, x) for x in range(9, -1, -1)],
            )]),
        ),
        (
            "all_equal_bases",
            format_cases([(
                [(42, -42)] * 50,
                [(0, 42), (1, -42), (0, 42), (1, -42)],
            )]),
        ),
        (
            "alternating_bombers",
            format_cases([(
                [(x, y) for x in range(12) for y in range(12)],
                [(i & 1, i // 2) for i in range(24)],
            )]),
        ),
    ]
    for label, text in structured_cases:
        assert oracle(text) == brute_force(text)
        suite.add("04_structured", label, text)

    adv_same_line = format_cases([(
        [(0, i) for i in range(100000)],
        [(0, 0)] * 100000,
    )])
    adv_same_point = format_cases([(
        [(0, 0)] * 100000,
        [(i & 1, 0) for i in range(100000)],
    )])
    adv_reverse_priority = format_cases([(
        [(i, i) for i in range(50000)],
        [(1, i) for i in range(49999, -1, -1)] + [(0, i) for i in range(50000)],
    )])
    suite.add("05_adversarial", "all_on_one_line", adv_same_line)
    suite.add("05_adversarial", "all_at_origin", adv_same_point)
    suite.add("05_adversarial", "reverse_priority", adv_reverse_priority)

    suite.random_cases(make_random_block, seeds=32, per_seed=10)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "full_negative", max_in_text)
    suite.add("09_max_output", "distinct_hits", max_out_text)

    format_text = "\n\n  3   2  \n\n1   2\n  1 3\n2  3  \n\n0   1\n  1 3\n\n\n 2 3 \n 0 0 \n 1 0 \n 0 0 \n 1 0 \n 0 1 \n\n  0   0 \n\n"
    assert oracle(format_text) == brute_force(format_text)
    suite.add("10_format", "blank_and_spaces", format_text)

    state_text = format_cases([
        ([(1, 1), (2, 2), (3, 3), (4, 4)], [(0, 1), (1, 2), (0, 3), (1, 4)]),
        ([], [(0, 1), (1, 2)]),
        ([(1, 1)], [(1, 1), (0, 1)]),
        ([(100, -100), (100, -100)], []),
        ([(100, -100)], [(0, 999), (0, 100)]),
    ])
    assert oracle(state_text) == brute_force(state_text)
    suite.add("11_state", "state_reset", state_text)

    numeric_cases = [
        (
            "signed_extremes",
            format_cases([(
                [(-1000000000, 1000000000), (1000000000, -1000000000), (-1, -1), (0, 0), (1, 1)],
                [(0, -1000000000), (1, -1000000000), (0, 0), (1, 1), (0, 1000000000)],
            )]),
        ),
        (
            "single_hit_100k",
            format_cases([(
                [(777777777, -777777777)] * 100000,
                [(0, 0), (1, -777777777), (0, 777777777)],
            )]),
        ),
    ]
    for label, text in numeric_cases:
        if label == "signed_extremes":
            assert oracle(text) == brute_force(text)
        suite.add("12_numeric", label, text)

    suite.add("13_long_run", "three_max_cases", build_long_run_case())
    suite.add("14_extreme", "combined_maxima", build_extreme_case())

    envelope_text = "0003\t0002  \r\n001\t2\r\n1\t+003  \r\n+2\t3\r\n00\t+1\r\n01\t003\r\n00\t00"
    assert oracle(envelope_text) == brute_force(envelope_text)
    suite.add("15_envelope", "crlf_tabs_zeros_eof", envelope_text, expected=oracle(envelope_text), raw=True)

    suite.skip(
        "16_recursion",
        "The statement defines independent line-bomb queries with no recursive or tree structure, so our offline sweep uses flat loops only.",
    )
    suite.add("17_memory", "distinct_ten_digit", format_cases([(
        [(-1000000000 + i * 19999, 1000000000 - i * 19997) for i in range(100000)],
        [(i & 1, -1000000000 + i * 19999 if (i & 1) == 0 else 1000000000 - i * 19997) for i in range(100000)],
    )]))
    suite.skip(
        "18_precision",
        "The statement uses exact integer coordinates and exact destroyed-base counts with no division, rounding, or floating-point operations.",
    )
    suite.add("19_collision", "stride_65536_keys", build_collision_case())

    trap_text = format_cases([(
        [(1, 1), (1, 2), (2, 1), (2, 2), (3, 3), (3, 3)],
        [(1, 1), (0, 1), (0, 2), (1, 2), (1, 1), (0, 3), (1, 3)],
    )])
    assert oracle(trap_text) == brute_force(trap_text)
    suite.add("20_heuristic_trap", "order_and_dup_trap", trap_text)

    suite.write()


if __name__ == "__main__":
    main()
