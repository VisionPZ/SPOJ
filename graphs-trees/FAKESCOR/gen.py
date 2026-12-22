#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_force_solve(team_need, prob_need):
    team_count = len(team_need)
    prob_count = len(prob_need)
    total = team_count * prob_count
    if sum(team_need) != sum(prob_need):
        return None
    for need in team_need:
        if need < 0 or need > prob_count:
            return None
    for need in prob_need:
        if need < 0 or need > team_count:
            return None
    for mask in range(1 << total):
        row_ok = True
        for row_idx in range(team_count):
            row_sum = 0
            for col_idx in range(prob_count):
                bit = (mask >> (total - 1 - (row_idx * prob_count + col_idx))) & 1
                row_sum += bit
            if row_sum != team_need[row_idx]:
                row_ok = False
                break
        if not row_ok:
            continue
        col_ok = True
        for col_idx in range(prob_count):
            col_sum = 0
            for row_idx in range(team_count):
                col_sum += (mask >> (total - 1 - (row_idx * prob_count + col_idx))) & 1
            if col_sum != prob_need[col_idx]:
                col_ok = False
                break
        if col_ok:
            lines = []
            for row_idx in range(team_count):
                line = []
                for col_idx in range(prob_count):
                    bit = (mask >> (total - 1 - (row_idx * prob_count + col_idx))) & 1
                    line.append("Y" if bit else "N")
                lines.append("".join(line))
            return lines
    return None


