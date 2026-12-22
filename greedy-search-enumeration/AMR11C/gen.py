#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def hungarian_max_weight(weights):
    row_count = len(weights)
    col_count = len(weights[0]) if row_count else 0
    if row_count == 0 or col_count == 0:
        return 0
    transposed = False
    if row_count > col_count:
        transposed = True
        matrix = [[weights[r][c] for r in range(row_count)] for c in range(col_count)]
        row_count, col_count = col_count, row_count
    else:
        matrix = weights
    max_entry = max(max(row) for row in matrix)
    if max_entry == 0:
        return 0
    u_pot = [0] * (row_count + 1)
    v_pot = [0] * (col_count + 1)
    match_col = [0] * (col_count + 1)
    prev_col = [0] * (col_count + 1)
    for row_idx in range(1, row_count + 1):
        match_col[0] = row_idx
        col_cur = 0
        min_slack = [10**18] * (col_count + 1)
        used = [False] * (col_count + 1)
        while True:
            used[col_cur] = True
            row_cur = match_col[col_cur]
            delta = 10**18
            col_next = 0
            for col_idx in range(1, col_count + 1):
                if not used[col_idx]:
                    cost = max_entry - matrix[row_cur - 1][col_idx - 1]
                    cur = cost - u_pot[row_cur] - v_pot[col_idx]
                    if cur < min_slack[col_idx]:
                        min_slack[col_idx] = cur
                        prev_col[col_idx] = col_cur
                    if min_slack[col_idx] < delta:
                        delta = min_slack[col_idx]
                        col_next = col_idx
            for col_idx in range(col_count + 1):
                if used[col_idx]:
                    u_pot[match_col[col_idx]] += delta
                    v_pot[col_idx] -= delta
                else:
                    min_slack[col_idx] -= delta
            col_cur = col_next
            if match_col[col_cur] == 0:
                break
        while col_cur != 0:
            col_prev = prev_col[col_cur]
            match_col[col_cur] = match_col[col_prev]
            col_cur = col_prev
    total = 0
    for col_idx in range(1, col_count + 1):
        if match_col[col_idx] != 0:
            total += matrix[match_col[col_idx] - 1][col_idx - 1]
    return total


def can_form_bitset(items, targets):
    max_target = max(targets)
    kept = [w for w in items if w <= max_target]
    if not kept:
        return set()
    total = sum(kept)
    common = math.gcd(*kept)
    mask = (1 << (min(max_target, total) + 1)) - 1
    bits = 1
    for weight in kept:
        bits |= (bits << weight) & mask
    hits = set()
    for target in targets:
        if target <= total and (common == 1 or target % common == 0):
            if (bits >> target) & 1:
                hits.add(target)
    return hits


def solve_oracle(raw_text):
    tokens = raw_text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    answers = []
    for _ in range(case_count):
        eater_count = int(tokens[pos])
        vault_count = int(tokens[pos + 1])
        pos += 2
        bag_caps = [int(x) for x in tokens[pos:pos + eater_count]]
        pos += eater_count
        unique_caps = set(bag_caps)
        vault_hits = []
        for _ in range(vault_count):
            item_count = int(tokens[pos])
            pos += 1
            items = [int(x) for x in tokens[pos:pos + item_count]]
            pos += item_count
            vault_hits.append(can_form_bitset(items, unique_caps))
        weights = [
            [bag_caps[eater_idx] if bag_caps[eater_idx] in vault_hits[vault_idx] else 0
             for vault_idx in range(vault_count)]
            for eater_idx in range(eater_count)
        ]
        answers.append(str(hungarian_max_weight(weights)))
    return "\n".join(answers) + "\n"


def format_case(bag_caps, vaults, blank_after=False, sep=" ", line_end="\n"):
    lines = [f"{len(bag_caps)}{sep}{len(vaults)}"]
    lines.append(sep.join(str(x) for x in bag_caps))
    for items in vaults:
        lines.append(f"{len(items)}{sep}" + sep.join(str(x) for x in items))
    block = line_end.join(lines) + line_end
    if blank_after:
        block += line_end
    return block


def make_input(cases, sep=" ", line_end="\n", blank_after=False):
    parts = [f"{len(cases)}{line_end}"]
    for bag_caps, vaults in cases:
        parts.append(format_case(bag_caps, vaults, blank_after=blank_after, sep=sep, line_end=line_end))
    return "".join(parts)


