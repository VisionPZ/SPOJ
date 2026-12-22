import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

INT32_MIN = -(1 << 31)
INT32_MAX = (1 << 31) - 1
MAX_N = 100
MAX_INPUT_TARGET = 500_000
MAX_OUTPUT_TARGET = 100_000


def solve_one_dp(mosques):
    kept = [(t, x, m) for x, t, m in mosques if m > 0]
    count = len(kept)
    if count == 0:
        return 0
    if count == 1:
        return kept[0][2]
    kept.sort()
    times = [0] + [item[0] for item in kept]
    xs = [0] + [item[1] for item in kept]
    gains = [0] + [item[2] for item in kept]

    dp = [[-1] * (count + 1) for _ in range(count + 1)]
    dp[0][0] = 0
    best_ans = 0

    for cur in range(1, count + 1):
        cur_t = times[cur]
        cur_x = xs[cur]
        cur_m = gains[cur]
        reach = [True]
        for prev in range(1, cur):
            reach.append(abs(cur_x - xs[prev]) <= cur_t - times[prev])
        reach_indices = [idx for idx in range(cur) if reach[idx]]

        best_new = [-1] * cur
        for right in range(cur):
            row = dp[right]
            reach_right = reach[right]
            if reach_right:
                for left in range(right + 1):
                    val = dp[left][right]
                    if val >= 0 and val > best_new[left]:
                        best_new[left] = val
            for left in reach_indices:
                if left > right:
                    break
                val = dp[left][right]
                if val >= 0 and val > best_new[right]:
                    best_new[right] = val

        for partner in range(cur):
            if best_new[partner] >= 0:
                total = best_new[partner] + cur_m
                dp[partner][cur] = total
                if total > best_ans:
                    best_ans = total

    return best_ans


def solve_one_bruteforce(mosques):
    kept = [(t, x, m) for x, t, m in mosques if m > 0]
    kept.sort()
    count = len(kept)
    if count == 0:
        return 0

    def valid_chain(indices):
        for pos in range(len(indices) - 1):
            t1, x1, _ = kept[indices[pos]]
            t2, x2, _ = kept[indices[pos + 1]]
            if abs(x2 - x1) > t2 - t1:
                return False
        return True

    best = 0
    def dfs(idx, first, second, total):
        nonlocal best
        if idx == count:
            if total > best:
                best = total
            return
        dfs(idx + 1, first, second, total)
        t_cur, x_cur, m_cur = kept[idx]
        if not first or abs(x_cur - kept[first[-1]][1]) <= t_cur - kept[first[-1]][0]:
            first.append(idx)
            dfs(idx + 1, first, second, total + m_cur)
            first.pop()
        if not second or abs(x_cur - kept[second[-1]][1]) <= t_cur - kept[second[-1]][0]:
            second.append(idx)
            dfs(idx + 1, first, second, total + m_cur)
            second.pop()

    dfs(0, [], [], 0)
    return best