def solve_oracle_case(team_need, prob_need):
    team_count = len(team_need)
    prob_count = len(prob_need)
    if sum(team_need) != sum(prob_need):
        return None
    for need in team_need:
        if need < 0 or need > prob_count:
            return None
    for need in prob_need:
        if need < 0 or need > team_count:
            return None

    row_mask = [0] * team_count
    col_mask = [0] * prob_count
    col_rem = list(prob_need)
    full_prob_mask = (1 << prob_count) - 1

    for team_idx in range(team_count):
        need = team_need[team_idx]
        if need == 0:
            continue
        candidates = [col_idx for col_idx in range(prob_count) if col_rem[col_idx] > 0]
        if len(candidates) >= need:
            chosen = candidates[:need]
            for col_idx in chosen:
                row_mask[team_idx] |= 1 << col_idx
                col_mask[col_idx] |= 1 << team_idx
                col_rem[col_idx] -= 1
            continue
        for col_idx in candidates:
            row_mask[team_idx] |= 1 << col_idx
            col_mask[col_idx] |= 1 << team_idx
            col_rem[col_idx] -= 1
        still = need - len(candidates)
        allowed_team_mask = (1 << team_idx) - 1
        for _ in range(still):
            unvisited_teams = allowed_team_mask
            unvisited_probs = full_prob_mask
            parent_prob = [-1] * prob_count
            parent_team = [-1] * team_count
            queue = deque()
            init_probs = unvisited_probs & ~row_mask[team_idx]
            unvisited_probs ^= init_probs
            bits = init_probs
            found_prob = -1
            while bits:
                lsb = bits & -bits
                prob_idx = lsb.bit_length() - 1
                bits ^= lsb
                parent_prob[prob_idx] = team_idx
                if col_rem[prob_idx] > 0:
                    found_prob = prob_idx
                    break
                queue.append(prob_idx)
            while found_prob == -1 and queue:
                cur_prob = queue.popleft()
                next_teams = unvisited_teams & col_mask[cur_prob]
                unvisited_teams ^= next_teams
                tbits = next_teams
                while tbits and found_prob == -1:
                    tlsb = tbits & -tbits
                    next_team = tlsb.bit_length() - 1
                    tbits ^= tlsb
                    parent_team[next_team] = cur_prob
                    next_probs = unvisited_probs & ~row_mask[next_team]
                    unvisited_probs ^= next_probs
                    pbits = next_probs
                    while pbits:
                        plsb = pbits & -pbits
                        next_prob = plsb.bit_length() - 1
                        pbits ^= plsb
                        parent_prob[next_prob] = next_team
                        if col_rem[next_prob] > 0:
                            found_prob = next_prob
                            break
                        queue.append(next_prob)
            if found_prob == -1:
                return None
            col_rem[found_prob] -= 1
            cur_prob = found_prob
            while True:
                owner_team = parent_prob[cur_prob]
                row_mask[owner_team] |= 1 << cur_prob
                col_mask[cur_prob] |= 1 << owner_team
                if owner_team == team_idx:
                    break
                prev_prob = parent_team[owner_team]
                row_mask[owner_team] ^= 1 << prev_prob
                col_mask[prev_prob] ^= 1 << owner_team
                cur_prob = prev_prob

    full_team_mask = (1 << team_count) - 1
    for row_idx in range(team_count):
        future_team_mask = full_team_mask ^ ((1 << (row_idx + 1)) - 1)
        cur_row = row_mask[row_idx]
        if cur_row == 0 or future_team_mask == 0:
            continue
        for col_idx in range(prob_count):
            if ((cur_row >> col_idx) & 1) == 0:
                continue
            start_probs = (full_prob_mask ^ ((1 << (col_idx + 1)) - 1)) & ~cur_row
            if start_probs == 0:
                continue
            unvisited_teams = future_team_mask
            unvisited_probs = full_prob_mask ^ start_probs
            parent_prob = [-1] * prob_count
            parent_team = [-1] * team_count
            queue = deque()
            bits = start_probs
            found = False
            while bits:
                lsb = bits & -bits
                prob_idx = lsb.bit_length() - 1
                bits ^= lsb
                parent_prob[prob_idx] = row_idx
                queue.append(prob_idx)
            while queue and not found:
                cur_prob = queue.popleft()
                next_teams = unvisited_teams & col_mask[cur_prob]
                unvisited_teams ^= next_teams
                tbits = next_teams
                while tbits and not found:
                    tlsb = tbits & -tbits
                    next_team = tlsb.bit_length() - 1
                    tbits ^= tlsb
                    parent_team[next_team] = cur_prob
                    next_probs = unvisited_probs & ~row_mask[next_team]
                    if (next_probs >> col_idx) & 1:
                        parent_prob[col_idx] = next_team
                        found = True
                        break
                    unvisited_probs ^= next_probs
                    pbits = next_probs
                    while pbits:
                        plsb = pbits & -pbits
                        next_prob = plsb.bit_length() - 1
                        pbits ^= plsb
                        parent_prob[next_prob] = next_team
                        queue.append(next_prob)
            if found:
                cur_row ^= 1 << col_idx
                row_mask[row_idx] = cur_row
                col_mask[col_idx] ^= 1 << row_idx
                cur_prob = col_idx
                while True:
                    owner_team = parent_prob[cur_prob]
                    row_mask[owner_team] |= 1 << cur_prob
                    col_mask[cur_prob] |= 1 << owner_team
                    if owner_team == row_idx:
                        cur_row = row_mask[row_idx]
                        break
                    prev_prob = parent_team[owner_team]
                    row_mask[owner_team] ^= 1 << prev_prob
                    col_mask[prev_prob] ^= 1 << owner_team
                    cur_prob = prev_prob

    lines = []
    for row_idx in range(team_count):
        mask = row_mask[row_idx]
        lines.append("".join("Y" if (mask >> col_idx) & 1 else "N" for col_idx in range(prob_count)))
    return lines


def oracle(text):
    tokens = [int(tok) for tok in re.findall(r"\d+", text)]
    pos = 0
    blocks = []
    while pos + 1 < len(tokens):
        team_count = tokens[pos]
        prob_count = tokens[pos + 1]
        pos += 2
        if team_count == 0 and prob_count == 0:
            break
        team_need = tokens[pos:pos + team_count]
        pos += team_count
        prob_need = tokens[pos:pos + prob_count]
        pos += prob_count
        res = solve_oracle_case(team_need, prob_need)
        if res is None:
            blocks.append("Impossible")
        else:
            blocks.append("\n".join(res))
    if not blocks:
        return ""
    return "\n\n".join(blocks) + "\n"


def format_cases(cases):
    parts = []
    for team_need, prob_need in cases:
        parts.append(
            f"{len(team_need)} {len(prob_need)}\n"
            + " ".join(str(x) for x in team_need)
            + "\n"
            + " ".join(str(x) for x in prob_need)
        )
    parts.append("0 0")
    return "\n\n".join(parts) + "\n"


