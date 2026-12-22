#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def ceil_div(numerator, denominator):
    if numerator <= 0:
        return 0
    return (numerator + denominator - 1) // denominator


def dp_small_exact(a1, b1, c1, d1, a2, b2, c2, d2, initial_n, cost_x, train_t, horizon=45):
    if a2 == 0 and b2 == 0 and c2 == 0 and d2 == 0:
        return 0
    need_other = ceil_div(b2, b1) + ceil_div(c2, c1) + ceil_div(d2, d1)
    states = {(initial_n, 0, 0, 0, 0)}
    for sec in range(1, horizon + 1):
        nxt = set()
        for working, rem, food_vs, other_vs, trained in states:
            choices = [(rem, trained)]
            if rem == 0 and food_vs * a1 >= (trained + 1) * cost_x:
                choices.append((train_t, trained + 1))
            for ch_rem, ch_tr in choices:
                need_f = ceil_div(a2 + ch_tr * cost_x, a1)
                new_rem = ch_rem - 1 if ch_rem > 0 else 0
                new_w = working + 1 if ch_rem == 1 else working
                max_f = min(working, max(0, max(need_f, ceil_div((ch_tr + 2) * cost_x, a1)) - food_vs))
                for take_f in range(max_f + 1):
                    take_o = working - take_f
                    nf = food_vs + take_f
                    no = min(need_other, other_vs + take_o)
                    if nf >= need_f and no >= need_other:
                        return sec
                    nxt.add((new_w, new_rem, nf, no, ch_tr))
        states = nxt
    raise ValueError("exceeded horizon in dp_small_exact")


def tick_oracle(a1, b1, c1, d1, a2, b2, c2, d2, initial_n, cost_x, train_t, horizon=2000):
    need_other = ceil_div(b2, b1) + ceil_div(c2, c1) + ceil_div(d2, d1)
    if need_other == 0 and a2 == 0:
        return 0
    working = initial_n
    rem = 0
    total_vs = 0
    trained = 0
    for sec in range(1, horizon + 1):
        if rem == 0 and total_vs * a1 >= (trained + 1) * cost_x:
            rem = train_t
            trained += 1
        prev_working = working
        total_vs += working
        if rem > 0:
            rem -= 1
            if rem == 0:
                working += 1
        useful = prev_working - initial_n
        if total_vs >= need_other + ceil_div(a2 + useful * cost_x, a1):
            return sec
    raise ValueError("exceeded horizon in tick_oracle")


def oracle_case(a1, b1, c1, d1, a2, b2, c2, d2, initial_n, cost_x, train_t):
    need_other = ceil_div(b2, b1) + ceil_div(c2, c1) + ceil_div(d2, d1)
    best = ceil_div(need_other + ceil_div(a2, a1), initial_n)
    if best == 0:
        return 0

    trained = 0
    working = initial_n
    cur_time = 0
    vs = 0
    finish_sum = 0
    saturated = False
    while True:
        req_vs = ceil_div((trained + 1) * cost_x, a1)
        if vs < req_vs:
            wait = ceil_div(req_vs - vs, working)
            cur_time += wait
            vs += wait * working
        ready = cur_time + train_t
        if ready >= best:
            break
        trained += 1
        finish_sum += ready
        cand = ceil_div(finish_sum + need_other + ceil_div(a2 + trained * cost_x, a1), initial_n + trained)
        if cand < best:
            best = cand
        prev_w = working
        cur_time = ready
        vs += prev_w * train_t
        working += 1
        if prev_w * train_t * a1 >= cost_x:
            saturated = True
            break

    if not saturated:
        return best

    base_trained = trained
    base_ready = cur_time
    base_sum = finish_sum
    base_w = working

    def exact_eval(extra):
        tot_tr = base_trained + extra
        tot_w = initial_n + tot_tr
        p_sum = base_sum + extra * base_ready + train_t * extra * (extra + 1) // 2
        f_sec = ceil_div(a2 + tot_tr * cost_x, a1)
        return ceil_div(p_sum + need_other + f_sec, tot_w)

    def real_scaled_num(extra):
        tot_tr = base_trained + extra
        p_sum = base_sum + extra * base_ready + train_t * extra * (extra + 1) // 2
        return (p_sum + need_other) * a1 + (a2 + tot_tr * cost_x)

    def real_less(left_e, right_e):
        return real_scaled_num(left_e) * (base_w + right_e) < real_scaled_num(right_e) * (base_w + left_e)

    hi = 1
    while real_less(hi * 2, hi):
        hi *= 2
        if hi > 10**12:
            break
    hi *= 2
    lo = 0
    while hi - lo > 10:
        left_mid = lo + (hi - lo) // 3
        right_mid = hi - (hi - lo) // 3
        if real_less(left_mid, right_mid):
            hi = right_mid
        else:
            lo = left_mid

    start = max(0, lo - 40)
    end = hi + 40
    for extra in range(start, end + 1):
        val = exact_eval(extra)
        if val < best:
            best = val
    return best


