#!/usr/bin/env python3
"""Independent oracle and level-2 hard-case generator for SPOJ MNTILE."""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def ways_dp(w, h):
    """Exact domino tiling count for a w x h grid via broken-profile DP."""
    if w < 0 or h < 0:
        raise ValueError(f"negative grid dimensions: {w} {h}")
    if w > h:
        w, h = h, w
    if (w * h) & 1:
        return 0
    if w == 0:
        return 1
    dp = {0: 1}
    for _ in range(h):
        for r in range(w):
            ndp = {}
            bit = 1 << r
            nxt = 1 << (r + 1)
            for mask, count in dp.items():
                if mask & bit:
                    nmask = mask ^ bit
                    ndp[nmask] = ndp.get(nmask, 0) + count
                else:
                    nmask = mask | bit
                    ndp[nmask] = ndp.get(nmask, 0) + count
                    if r + 1 < w and not (mask & nxt):
                        nmask2 = mask | nxt
                        ndp[nmask2] = ndp.get(nmask2, 0) + count
            dp = ndp
    return dp.get(0, 0)


CACHE = {}


def ways(w, h):
    key = (w, h) if w <= h else (h, w)
    if key not in CACHE:
        CACHE[key] = ways_dp(key[0], key[1])
    return CACHE[key]


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    out = []
    for i in range(t):
        w = int(tokens[1 + 2 * i])
        h = int(tokens[2 + 2 * i])
        out.append(str(ways(w, h)))
    return "\n".join(out) + "\n"


def block(pairs):
    return f"{len(pairs)}\n" + "".join(f"{w} {h}\n" for w, h in pairs)


def print_trace():
    for m, n in [(2, 3), (3, 4)]:
        jm = (m + 1) // 2
        km = (n + 1) // 2
        print(f"W={m}, H={n}, rows={jm}, cols={km}")
        p = 1.0
        for j in range(1, jm + 1):
            a = math.cos(math.pi * j / (m + 1))
            for k in range(1, km + 1):
                b = math.cos(math.pi * k / (n + 1))
                f = 4.0 * (a * a + b * b)
                p *= f
                print(f"  (j={j}, k={k}): a^2={a*a:.6f}, b^2={b*b:.6f}, factor={f:.6f}, running={p:.6f}")
        print(f"  rounded={round(p)}, exact_dp={ways(m, n)}")


