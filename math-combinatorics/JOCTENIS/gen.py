#!/usr/bin/env python3
from decimal import Decimal, getcontext, ROUND_HALF_UP
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import random
import sys

getcontext().prec = 60

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """1 1 2 2
0 50
50 0
3 3 6 2
0 88 2 76 71 24 50 4
12 0 54 37 84 95 88 98
98 46 0 66 36 13 33 33
24 63 34 0 29 21 96 63
29 16 64 71 0 0 47 13
76 5 87 79 100 0 56 89
50 12 67 4 53 44 0 23
96 2 67 37 87 11 77 0
-1 -1 -1 -1
"""

SET_CACHE = {}
MATCH_CACHE = {}
ZERO = Decimal(0)
ONE = Decimal(1)
HUNDRED = Decimal(100)
QUANT = Decimal("0.01")


def oracle_set_stats(prob_int, need_games, need_diff):
    if prob_int == 0:
        return ZERO, Decimal(need_games)
    if prob_int == 100:
        return ONE, Decimal(need_games)
    if prob_int > 50:
        win_m, exp_m = oracle_set_stats(100 - prob_int, need_games, need_diff)
        return ONE - win_m, exp_m
    key = (prob_int, need_games, need_diff)
    if key in SET_CACHE:
        return SET_CACHE[key]
    p = Decimal(prob_int) / HUNDRED
    q = ONE - p
    size = 2 * need_diff - 1
    cp = [ZERO] * size
    dw = [ZERO] * size
    de = [ZERO] * size
    for idx in range(size):
        rhs_w = p if idx == size - 1 else ZERO
        if idx == 0:
            cp[0] = -p
            dw[0] = rhs_w
            de[0] = ONE
        else:
            denom = ONE + q * cp[idx - 1]
            cp[idx] = -p / denom
            dw[idx] = (rhs_w + q * dw[idx - 1]) / denom
            de[idx] = (ONE + q * de[idx - 1]) / denom
    walk_w = [ZERO] * size
    walk_e = [ZERO] * size
    walk_w[size - 1] = dw[size - 1]
    walk_e[size - 1] = de[size - 1]
    for idx in range(size - 2, -1, -1):
        walk_w[idx] = dw[idx] - cp[idx] * walk_w[idx + 1]
        walk_e[idx] = de[idx] - cp[idx] * walk_e[idx + 1]
    deuce = need_games - need_diff
    if deuce == 0:
        res = (walk_w[need_diff - 1], walk_e[need_diff - 1])
        SET_CACHE[key] = res
        return res
    dp = [ZERO] * need_games
    dp[0] = ONE
    win_prob = ZERO
    exp_games = ZERO
    for wins in range(need_games):
        next_dp = [ZERO] * need_games
        for losses in range(need_games):
            val = dp[losses]
            if val == ZERO:
                continue
            pa = val * p
            if wins + 1 == need_games:
                win_prob += pa
                exp_games += pa * Decimal(wins + 1 + losses)
            elif wins + 1 >= deuce and losses >= deuce:
                idx = (wins + 1 - losses) + (need_diff - 1)
                win_prob += pa * walk_w[idx]
                exp_games += pa * (Decimal(wins + 1 + losses) + walk_e[idx])
            else:
                next_dp[losses] += pa
            pb = val * q
            if losses + 1 == need_games:
                exp_games += pb * Decimal(wins + losses + 1)
            elif wins >= deuce and losses + 1 >= deuce:
                idx = (wins - (losses + 1)) + (need_diff - 1)
                win_prob += pb * walk_w[idx]
                exp_games += pb * (Decimal(wins + losses + 1) + walk_e[idx])
            else:
                dp[losses + 1] += pb
        dp = next_dp
    res = (win_prob, exp_games)
    SET_CACHE[key] = res
    return res


