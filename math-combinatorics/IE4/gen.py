#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools").is_dir():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD_PRIME = 10007
MAX_COORD = 100_000_000
MAX_CASES = 100
MAX_ROCKS = 10
MAX_INPUT_BYTES = 4 + MAX_CASES * (len("100000000 100000000 10\n") + MAX_ROCKS * len("100000000 100000000\n"))
MAX_OUTPUT_BYTES = (
    9 * len("Case #1: 10006\n")
    + 90 * len("Case #10: 10006\n")
    + 1 * len("Case #100: 10006\n")
)

FACT_MOD = [1] * MOD_PRIME
for idx in range(1, MOD_PRIME):
    FACT_MOD[idx] = (FACT_MOD[idx - 1] * idx) % MOD_PRIME


def prime_valuation(value, prime):
    total = 0
    current = value // prime
    while current > 0:
        total += current
        current //= prime
    return total


def fact_without_prime(value):
    result = 1
    current = value
    while current > 0:
        quotient, remainder = divmod(current, MOD_PRIME)
        if quotient & 1:
            result = (MOD_PRIME - result) % MOD_PRIME
        result = (result * FACT_MOD[remainder]) % MOD_PRIME
        current = quotient
    return result


def comb_mod_padic(total_steps, choose_steps):
    if choose_steps < 0 or choose_steps > total_steps:
        return 0
    rem_steps = total_steps - choose_steps
    exp_num = prime_valuation(total_steps, MOD_PRIME)
    exp_den = prime_valuation(choose_steps, MOD_PRIME) + prime_valuation(rem_steps, MOD_PRIME)
    if exp_num > exp_den:
        return 0
    num_part = fact_without_prime(total_steps)
    den_part = (fact_without_prime(choose_steps) * fact_without_prime(rem_steps)) % MOD_PRIME
    return (num_part * pow(den_part, MOD_PRIME - 2, MOD_PRIME)) % MOD_PRIME


def pair_ways(start_row, start_col, end_row, end_col):
    delta_row = end_row - start_row
    delta_col = end_col - start_col
    if delta_row < 0 or delta_col < 0:
        return 0
    delta_sum = delta_row + delta_col
    if delta_sum % 3 != 0:
        return 0
    total_steps = delta_sum // 3
    down_two = delta_row - total_steps
    right_two = delta_col - total_steps
    if down_two < 0 or right_two < 0:
        return 0
    return comb_mod_padic(total_steps, down_two)


def grid_dp_oracle(height, width, rocks):
    blocked = set(rocks)
    table = [[0] * (width + 1) for _ in range(height + 1)]
    table[1][1] = 1
    for row in range(1, height + 1):
        for col in range(1, width + 1):
            if (row == 1 and col == 1) or (row, col) in blocked:
                continue
            ways = 0
            if row >= 3 and col >= 2:
                ways += table[row - 2][col - 1]
            if row >= 2 and col >= 3:
                ways += table[row - 1][col - 2]
            table[row][col] = ways % MOD_PRIME
    return table[height][width]


def solve_case_inclusion_exclusion(height, width, rocks):
    ordered = sorted(
        (r, c) for (r, c) in rocks
        if 1 <= r <= height and 1 <= c <= width and (r, c) != (1, 1) and (r, c) != (height, width)
    )
    rock_count = len(ordered)
    nodes = [(1, 1)] + ordered + [(height, width)]
    node_count = rock_count + 2
    bridge = [[0] * node_count for _ in range(node_count)]
    for left in range(node_count):
        lr, lc = nodes[left]
        for right in range(left + 1, node_count):
            rr, rc = nodes[right]
            bridge[left][right] = pair_ways(lr, lc, rr, rc)
    total = bridge[0][node_count - 1]
    for mask in range(1, 1 << rock_count):
        prev = 0
        ways = 1
        sign = 1
        for bit in range(rock_count):
            if mask & (1 << bit):
                sign = -sign
                nxt = bit + 1
                ways = (ways * bridge[prev][nxt]) % MOD_PRIME
                if ways == 0:
                    break
                prev = nxt
        if ways != 0:
            ways = (ways * bridge[prev][node_count - 1]) % MOD_PRIME
            total = (total + sign * ways) % MOD_PRIME
    return total


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    pos = 1
    lines = []
    for case_index in range(1, case_count + 1):
        height = int(tokens[pos])
        width = int(tokens[pos + 1])
        rock_count = int(tokens[pos + 2])
        pos += 3
        rocks = []
        for _ in range(rock_count):
            rocks.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        ans = solve_case_inclusion_exclusion(height, width, rocks)
        lines.append(f"Case #{case_index}: {ans}")
    return "\n".join(lines) + "\n"