def make_random_block(rng, per_seed):
    case_count = 10
    cases = []
    vault_budget = per_seed
    for tc_idx in range(case_count):
        mode = (tc_idx + rng.randrange(4)) % 4
        if mode == 0:
            eater_count = rng.randint(1, 10)
            vault_count = rng.randint(1, 10)
            cap_max = rng.choice([20, 100, 1000])
            bag_caps = [rng.randint(1, cap_max) for _ in range(eater_count)]
            vaults = [[rng.randint(1, cap_max) for _ in range(rng.randint(1, 12))] for _ in range(vault_count)]
        elif mode == 1:
            eater_count = rng.randint(5, 25)
            vault_count = rng.randint(5, 25)
            bag_caps = [rng.randint(1, 50_000) for _ in range(eater_count)]
            vaults = []
            for _ in range(vault_count):
                cnt = rng.randint(1, 20)
                if rng.randrange(3) == 0:
                    chosen = rng.choice(bag_caps)
                    parts = []
                    rem = chosen
                    while rem > 0 and len(parts) < cnt - 1:
                        take = rng.randint(1, rem)
                        parts.append(take)
                        rem -= take
                    if rem > 0:
                        parts.append(rem)
                    while len(parts) < cnt:
                        parts.append(rng.randint(1, 50_000))
                    rng.shuffle(parts)
                    vaults.append(parts)
                else:
                    vaults.append([rng.randint(1, 20_000) for _ in range(cnt)])
        elif mode == 2:
            eater_count = rng.randint(10, 50)
            vault_count = rng.randint(10, 50)
            bag_caps = [rng.randint(1, 10_000_000) for _ in range(eater_count)]
            vaults = []
            for _ in range(vault_count):
                cnt = rng.randint(1, 25)
                if rng.randrange(2) == 0:
                    items = [rng.randint(1, 1_500_000) for _ in range(cnt)]
                else:
                    items = [rng.randint(1, 10_000_000) for _ in range(cnt)]
                vaults.append(items)
        else:
            eater_count = rng.randint(2, 20)
            vault_count = rng.randint(2, 20)
            pool = [rng.randint(1, 500) for _ in range(rng.randint(1, 4))]
            bag_caps = [rng.choice(pool) for _ in range(eater_count)]
            vaults = [[rng.randint(1, 300) for _ in range(rng.randint(1, 18))] for _ in range(vault_count)]
        vault_budget -= vault_count
        cases.append((bag_caps, vaults))
    return make_input(cases)


def make_exhaustive():
    items = []
    for mask_a in range(1, 8):
        for mask_b in range(1, 8):
            if mask_a > mask_b:
                continue
            va = [i + 1 for i in range(3) if (mask_a >> i) & 1]
            vb = [i + 1 for i in range(3) if (mask_b >> i) & 1]
            label = f"m{mask_a}_{mask_b}"
            items.append((label, make_input([([1, 2, 3, 4], [va, vb])])))
    all_bags = []
    for c1 in (1, 2, 3):
        for c2 in (1, 2, 3):
            for c3 in (1, 2, 3):
                all_bags.append(([c1, c2, c3], [[1, 2], [2, 3], [1, 3]]))
    for idx in range(0, len(all_bags), 9):
        items.append((f"bags_{idx // 9}", make_input(all_bags[idx:idx + 9])))
    return items


def check_oracle_asserts():
    sample = (
        "2\n"
        "2 3\n3 9\n2 4 5\n2 3 9\n1 10\n"
        "4 4\n3 7 8 10\n3 1 2 4\n2 3 7\n4 2 2 4 4\n1 3\n"
    )
    assert solve_oracle(sample) == "12\n28\n"
    assert solve_oracle("1\n2 2\n10 9\n2 9 1\n1 10\n") == "19\n"
    assert solve_oracle("1\n3 2\n100 1 1\n2 100 1\n1 1\n") == "101\n"
    assert solve_oracle("1\n2 2\n5 5\n2 2 2\n1 6\n") == "0\n"


