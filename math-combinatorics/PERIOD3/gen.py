#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

MAX_PERIOD = 50
MAX_ABS_Y = 10 ** 9 - 1
MAX_QUERY = 10 ** 9 - 1
MIN_I32 = -(1 << 31)
MAX_I32 = (1 << 31) - 1


def value_at(components, position):
    return sum(comp[position % len(comp)] for comp in components)


def render(components, size, queries):
    values = [value_at(components, pos) for pos in range(size * size)]
    lines = [str(size)]
    lines.append(" ".join(str(val) for val in values))
    lines.append(" ".join(str(pos) for pos in queries))
    return "\n".join(lines) + "\n"


def expected_text(components, size, queries):
    return " ".join(str(value_at(components, pos)) for pos in queries) + "\n"


def make_case(components, size, queries, check_bounds=True):
    assert 1 <= size <= MAX_PERIOD
    assert len(queries) == size * size
    for comp in components:
        assert 1 <= len(comp) <= size
    if check_bounds:
        for pos in range(size * size):
            val = value_at(components, pos)
            assert -MAX_ABS_Y <= val <= MAX_ABS_Y, (pos, val)
        for pos in queries:
            ans = value_at(components, pos)
            assert MIN_I32 <= ans <= MAX_I32, (pos, ans)
    return render(components, size, queries), expected_text(components, size, queries)