def oracle_text(text):
    tokens = text.split()
    out_lines = []
    idx = 0
    case_id = 0
    total = len(tokens)
    while idx + 10 < total:
        vals = [int(tokens[idx + offset]) for offset in range(11)]
        idx += 11
        case_id += 1
        ans = oracle_case(*vals)
        out_lines.append(f"Case {case_id}: {ans}\n")
    return "".join(out_lines)


def format_cases(rows):
    return "".join(
        f"{r[0]} {r[1]} {r[2]} {r[3]}\n{r[4]} {r[5]} {r[6]} {r[7]}\n{r[8]} {r[9]} {r[10]}\n"
        for r in rows
    )


SAMPLE_IN = """1 1 1 1
1 1 1 1
4 1 1
1 1 1 1
2 2 2 2
1 1 1
1 1 1 1
10 10 10 10
1 1 25
"""
SAMPLE_OUT = """Case 1: 1
Case 2: 5
Case 3: 34
"""
assert oracle_text(SAMPLE_IN) == SAMPLE_OUT
assert dp_small_exact(1, 1, 1, 1, 1, 1, 1, 1, 4, 1, 1) == 1
assert dp_small_exact(1, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1) == 5
assert dp_small_exact(1, 1, 1, 1, 10, 10, 10, 10, 1, 1, 25) == 34
assert dp_small_exact(3, 1, 1, 1, 10, 0, 0, 0, 1, 2, 1) == oracle_case(3, 1, 1, 1, 10, 0, 0, 0, 1, 2, 1)
assert dp_small_exact(3, 2, 1, 1, 7, 5, 2, 1, 1, 4, 1) == oracle_case(3, 2, 1, 1, 7, 5, 2, 1, 1, 4, 1)
assert dp_small_exact(10, 1, 1, 1, 0, 6, 6, 6, 2, 1, 1) == oracle_case(10, 1, 1, 1, 0, 6, 6, 6, 2, 1, 1)
for check_case in [
    (1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1),
    (3, 1, 2, 1, 8, 5, 4, 3, 1, 4, 2),
    (1, 3, 2, 4, 15, 9, 8, 12, 2, 3, 2),
    (2, 2, 2, 2, 20, 20, 20, 20, 1, 5, 3),
    (5, 1, 1, 1, 1, 20, 20, 20, 1, 1, 1),
]:
    assert oracle_case(*check_case) == tick_oracle(*check_case), f"mismatch on {check_case}"


