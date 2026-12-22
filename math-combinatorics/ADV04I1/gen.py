#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 100


def enumerate_partitions(n, limit=None):
    if limit is None:
        limit = n
    if n == 0:
        yield ()
        return
    for h in range(min(n, limit), 0, -1):
        for rest in enumerate_partitions(n - h, h):
            yield (h,) + rest


def has_domino_tiling(part):
    cells = {(r, c) for c, h in enumerate(part) for r in range(h)}
    if len(cells) % 2:
        return False
    black = [p for p in cells if (p[0] + p[1]) % 2 == 0]
    white = len(cells) - len(black)
    if len(black) != white:
        return False
    adj = {
        (r, c): [
            (r + dr, c + dc)
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if (r + dr, c + dc) in cells
        ]
        for r, c in black
    }
    match = {}

    def dfs(u, vis):
        for v in adj[u]:
            if v in vis:
                continue
            vis.add(v)
            if v not in match or dfs(match[v], vis):
                match[v] = u
                return True
        return False

    return sum(dfs(u, set()) for u in black) == len(black)


def build_table_by_color_dp(max_n):
    dp = {(0, 0, 0): 1}
    for h in range(max_n, 0, -1):
        ndp = {}
        for (s, par, diff), cnt in dp.items():
            for c in range((max_n - s) // h + 1):
                ns = s + c * h
                npar = (par + c) & 1
                if (h & 1) and (c & 1):
                    nd = diff + (1 if par == 0 else -1)
                else:
                    nd = diff
                key = (ns, npar, nd)
                ndp[key] = ndp.get(key, 0) + cnt
        dp = ndp
    table = [0] * (max_n + 1)
    for (s, _par, diff), cnt in dp.items():
        if diff == 0:
            table[s] += cnt
    return table


TABLE = build_table_by_color_dp(MAX_N)
for _n in range(1, 17):
    _brute = sum(1 for _p in enumerate_partitions(_n) if has_domino_tiling(_p))
    assert TABLE[_n] == _brute, (_n, TABLE[_n], _brute)
assert TABLE[1] == 0
assert TABLE[2] == 2
assert TABLE[3] == 0
assert TABLE[4] == 5
assert TABLE[6] == 10
assert TABLE[100] == 103679156


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    out = []
    for i in range(1, t + 1):
        n = int(tokens[i])
        out.append(str(TABLE[n]))
    return "\n".join(out) + "\n"


def fmt_case(vals):
    return f"{len(vals)}\n" + "\n".join(str(v) for v in vals)


def main():
    suite = Suite(
        "ADV04I1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=404,
        max_output_bytes=1000,
    )
    suite.sample("3\n2\n3\n4")

    suite.add("02_tiny", "n1", fmt_case([1]))
    suite.add("02_tiny", "n2", fmt_case([2]))
    suite.add("02_tiny", "n3", fmt_case([3]))
    suite.add("02_tiny", "n4", fmt_case([4]))
    suite.add("02_tiny", "n5", fmt_case([5]))
    suite.add("02_tiny", "small_odds", fmt_case([1, 3, 5, 7, 9]))
    suite.add("02_tiny", "small_evens", fmt_case([2, 4, 6, 8, 10]))

    suite.add("03_boundary", "n98_99_100", fmt_case([98, 99, 100]))
    suite.add("03_boundary", "ends_and_mid", fmt_case([1, 2, 49, 50, 51, 99, 100]))
    suite.add("03_boundary", "powers_of_two", fmt_case([1, 2, 4, 8, 16, 32, 64]))
    suite.add("03_boundary", "around_fifty", fmt_case(list(range(45, 56))))
    suite.add("03_boundary", "t100_mixed_bounds", fmt_case([1, 100] * 50))

    suite.add("04_structured", "all_1_to_100", fmt_case(list(range(1, 101))))
    suite.add("04_structured", "all_100_to_1", fmt_case(list(range(100, 0, -1))))
    suite.add("04_structured", "all_evens_2_to_100", fmt_case(list(range(2, 101, 2))))
    suite.add("04_structured", "all_odds_1_to_99", fmt_case(list(range(1, 100, 2))))
    suite.add("04_structured", "all_one", fmt_case([1] * 100))
    suite.add("04_structured", "all_98", fmt_case([98] * 100))
    suite.add("04_structured", "all_99", fmt_case([99] * 100))
    suite.add("04_structured", "even_odd_alt", fmt_case([2 + (i % 2) + 2 * (i // 2) for i in range(98)]))

    suite.add("05_adversarial", "high_evens", fmt_case([80 + 2 * (i % 11) for i in range(100)]))
    suite.add("05_adversarial", "alternating_max_min", fmt_case([100 if i % 2 == 0 else 1 for i in range(100)]))
    suite.add("05_adversarial", "mostly_99_with_100", fmt_case([99] * 99 + [100]))
    suite.add("05_adversarial", "staircase_repeat", fmt_case([2 * (i % 50 + 1) for i in range(100)]))

    suite.random_cases(
        lambda rng, count: fmt_case([rng.randint(1, 100) for _ in range(rng.randint(1, 100))]),
        seeds=32,
        per_seed=100,
    )

    suite.exhaustive_cases(
        lambda: [
            (f"single_{n:03d}", fmt_case([n]))
            for n in range(6, 30)
        ]
    )

    suite.add("08_max_input", "t100_all_100", fmt_case([100] * 100))
    suite.add("09_max_output", "t100_all_100_dup_avoid", fmt_case([100] * 99 + [98]))
    suite.add("09_max_output", "t100_98_and_100", fmt_case([100] * 98 + [100, 96]))

    suite.add("10_format", "blank_lines", "4\n\n2\n\n3\n\n4\n\n100\n\n")
    suite.add("10_format", "spaces_between", "4   1   2   99   100\n")
    suite.add("10_format", "leading_blank", "\n\n3\n10\n20\n30\n")

    suite.add("11_state", "repeated_100_and_99", fmt_case([100, 99, 100, 99, 2, 1, 2, 1, 50, 50]))
    suite.add("11_state", "descending_saw", fmt_case([100, 50, 100, 2, 100, 3, 100, 4]))

    suite.add("12_numeric", "max_value_check", fmt_case([90, 92, 94, 96, 98, 100]))
    suite.add("12_numeric", "odd_large", fmt_case([89, 91, 93, 95, 97, 99]))
    suite.add("12_numeric", "primes_up_to_97", fmt_case([2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]))

    suite.add("13_long_run", "t100_evens_cycled", fmt_case([100 - 2 * (i % 25) for i in range(100)]))
    suite.add("14_extreme", "t100_max_plus_odds", fmt_case([100] * 50 + [99] * 50))
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof_nl", "004\r\n\t0002  \r\n 0003\t\r\n00004\r\n\t00100", raw=True)
    suite.add("15_envelope", "trailing_spaces", "3   \n2   \n50   \n100   ", raw=True)

    suite.skip("16_recursion", "constraints fix 1 <= n <= 100 and the DP solution is purely iterative without recursion or tree traversal")
    suite.skip("17_memory", "constraints bound T <= 100 and n <= 100 so the entire DP table holds only 51 integers")
    suite.skip("18_precision", "answers are exact integers bounded by 103679156 for n = 100 with no floating-point or rounding arithmetic")
    suite.skip("19_collision", "problem uses direct array indexing over 0..50 with no hashing, maps, or key lookups")
    suite.skip("20_heuristic_trap", "problem asks for an exact count computed by deterministic generating-function DP with no greedy decision step")

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