def build_suite():
    check_oracle_asserts()
    suite = Suite(
        code="AMR11C",
        oracle=solve_oracle,
        root=ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=118563,
        max_output_bytes=100,
    )

    sample = (
        "2\n"
        "2 3\n3 9\n2 4 5\n2 3 9\n1 10\n"
        "4 4\n3 7 8 10\n3 1 2 4\n2 3 7\n4 2 2 4 4\n1 3\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "match_one", make_input([([7], [[7]])]))
    suite.add("02_tiny", "miss_one", make_input([([7], [[6]])]))
    suite.add("02_tiny", "min_vals", make_input([([1], [[1]]), ([1], [[2]])]))

    suite.add("03_boundary", "one_eater_fifty_vaults",
              make_input([([10_000_000], [[9_999_999]] * 49 + [[5_000_000, 5_000_000]])]))
    suite.add("03_boundary", "fifty_eaters_one_vault",
              make_input([([10_000_000] * 50, [[10_000_000]])]))
    suite.add("03_boundary", "fifty_eaters_min_items",
              make_input([([1] * 50, [[1] for _ in range(50)])]))
    suite.add("03_boundary", "all_items_over_cap",
              make_input([([10, 20, 30], [[100] * 25, [31] * 25, [10_000_000] * 25])]))

    suite.add("04_structured", "powers_of_two",
              make_input([([1 << k for k in range(24)] + [10_000_000],
                           [[1 << k for k in range(24)]] * 10)]))
    suite.add("04_structured", "all_equal_weights",
              make_input([([k * 3 for k in range(1, 26)],
                           [[3] * 25 for _ in range(25)])]))
    suite.add("04_structured", "dup_bags_alternating",
              make_input([([100] * 25 + [99] * 25,
                           [[2] * 25 if i % 2 == 0 else [3] * 25 for i in range(50)])]))
    suite.add("04_structured", "sorted_desc_caps",
              make_input([([10_000_000 - k for k in range(50)],
                           [[10_000_000 - k] for k in range(50)])]))

    rng_adv = random.Random(20261105)
    adv_cases_1 = []
    for _ in range(10):
        caps = [4_000_001 + 40_000 * j for j in range(50)]
        vaults = []
        for _ in range(50):
            items = [((rng_adv.randint(1, 350_000)) * 2) for _ in range(24)] + [9_999_999]
            vaults.append(items)
        adv_cases_1.append((caps, vaults))
    suite.add("05_adversarial", "no_match_gcd1_full", make_input(adv_cases_1))

    adv_chain = []
    for _ in range(10):
        caps = [100 + j for j in range(50)]
        vaults = []
        for i in range(50):
            if i == 49:
                vaults.append([caps[0]])
            else:
                vaults.append([caps[i], caps[i + 1]])
        adv_chain.append((caps, vaults))
    suite.add("05_adversarial", "augment_chain_50", make_input(adv_chain))

    adv_even_odd = []
    for _ in range(10):
        caps = [5_000_001 + 2 * j for j in range(50)]
        vaults = [[(2 * (rng_adv.randint(1, 200_000))) for _ in range(25)] for _ in range(50)]
        adv_even_odd.append((caps, vaults))
    suite.add("05_adversarial", "parity_impossible", make_input(adv_even_odd))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    for tc in range(10):
        caps = [10_000_000 - tc * 10 - j for j in range(50)]
        vaults = [[10_000_000 for _ in range(25)] for _ in range(50)]
        max_in_cases.append((caps, vaults))
    suite.add("08_max_input", "ten_max_dense", make_input(max_in_cases))

    max_out_cases = [([10_000_000] * 50, [[10_000_000] for _ in range(50)]) for _ in range(10)]
    suite.add("09_max_output", "all_half_billion", make_input(max_out_cases))

    max_out_25 = [
        ([10_000_000] * 50, [[400_000] * 25 for _ in range(50)])
        for _ in range(10)
    ]
    suite.add("09_max_output", "twentyfive_items_sum", make_input(max_out_25))

    suite.add("10_format", "blank_lines_and_spaces",
              make_input([([3, 9], [[4, 5], [3, 9], [10]]),
                          ([3, 7, 8, 10], [[1, 2, 4], [3, 7], [2, 2, 4, 4], [3]])],
                         sep="   ", blank_after=True))
    suite.add("10_format", "crlf_blank_after",
              make_input([([10, 5], [[5, 5], [5]]),
                          ([12, 8], [[4, 8], [4, 4]])],
                         line_end="\r\n", blank_after=True),
              raw=True)

    suite.add("11_state", "repeat_then_small",
              make_input([([10, 20, 30], [[10, 20], [5, 15], [1, 2, 3]])] * 5 +
                         [([1], [[2]]), ([50], [[25, 25]])] * 2))
    suite.add("11_state", "shrink_and_grow",
              make_input([([100] * 50, [[100] * 25 for _ in range(50)]),
                          ([1], [[2]]),
                          ([99] * 50, [[33] * 3 for _ in range(50)]),
                          ([1], [[1]])]))

    suite.add("12_numeric", "near_ten_million",
              make_input([([10_000_000, 9_999_999, 1],
                           [[10_000_000] * 25, [9_999_998, 1], [1] * 25])]))
    suite.add("12_numeric", "total_sum_250m",
              make_input([([10_000_000, 9_999_999, 5_000_000],
                           [[10_000_000] * 25, [10_000_000] * 24 + [9_999_999]])]))

    rng_long = random.Random(20269991)
    long_cases = []
    for _ in range(10):
        caps = [9_000_001 + 19_000 * j for j in range(50)]
        vaults = []
        for _ in range(50):
            items = [256 << k for k in range(14)] + [rng_long.randint(1, 500_000) for _ in range(11)]
            rng_long.shuffle(items)
            vaults.append(items)
        long_cases.append((caps, vaults))
    suite.add("13_long_run", "distinct_pow2_spread", make_input(long_cases))

    long_small_sum = []
    for _ in range(10):
        caps = [4_000_001 + 10_000 * j for j in range(50)]
        vaults = [[rng_long.randint(1, 300_000) for _ in range(25)] for _ in range(50)]
        long_small_sum.append((caps, vaults))
    suite.add("13_long_run", "full_25_random_mid", make_input(long_small_sum))

    extreme_cases = []
    for tc in range(10):
        caps = [10_000_000 - j * 17 - tc for j in range(50)]
        vaults = []
        for v in range(50):
            if v % 5 == 0:
                target = caps[v]
                part1 = target // 3
                part2 = target // 3
                part3 = target - part1 - part2
                items = [part1, part2, part3] + [rng_long.randint(1, 400_000) for _ in range(22)]
            else:
                items = [rng_long.randint(1, 500_000) for _ in range(25)]
            vaults.append(items)
        extreme_cases.append((caps, vaults))
    suite.add("14_extreme", "max_all_combined", make_input(extreme_cases))

    env_no_nl = "2\n2 2\n00003 00009\n002 0004 0005\n002 0003 0009\n1 1\n10\n1 10"
    suite.add("15_envelope", "no_trailing_nl_leading_zeros", env_no_nl,
              expected=solve_oracle(env_no_nl), raw=True)
    env_tabs = "2\t\r\n2\t2\t \r\n3\t9\r\n2\t4\t5\r\n2\t3\t9\r\n   \r\n1\t2\r\n15\r\n2\t7\t8\r\n1\t14\r\n\r\n"
    suite.add("15_envelope", "tabs_crlf_blank_only", env_tabs,
              expected=solve_oracle(env_tabs), raw=True)

    rec_caps = [1000 + j for j in range(50)]
    rec_vaults = [[rec_caps[i], rec_caps[i + 1]] if i < 49 else [rec_caps[0]] for i in range(50)]
    suite.add("16_recursion", "depth_50_augment_chain",
              make_input([(rec_caps, rec_vaults)] * 10))

    mem_cases = []
    for _ in range(10):
        caps = [10_000_000 - j for j in range(50)]
        vaults = [[1 << k for k in range(23)] + [999_999, 1_000_001] for _ in range(50)]
        mem_cases.append((caps, vaults))
    suite.add("17_memory", "full_bitset_span", make_input(mem_cases))

    suite.skip(
        "18_precision",
        "All bag capacities, gold item weights, and robbed totals are exact integers with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "The solution uses an exact bitset and flat indexed arrays with no hash table or hash-based container.",
    )

    suite.add("20_heuristic_trap", "naive_first_fit_fails",
              make_input([([10, 9], [[9, 1], [10]])]))
    suite.add("20_heuristic_trap", "max_card_wrong_weight",
              make_input([([100, 1, 1], [[100, 1], [1]])]))
    suite.add("20_heuristic_trap", "greedy_vault_order_trap",
              make_input([([10, 8, 7], [[7, 3], [8, 2], [7, 1, 2]])]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