def oracle(text):
    tokens = list(map(int, text.split()))
    pos = 0
    out_lines = []
    while pos < len(tokens):
        n = tokens[pos]
        pos += 1
        if n == 0:
            break
        mosques = []
        for _ in range(n):
            mosques.append((tokens[pos], tokens[pos + 1], tokens[pos + 2]))
            pos += 3
        out_lines.append(str(solve_one_dp(mosques)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def fmt_case(mosques):
    lines = [str(len(mosques))]
    for x, t, m in mosques:
        lines.append(f"{x} {t} {m}")
    return "\n".join(lines)


def fmt_blocks(blocks):
    return "\n".join(fmt_case(block) for block in blocks) + "\n0\n"


def greedy_single_path_then_second(mosques):
    kept = [(t, x, m) for x, t, m in mosques if m > 0]
    kept.sort()

    def best_single(items):
        count = len(items)
        if count == 0:
            return 0, set()
        dp = [items[i][2] for i in range(count)]
        parent = [-1] * count
        best_idx = 0
        for i in range(count):
            ti, xi, mi = items[i]
            for j in range(i):
                tj, xj, _ = items[j]
                if abs(xi - xj) <= ti - tj and dp[j] + mi > dp[i]:
                    dp[i] = dp[j] + mi
                    parent[i] = j
            if dp[i] > dp[best_idx]:
                best_idx = i
        used = set()
        cur = best_idx
        while cur != -1:
            used.add(cur)
            cur = parent[cur]
        return dp[best_idx], used

    first_val, used = best_single(kept)
    rest = [kept[i] for i in range(len(kept)) if i not in used]
    second_val, _ = best_single(rest)
    return first_val + second_val


def run_self_checks():
    sample_text = (
        "3\n7 6 19\n2 3 18\n9 8 13\n"
        "4\n1 4 5\n3 4 5\n2 5 5\n4 5 5\n"
        "4\n1 4 5\n3 4 5\n2 5 5\n5 5 5\n0\n"
    )
    assert oracle(sample_text) == "50\n20\n15\n"

    trap = [(0, 2, 10), (5, 5, 10), (-4, 6, 10), (0, 5, 5), (2, 10, 10)]
    assert solve_one_dp(trap) == 40
    assert solve_one_bruteforce(trap) == 40
    assert greedy_single_path_then_second(trap) == 35

    overflow_case = [
        (INT32_MIN, INT32_MIN, INT32_MAX),
        (INT32_MAX, INT32_MAX, INT32_MAX),
        (INT32_MIN, INT32_MAX, INT32_MAX),
    ]
    assert solve_one_dp(overflow_case) == 3 * INT32_MAX
    assert solve_one_bruteforce(overflow_case) == 3 * INT32_MAX

    all_nonpos = [(1, 1, 0), (2, 2, -5), (3, 3, INT32_MIN)]
    assert solve_one_dp(all_nonpos) == 0
    assert solve_one_bruteforce(all_nonpos) == 0

    rng = random.Random(123456)
    for _ in range(100):
        n = rng.randint(1, 7)
        case = [(rng.randint(-4, 4), rng.randint(-4, 4), rng.randint(-2, 10)) for _ in range(n)]
        assert solve_one_dp(case) == solve_one_bruteforce(case)


def build_random_block(rng, per_seed):
    blocks = []
    remaining = per_seed
    mode = rng.randint(0, 2)
    while remaining > 0:
        n = min(remaining, rng.randint(1, 25))
        remaining -= n
        if mode == 0:
            case = [
                (rng.randint(-6, 6), rng.randint(-6, 6), rng.randint(0, 100))
                for _ in range(n)
            ]
        elif mode == 1:
            case = [
                (rng.randint(-1000, 1000), rng.randint(-1000, 1000), rng.randint(1, 1_000_000))
                for _ in range(n)
            ]
        else:
            case = [
                (rng.randint(INT32_MIN, INT32_MAX), rng.randint(INT32_MIN, INT32_MAX), rng.randint(-50, INT32_MAX))
                for _ in range(n)
            ]
        blocks.append(case)
    return fmt_blocks(blocks)


def build_exhaustive():
    cases = []
    coords = [(0, 0), (1, 0), (0, 1), (1, 1)]
    seen = set()
    for mask in range(1, 1 << 4):
        base = []
        for bit in range(4):
            if mask & (1 << bit):
                x, t = coords[bit]
                base.append((x, t, bit + 1))
        for extra_t in (0, 1, 2):
            for extra_x in (0, 1, 2):
                block = base + [(extra_x, extra_t, 5)]
                key = tuple(block)
                if key not in seen and len(cases) < 6:
                    seen.add(key)
                    cases.append((f"e{len(cases):02d}", fmt_blocks([block])))
    return cases


def build_max_input_case():
    rng = random.Random(20261222)
    blocks = []
    for c_idx in range(160):
        base_t = -2_000_000_000 + c_idx * 1000
        block = []
        for i in range(MAX_N):
            x = rng.randint(INT32_MIN, INT32_MAX)
            t = base_t + rng.randint(0, 100000)
            m = rng.randint(1_000_000_000, INT32_MAX)
            block.append((x, t, m))
        blocks.append(block)
    text = fmt_blocks(blocks)
    return text


def build_max_output_case():
    blocks = []
    for i in range(9500):
        x = (i * 17) - 100000
        t = i * 31
        m = INT32_MAX - (i % 1000)
        blocks.append([(x, t, m)])
    return fmt_blocks(blocks)


def build_dense_long_run(seed, num_cases):
    rng = random.Random(seed)
    blocks = []
    for _ in range(num_cases):
        block = []
        for i in range(MAX_N):
            t = i * 10
            x = rng.randint(-5, 5)
            m = rng.randint(1, INT32_MAX)
            block.append((x, t, m))
        blocks.append(block)
    return fmt_blocks(blocks)


def build_bipartite_adversarial(num_cases):
    blocks = []
    for c_idx in range(num_cases):
        block = []
        for i in range(50):
            block.append((0, i * 2, 1000 + i + c_idx))
            block.append((1000, i * 2, 1000 + i + c_idx))
        blocks.append(block)
    return fmt_blocks(blocks)


def main():
    run_self_checks()
    suite = Suite(
        "PCPC12H",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(
        "3\n7 6 19\n2 3 18\n9 8 13\n"
        "4\n1 4 5\n3 4 5\n2 5 5\n4 5 5\n"
        "4\n1 4 5\n3 4 5\n2 5 5\n5 5 5\n0\n"
    )

    suite.add("02_tiny", "single_pos", fmt_blocks([[(0, 0, 7)]]))
    suite.add("02_tiny", "single_zero", fmt_blocks([[(0, 0, 0)]]))
    suite.add("02_tiny", "single_neg", fmt_blocks([[(-5, -3, -10)]]))
    suite.add("02_tiny", "two_reachable", fmt_blocks([[(0, 0, 5), (2, 2, 8)]]))
    suite.add("02_tiny", "two_unreachable", fmt_blocks([[(0, 0, 5), (3, 2, 8)]]))
    suite.add("02_tiny", "three_incomparable", fmt_blocks([[(0, 5, 1), (1, 5, 9), (2, 5, 4)]]))

    suite.add("03_boundary", "int32_extremes_reach", fmt_blocks([[
        (INT32_MIN, INT32_MIN, INT32_MAX),
        (INT32_MAX, INT32_MAX, INT32_MAX),
    ]]))
    suite.add("03_boundary", "int32_extremes_one_short", fmt_blocks([[
        (INT32_MIN, INT32_MIN, INT32_MAX),
        (INT32_MAX, INT32_MAX - 1, INT32_MAX),
        (0, 0, 1),
    ]]))
    suite.add("03_boundary", "max_n_same_point", fmt_blocks([[
        (0, 0, INT32_MAX) for _ in range(MAX_N)
    ]]))
    suite.add("03_boundary", "max_n_same_time_diff_x", fmt_blocks([[
        (i, 100, 1000 + i) for i in range(MAX_N)
    ]]))
    suite.add("03_boundary", "all_negative_coords", fmt_blocks([[
        (-100, -100, 10), (-90, -90, 20), (-80, -80, 30), (-105, -95, 15),
    ]]))

    suite.add("04_structured", "already_sorted", fmt_blocks([[
        (i, i * 2, i + 1) for i in range(40)
    ]]))
    suite.add("04_structured", "reverse_sorted", fmt_blocks([[
        (i, (39 - i) * 2, i + 1) for i in range(40)
    ]]))
    suite.add("04_structured", "all_equal_m", fmt_blocks([[
        (i % 7, i // 2, 100) for i in range(60)
    ]]))
    suite.add("04_structured", "alternating_two_lanes", fmt_blocks([[
        (0 if i % 2 == 0 else 500, i, 10 + (i % 5)) for i in range(80)
    ]]))

    suite.add("05_adversarial", "two_crossing_chains", build_bipartite_adversarial(10))
    suite.add("05_adversarial", "antichain_full_n", fmt_blocks([[
        (i * 10, i, 1_000_000 + i) for i in range(MAX_N)
    ]]))
    suite.add("05_adversarial", "tight_diagonal_ties", fmt_blocks([[
        (i, i, 1000) for i in range(50)
    ] + [
        (i, i + 2, 1000) for i in range(50)
    ]]))
    suite.add("05_adversarial", "nested_diamonds", fmt_blocks([[
        (0, 0, 5), (2, 2, 5), (-2, 2, 5), (0, 4, 10),
        (4, 4, 5), (-4, 4, 5), (2, 6, 10), (-2, 6, 10),
        (0, 8, 20), (1, 8, 15), (-1, 8, 15), (0, 10, 10),
    ]]))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "max_160x100", build_max_input_case())
    suite.add("09_max_output", "many_single_mosque", build_max_output_case())

    suite.add(
        "10_format",
        "spaces_blanks_crlf",
        "\n  3  \r\n   7   6   19 \r\n\r\n  2\t3\t18\r\n  9 8 13\r\n\n"
        "  4\n1 4 5\n3 4 5\n2 5 5\n4 5 5\n\n   0   \r\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "leading_plus_and_zeros",
        "003\n+007 +006 +0019\n+02 +03 +018\n009 008 0013\n000\n",
    )

    suite.add("11_state", "repeated_identical", fmt_blocks([
        [(0, 0, 10), (5, 5, 10), (-4, 6, 10), (0, 5, 5), (2, 10, 10)],
        [(0, 0, 10), (5, 5, 10), (-4, 6, 10), (0, 5, 5), (2, 10, 10)],
        [(0, 0, 0)],
        [(0, 0, 10), (5, 5, 10), (-4, 6, 10), (0, 5, 5), (2, 10, 10)],
        [(i, 0, 1) for i in range(MAX_N)],
        [(0, 0, 1)],
    ]))
    suite.add("11_state", "descending_sizes", fmt_blocks([
        [(0, i, i + 1) for i in range(n)] for n in (100, 50, 10, 3, 2, 1, 20, 1)
    ]))

    suite.add("12_numeric", "max_sum_over_int32", fmt_blocks([[
        (0, i, INT32_MAX) for i in range(MAX_N)
    ]]))
    suite.add("12_numeric", "two_lanes_max_sum", fmt_blocks([[
        (0, i * 2, INT32_MAX) for i in range(50)
    ] + [
        (1000000000, i * 2, INT32_MAX) for i in range(50)
    ]]))
    suite.add("12_numeric", "int32_min_diff_exact", fmt_blocks([[
        (INT32_MIN, 0, 100),
        (INT32_MAX, 0, 200),
        (0, INT32_MIN, 300),
        (0, INT32_MAX, 400),
    ]]))
    suite.add("12_numeric", "mixed_negative_money", fmt_blocks([[
        (0, 0, 10), (0, 1, -100), (0, 2, 20), (0, 3, INT32_MIN), (0, 4, 0), (0, 5, 30),
    ]]))

    suite.add("13_long_run", "dense_complete_80x100", build_dense_long_run(777, 80))
    suite.add("13_long_run", "dense_bipartite_80x100", build_bipartite_adversarial(80))

    suite.add("14_extreme", "combined_max_all", fmt_blocks([
        [
            (INT32_MIN if i % 2 == 0 else INT32_MAX, -2_000_000_000 + i * 2, INT32_MAX)
            for i in range(MAX_N)
        ]
        for _ in range(40)
    ]))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n0 0 10\n1 1 20\n0",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "tabs_crlf_trailing_spaces",
        "2\t\r\n0\t0\t10  \r\n1\t1\t20\t\r\n0  ",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_huge_padding",
        "000000002\n000000000 000000000 000000010\n-00000001 000000001 000000020\n000000000\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The statement limits each test case to n <= 100 mosques with no recursive tree or chain structure.",
    )

    suite.add("17_memory", "full_max_n_tables", fmt_blocks([
        [(i * 10 - 500, i * 20, INT32_MAX) for i in range(MAX_N)]
    ]))

    suite.skip(
        "18_precision",
        "The statement uses only 32-bit signed integer inputs x, t, m and exact integer outputs with no floats.",
    )
    suite.skip(
        "19_collision",
        "The statement has integer coordinates and times with n <= 100, so no hash table or string keys are needed.",
    )

    suite.add("20_heuristic_trap", "five_mosque_greedy_trap", fmt_blocks([[
        (0, 2, 10),
        (5, 5, 10),
        (-4, 6, 10),
        (0, 5, 5),
        (2, 10, 10),
    ]]))
    suite.add("20_heuristic_trap", "scaled_greedy_trap", fmt_blocks([[
        (0, 200, 1_000_000_000),
        (500, 500, 1_000_000_000),
        (-400, 600, 1_000_000_000),
        (0, 500, 500_000_000),
        (200, 1000, 1_000_000_000),
    ]]))
    suite.add("20_heuristic_trap", "greedy_trap_with_negative_t", fmt_blocks([[
        (0, -10, 100),
        (5, -7, 100),
        (-4, -6, 100),
        (0, -7, 50),
        (2, -2, 100),
    ]]))

    suite.write()


if __name__ == "__main__":
    main()