def oracle_match_stats(prob_int, need_sets, need_games, need_diff):
    if prob_int > 50:
        win_m, exp_m = oracle_match_stats(100 - prob_int, need_sets, need_games, need_diff)
        return ONE - win_m, exp_m
    key = (prob_int, need_sets, need_games, need_diff)
    if key in MATCH_CACHE:
        return MATCH_CACHE[key]
    set_w, set_e = oracle_set_stats(prob_int, need_games, need_diff)
    set_l = ONE - set_w
    dp = [[ZERO] * (need_sets + 1) for _ in range(need_sets + 1)]
    dp[0][0] = ONE
    win_prob = ZERO
    exp_sets = ZERO
    for sa in range(need_sets):
        for sb in range(need_sets):
            val = dp[sa][sb]
            if val == ZERO:
                continue
            wa = val * set_w
            wb = val * set_l
            if sa + 1 == need_sets:
                win_prob += wa
                exp_sets += wa * Decimal(sa + 1 + sb)
            else:
                dp[sa + 1][sb] += wa
            if sb + 1 == need_sets:
                exp_sets += wb * Decimal(sa + sb + 1)
            else:
                dp[sa][sb + 1] += wb
    res = (win_prob, exp_sets * set_e)
    MATCH_CACHE[key] = res
    return res


def oracle_brackets(players, match_prob, match_exp):
    count = len(players)
    if count == 1:
        return [(ZERO, {players[0]: ONE})]
    half = count // 2
    first = players[0]
    rest = players[1:]
    outcomes = []
    for chosen in combinations(rest, half - 1):
        left_group = [first] + list(chosen)
        left_set = set(left_group)
        right_group = [p for p in players if p not in left_set]
        left_list = oracle_brackets(left_group, match_prob, match_exp)
        right_list = oracle_brackets(right_group, match_prob, match_exp)
        for lexp, lprob in left_list:
            for rexp, rprob in right_list:
                total_exp = lexp + rexp
                win_map = {}
                for lp, lw in lprob.items():
                    acc = ZERO
                    for rp, rw in rprob.items():
                        meet = lw * rw
                        total_exp += meet * match_exp[lp][rp]
                        acc += meet * match_prob[lp][rp]
                    win_map[lp] = acc
                for rp, rw in rprob.items():
                    acc = ZERO
                    for lp, lw in lprob.items():
                        acc += lw * rw * match_prob[rp][lp]
                    win_map[rp] = acc
                outcomes.append((total_exp, win_map))
    return outcomes


def oracle_solve_case(rounds, need_sets, need_games, need_diff, grid):
    players = list(range(1 << rounds))
    count = len(players)
    mp = [[ZERO] * count for _ in range(count)]
    me = [[ZERO] * count for _ in range(count)]
    for i in range(count):
        for j in range(i + 1, count):
            wm, em = oracle_match_stats(grid[i][j], need_sets, need_games, need_diff)
            mp[i][j] = wm
            mp[j][i] = ONE - wm
            me[i][j] = em
            me[j][i] = em
    best = max(exp for exp, _ in oracle_brackets(players, mp, me))
    return best


def format_case_dec(val):
    return str(val.quantize(QUANT, rounding=ROUND_HALF_UP))


def oracle(text):
    tokens = text.split()
    pos = 0
    lines = []
    while pos < len(tokens):
        rounds = int(tokens[pos])
        need_sets = int(tokens[pos + 1])
        need_games = int(tokens[pos + 2])
        need_diff = int(tokens[pos + 3])
        pos += 4
        if rounds == -1:
            break
        count = 1 << rounds
        grid = []
        for _ in range(count):
            row = [int(tokens[pos + c]) for c in range(count)]
            pos += count
            grid.append(row)
        lines.append(format_case_dec(oracle_solve_case(rounds, need_sets, need_games, need_diff, grid)))
    return "\n".join(lines) + ("\n" if lines else "")