def random_feasible(rng, team_count, prob_count, density):
    team_need = [0] * team_count
    prob_need = [0] * prob_count
    for row_idx in range(team_count):
        for col_idx in range(prob_count):
            if rng.random() < density:
                team_need[row_idx] += 1
                prob_need[col_idx] += 1
    return team_need, prob_need


def run_self_checks():
    assert solve_oracle_case([1, 2], [1, 1]) is None
    assert solve_oracle_case([2, 1, 2], [1, 2, 2]) == ["NYY", "NNY", "YYN"]
    assert solve_oracle_case([3, 3, 1], [3, 1, 1, 0, 2]) == ["YNYNY", "YYNNY", "YNNNN"]
    rng = random.Random(12345)
    for _ in range(80):
        tc = rng.randint(1, 3)
        pc = rng.randint(1, 4)
        team_need = [rng.randint(0, pc + 1) for _ in range(tc)]
        prob_need = [rng.randint(0, tc + 1) for _ in range(pc)]
        assert solve_oracle_case(team_need, prob_need) == brute_force_solve(team_need, prob_need)


def build_max_input_case():
    cases = []
    rng = random.Random(990011)
    for idx in range(50):
        if idx < 10:
            team_need = [80] * 80
            prob_need = [80] * 80
        elif idx < 25:
            team_need = [90] * 80
            prob_need = [90] * 80
        elif idx < 35:
            team_need = [10 + (k % 70) for k in range(80)]
            prob_need = [10 + ((k * 3) % 70) for k in range(80)]
            diff = sum(team_need) - sum(prob_need)
            if diff > 0:
                prob_need[0] = min(80, prob_need[0] + diff)
            elif diff < 0:
                team_need[0] = min(80, team_need[0] - diff)
        else:
            team_need, prob_need = random_feasible(rng, 80, 80, 0.5)
        cases.append((team_need, prob_need))
    return format_cases(cases)


def build_max_output_case():
    cases = []
    rng = random.Random(880022)
    for idx in range(40):
        if idx == 0:
            cases.append(([80] * 80, [80] * 80))
        elif idx == 1:
            cases.append(([0] * 80, [0] * 80))
        elif idx == 2:
            seq = list(range(1, 81))
            cases.append((seq, list(reversed(seq))))
        elif idx == 3:
            cases.append(([40] * 80, [40] * 80))
        elif idx == 4:
            cases.append(([79] * 80, [79] * 80))
        elif idx == 5:
            cases.append(([1] * 80, [1] * 80))
        else:
            density = 0.25 + 0.5 * ((idx % 5) / 4.0)
            cases.append(random_feasible(rng, 80, 80, density))
    return format_cases(cases)