def build():
    all_pairs = [(w, h) for w in range(23) for h in range(23 - w)]
    max_input_bytes = len(block([(10, 12)] * 276).encode("utf-8"))
    max_output_bytes = len(oracle(block([(10, 12)] * 276)).encode("utf-8"))
    suite = Suite(
        "MNTILE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("6\n1 2\n2 3\n3 4\n4 5\n5 6\n6 7\n")

    tiny_pairs = [(0, 0), (0, 1), (1, 0), (1, 1), (1, 2), (2, 1), (2, 2), (1, 3)]
    for w, h in tiny_pairs:
        suite.add("02_tiny", f"w{w}_h{h}", block([(w, h)]))

    boundary_pairs = [
        (0, 22), (22, 0), (11, 11), (10, 12), (12, 10),
        (1, 21), (21, 1), (0, 21), (21, 0),
    ]
    for w, h in boundary_pairs:
        suite.add("03_boundary", f"w{w}_h{h}", block([(w, h)]))

    diag22 = [(w, 22 - w) for w in range(23)]
    suite.add("04_structured", "diag22_asc", block(diag22))
    suite.add("04_structured", "diag22_desc", block(list(reversed(diag22))))
    suite.add("04_structured", "squares", block([(k, k) for k in range(12)]))
    suite.add("04_structured", "zero_w", block([(0, k) for k in range(23)]))
    suite.add("04_structured", "zero_h", block([(k, 0) for k in range(23)]))
    suite.add("04_structured", "alt_odd_even", block([(11, 11), (10, 12)] * 50))

    by_desc_val = sorted(all_pairs, key=lambda p: (-ways(p[0], p[1]), p[0], p[1]))
    suite.add("05_adversarial", "all_desc_val", block(by_desc_val))
    suite.add("05_adversarial", "all_odd_max", block([(11, 11)] * 276))
    suite.add("05_adversarial", "alt_max_odd", block([(10, 12), (11, 11)] * 138))
    suite.add("05_adversarial", "repeat_diag22", block((diag22 * 12)[:276]))

    def make_random(rng, _per_seed):
        count = rng.randint(40, 276)
        return block([rng.choice(all_pairs) for _ in range(count)])

    suite.random_cases(make_random, seeds=32)

    tiny_set = set(tiny_pairs)
    for w in range(6):
        for h in range(6 - w):
            if (w, h) not in tiny_set:
                suite.add("07_exhaustive", f"w{w}_h{h}", block([(w, h)]))
    suite.add("07_exhaustive", "all_276", block(all_pairs))

    suite.add("08_max_input", "t276_10x12", block([(10, 12)] * 276))
    suite.add("09_max_output", "t276_12x10", block([(12, 10)] * 276))

    suite.add("10_format", "blank_lines", "3\n\n1 2\n\n\n10 12\n\n0 22\n\n", raw=True)
    suite.add("10_format", "extra_spaces", "3\n  1    2  \n   10   12\n0     22   \n", raw=True)
    suite.add("10_format", "split_lines", "3\n1\n2\n10\n12\n11\n11\n", raw=True)

    suite.add("11_state", "zero_max_odd", block([(0, 0), (10, 12), (11, 11), (0, 22), (12, 10), (1, 1)] * 40))
    suite.add("11_state", "odd_then_even", block([(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 7), (8, 8)] * 20))
    suite.add("11_state", "mirror_pairs", block([(10, 12), (12, 10), (2, 20), (20, 2), (0, 22), (22, 0)] * 30))

    suite.add("12_numeric", "over_int32", block([(8, 12), (12, 8), (9, 12), (12, 9), (10, 10), (10, 12), (12, 10)]))
    suite.add("12_numeric", "large_odd", block([(11, 11), (9, 13), (13, 9), (7, 15), (15, 7), (5, 17), (17, 5), (3, 19), (19, 3), (1, 21), (21, 1)]))
    suite.add("12_numeric", "even_sum22", block([(w, 22 - w) for w in range(0, 23, 2)]))
    suite.add("12_numeric", "sum21", block([(w, 21 - w) for w in range(22)]))

    suite.add("13_long_run", "t276_mixed_max", block([(10, 12)] * 138 + [(12, 10)] * 138))
    suite.add("13_long_run", "t276_10x11", block([(10, 11)] * 276))

    suite.add("14_extreme", "t275_max_plus_odd", block([(10, 12)] * 275 + [(11, 11)]))
    suite.add("14_extreme", "t274_max_plus_zeros", block([(12, 10)] * 274 + [(0, 22), (22, 0)]))

    suite.add("15_envelope", "crlf", "4\r\n1 2\r\n10 12\r\n11 11\r\n0 22\r\n", raw=True)
    suite.add("15_envelope", "tabs", "4\t\n1\t2\n10\t12\n11\t11\n0\t22\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "4\n001 002\n010 012\n011 011\n000 022\n", raw=True)
    suite.add("15_envelope", "no_eof_newline", "3\n1 2\n10 12\n12 10", raw=True)

    suite.skip("16_recursion", "Iterative nested loops compute the closed-form Kasteleyn product with no recursion or graph chain in the specification.")
    suite.skip("17_memory", "Only scalar variables are needed for each WxH query with W+H <= 22; no array or dynamic allocation grows with input size.")

    suite.add("18_precision", "sum22_plus_max_even", block([(8, 14), (14, 8), (10, 12), (12, 10), (10, 11), (11, 10), (6, 16), (16, 6), (4, 18), (18, 4), (2, 20), (20, 2), (10, 10), (9, 12), (12, 9)]))
    suite.add("18_precision", "sum20_21_22", block([(w, h) for w, h in all_pairs if 20 <= w + h <= 22]))

    suite.skip("19_collision", "No hash table, map, or keyed lookup exists because each query evaluates the closed-form product directly from W and H.")
    suite.skip("20_heuristic_trap", "Exact closed-form domino tiling count over WxH grids has no greedy choice, heuristic step, or optimization objective.")

    suite.write()


if __name__ == "__main__":
    if "--trace" in sys.argv:
        print_trace()
    else:
        build()