def format_case(height, width, rocks):
    lines = [f"{height} {width} {len(rocks)}"]
    for r, c in rocks:
        lines.append(f"{r} {c}")
    return "\n".join(lines)


def format_cases(cases):
    body = [str(len(cases))]
    for height, width, rocks in cases:
        body.append(format_case(height, width, rocks))
    return "\n".join(body) + "\n"


def board_from_steps(down_two, right_two):
    return 1 + 2 * down_two + right_two, 1 + down_two + 2 * right_two


def self_check():
    assert all(MOD_PRIME % d != 0 for d in range(2, int(math.isqrt(MOD_PRIME)) + 1))
    assert solve_case_inclusion_exclusion(1, 1, []) == 1
    assert solve_case_inclusion_exclusion(4, 4, [(2, 1)]) == 2
    assert solve_case_inclusion_exclusion(3, 3, []) == 0
    assert solve_case_inclusion_exclusion(7, 10, [(1, 2), (7, 1)]) == 5
    assert solve_case_inclusion_exclusion(4, 4, [(3, 2)]) == 1
    assert comb_mod_padic(10007, 1) == 0
    assert comb_mod_padic(10007, 10007) == 1
    assert comb_mod_padic(2 * 10007, 10007) == 2
    rng = random.Random(12345)
    for _ in range(40):
        height = rng.randint(1, 28)
        width = rng.randint(1, 28)
        pool = [(r, c) for r in range(1, height + 1) for c in range(1, width + 1) if (r, c) not in ((1, 1), (height, width))]
        rock_count = rng.randint(0, min(8, len(pool)))
        rocks = rng.sample(pool, rock_count)
        assert solve_case_inclusion_exclusion(height, width, rocks) == grid_dp_oracle(height, width, rocks)


def find_five_digit_cases(needed=100):
    found = []
    for total_steps in range(18, 2500):
        for down_two in range(1, total_steps):
            right_two = total_steps - down_two
            val = comb_mod_padic(total_steps, down_two)
            if 10000 <= val <= 10006:
                h, w = board_from_steps(down_two, right_two)
                found.append((h, w, []))
                if len(found) == needed:
                    return found
    raise RuntimeError("insufficient 5-digit cases")