def make_random_block(rng, count):
    rows = []
    for idx in range(count):
        mode = idx % 5
        if mode == 0:
            rows.append((
                rng.randint(1, 10), rng.randint(1, 10), rng.randint(1, 10), rng.randint(1, 10),
                rng.randint(0, 50), rng.randint(0, 50), rng.randint(0, 50), rng.randint(0, 50),
                rng.randint(1, 10), rng.randint(1, 20), rng.randint(1, 20),
            ))
        elif mode == 1:
            rows.append((
                rng.randint(1, 10**6), rng.randint(1, 10**6), rng.randint(1, 10**6), rng.randint(1, 10**6),
                rng.randint(0, 10**12), rng.randint(0, 10**12), rng.randint(0, 10**12), rng.randint(0, 10**12),
                rng.randint(1, 100), rng.randint(1, 10**5), rng.randint(1, 10**5),
            ))
        elif mode == 2:
            rows.append((
                rng.randint(1, 10**18), rng.randint(1, 10**18), rng.randint(1, 10**18), rng.randint(1, 10**18),
                rng.randint(0, 10**18), rng.randint(0, 10**18), rng.randint(0, 10**18), rng.randint(0, 10**18),
                rng.randint(1, 10**5), rng.randint(1, 10**5), rng.randint(1, 10**5),
            ))
        elif mode == 3:
            a1 = rng.randint(1, 5)
            n = rng.randint(1, 20)
            t = rng.randint(1, 50)
            x = rng.randint(1, 1000)
            rows.append((
                a1, rng.randint(1, 100), rng.randint(1, 100), rng.randint(1, 100),
                rng.randint(0, 10**18), rng.randint(0, 10**18), rng.randint(0, 10**18), rng.randint(0, 10**18),
                n, x, t,
            ))
        else:
            a1 = rng.choice([1, 2, 3, 7, 100, 10**5 - 1, 10**5, 10**5 + 1, 10**18])
            x = rng.randint(1, 10**5)
            t = rng.randint(1, 10**5)
            n = rng.randint(1, 10**5)
            rows.append((
                a1, rng.randint(1, 10**18), rng.randint(1, 10**18), rng.randint(1, 10**18),
                rng.randint(0, 10**18), rng.randint(0, 10**18), rng.randint(0, 10**18), rng.randint(0, 10**18),
                n, x, t,
            ))
    return format_cases(rows)