def random_components(rng, size, count, max_total_mag):
    limit = max(1, max_total_mag // max(1, count))
    components = []
    for _ in range(count):
        period = rng.randint(1, size)
        components.append([rng.randint(-limit, limit) for _ in range(period)])
    return components


def gaussian_oracle_small(size, values, queries):
    rows = []
    var_info = []
    for period in range(1, size + 1):
        for residue in range(period):
            var_info.append((period, residue))
    from fractions import Fraction
    num_vars = len(var_info)
    for pos in range(size * size):
        row = [Fraction(0)] * (num_vars + 1)
        for col, (period, residue) in enumerate(var_info):
            if pos % period == residue:
                row[col] = Fraction(1)
        row[num_vars] = Fraction(values[pos])
        rows.append(row)
    pivots = []
    cur_row = 0
    for col in range(num_vars):
        pivot = None
        for r in range(cur_row, len(rows)):
            if rows[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        rows[cur_row], rows[pivot] = rows[pivot], rows[cur_row]
        factor = rows[cur_row][col]
        for c in range(col, num_vars + 1):
            rows[cur_row][c] /= factor
        for r in range(len(rows)):
            if r != cur_row and rows[r][col] != 0:
                mult = rows[r][col]
                for c in range(col, num_vars + 1):
                    rows[r][c] -= mult * rows[cur_row][c]
        pivots.append((cur_row, col))
        cur_row += 1
    sol = [Fraction(0)] * num_vars
    for r, col in pivots:
        sol[col] = rows[r][num_vars]
    out = []
    for pos in queries:
        total = Fraction(0)
        for col, (period, residue) in enumerate(var_info):
            if pos % period == residue:
                total += sol[col]
        assert total.denominator == 1
        out.append(str(total.numerator))
    return " ".join(out) + "\n"


SAMPLE_SIZE = 3
SAMPLE_COMPONENTS = [[10], [5, -8], [0, 1, 2]]
SAMPLE_QUERIES = [10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]
SAMPLE_INPUT = render(SAMPLE_COMPONENTS, SAMPLE_SIZE, SAMPLE_QUERIES)
SAMPLE_OUTPUT = "16 16 16 16 16 16 16 16 16\n"
assert SAMPLE_INPUT == (
    "3\n"
    "15 3 17 2 16 4 15 3 17\n"
    "10 100 1000 10000 100000 1000000 10000000 100000000 1000000000\n"
)
assert expected_text(SAMPLE_COMPONENTS, SAMPLE_SIZE, SAMPLE_QUERIES) == SAMPLE_OUTPUT
assert gaussian_oracle_small(
    SAMPLE_SIZE,
    [value_at(SAMPLE_COMPONENTS, pos) for pos in range(SAMPLE_SIZE * SAMPLE_SIZE)],
    SAMPLE_QUERIES,
) == SAMPLE_OUTPUT


def build_extreme_i32_components():
    periods = [49, 47, 43, 41, 37]
    lcm_val = 1
    for p in periods:
        lcm_val *= p
    target_neg = lcm_val - 1
    target_pos = lcm_val - 2
    neg_pulses = [-429496730, -429496730, -429496730, -429496730, -429496728]
    pos_pulses = [429496729, 429496729, 429496729, 429496729, 429496731]
    assert sum(neg_pulses) == MIN_I32
    assert sum(pos_pulses) == MAX_I32
    components = []
    for period, neg_val, pos_val in zip(periods, neg_pulses, pos_pulses):
        comp = [0] * period
        comp[target_neg % period] = neg_val
        comp[target_pos % period] = pos_val
        components.append(comp)
    assert value_at(components, target_neg) == MIN_I32
    assert value_at(components, target_pos) == MAX_I32
    return components, target_neg, target_pos, lcm_val


def build_max_input_case():
    size = MAX_PERIOD
    components = [[-999999999]]
    queries = [MAX_QUERY - (idx % 1000) for idx in range(size * size)]
    return make_case(components, size, queries)


def build_max_output_case():
    size = MAX_PERIOD
    components = [[-999999999]]
    queries = [100000000 + idx for idx in range(size * size)]
    return make_case(components, size, queries)


def build():
    suite = Suite(
        "PERIOD3",
        lambda text: "",
        ROOT,
        level=2,
        max_input_bytes=52503,
        max_output_bytes=30000,
    )
    suite.add("01_sample", "sample", SAMPLE_INPUT, expected=SAMPLE_OUTPUT)

    tiny_defs = [
        ("n1_zero", [[0]], 1, [4]),
        ("n1_pos", [[7]], 1, [3]),
        ("n1_neg", [[-7]], 1, [999999999]),
        ("n2_zero", [[0]], 2, [5, 6, 7, 8]),
        ("n2_p1", [[5]], 2, [1, 2, 10, 11]),
        ("n2_p2", [[3, -4]], 2, [1, 2, 3, 100]),
        ("n2_mix", [[2], [-5, 7]], 2, [1, 2, 3, 999999999]),
    ]
    for label, comps, size, queries in tiny_defs:
        text, out = make_case(comps, size, queries)
        suite.add("02_tiny", label, text, expected=out)

    boundary_defs = [
        ("n1_maxpos", [[MAX_ABS_Y]], 1, [1]),
        ("n1_maxneg", [[-MAX_ABS_Y]], 1, [MAX_QUERY]),
        ("n1_q1e9", [[123456789]], 1, [10 ** 9]),
        ("n50_qmin", [[1000000]], 50, [1] * 2500),
        ("n50_qmax", [[-1000000]], 50, [MAX_QUERY] * 2500),
        ("n50_q0", [[123, -456, 789]], 50, [0] * 2500),
    ]
    for label, comps, size, queries in boundary_defs:
        text, out = make_case(comps, size, queries, check_bounds=False)
        suite.add("03_boundary", label, text, expected=out)

    structured_rng = random.Random(20260301)
    all_periods_50 = [
        [structured_rng.randint(-1000000, 1000000) for _ in range(period)]
        for period in range(1, 51)
    ]
    structured_defs = [
        ("alt_n50", [[MAX_ABS_Y, -MAX_ABS_Y]], 50, list(range(1, 2501))),
        ("rev_n50", [[1, -2, 3, -4, 5]], 50, [MAX_QUERY - idx for idx in range(2500)]),
        ("prime47", [[(idx * 17) % 1000 - 500 for idx in range(47)]], 50, [idx * 47 + 13 for idx in range(1, 2501)]),
        ("all_1_to_50", all_periods_50, 50, [idx * 399999 + 1 for idx in range(2500)]),
        ("dup_queries", [[3, -7, 11, -13, 17, -19, 23]], 50, [777777777] * 2500),
        ("const_zero_n50", [[0]], 50, [idx + 1 for idx in range(2500)]),
    ]
    for label, comps, size, queries in structured_defs:
        text, out = make_case(comps, size, queries)
        suite.add("04_structured", label, text, expected=out)

    adv_rng = random.Random(20260501)
    prime_periods = [p for p in range(2, 51) if all(p % d != 0 for d in range(2, p))]
    prime_power_periods = [2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 23, 25, 27, 29, 31, 32, 37, 41, 43, 47, 49]
    adv_defs = [
        ("primes_only", [[adv_rng.randint(-5000000, 5000000) for _ in range(p)] for p in prime_periods], 50, [adv_rng.randint(1, MAX_QUERY) for _ in range(2500)]),
        ("prime_powers", [[adv_rng.randint(-5000000, 5000000) for _ in range(p)] for p in prime_power_periods], 50, [adv_rng.randint(1, MAX_QUERY) for _ in range(2500)]),
        ("dense_50", [[adv_rng.randint(-15000000, 15000000) for _ in range(p)] for p in range(1, 51)], 50, [adv_rng.randint(1, MAX_QUERY) for _ in range(2500)]),
    ]
    for label, comps, size, queries in adv_defs:
        text, out = make_case(comps, size, queries)
        suite.add("05_adversarial", label, text, expected=out)

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        if seed < 8:
            size = rng.randint(1, 8)
        elif seed < 20:
            size = rng.randint(9, 30)
        elif seed < 28:
            size = rng.randint(31, 49)
        else:
            size = 50
        count = rng.randint(1, size)
        comps = random_components(rng, size, count, MAX_ABS_Y // 2)
        queries = [rng.randint(1, MAX_QUERY) for _ in range(size * size)]
        text, out = make_case(comps, size, queries)
        suite.add("06_random", f"s{seed:02d}", text, seed=seed, expected=out)

    for val in range(-3, 4):
        for query in (1, 2, 10):
            text, out = make_case([[val]], 1, [query])
            suite.add("07_exhaustive", f"n1_v{val}_q{query}", text, expected=out)
    seen_n2 = set()
    for y0 in range(-2, 3):
        for y1 in range(-2, 3):
            if (y0, y1) in seen_n2:
                continue
            seen_n2.add((y0, y1))
            text, out = make_case([[y0, y1]], 2, [1, 2, 3, 4])
            suite.add("07_exhaustive", f"n2_{y0}_{y1}", text, expected=out)

    max_in_text, max_in_out = build_max_input_case()
    suite.add("08_max_input", "max50_neg9", max_in_text, expected=max_in_out)

    max_out_text, max_out_out = build_max_output_case()
    suite.add("09_max_output", "max50_out9", max_out_text, expected=max_out_out)

    fmt_text, fmt_out = make_case([[10], [5, -8], [0, 1, 2]], 3, SAMPLE_QUERIES)
    fmt_lines = fmt_text.strip().split("\n")
    fmt_spaced = f"  {fmt_lines[0]}  \n\n  " + "   ".join(fmt_lines[1].split()) + "  \n\n" + "  ".join(fmt_lines[2].split()) + "  \n"
    suite.add("10_format", "extra_spaces_blanks", fmt_spaced, expected=fmt_out, raw=True)

    state_rng = random.Random(20261101)
    state_comps = [[0] * 48 + [state_rng.randint(-1000000, 1000000)], [0] * 49 + [state_rng.randint(-1000000, 1000000)]]
    state_text, state_out = make_case(state_comps, 50, [state_rng.randint(1, MAX_QUERY) for _ in range(2500)])
    suite.add("11_state", "sparse_high_periods", state_text, expected=state_out)

    ext_comps, target_neg, target_pos, lcm_val = build_extreme_i32_components()
    num_queries = [target_neg, target_pos, lcm_val, target_neg + lcm_val, target_pos + lcm_val, target_neg + 2 * lcm_val]
    while len(num_queries) < 2500:
        num_queries.append(1 + len(num_queries) * 399989)
    num_text, num_out = make_case(ext_comps, 50, num_queries)
    suite.add("12_numeric", "signed_i32_extremes", num_text, expected=num_out)

    long_rng = random.Random(20261301)
    long_comps = [[long_rng.randint(-19000000, 19000000) for _ in range(p)] for p in range(1, 51)]
    long_text, long_out = make_case(long_comps, 50, [long_rng.randint(1, MAX_QUERY) for _ in range(2500)])
    suite.add("13_long_run", "full_50_dense", long_text, expected=long_out)

    long_rng2 = random.Random(20261302)
    long_comps2 = [[long_rng2.randint(-19000000, 19000000) for _ in range(p)] for p in range(1, 51)]
    long_text2, long_out2 = make_case(long_comps2, 50, [MAX_QUERY - idx * 31337 for idx in range(2500)])
    suite.add("13_long_run", "full_50_high_queries", long_text2, expected=long_out2)

    ext_queries = [target_neg if idx % 2 == 0 else target_pos for idx in range(2500)]
    ext_text, ext_out = make_case(ext_comps, 50, ext_queries)
    suite.add("14_extreme", "combined_max50_i32", ext_text, expected=ext_out)

    env_lines = fmt_text.strip().split("\n")
    env_crlf = f"0{env_lines[0]}\t\r\n" + "\t".join(env_lines[1].split()) + "\r\n\r\n" + " ".join(env_lines[2].split())
    suite.add("15_envelope", "crlf_tabs_no_eol", env_crlf, expected=fmt_out, raw=True)

    suite.skip(
        "16_recursion",
        "Problem takes one flat array of N*N values with N<=50 and uses purely iterative loops without recursion.",
    )

    mem_rng = random.Random(20261701)
    mem_comps = [[mem_rng.randint(-10000000, 10000000) for _ in range(p)] for p in range(1, 51)]
    mem_text, mem_out = make_case(mem_comps, 50, [mem_rng.randint(1, MAX_QUERY) for _ in range(2500)])
    suite.add("17_memory", "max_degree_774_tables", mem_text, expected=mem_out)

    suite.skip(
        "18_precision",
        "All inputs y, queries x, and outputs f(x) are exact integers solved via exact modular arithmetic with zero floating point.",
    )
    suite.skip(
        "19_collision",
        "Periods are contiguous integers 1..50 indexed directly in flat arrays with no hash tables or associative maps.",
    )

    trap_rng = random.Random(20262001)
    trap_periods = [29, 31, 37, 41, 43, 47]
    trap_comps = [[trap_rng.randint(-100000000, 100000000) for _ in range(p)] for p in trap_periods]
    trap_queries = [trap_rng.randint(10000000, MAX_QUERY) for _ in range(2500)]
    trap_text, trap_out = make_case(trap_comps, 50, trap_queries)
    suite.add("20_heuristic_trap", "coprime_periods_no_short_repeat", trap_text, expected=trap_out)

    suite.write()


if __name__ == "__main__":
    build()