def exact_fraction_set(prob_int, need_games, need_diff):
    p = Fraction(prob_int, 100)
    q = 1 - p
    states = []
    state_idx = {}
    for a in range(need_games):
        for b in range(need_games):
            if a >= need_games and b >= need_games:
                continue
            if a >= need_games - need_diff and b >= need_games - need_diff and abs(a - b) >= need_diff:
                continue
            if a >= need_games - need_diff and b >= need_games - need_diff:
                continue
            state_idx[(a, b)] = len(states)
            states.append(("pre", a, b))
    for k in range(-(need_diff - 1), need_diff):
        state_idx[("d", k)] = len(states)
        states.append(("deuce", k, 0))
    n = len(states)
    mat_w = [[Fraction(0)] * (n + 1) for _ in range(n)]
    mat_e = [[Fraction(0)] * (n + 1) for _ in range(n)]
    def target_ref(kind, a, b):
        if kind == "pre":
            if a >= need_games and a - b >= need_diff:
                return ("win", 0)
            if b >= need_games and b - a >= need_diff:
                return ("lose", 0)
            if a >= need_games - need_diff and b >= need_games - need_diff:
                return ("var", state_idx[("d", a - b)])
            return ("var", state_idx[(a, b)])
        else:
            if a == need_diff:
                return ("win", 0)
            if a == -need_diff:
                return ("lose", 0)
            return ("var", state_idx[("d", a)])
    for i, (kind, a, b) in enumerate(states):
        mat_w[i][i] = Fraction(1)
        mat_e[i][i] = Fraction(1)
        mat_e[i][n] = Fraction(1)
        if kind == "pre":
            w_res = target_ref("pre", a + 1, b)
            l_res = target_ref("pre", a, b + 1)
        else:
            w_res = target_ref("deuce", a + 1, 0)
            l_res = target_ref("deuce", a - 1, 0)
        for prob, res in ((p, w_res), (q, l_res)):
            if res[0] == "win":
                mat_w[i][n] += prob
            elif res[0] == "var":
                mat_w[i][res[1]] -= prob
                mat_e[i][res[1]] -= prob
    def solve_gauss(mat):
        m = [row[:] for row in mat]
        for col in range(n):
            piv = col
            while m[piv][col] == 0:
                piv += 1
            m[col], m[piv] = m[piv], m[col]
            pv = m[col][col]
            for j in range(col, n + 1):
                m[col][j] /= pv
            for r in range(n):
                if r != col and m[r][col] != 0:
                    fac = m[r][col]
                    for j in range(col, n + 1):
                        m[r][j] -= fac * m[col][j]
        return [m[i][n] for i in range(n)]
    start = state_idx[(0, 0)] if need_games > need_diff else state_idx[("d", 0)]
    return solve_gauss(mat_w)[start], solve_gauss(mat_e)[start]


def check_oracle_asserts():
    for p_int, j, d in [(50, 2, 2), (50, 2, 1), (37, 4, 2), (12, 5, 3), (49, 3, 1), (0, 3, 2), (100, 3, 2)]:
        fw, fe = exact_fraction_set(p_int, j, d)
        dw, de = oracle_set_stats(p_int, j, d)
        assert abs(float(dw) - float(fw)) < 1e-14, (p_int, j, d, dw, fw)
        assert abs(float(de) - float(fe)) < 1e-14, (p_int, j, d, de, fe)
    assert oracle(SAMPLE_INPUT) == "4.00\n224.08\n"
    exact_tie = format_case_dec(Decimal("12.345"))
    assert exact_tie == "12.35", exact_tie


def make_symmetric(grid):
    n = len(grid)
    out = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            val = int(grid[i][j])
            out[i][j] = val
            out[j][i] = 100 - val
    return out


def fmt_case(rounds, need_sets, need_games, need_diff, grid, sep=" ", line_end="\n", pad_nums=False):
    if pad_nums:
        header = f"{rounds:03d}{sep}{need_sets:03d}{sep}{need_games:03d}{sep}{need_diff:03d}"
    else:
        header = f"{rounds}{sep}{need_sets}{sep}{need_games}{sep}{need_diff}"
    rows = [header]
    for row in grid:
        if pad_nums:
            rows.append(sep.join(f"{val:03d}" for val in row))
        else:
            rows.append(sep.join(str(val) for val in row))
    return line_end.join(rows) + line_end


def fmt_block(cases, sep=" ", line_end="\n", extra_blank=False, trailing_nl=True, pad_nums=False):
    parts = []
    for rounds, need_sets, need_games, need_diff, grid in cases:
        parts.append(fmt_case(rounds, need_sets, need_games, need_diff, grid, sep=sep, line_end=line_end, pad_nums=pad_nums))
        if extra_blank:
            parts.append(line_end)
    if pad_nums:
        parts.append(f"-01{sep}-01{sep}-01{sep}-01")
    else:
        parts.append(f"-1{sep}-1{sep}-1{sep}-1")
    text = "".join(parts)
    if trailing_nl:
        text += line_end
    return text


def uniform_grid(count, val):
    grid = [[0] * count for _ in range(count)]
    for i in range(count):
        for j in range(i + 1, count):
            grid[i][j] = val
            grid[j][i] = 100 - val
    return grid