def build_suite():
    run_self_checks()
    max_in_text = build_max_input_case()
    max_out_text = build_max_output_case()
    max_in_bytes = len(max_in_text.encode("utf-8"))
    max_out_bytes = len(oracle(max_out_text).encode("utf-8"))

    suite = Suite(
        "FAKESCOR",
        oracle,
        HERE,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    sample_text = (
        "2 2\n"
        "1 2\n"
        "1 1\n"
        "\n"
        "3 3\n"
        "2 1 2\n"
        "1 2 2\n"
        "\n"
        "3 5\n"
        "3 3 1\n"
        "3 1 1 0 2\n"
        "\n"
        "0 0\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "single_cell_cases", format_cases([
        ([0], [0]),
        ([1], [1]),
        ([0], [1]),
        ([1], [0]),
        ([2], [1]),
        ([90], [90]),
    ]))
    suite.add("02_tiny", "vectors_1x2_and_2x1", format_cases([
        ([0, 0], [0]),
        ([1, 0], [1]),
        ([0, 1], [1]),
        ([1, 1], [2]),
        ([1, 1], [1]),
        ([2], [1, 1]),
        ([1], [0, 1]),
        ([1], [1, 0]),
        ([0], [0, 0]),
        ([3], [1, 1]),
    ]))
    suite.add("02_tiny", "square_2x2_corners", format_cases([
        ([0, 0], [0, 0]),
        ([2, 2], [2, 2]),
        ([1, 1], [1, 1]),
        ([2, 0], [1, 1]),
        ([1, 1], [2, 0]),
    ]))

    suite.add("03_boundary", "strip_1x80_and_80x1", format_cases([
        ([80], [1] * 80),
        ([0], [0] * 80),
        ([1] * 80, [80]),
        ([0] * 80, [0]),
        ([81], [1] * 80),
        ([90], [1] * 80),
        ([1] * 80, [81]),
        ([1] * 80, [90]),
        ([80] + [0] * 79, [1] * 80),
        ([0] * 79 + [80], [1] * 80),
        ([1] * 80, [80] + [0] * 79),
        ([1] * 80, [0] * 79 + [80]),
    ]))
    suite.add("03_boundary", "square_80x80_min_max", format_cases([
        ([80] * 80, [80] * 80),
        ([0] * 80, [0] * 80),
        ([80] * 79 + [81], [80] * 80),
        ([80] * 80, [80] * 79 + [81]),
        ([80] * 79 + [79], [80] * 80),
        ([80] * 80, [80] * 79 + [79]),
        ([1] * 80, [0] * 80),
        ([40] + [0] * 79, [1] * 40 + [0] * 40),
    ]))

    stair = list(range(1, 81))
    suite.add("04_structured", "staircase_orders", format_cases([
        (stair, list(stair)),
        (stair, list(reversed(stair))),
        (list(reversed(stair)), stair),
        ([6, 5, 4, 3, 2, 1], [1, 2, 3, 4, 5, 6]),
    ]))
    suite.add("04_structured", "alternating_and_regular", format_cases([
        ([40] * 80, [40] * 80),
        ([0, 80] * 40, [40] * 80),
        ([40] * 80, [0, 80] * 40),
        ([1, 79] * 40, [40] * 80),
        ([10] * 80, [10] * 80),
        ([2, 2, 2, 2, 2], [2, 2, 2, 2, 2]),
    ]))
    suite.add("04_structured", "block_matrices", format_cases([
        ([20] * 40 + [60] * 40, [60] * 40 + [20] * 40),
        ([1] * 10 + [0] * 10, [1] * 10 + [0] * 10),
        ([3, 3, 2, 2, 1, 1], [4, 3, 2, 2, 1, 0]),
        ([5, 5, 5, 0, 0], [3, 3, 3, 3, 3]),
        ([4, 4, 2, 2], [3, 3, 3, 3]),
    ]))

    suite.add("05_adversarial", "small_tight_ryser", format_cases([
        ([3, 3, 2], [3, 3, 2]),
        ([4, 4, 4, 1], [4, 3, 3, 3]),
        ([5, 5, 5, 5, 1], [5, 4, 4, 4, 4]),
        ([10, 10, 10, 10, 10, 10, 1, 1, 1, 1], [7, 7, 7, 7, 7, 7, 6, 6, 5, 5]),
        ([8, 8, 8, 8, 2, 2, 2, 2], [8, 8, 4, 4, 4, 4, 4, 4]),
        ([1, 1, 1, 8, 8, 8, 8, 8], [8, 7, 6, 5, 5, 4, 4, 4]),
        ([5, 5, 4, 4, 3, 3, 2, 2, 1, 1], [6, 5, 5, 4, 3, 3, 2, 1, 1, 0]),
        ([5, 5, 5, 1, 1, 1], [6, 6, 1, 1, 1, 1, 1, 1]),
    ]))
    suite.add("05_adversarial", "large_tight_ryser", format_cases([
        ([79] * 40 + [1] * 40, [40] * 80),
        ([40] * 40 + [40] * 40, [79] * 40 + [1] * 40),
        ([80 - k for k in range(80)], [k + 1 for k in range(80)]),
        ([2] * 40 + [78] * 40, [40] * 80),
        ([60] * 20 + [20] * 20 + [10] * 40, [30] * 40 + [25] * 40),
        ([70] * 10 + [50] * 20 + [30] * 30 + [10] * 20, [40] * 40 + [30] * 40),
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            mode = idx % 5
            if mode == 0:
                tc = rng.randint(1, 8)
                pc = rng.randint(1, 8)
                cases.append(random_feasible(rng, tc, pc, rng.random()))
            elif mode == 1:
                tc = rng.randint(1, 12)
                pc = rng.randint(1, 12)
                team_need = [rng.randint(0, pc) for _ in range(tc)]
                prob_need = [rng.randint(0, tc) for _ in range(pc)]
                cases.append((team_need, prob_need))
            elif mode == 2:
                tc = rng.randint(1, 10)
                pc = rng.randint(1, 10)
                team_need, prob_need = random_feasible(rng, tc, pc, 0.5)
                if sum(team_need) > 0:
                    pos = rng.randrange(tc)
                    team_need[pos] = min(90, team_need[pos] + 1)
                cases.append((team_need, prob_need))
            elif mode == 3:
                tc = rng.randint(2, 16)
                pc = rng.randint(2, 16)
                cases.append(random_feasible(rng, tc, pc, rng.uniform(0.1, 0.9)))
            else:
                tc = rng.randint(1, 6)
                pc = rng.randint(1, 6)
                team_need = [rng.choice([0, pc, rng.randint(0, min(90, pc + 2))]) for _ in range(tc)]
                prob_need = [rng.choice([0, tc, rng.randint(0, min(90, tc + 2))]) for _ in range(pc)]
                cases.append((team_need, prob_need))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        cases_2x2 = []
        for r0 in range(3):
            for r1 in range(3):
                for c0 in range(3):
                    for c1 in range(3):
                        cases_2x2.append(([r0, r1], [c0, c1]))
        yield ("all_2x2", format_cases(cases_2x2))

        cases_2x3 = []
        for r0 in range(4):
            for r1 in range(4):
                for c0 in range(3):
                    for c1 in range(3):
                        for c2 in range(3):
                            cases_2x3.append(([r0, r1], [c0, c1, c2]))
        yield ("all_2x3", format_cases(cases_2x3))

        cases_3x2 = []
        for r0 in range(3):
            for r1 in range(3):
                for r2 in range(3):
                    for c0 in range(4):
                        for c1 in range(4):
                            cases_3x2.append(([r0, r1, r2], [c0, c1]))
        yield ("all_3x2", format_cases(cases_3x2))

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "fifty_80x80_max_digits", max_in_text)
    suite.add("09_max_output", "forty_80x80_dense_out", max_out_text)

    suite.add("10_format", "blank_lines_and_spaces",
              "  2   2  \n"
              "  1   2\n"
              "1   1  \n"
              "\n\n\n"
              "3 3\n"
              "2 1 2\n"
              "1 2 2\n"
              "   \n"
              "1 1\n"
              "1\n"
              "1\n"
              "\n"
              "0   0  \n")
    suite.add("10_format", "single_case_no_sep",
              "3 5\n3 3 1\n3 1 1 0 2\n0 0\n")
    suite.add("10_format", "only_impossible_case",
              "2 2\n1 2\n1 1\n\n0 0\n")

    suite.add("11_state", "mixed_sizes_repeated_blocks", format_cases([
        ([80] * 80, [80] * 80),
        ([1], [1]),
        ([0], [0]),
        ([2, 1, 2], [1, 2, 2]),
        ([2, 1, 2], [1, 2, 2]),
        ([80] * 80, [79] * 80),
        ([3, 3, 1], [3, 1, 1, 0, 2]),
        ([1, 2], [1, 1]),
        ([1, 2], [1, 1]),
        ([0] * 80, [0] * 80),
        ([40] * 80, [40] * 80),
        ([1, 0, 1], [1, 1, 0]),
    ]))
    suite.add("11_state", "impossible_then_feasible", format_cases([
        ([90] * 80, [90] * 80),
        ([3, 3, 1], [3, 1, 1, 0, 2]),
        ([80] * 80, [79] * 80),
        ([2, 1, 2], [1, 2, 2]),
        ([1, 1], [0, 0]),
        ([1, 1], [1, 1]),
    ]))

    suite.add("12_numeric", "sums_and_90_caps", format_cases([
        ([90] * 80, [90] * 80),
        ([81] * 80, [81] * 80),
        ([80] * 80, [79] + [80] * 79),
        ([79] + [80] * 79, [80] * 80),
        ([80] * 79 + [0], [79] * 80),
        ([79] * 80, [80] * 79 + [0]),
        ([80] * 79 + [0], [79] * 79 + [80]),
        ([80] * 80, [80] * 79 + [0]),
        ([0] * 79 + [90], [1] * 80),
        ([1] * 80, [0] * 79 + [90]),
        ([64, 64, 64, 64], [4, 4, 4, 4]),
        ([45] * 2, [0] * 80),
    ]))
    suite.add("12_numeric", "off_by_one_sums", format_cases([
        ([80] * 80, [80] * 79 + [79]),
        ([80] * 79 + [79], [80] * 80),
        ([40] * 80, [40] * 79 + [39]),
        ([40] * 80, [40] * 79 + [41]),
        ([0] * 80, [0] * 79 + [1]),
        ([0] * 79 + [1], [0] * 80),
    ]))

    long_rng = random.Random(770033)
    long_cases = [random_feasible(long_rng, 80, 80, 0.5) for _ in range(30)]
    long_cases += [(stair, list(reversed(stair))) for _ in range(5)]
    suite.add("13_long_run", "thirtyfive_80x80_feasible", format_cases(long_cases))

    ext_cases = [
        ([80] * 80, [80] * 80),
        ([90] * 80, [90] * 80),
        (stair, list(stair)),
        ([79] * 80, [79] * 80),
        ([40] * 80, [40] * 80),
        ([0, 80] * 40, [40] * 80),
        ([80] * 79 + [79], [80] * 80),
        ([1] * 80, [1] * 80),
        ([80 - k for k in range(80)], [k + 1 for k in range(80)]),
        ([20] * 40 + [60] * 40, [60] * 40 + [20] * 40),
    ]
    suite.add("14_extreme", "combined_80x80_and_90s", format_cases(ext_cases))

    env_text = (
        "002\t002  \r\n"
        "01\t02\r\n"
        "001 001\r\n"
        "\r\n"
        " \t \r\n"
        "03\t03\r\n"
        "002   001   002   \r\n"
        "01\t02\t02\r\n"
        "\r\n"
        "03 05\r\n"
        "3 3 1\r\n"
        "3 1 1 0 2\r\n"
        "\r\n"
        "00 00"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof_nl", env_text, raw=True, expected=oracle(env_text))

    suite.skip(
        "16_recursion",
        "No recursion is used because T and P are at most 80 and the solver runs iteratively on flat arrays.",
    )

    mem_cases = [random_feasible(random.Random(5500 + idx), 80, 80, 0.5) for idx in range(10)]
    suite.add("17_memory", "ten_80x80_flat_matrices", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "All statement inputs and outputs are exact integers and Y/N characters with no floating-point math.",
    )
    suite.skip(
        "19_collision",
        "Teams and problems are indexed 1 to T and 1 to P (at most 80) in flat arrays with no hash containers.",
    )

    suite.add("20_heuristic_trap", "greedy_havel_hakimi_traps", format_cases([
        ([2, 1, 2], [1, 2, 2]),
        ([2, 2, 1], [2, 2, 1]),
        ([3, 2, 2, 1], [2, 2, 2, 2]),
        ([2, 2, 2, 2], [3, 2, 2, 1]),
        ([2, 2, 2, 1], [3, 2, 1, 1]),
    ]))
    suite.add("20_heuristic_trap", "indirect_majorization_traps", format_cases([
        ([3, 3, 2, 1, 1], [4, 2, 2, 1, 1]),
        ([4, 4, 2, 2, 2], [5, 3, 2, 2, 2]),
        ([1, 2, 3, 4], [4, 3, 2, 1]),
        ([2, 3, 2, 2, 1], [4, 2, 2, 1, 1]),
        ([3, 3, 3, 1], [3, 3, 3, 1]),
    ]))
    env_text_extra = (
        "0001\t0001\n"
        "00\n"
        "00\n"
        "0 0"
    )
    suite.add("15_envelope", "leading_zeros_no_eof_nl", env_text_extra, raw=True, expected=oracle(env_text_extra))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