def make_reachable_chain_rocks(down_two_total, right_two_total, count, rng=None):
    rocks = set()
    used_a = 0
    used_b = 0
    step_a = max(1, down_two_total // (count + 2))
    step_b = max(1, right_two_total // (count + 2))
    for idx in range(count):
        if rng is None:
            used_a += step_a
            used_b += step_b
        else:
            max_a = down_two_total - (count - idx)
            max_b = right_two_total - (count - idx)
            if used_a + 1 <= max_a:
                used_a = rng.randint(used_a + 1, min(max_a, used_a + max(1, step_a * 2)))
            if used_b + 1 <= max_b:
                used_b = rng.randint(used_b + 1, min(max_b, used_b + max(1, step_b * 2)))
        r, c = board_from_steps(used_a, used_b)
        rocks.add((r, c))
    return sorted(rocks)


def make_random_case(rng, small_mode):
    if small_mode:
        height = rng.randint(1, 25)
        width = rng.randint(1, 25)
        rock_count = rng.randint(0, min(MAX_ROCKS, max(0, height * width - 2)))
        rocks = set()
        while len(rocks) < rock_count:
            r = rng.randint(1, height)
            c = rng.randint(1, width)
            if (r, c) != (1, 1) and (r, c) != (height, width):
                rocks.add((r, c))
        rock_list = list(rocks)
        rng.shuffle(rock_list)
        return (height, width, rock_list)
    mode = rng.randrange(4)
    if mode == 0:
        down_two = rng.randint(0, 33_000_000)
        right_two = rng.randint(0, 33_000_000)
        height, width = board_from_steps(down_two, right_two)
        height = min(height, MAX_COORD)
        width = min(width, MAX_COORD)
        if (height + width - 2) % 3 == 0:
            total = (height + width - 2) // 3
            a_tot = (height - 1) - total
            b_tot = (width - 1) - total
            if a_tot >= 1 and b_tot >= 1:
                rock_count = rng.randint(0, MAX_ROCKS)
                rocks = set()
                attempts = 0
                while len(rocks) < rock_count and attempts < 80:
                    attempts += 1
                    ra = rng.randint(0, a_tot)
                    rb = rng.randint(0, b_tot)
                    if (ra, rb) in ((0, 0), (a_tot, b_tot)):
                        continue
                    rocks.add(board_from_steps(ra, rb))
                rock_list = list(rocks)
                rng.shuffle(rock_list)
                return (height, width, rock_list)
    if mode == 1:
        height = rng.randint(1, MAX_COORD)
        width = rng.randint(1, MAX_COORD)
        rock_count = rng.randint(0, MAX_ROCKS)
        rocks = set()
        while len(rocks) < rock_count:
            r = rng.randint(1, height)
            c = rng.randint(1, width)
            if (r, c) != (1, 1) and (r, c) != (height, width):
                rocks.add((r, c))
        return (height, width, list(rocks))
    if mode == 2:
        total = rng.randint(MOD_PRIME - 5, 3 * MOD_PRIME + 5)
        a_tot = rng.randint(0, total)
        b_tot = total - a_tot
        height, width = board_from_steps(a_tot, b_tot)
        rock_count = rng.randint(0, min(MAX_ROCKS, max(0, (a_tot + 1) * (b_tot + 1) - 2)))
        rocks = set()
        attempts = 0
        while len(rocks) < rock_count and attempts < 80:
            attempts += 1
            ra = rng.randint(0, a_tot)
            rb = rng.randint(0, b_tot)
            if (ra, rb) in ((0, 0), (a_tot, b_tot)):
                continue
            rocks.add(board_from_steps(ra, rb))
        rock_list = list(rocks)
        rng.shuffle(rock_list)
        return (height, width, rock_list)
    height = rng.randint(1, 200)
    width = rng.randint(1, 200)
    rock_count = rng.randint(0, min(MAX_ROCKS, max(0, height * width - 2)))
    rocks = set()
    while len(rocks) < rock_count:
        r = rng.randint(1, height)
        c = rng.randint(1, width)
        if (r, c) != (1, 1) and (r, c) != (height, width):
            rocks.add((r, c))
    return (height, width, list(rocks))


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        cases.append(make_random_case(rng, idx < per_seed // 4))
    return format_cases(cases)


def make_exhaustive_blocks():
    small_no_rock = []
    for height in range(1, 6):
        for width in range(1, 6):
            small_no_rock.append((height, width, []))
    yield ("no_rock_5x5", format_cases(small_no_rock))

    single_rock_cases = []
    for height, width in ((4, 4), (5, 4), (4, 5), (5, 5), (6, 6)):
        for r in range(1, height + 1):
            for c in range(1, width + 1):
                if (r, c) in ((1, 1), (height, width)):
                    continue
                single_rock_cases.append((height, width, [(r, c)]))
    chunk_size = MAX_CASES
    for start in range(0, len(single_rock_cases), chunk_size):
        yield (f"single_rock_{start // chunk_size}", format_cases(single_rock_cases[start:start + chunk_size]))


def main():
    self_check()
    suite = Suite(
        code="IE4",
        oracle=oracle,
        root=ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "5\n"
        "1 1 0\n"
        "4 4 1\n"
        "2 1\n"
        "3 3 0\n"
        "7 10 2\n"
        "1 2\n"
        "7 1\n"
        "4 4 1\n"
        "3 2\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "min_boards", format_cases([
        (1, 1, []),
        (1, 2, []),
        (2, 1, []),
        (2, 2, []),
        (2, 3, []),
        (3, 2, []),
        (3, 3, []),
    ]))
    suite.add("02_tiny", "small_with_rocks", format_cases([
        (3, 4, []),
        (4, 3, []),
        (4, 4, []),
        (4, 4, [(2, 3), (3, 2)]),
        (5, 5, [(3, 2), (2, 3)]),
        (6, 6, [(2, 3), (3, 2)]),
        (7, 7, [(3, 2), (2, 3), (4, 4)]),
    ]))
    suite.add("02_tiny", "unreachable_one_by_one_rock", format_cases([
        (3, 10, []),
        (10, 3, []),
        (4, 4, [(1, 4), (4, 1)]),
        (5, 7, [(1, 2), (2, 1), (4, 6)]),
    ]))

    suite.add("03_boundary", "coord_extremes", format_cases([
        (1, MAX_COORD, []),
        (MAX_COORD, 1, []),
        (MAX_COORD, MAX_COORD, []),
        (MAX_COORD, MAX_COORD, [(1, 2), (2, 1), (MAX_COORD - 1, MAX_COORD), (MAX_COORD, MAX_COORD - 1)]),
        (MAX_COORD, 50_000_001, []),
        (50_000_001, MAX_COORD, []),
        (MAX_COORD - 1, MAX_COORD - 1, []),
        (MAX_COORD - 2, MAX_COORD - 2, []),
    ]))
    suite.add("03_boundary", "mod_prime_boundaries", format_cases([
        board_from_steps(MOD_PRIME - 1, 0) + ([],),
        board_from_steps(0, MOD_PRIME - 1) + ([],),
        board_from_steps(MOD_PRIME, 0) + ([],),
        board_from_steps(MOD_PRIME - 1, 1) + ([],),
        board_from_steps(MOD_PRIME, 1) + ([],),
        board_from_steps(MOD_PRIME - 1, MOD_PRIME - 1) + ([],),
        board_from_steps(MOD_PRIME, MOD_PRIME) + ([],),
        board_from_steps(MOD_PRIME, MOD_PRIME - 1) + ([],),
        board_from_steps(MOD_PRIME + 1, MOD_PRIME - 1) + ([],),
        board_from_steps(33_333_333, 33_333_333) + ([],),
        board_from_steps(49_999_999, 0) + ([],),
        board_from_steps(0, 49_999_999) + ([],),
    ]))
    suite.add("03_boundary", "zero_and_ten_rocks_max", format_cases([
        (MAX_COORD, MAX_COORD, []),
        (MAX_COORD, MAX_COORD, [(2 + k, 1 + k) for k in range(10)]),
        (MAX_COORD - 3, MAX_COORD - 3, [board_from_steps(k, k) for k in range(1, 11)]),
    ]))

    chain_rocks = [board_from_steps(k, 0) for k in range(1, 11)]
    reverse_chain = list(reversed(chain_rocks))
    diag_rocks = [board_from_steps(k, k) for k in range(1, 11)]
    unreachable_rocks = [(1, 2 + k) for k in range(10)]
    border_rocks = [(1, MAX_COORD - k) for k in range(5)] + [(MAX_COORD - k, 1) for k in range(5)]
    h_full, w_full = board_from_steps(12, 12)
    cut_rocks = [(4, 4), (7, 7), (10, 10), (13, 13), (16, 16), (19, 19), (22, 22), (25, 25), (28, 28), (31, 31)]
    col_sorted_rocks = sorted(diag_rocks + [(4, 3)], key=lambda p: (p[1], p[0]))[:10]
    row_sorted_rocks = sorted([(3 + 2 * k, 2 + k) for k in range(10)], key=lambda p: (p[0], p[1]))
    suite.add("04_structured", "chains_forward_reverse", format_cases([
        (23, 12, chain_rocks),
        (23, 12, reverse_chain),
        (h_full, w_full, diag_rocks),
        (h_full, w_full, list(reversed(diag_rocks))),
    ]))
    suite.add("04_structured", "cuts_and_unreachable", format_cases([
        (h_full, w_full, cut_rocks),
        (MAX_COORD, MAX_COORD, unreachable_rocks),
        (MAX_COORD, MAX_COORD, border_rocks),
    ]))
    suite.add("04_structured", "sorted_row_and_col", format_cases([
        (h_full, w_full, col_sorted_rocks),
        (25, 13, row_sorted_rocks),
        (7, 7, [(3, 2), (2, 3), (4, 4), (5, 3), (3, 5)]),
        (10, 10, [(3, 2), (2, 3), (5, 3), (4, 4), (3, 5), (6, 5), (5, 6), (8, 6), (7, 7), (6, 8)]),
    ]))

    adv_cases = []
    ah, aw = board_from_steps(MOD_PRIME - 1, 1)
    adv_cases.append((ah, aw, [(3, 2), (2, 3), board_from_steps(100, 1), board_from_steps(500, 0)]))
    bh, bw = board_from_steps(MOD_PRIME - 2, 2)
    adv_cases.append((bh, bw, [board_from_steps(k, 1) for k in range(1, 11)]))
    ch, cw = board_from_steps(MOD_PRIME - 1, MOD_PRIME)
    adv_cases.append((ch, cw, [board_from_steps(k * 900, k * 900) for k in range(1, 11)]))
    dh, dw = board_from_steps(33_333_333, 33_333_333)
    dense_rocks = make_reachable_chain_rocks(33_333_333, 33_333_333, 10)
    adv_cases.append((dh, dw, dense_rocks))
    for offset in range(1, 6):
        eh, ew = board_from_steps(MOD_PRIME * 2 + offset, MOD_PRIME - offset)
        adv_cases.append((eh, ew, [board_from_steps(k * 1000, k * 500) for k in range(1, 11)]))
    suite.add("05_adversarial", "mod_zero_and_dense_rocks", format_cases(adv_cases))
    suite.add("05_adversarial", "negative_mod_wrap", format_cases([
        board_from_steps(MOD_PRIME - 1, 2) + ([board_from_steps(MOD_PRIME - 2, 1), board_from_steps(MOD_PRIME - 1, 1)],),
        board_from_steps(MOD_PRIME, 1) + ([board_from_steps(MOD_PRIME - 1, 1)],),
        board_from_steps(2 * MOD_PRIME, 2) + ([board_from_steps(MOD_PRIME, 1), board_from_steps(MOD_PRIME, 0)],),
    ]))
    suite.add("05_adversarial", "overlapping_diamond_rocks", format_cases([
        board_from_steps(50, 50) + ([(3 + 2 * a + b, 2 + a + 2 * b) for a in range(2) for b in range(5)],),
        board_from_steps(20, 20) + ([board_from_steps(a, b) for a, b in ((1, 1), (2, 1), (1, 2), (2, 2), (3, 2), (2, 3), (4, 3), (3, 4), (5, 5), (6, 6))],),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=60)

    suite.exhaustive_cases(make_exhaustive_blocks)

    max_in_cases = []
    for case_idx in range(MAX_CASES):
        rocks = []
        base = MAX_COORD - 1 - case_idx
        for rock_idx in range(MAX_ROCKS):
            r = base - rock_idx
            c = MAX_COORD - 1 - rock_idx
            rocks.append((r, c))
        max_in_cases.append((MAX_COORD, MAX_COORD, rocks))
    suite.add("08_max_input", "full_100_max_coords", format_cases(max_in_cases))

    max_out_cases = find_five_digit_cases(MAX_CASES)
    suite.add("09_max_output", "all_five_digit_answers", format_cases(max_out_cases))

    format_text = (
        "  5  \n\n"
        " 1   1   0 \n"
        "\n"
        "4\t4\t1\n"
        "  2   1  \n\n"
        "3 3 0\n"
        "7  10  2\n"
        "1 2\n\n"
        "7 1\n"
        "4 4 1\n"
        "3 2  \n\n"
    )
    suite.add("10_format", "blanks_tabs_spaces", format_text, raw=True)
    suite.add("10_format", "leading_trailing_blanks", "\n\n  1\n\n  4   4   1 \n  3   2 \n\n", raw=True)

    state_cases = []
    for idx in range(50):
        state_cases.append((dh, dw, dense_rocks if idx % 2 == 0 else []))
    suite.add("11_state", "alternating_ten_and_zero_rocks", format_cases(state_cases))
    suite.add("11_state", "identical_repeats", format_cases([(4, 4, [(3, 2)])] * 25 + [(4, 4, [])] * 25 + [(7, 10, [(1, 2), (7, 1)])] * 25))

    num_cases = [
        board_from_steps(33_333_333, 33_333_333) + ([],),
        board_from_steps(33_333_332, 33_333_333) + ([],),
        board_from_steps(33_333_333, 33_333_332) + ([],),
        board_from_steps(MOD_PRIME - 1, 0) + ([],),
        board_from_steps(MOD_PRIME, 0) + ([],),
        board_from_steps(MOD_PRIME + 1, 0) + ([],),
        board_from_steps(2 * MOD_PRIME - 1, MOD_PRIME) + ([],),
        board_from_steps(2 * MOD_PRIME, MOD_PRIME) + ([],),
        board_from_steps(2 * MOD_PRIME, MOD_PRIME - 1) + ([],),
        board_from_steps(MOD_PRIME * 6660, 1) + ([],),
    ]
    suite.add("12_numeric", "max_step_and_prime_multiples", format_cases(num_cases))
    suite.add("12_numeric", "lucas_borrow_with_rocks", format_cases([
        board_from_steps(10006, 10006) + ([board_from_steps(5003, 5003)],),
        board_from_steps(10007, 10007) + ([board_from_steps(5000, 5000)],),
        board_from_steps(10008, 10008) + ([board_from_steps(10007, 0), board_from_steps(0, 10007)],),
        board_from_steps(20013, 10006) + ([board_from_steps(10006, 10006)],),
        board_from_steps(20014, 10007) + ([board_from_steps(10007, 10007)],),
        board_from_steps(6666, 6666) + ([board_from_steps(3333, 3333), board_from_steps(6665, 6665)],),
    ]))

    rng_long = random.Random(9001)
    long_run_cases = []
    for _ in range(MAX_CASES):
        a_tot = 33_333_333
        b_tot = 33_333_333
        lh, lw = board_from_steps(a_tot, b_tot)
        rocks = make_reachable_chain_rocks(a_tot, b_tot, MAX_ROCKS, rng_long)
        long_run_cases.append((lh, lw, rocks))
    suite.add("13_long_run", "hundred_max_reachable_chains", format_cases(long_run_cases))

    rng_ext = random.Random(77777)
    extreme_cases = []
    five_digit_sample = find_five_digit_cases(MAX_CASES)
    for idx in range(MAX_CASES):
        if idx < 50:
            a_tot = 33_300_000 + rng_ext.randint(0, 33_333)
            b_tot = 33_300_000 + rng_ext.randint(0, 33_333)
            xh, xw = board_from_steps(a_tot, b_tot)
            rocks = make_reachable_chain_rocks(a_tot, b_tot, MAX_ROCKS, rng_ext)
            extreme_cases.append((xh, xw, rocks))
        else:
            fh, fw, _ = five_digit_sample[idx]
            total = (fh + fw - 2) // 3
            a_tot = (fh - 1) - total
            b_tot = (fw - 1) - total
            rocks = [(1, 2 + k) for k in range(MAX_ROCKS)] if a_tot >= 0 else []
            extreme_cases.append((fh, fw, rocks))
    suite.add("14_extreme", "combined_max_coords_rocks_output", format_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", sample_text.rstrip("\n"), raw=True)
    suite.add("15_envelope", "crlf_endings", sample_text.replace("\n", "\r\n"), raw=True)
    suite.add(
        "15_envelope",
        "leading_zeros",
        "0003\n00001 00001 00000\n00004 00004 00001\n00003 00002\n00007 00010 00002\n00001 00002\n00007 00001\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "tabs_and_trailing_spaces",
        "2 \t \r\n\t4\t4\t1   \r\n  3\t2\t\r\n   \r\n100000000\t100000000\t0   ",
        raw=True,
    )

    mem_cases = []
    for idx in range(MAX_CASES):
        mh = MAX_COORD - idx * 3
        mw = MAX_COORD - idx * 3
        rocks = make_reachable_chain_rocks((mh - 1) // 3, (mw - 1) // 3, MAX_ROCKS)
        mem_cases.append((mh, mw, rocks))
    suite.add("17_memory", "sparse_coords_1e8_board", format_cases(mem_cases))

    suite.skip(
        "16_recursion",
        "Board constraints allow at most 10 rocks and the solution uses iterative dynamic programming with no recursion or deep tree.",
    )
    suite.skip(
        "18_precision",
        "The statement asks for an exact integer count modulo prime 10007 with no floating-point input, rounding, or tolerance.",
    )
    suite.skip(
        "19_collision",
        "At most 10 rocks fit in fixed-size arrays sorted by coordinates, so the solution uses no hash table or collision-prone lookup.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The statement requests the exact number of knight paths modulo 10007 rather than an optimization, greedy decision, or heuristic.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases "
        f"(max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']})"
    )


if __name__ == "__main__":
    main()