def transitive_grid(count, high=100):
    grid = [[0] * count for _ in range(count)]
    for i in range(count):
        for j in range(i + 1, count):
            grid[i][j] = high
            grid[j][i] = 100 - high
    return grid


def cyclic_grid(count, val=80):
    grid = [[0] * count for _ in range(count)]
    for i in range(count):
        for j in range(i + 1, count):
            if (j - i) % 2 == 1:
                grid[i][j] = val
                grid[j][i] = 100 - val
            else:
                grid[i][j] = 100 - val
                grid[j][i] = val
    return grid


def alternating_grid(count, low=1, high=99):
    grid = [[0] * count for _ in range(count)]
    for i in range(count):
        for j in range(i + 1, count):
            val = high if (i + j) % 2 == 1 else low
            grid[i][j] = val
            grid[j][i] = 100 - val
    return grid


def tiered_grid(count):
    rating = [10 * i for i in range(count)]
    grid = [[0] * count for _ in range(count)]
    for i in range(count):
        for j in range(i + 1, count):
            val = max(0, min(100, 50 + (rating[i] - rating[j])))
            grid[i][j] = val
            grid[j][i] = 100 - val
    return grid


def random_grid(rng, count, low=0, high=100):
    grid = [[0] * count for _ in range(count)]
    for i in range(count):
        for j in range(i + 1, count):
            val = rng.randint(low, high)
            grid[i][j] = val
            grid[j][i] = 100 - val
    return grid


def heuristic_trap_grid_4():
    return [
        [0, 50, 100, 100],
        [50, 0, 100, 100],
        [0, 0, 0, 50],
        [0, 0, 50, 0],
    ]


def heuristic_trap_grid_8():
    return [
        [0, 50, 50, 50, 100, 100, 100, 100],
        [50, 0, 50, 50, 100, 100, 100, 100],
        [50, 50, 0, 50, 100, 100, 100, 100],
        [50, 50, 50, 0, 100, 100, 100, 100],
        [0, 0, 0, 0, 0, 50, 50, 50],
        [0, 0, 0, 0, 50, 0, 50, 50],
        [0, 0, 0, 0, 50, 50, 0, 50],
        [0, 0, 0, 0, 50, 50, 50, 0],
    ]