def build_suite():
    big = 10**18
    cap = 10**5
    suite = Suite(
        "AGE2",
        oracle_text,
        ROOT,
        level=2,
        max_input_bytes=1000000,
        max_output_bytes=280000,
    )
    suite.sample(SAMPLE_IN)

    suite.add("02_tiny", "zeros", format_cases([
        (1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1),
        (big, big, big, big, 0, 0, 0, 0, cap, cap, cap),
        (1, 1, 1, 1, 0, 0, 0, 0, 1, cap, cap),
    ]))
    suite.add("02_tiny", "single_unit", format_cases([
        (1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 0, 1, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 0, 0, 1, 0, 1, 1, 1),
        (1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1),
        (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1),
        (1, 1, 1, 1, 1, 1, 1, 1, 3, 1, 1),
        (1, 1, 1, 1, 1, 1, 1, 1, 5, 1, 1),
    ]))
    suite.add("02_tiny", "one_train_helps", format_cases([
        (1, 1, 1, 1, 3, 0, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 4, 0, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 5, 0, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 6, 0, 0, 0, 1, 2, 1),
    ]))
    suite.add("02_tiny", "no_train_optimal", format_cases([
        (5, 5, 5, 5, 5, 5, 5, 5, 4, 100, 100),
        (1, 1, 1, 1, 2, 2, 2, 2, 10, 50, 50),
    ]))

    suite.add("03_boundary", "min_max_values", format_cases([
        (1, 1, 1, 1, big, big, big, big, 1, 1, 1),
        (1, 1, 1, 1, big, big, big, big, cap, 1, 1),
        (1, 1, 1, 1, big, big, big, big, 1, cap, cap),
        (1, 1, 1, 1, big, big, big, big, cap, cap, cap),
        (big, big, big, big, big, big, big, big, 1, 1, 1),
        (big, big, big, big, big - 1, big - 1, big - 1, big - 1, 1, cap, cap),
        (big - 1, big - 1, big - 1, big - 1, big, big, big, big, 1, 1, 1),
        (big, 1, 1, 1, 0, big, 0, 0, 1, 1, 1),
        (1, big, big, big, big, 0, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 1, 0, 0, 0, 1, cap, 1),
        (1, 1, 1, 1, 0, 1, 0, 0, 1, cap, 1),
        (1, 1, 1, 1, 0, 0, 1, 0, 1, 1, cap),
        (1, 1, 1, 1, 0, 0, 0, 1, cap, cap, 1),
    ]))
    suite.add("03_boundary", "saturation_edges", format_cases([
        (1, 1, 1, 1, 100, 100, 100, 100, 1, 10, 9),
        (1, 1, 1, 1, 100, 100, 100, 100, 1, 10, 10),
        (1, 1, 1, 1, 100, 100, 100, 100, 1, 10, 11),
        (2, 1, 1, 1, 100, 100, 100, 100, 5, 99, 10),
        (2, 1, 1, 1, 100, 100, 100, 100, 5, 100, 10),
        (2, 1, 1, 1, 100, 100, 100, 100, 5, 101, 10),
        (3, 1, 1, 1, 1000, 1000, 1000, 1000, 3, 27, 3),
        (3, 1, 1, 1, 1000, 1000, 1000, 1000, 3, 28, 3),
    ]))
    suite.add("03_boundary", "large_rates_tiny_goals", format_cases([
        (big, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1),
        (1, big, 1, 1, 1, 1, 1, 1, 1, 1, 1),
        (1, 1, big, 1, 1, 1, 1, 1, 1, 1, 1),
        (1, 1, 1, big, 1, 1, 1, 1, 1, 1, 1),
    ]))
    suite.add("03_boundary", "max_n_and_t", format_cases([
        (1, 1, 1, 1, big, 0, 0, 0, cap, 1, cap),
        (1, 1, 1, 1, 0, big, 0, 0, cap, cap, 1),
        (1, 1, 1, 1, 0, 0, big, 0, cap, 1, 1),
        (1, 1, 1, 1, 0, 0, 0, big, 1, cap, cap),
    ]))

    suite.add("04_structured", "equal_and_powers", format_cases([
        (1, 2, 4, 8, 16, 32, 64, 128, 1, 1, 1),
        (8, 4, 2, 1, 128, 64, 32, 16, 2, 4, 8),
        (10, 100, 1000, 10000, 10**6, 10**6, 10**6, 10**6, 10, 100, 10),
        (10**9, 10**9, 10**9, 10**9, big, big, big, big, 1, 1, 1),
        (cap, cap, cap, cap, big, big, big, big, 1, cap, 1),
        (cap - 1, cap, cap + 1, cap + 2, big, big, big, big, 1, cap, 1),
        (cap, 1, 1, 1, 0, big, big, big, 1, cap, 1),
        (1, 1, 1, 1, big, 0, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 0, big, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 0, 0, big, 0, 1, 1, 1),
        (1, 1, 1, 1, 0, 0, 0, big, 1, 1, 1),
    ]))
    suite.add("04_structured", "single_resource_only", format_cases([
        (1, 1, 1, 1, 10**12, 0, 0, 0, 1, 1000, 10),
        (1, 1, 1, 1, 0, 10**12, 0, 0, 1, 1000, 10),
        (1, 1, 1, 1, 0, 0, 10**12, 0, 1, 1000, 10),
        (1, 1, 1, 1, 0, 0, 0, 10**12, 1, 1000, 10),
    ]))
    suite.add("04_structured", "geometric_rates", format_cases([
        (1, 10, 100, 1000, 10**15, 10**15, 10**15, 10**15, 1, 10, 10),
        (1000, 100, 10, 1, 10**15, 10**15, 10**15, 10**15, 1, 10, 10),
    ]))

    suite.add("05_adversarial", "worst_shapes", format_cases([
        (1, 1, 1, 1, big, big, big, big, 1, cap, 1),
        (1, 1, 1, 1, big, big, big, big, 1, 1, cap),
        (1, 1, 1, 1, big, big, big, big, 1, cap, cap),
        (1, big, big, big, big, 0, 0, 0, 1, cap, 1),
        (big, 1, big, big, 0, big, 0, 0, 1, 1, 1),
        (big, 1, 1, 1, 0, big, big, big, 1, 1, 1),
        (big, 1, 1, 1, 0, big, big, big, 1, cap, 1),
        (1, 1, 1, 1, big, big, big, big, 2, cap, 1),
        (2, 1, 1, 1, big, big, big, big, 1, cap, 1),
        (1, 1, 1, 1, big, big, big, big, 1, cap, 2),
        (1, 1, 1, 1, big, big, big, big, 1, cap, 3),
        (1, 1, 1, 1, big, big, big, big, 1, cap, 316),
        (1, 1, 1, 1, big, big, big, big, 1, cap, 317),
    ]))
    suite.add("05_adversarial", "derivative_zero_edges", format_cases([
        (1, 1, 1, 1, 6, 6, 6, 6, 1, 1, 1),
        (1, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1),
        (1, 1, 1, 1, 3, 2, 2, 2, 1, 1, 1),
        (1, 1, 1, 1, 1, 2, 2, 2, 1, 1, 1),
        (3, 1, 1, 1, 1, 12, 12, 12, 1, 4, 1),
        (3, 1, 1, 1, 2, 12, 12, 12, 1, 4, 1),
        (3, 1, 1, 1, 3, 12, 12, 12, 1, 4, 1),
        (7, 1, 1, 1, 1, 50, 50, 50, 1, 10, 1),
        (7, 1, 1, 1, 6, 50, 50, 50, 1, 10, 1),
        (big, 1, 1, 1, 1, 100, 100, 100, 1, cap, 1),
        (big, 1, 1, 1, big - 1, 100, 100, 100, 1, cap, 1),
        (big, 1, 1, 1, big, 100, 100, 100, 1, cap, 1),
    ]))
    suite.add("05_adversarial", "max_extra_villagers", format_cases([
        (big, 1, 1, 1, 0, big, big, big, 1, 1, 1),
        (big, 1, 1, 1, big, big, big, big, 1, 1, 1),
    ]))
    suite.add("05_adversarial", "slow_phase1_t2", format_cases([
        (1, 1, 1, 1, big, big, big, big, 1, cap, 2),
        (1, 1, 1, 1, big, 0, 0, 0, 1, cap, 2),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    ex_rows = []
    for a1 in (1, 2, 3):
        for a2 in (0, 1, 4):
            for b2 in (0, 2):
                for initial_n in (1, 2):
                    for cost_x in (1, 3):
                        for train_t in (1, 2):
                            ex_rows.append((a1, 1, 2, 1, a2, b2, 1, 0, initial_n, cost_x, train_t))
    suite.add("07_exhaustive", "small_grid", format_cases(ex_rows))

    max_in_rows = []
    rng_in = random.Random(20269901)
    target_in_cases = 5700
    for idx in range(target_in_cases):
        a1 = rng_in.randint(10**17, big)
        b1 = rng_in.randint(10**17, big)
        c1 = rng_in.randint(10**17, big)
        d1 = rng_in.randint(10**17, big)
        a2 = rng_in.randint(10**17, big)
        b2 = rng_in.randint(10**17, big)
        c2 = rng_in.randint(10**17, big)
        d2 = rng_in.randint(10**17, big)
        n = rng_in.randint(10000, cap)
        x = rng_in.randint(10000, cap)
        t = rng_in.randint(10000, cap)
        max_in_rows.append((a1, b1, c1, d1, a2, b2, c2, d2, n, x, t))
    suite.add("08_max_input", "wide_eof", format_cases(max_in_rows))

    max_out_rows = []
    for idx in range(12500):
        goal = big - (idx % 1000)
        max_out_rows.append((1, 1, 1, 1, goal, goal, goal, goal, 1, 1, 1 + (idx % 17)))
    suite.add("09_max_output", "many_cases", format_cases(max_out_rows))

    fmt_text = (
        "\r\n  1   1 1\t1\r\n"
        "1 1 1 1\r\n"
        "4 1 1  \r\n\r\n"
        "  1 1 1 1  \r\n"
        "2\t2\t2\t2\r\n"
        "1 1 1\r\n\r\n\r\n"
        "1 1 1 1\r\n"
        "10 10 10 10\r\n"
        "1 1 25\r\n"
    )
    suite.add("10_format", "crlf_tabs_blanks", fmt_text, expected=SAMPLE_OUT, raw=True)

    state_rows = [
        (1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, big, big, big, big, 1, 1, 1),
        (1, 1, 1, 1, 0, 0, 0, 0, cap, cap, cap),
        (1, 1, 1, 1, big, big, big, big, 1, cap, cap),
        (1, 1, 1, 1, 1, 1, 1, 1, 4, 1, 1),
        (1, 1, 1, 1, 1, 1, 1, 1, 4, 1, 1),
        (1, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1),
        (1, 1, 1, 1, 10, 10, 10, 10, 1, 1, 25),
        (big, 1, 1, 1, 0, big, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 1, 0, 0, 0, 1, cap, cap),
    ]
    suite.add("11_state", "mixed_and_repeated", format_cases(state_rows * 10))

    suite.add("12_numeric", "u64_boundaries", format_cases([
        (1, 1, 1, 1, big, big, big, big, 1, cap, 1),
        (1, 1, 1, 1, big, big, big, big, 1, 1, cap),
        (1, 1, 1, 1, big, big, big, big, 1, cap, cap),
        (1, 1, 1, 1, 0, big, big, big, 1, 1, 1),
        (big, 1, 1, 1, big, big, big, big, 1, 1, 1),
        (big, 1, 1, 1, big, big, big, big, cap, cap, 1),
        (1, 1, 1, 1, big - 1, big - 1, big - 1, big - 1, 1, cap, 1),
        (1, 1, 1, 1, (1 << 59), (1 << 59), (1 << 59), (1 << 59), 1, cap, 1),
        (1, 1, 1, 1, (1 << 58), (1 << 58), (1 << 58), (1 << 58), 1, 1, cap),
        (big - 1, big - 2, big - 3, big - 4, big, big, big, big, 1, cap, 1),
        (big - 1, 1, 1, 1, big, big, big, big, 1, cap, 1),
        (1, big - 1, big - 1, big - 1, big, big, big, big, 1, cap, 1),
    ]))
    suite.add("12_numeric", "wide_mul_stress", format_cases([
        (1, 1, 1, 1, big, big, big, big, 1, 99999, 1),
        (1, 1, 1, 1, big, big, big, big, 1, 99999, 99999),
        (big - 1, 1, 1, 1, big - 1, big, big, big, 1, 1, 1),
    ]))

    long_rows = []
    for idx in range(40):
        long_rows.append((
            1, 1, 1, 1,
            big - idx, big - idx, big - idx, big - idx,
            1, cap - (idx % 5), 1,
        ))
    for idx in range(20):
        long_rows.append((
            1, 1, 1, 1,
            big - idx, 0, 0, 0,
            1, cap - idx, 1 + (idx % 2),
        ))
    suite.add("13_long_run", "max_phase1_repeated", format_cases(long_rows))
    suite.add("13_long_run", "max_answer_repeated", format_cases([
        (1, 1, 1, 1, big - idx, big - idx, big - idx, big - idx, 1, cap, cap)
        for idx in range(100)
    ]))

    extreme_rows = [
        (1, 1, 1, 1, big, big, big, big, 1, cap, 1),
        (1, 1, 1, 1, big, big, big, big, 1, cap, cap),
        (1, 1, 1, 1, big, big, big, big, cap, cap, cap),
        (1, 1, 1, 1, big, big, big, big, 1, 1, cap),
        (big, 1, 1, 1, big, big, big, big, 1, cap, 1),
        (1, 1, 1, 1, 0, big, big, big, 1, cap, 1),
    ]
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_rows * 5))
    suite.add("14_extreme", "max_extra_and_cost", format_cases([
        (1, 1, 1, 1, big, big, big, big, 1, cap - idx, 1 + (idx % 3))
        for idx in range(20)
    ]))

    env_text = (
        "00001 00001 00001 00001\t\n"
        "00001 00001 00001 00001  \n"
        "00004 00001 00001\r\n"
        "   \n"
        + "0" * 40 + "1 " + "0" * 40 + "1 1 1\n"
        + "0" * 40 + "2 2 2 2\n"
        + "00001 00001 00001\n"
        + "\t\n"
        + "1 1 1 1\n"
        + "10 10 10 10\n"
        + "1 1 25"
    )
    suite.add("15_envelope", "leading_zeros_no_eof_nl", env_text, expected=SAMPLE_OUT, raw=True)

    suite.skip(
        "16_recursion",
        "The problem specifies four scalar resource rates and goals with no graph or tree input, so the algorithm is strictly iterative and never recurses.",
    )
    suite.skip(
        "17_memory",
        "The algorithm tracks only constant scalar state per test case with no arrays or tables proportional to input parameters, only fixed-size IO buffers.",
    )

    suite.add("18_precision", "exact_ceil_cancellation", format_cases([
        (big - 1, big - 1, big - 1, big - 1, big, big, big, big, 1, 1, 1),
        (big - 1, big, big, big, big, big, big, big, 1, cap, 1),
        (big, big - 1, big - 2, big - 3, big, big, big, big, 1, cap, cap),
        (10**17 + 1, 10**17 + 3, 10**17 + 7, 10**17 + 9, big, big - 1, big - 2, big - 3, 1, 1, 1),
        (3, 7, 11, 13, big - 1, big - 2, big - 3, big - 4, 1, cap, 1),
        (999999999999999989, 1, 1, 1, big, 1, 1, 1, 1, 1, 1),
        (999999999999999989, 999999999999999989, 1, 1, big, big, 0, 0, 1, cap, 1),
        (1, 1, 1, 1, 10**16 + 1, 10**16 + 1, 10**16 + 1, 10**16 + 1, 1, 1, 1),
        (1, 1, 1, 1, 10**16 + 3, 10**16 + 5, 10**16 + 7, 10**16 + 9, 1, 99991, 99989),
        (cap + 1, cap + 3, cap + 7, cap + 9, big, big, big, big, 1, cap, 1),
    ]))

    suite.skip(
        "19_collision",
        "Each test case maps eleven integers directly through arithmetic and binary search with no hash table, dictionary, map, or set container.",
    )

    suite.add("20_heuristic_trap", "greedy_and_ceil_traps", format_cases([
        (1, 1, 1, 1, 10, 10, 10, 10, 1, 1, 25),
        (1, 1, 1, 1, 1000, 1000, 1000, 1000, 1, 500, 100),
        (3, 1, 1, 1, 10, 0, 0, 0, 1, 4, 1),
        (3, 1, 1, 1, 0, 10, 10, 10, 1, 4, 1),
        (1000, 1, 1, 1, 0, 50, 50, 50, 10, 1, 1),
        (1000000, 1, 1, 1, 0, 10**9, 0, 0, 100, 1, 1),
        (1, 1, 1, 1, 500, 500, 500, 500, 1, 200, 50),
        (1, 1, 1, 1, 100, 100, 100, 100, 1, 10, 100),
        (1, 1, 1, 1, 99, 99, 99, 99, 1, 10, 100),
        (1, 1, 1, 1, 101, 101, 101, 101, 1, 10, 100),
        (5, 1, 1, 1, 1, 100, 100, 100, 1, 7, 1),
        (5, 1, 1, 1, 4, 100, 100, 100, 1, 7, 1),
    ]))
    suite.add("20_heuristic_trap", "dip_then_rise", format_cases([
        (1, 1, 1, 1, 100000, 100000, 100000, 100000, 1, 5000, 100),
        (1, 1, 1, 1, 50000, 50000, 50000, 50000, 2, 1000, 50),
    ]))
    suite.add("18_precision", "near_power_of_two", format_cases([
        ((1 << 53) - 1, (1 << 53) + 1, (1 << 54) - 1, (1 << 54) + 1, big, big, big, big, 1, 1, 1),
        ((1 << 53) + 1, 1, 1, 1, (1 << 53) + 2, big, big, big, 1, 1, 1),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