def build_suite():
    check_oracle_asserts()
    suite = Suite(
        "JOCTENIS",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=200000,
        max_output_bytes=10000,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_p50", fmt_block([(1, 1, 1, 1, uniform_grid(2, 50))]))
    suite.add("02_tiny", "min_p0", fmt_block([(1, 1, 1, 1, uniform_grid(2, 0))]))
    suite.add("02_tiny", "min_p100", fmt_block([(1, 1, 1, 1, uniform_grid(2, 100))]))
    suite.add("02_tiny", "min_p1", fmt_block([(1, 1, 1, 1, uniform_grid(2, 1))]))
    suite.add("02_tiny", "min_p49", fmt_block([(1, 1, 1, 1, uniform_grid(2, 49))]))

    suite.add("03_boundary", "k1_s10_j100_d100", fmt_block([(1, 10, 100, 100, uniform_grid(2, 50))]))
    suite.add("03_boundary", "k1_s10_j100_d1", fmt_block([(1, 10, 100, 1, uniform_grid(2, 50))]))
    suite.add("03_boundary", "k2_s10_j100_d100", fmt_block([(2, 10, 100, 100, uniform_grid(4, 50))]))
    suite.add("03_boundary", "k3_s1_j1_d1", fmt_block([(3, 1, 1, 1, uniform_grid(8, 50))]))
    suite.add("03_boundary", "k3_s10_j100_d1", fmt_block([(3, 10, 100, 1, uniform_grid(8, 49))]))
    suite.add("03_boundary", "k3_s10_j100_d100_p0", fmt_block([(3, 10, 100, 100, transitive_grid(8, 0))]))
    suite.add("03_boundary", "k3_s10_j100_d100_p1", fmt_block([(3, 10, 100, 100, transitive_grid(8, 1))]))

    suite.add("04_structured", "equal_50_k3", fmt_block([(3, 5, 10, 2, uniform_grid(8, 50))]))
    suite.add("04_structured", "transitive_100", fmt_block([(3, 4, 8, 3, transitive_grid(8, 100))]))
    suite.add("04_structured", "cyclic_80", fmt_block([(3, 3, 6, 2, cyclic_grid(8, 80))]))
    suite.add("04_structured", "alternating_1_99", fmt_block([(3, 4, 12, 4, alternating_grid(8, 1, 99))]))
    suite.add("04_structured", "tiered_k3", fmt_block([(3, 6, 15, 5, tiered_grid(8))]))

    suite.add("05_adversarial", "near_half_d100", fmt_block([(3, 10, 100, 100, alternating_grid(8, 49, 51))]))
    suite.add("05_adversarial", "extreme_ratio_j100_d50", fmt_block([(3, 10, 100, 50, alternating_grid(8, 1, 99))]))
    suite.add("05_adversarial", "mixed_zero_hundred", fmt_block([
        (3, 8, 50, 25, [
            [0, 0, 100, 50, 49, 51, 1, 99],
            [100, 0, 0, 100, 50, 49, 51, 1],
            [0, 100, 0, 0, 100, 50, 49, 51],
            [50, 0, 100, 0, 0, 100, 50, 49],
            [51, 50, 0, 100, 0, 0, 100, 50],
            [49, 51, 50, 0, 100, 0, 0, 100],
            [99, 49, 51, 50, 0, 100, 0, 0],
            [1, 99, 49, 51, 50, 0, 100, 0],
        ])
    ]))

    def make_random_block(rng, _per_seed):
        cases = []
        for idx in range(7):
            rounds = rng.choice([1, 2, 3]) if idx < 4 else 3
            need_sets = rng.randint(1, 10)
            need_games = rng.randint(1, 100 if idx >= 5 else 25)
            need_diff = rng.randint(1, need_games)
            if idx % 3 == 0:
                grid = random_grid(rng, 1 << rounds, 45, 55)
            elif idx % 3 == 1:
                grid = random_grid(rng, 1 << rounds, 0, 100)
            else:
                grid = random_grid(rng, 1 << rounds, 1, 99)
            cases.append((rounds, need_sets, need_games, need_diff, grid))
        return fmt_block(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        cases = []
        for need_sets in (1, 2):
            for need_games in (1, 2, 3):
                for need_diff in range(1, need_games + 1):
                    for prob_int in (0, 25, 50):
                        cases.append((1, need_sets, need_games, need_diff, uniform_grid(2, prob_int)))
        return [("k1_small", fmt_block(cases))]

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    rng_max = random.Random(20261222)
    base_grids = [
        alternating_grid(8, 49, 51),
        alternating_grid(8, 48, 52),
        uniform_grid(8, 50),
        cyclic_grid(8, 55),
        tiered_grid(8),
        random_grid(rng_max, 8, 10, 90),
    ]
    for idx in range(1050):
        max_in_cases.append((3, 10, 100, 100, base_grids[idx % len(base_grids)]))
    suite.add("08_max_input", "k3_1050_cases", fmt_block(max_in_cases))

    max_out_cases = []
    out_grids = [
        uniform_grid(8, 50),
        alternating_grid(8, 49, 51),
        alternating_grid(8, 48, 52),
    ]
    for idx in range(1000):
        max_out_cases.append((3, 10, 100, 100, out_grids[idx % len(out_grids)]))
    suite.add("09_max_output", "k3_1000_maxout", fmt_block(max_out_cases))

    suite.add("10_format", "crlf_and_blanks", fmt_block([
        (1, 1, 2, 2, uniform_grid(2, 50)),
        (2, 2, 4, 2, cyclic_grid(4, 60)),
        (3, 3, 6, 2, tiered_grid(8)),
    ], sep="   ", line_end="\r\n", extra_blank=True), raw=True)

    suite.add("11_state", "mixed_cache_switches", fmt_block([
        (3, 10, 100, 100, uniform_grid(8, 50)),
        (1, 1, 1, 1, uniform_grid(2, 50)),
        (3, 10, 100, 100, uniform_grid(8, 50)),
        (2, 5, 20, 1, alternating_grid(4, 49, 51)),
        (3, 10, 100, 1, alternating_grid(8, 1, 99)),
        (3, 10, 100, 100, uniform_grid(8, 50)),
    ]))

    suite.add("12_numeric", "max_value_and_binom", fmt_block([
        (3, 10, 100, 100, uniform_grid(8, 50)),
        (3, 10, 100, 1, uniform_grid(8, 50)),
        (3, 10, 100, 1, alternating_grid(8, 1, 99)),
        (3, 10, 100, 50, alternating_grid(8, 1, 99)),
        (3, 10, 100, 99, alternating_grid(8, 1, 99)),
        (3, 10, 100, 100, alternating_grid(8, 1, 99)),
    ]))

    long_run_cases = []
    jd_pairs = [(100, 100), (100, 99), (100, 50), (100, 2), (100, 1), (99, 50), (80, 40)]
    for idx in range(1400):
        j_val, d_val = jd_pairs[idx % len(jd_pairs)]
        long_run_cases.append((3, 10, j_val, d_val, base_grids[idx % len(base_grids)]))
    suite.add("13_long_run", "sustained_jd_switches", fmt_block(long_run_cases))

    extreme_cases = []
    for idx in range(500):
        d_val = (100, 50, 1)[idx % 3]
        extreme_cases.append((3, 10, 100, d_val, base_grids[idx % len(base_grids)]))
    suite.add("14_extreme", "combined_maxima", fmt_block(extreme_cases))

    envelope_text = fmt_block([
        (1, 1, 2, 2, uniform_grid(2, 50)),
        (2, 3, 6, 2, tiered_grid(4)),
        (3, 1, 4, 2, cyclic_grid(8, 55)),
    ], sep="\t", line_end="\r\n", extra_blank=True, trailing_nl=False, pad_nums=True)
    suite.add("15_envelope", "no_nl_tabs_crlf_zeros", envelope_text, raw=True, expected=oracle(envelope_text))

    suite.skip("16_recursion", "Tournament depth K is capped at 3 rounds (8 players) with no recursive chains or trees.")
    suite.skip("17_memory", "State uses fixed 8-player matrices and 201-entry arrays for J <= 100, needing only a few KiB.")

    precision_cases = [
        (1, 1, 2, 1, uniform_grid(2, 50)),
        (1, 2, 1, 1, uniform_grid(2, 50)),
        (1, 1, 1, 1, uniform_grid(2, 49)),
        (1, 1, 1, 1, uniform_grid(2, 51)),
        (1, 10, 100, 100, uniform_grid(2, 49)),
        (1, 10, 100, 100, uniform_grid(2, 1)),
        (1, 10, 100, 1, uniform_grid(2, 49)),
        (1, 10, 100, 2, uniform_grid(2, 49)),
        (3, 10, 100, 100, alternating_grid(8, 49, 51)),
    ]
    exact_half_cases = []
    for k_val in (1, 2, 3):
        for s_val in range(1, 11):
            for j_val in (1, 2, 3, 4, 6):
                for d_val in range(1, min(j_val, 3) + 1):
                    val = oracle_solve_case(k_val, s_val, j_val, d_val, uniform_grid(1 << k_val, 50))
                    scaled = val * HUNDRED
                    if scaled == int(scaled) + Decimal("0.5"):
                        exact_half_cases.append((k_val, s_val, j_val, d_val, uniform_grid(1 << k_val, 50)))
    if exact_half_cases:
        precision_cases.extend(exact_half_cases[:10])
    suite.add("18_precision", "ties_and_near_half", fmt_block(precision_cases))

    suite.skip("19_collision", "No hash tables or key lookups are used; all indices are bounded integers in 0..100.")

    suite.add("20_heuristic_trap", "greedy_vs_optimal", fmt_block([
        (2, 5, 10, 2, heuristic_trap_grid_4()),
        (3, 5, 10, 2, heuristic_trap_grid_8()),
        (3, 3, 6, 2, [
            [0, 50, 100, 0, 50, 50, 100, 0],
            [50, 0, 100, 0, 50, 50, 100, 0],
            [0, 0, 0, 50, 0, 0, 50, 50],
            [100, 100, 50, 0, 100, 100, 50, 50],
            [50, 50, 100, 0, 0, 50, 100, 0],
            [50, 50, 100, 0, 50, 0, 100, 0],
            [0, 0, 50, 50, 0, 0, 0, 50],
            [100, 100, 50, 50, 100, 100, 50, 0],
        ]),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
