#!/usr/bin/env python3
import heapq
import itertools
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parent.parent / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite


def solve_bruteforce(values):
    smallest = min(values)
    if smallest == 1:
        return 0
    total_gcd = 0
    for val in values:
        total_gcd = math.gcd(total_gcd, val)
    if total_gcd > 1:
        return -1
    limit = smallest * max(values) + 5
    reachable = [False] * limit
    reachable[0] = True
    unique_vals = sorted(set(values))
    for amount in range(1, limit):
        for coin in unique_vals:
            if coin <= amount and reachable[amount - coin]:
                reachable[amount] = True
                break
    return sum(1 for amount in range(1, limit) if not reachable[amount])


def solve_dijkstra(values, cache=None):
    smallest = min(values)
    if smallest == 1:
        return 0
    total_gcd = 0
    for val in values:
        total_gcd = math.gcd(total_gcd, val)
    if total_gcd > 1:
        return -1
    edges = tuple(sorted({val for val in values if val > smallest and val % smallest != 0}))
    if len(edges) == 1:
        return (smallest - 1) * (edges[0] - 1) // 2
    key = (smallest, edges)
    if cache is not None and key in cache:
        return cache[key]
    infinity = 10 ** 18
    distances = [infinity] * smallest
    distances[0] = 0
    priority_queue = [(0, 0)]
    heappop = heapq.heappop
    heappush = heapq.heappush
    while priority_queue:
        curr_dist, curr_rem = heappop(priority_queue)
        if curr_dist != distances[curr_rem]:
            continue
        for weight in edges:
            next_dist = curr_dist + weight
            next_rem = (curr_rem + weight) % smallest
            if next_dist < distances[next_rem]:
                distances[next_rem] = next_dist
                heappush(priority_queue, (next_dist, next_rem))
    missing = sum(dist // smallest for dist in distances)
    if cache is not None:
        cache[key] = missing
    return missing


assert solve_dijkstra([4, 5]) == solve_bruteforce([4, 5]) == 6
assert solve_dijkstra([11, 12, 13]) == solve_bruteforce([11, 12, 13]) == 30
assert solve_dijkstra([6, 9, 20]) == solve_bruteforce([6, 9, 20]) == 22
assert solve_dijkstra([2, 4]) == -1

ORACLE_CACHE = {}


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    if not tokens:
        return ""
    test_count = tokens[0]
    pos = 1
    out_lines = []
    for _ in range(test_count):
        item_count = tokens[pos]
        pos += 1
        values = tokens[pos:pos + item_count]
        pos += item_count
        ans = solve_dijkstra(values, ORACLE_CACHE)
        out_lines.append("Infinite" if ans < 0 else str(ans))
    return "\n".join(out_lines) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for values in cases:
        lines.append(f"{len(values)} " + " ".join(str(val) for val in values))
    return "\n".join(lines) + "\n"


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        bucket = idx % 20
        if bucket < 14:
            item_count = rng.randint(1, 30)
            upper = rng.randint(2, 300)
            if rng.random() < 0.25:
                step = rng.randint(2, 12)
                max_mult = max(1, upper // step)
                values = [rng.randint(1, max_mult) * step for _ in range(item_count)]
            else:
                values = [rng.randint(1, upper) for _ in range(item_count)]
        elif bucket < 19:
            item_count = rng.randint(1, 30)
            lower = rng.randint(1, 500)
            upper = rng.randint(lower, 1500)
            if rng.random() < 0.2:
                step = rng.randint(2, 7)
                low_mult = max(1, lower // step)
                high_mult = max(low_mult, upper // step)
                values = [rng.randint(low_mult, high_mult) * step for _ in range(item_count)]
            else:
                values = [rng.randint(lower, upper) for _ in range(item_count)]
        else:
            item_count = rng.randint(2, 30)
            if rng.random() < 0.3:
                base = rng.randint(50000, 99970)
                values = [rng.randint(base, 100000) for _ in range(item_count)]
            else:
                values = [rng.randint(1000, 100000) for _ in range(item_count)]
        cases.append(values)
    return format_cases(cases)


def make_exhaustive():
    base_subsets = []
    for size in range(1, 6):
        for combo in itertools.combinations([2, 3, 4, 5, 6], size):
            base_subsets.append(list(combo))
    pairs = [[left, right] for left in range(1, 11) for right in range(left, 11)]
    triples = [list(combo) for combo in itertools.combinations([2, 3, 4, 5, 6, 7], 3)]
    return [
        ("subsets_2_to_6", format_cases(base_subsets)),
        ("pairs_1_to_10", format_cases(pairs)),
        ("triples_2_to_7", format_cases(triples)),
    ]


def build_suite():
    suite = Suite(
        "INTCOMB",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=6393,
        max_output_bytes=330,
    )

    suite.sample("3\n2 2 4\n2 4 5\n3 11 12 13\n")

    suite.add("02_tiny", "minimal_shapes", format_cases([
        [1],
        [2],
        [3],
        [100000],
        [1, 1],
        [1, 2],
        [1, 100000],
        [2, 2],
        [2, 3],
        [3, 5],
        [2, 4, 6],
        [1, 2, 3],
    ]))
    suite.add("02_tiny", "single_values_1_to_10", format_cases([
        [val] for val in range(1, 11)
    ]))
    suite.add("02_tiny", "small_coprime_pairs", format_cases([
        [2, 3], [2, 5], [3, 4], [3, 7], [4, 5], [4, 7], [5, 6], [5, 7],
    ]))

    suite.add("03_boundary", "extremes_and_off_by_one", format_cases([
        [1] * 30,
        [2] * 30,
        [100000] * 30,
        [99999] * 30,
        [99999, 100000],
        [100000, 99999],
        [99998, 99999],
        [99997, 99999],
        [99997, 99999, 100000],
        [99998, 100000, 99999],
        [2, 99999],
        [2, 100000],
        [3, 99998],
        [3, 100000],
        [1] + [100000] * 29,
        [100000] * 29 + [1],
        [99971 + idx for idx in range(30)],
        [100000 - idx for idx in range(30)],
        [50000, 100000],
        [49999, 99998, 100000],
        [49999, 99998, 99999],
    ]))

    primes = [
        99577, 99581, 99607, 99611, 99623, 99643, 99661, 99667, 99679, 99689,
        99707, 99709, 99713, 99719, 99721, 99733, 99761, 99767, 99787, 99793,
        99809, 99817, 99823, 99829, 99833, 99839, 99859, 99871, 99877, 99881,
    ]
    suite.add("04_structured", "patterns", format_cases([
        list(range(2, 32)),
        list(range(31, 1, -1)),
        [1000] * 15 + [1001] * 15,
        [1001] * 15 + [1000] * 15,
        [10, 10000] * 15,
        [2 ** k for k in range(1, 17)],
        [2 ** k for k in range(16)] ,
        [7 * k for k in range(1, 31)],
        [7 * k for k in range(1, 30)] + [100000],
        [100000 - 3 * k for k in range(30)],
        [100000 - 3 * k for k in range(29)] + [99999],
        primes,
        list(reversed(primes)),
        [50000] * 28 + [99999, 100000],
        [12, 24, 36, 48, 60, 72, 84, 96, 108, 120],
        [12, 24, 36, 48, 60, 72, 84, 96, 108, 121],
    ]))

    import random
    adv_rng = random.Random(20269991)
    suite.add("05_adversarial", "consecutive_hi_30", format_cases([
        [99971 - shift + idx for idx in range(30)] for shift in range(30)
    ]))
    suite.add("05_adversarial", "scattered_hi_30", format_cases([
        sorted(adv_rng.sample(range(50000, 100001), 30)) for _ in range(30)
    ]))
    suite.add("05_adversarial", "even_then_odd_30", format_cases([
        [99940 + 2 * k - 2 * shift for k in range(29)] + [99999 - 2 * shift]
        for shift in range(30)
    ]))
    suite.add("05_adversarial", "layered_gcd_30", format_cases([
        [90090 - 210 * shift + 210 * k for k in range(15)]
        + [90090 - 210 * shift + 30 * k for k in range(1, 10)]
        + [90090 - 210 * shift + 6 * k for k in range(1, 5)]
        + [99997 - 2 * shift]
        for shift in range(30)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_max_100000", format_cases([[100000] * 30 for _ in range(30)]))
    suite.add("08_max_input", "distinct_hi_30", format_cases([
        [99971 - 2 * shift + idx for idx in range(30)] for shift in range(30)
    ]))

    suite.add("09_max_output", "coprime_pairs_30", format_cases([
        [99999, 100000] for _ in range(30)
    ]))
    suite.add("09_max_output", "coprime_dups_30", format_cases([
        [99999, 100000] * 15 for _ in range(30)
    ]))

    fmt_case = (
        "5\n\n"
        "  2   2    4  \n\n"
        "2  4   5\n"
        "\n\n"
        "  3   11 12 13   \n"
        "1   1  \n\n"
        "4   6  10  15  20\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", fmt_case, raw=True, expected=oracle(fmt_case))

    mixed_state = [
        [2, 4],
        [1],
        [99999, 100000],
        [11, 12, 13],
        [6, 10, 15],
        [100000] * 30,
        [99971 + idx for idx in range(30)],
        [4, 5],
        [1, 99999],
        [50000, 100000],
    ]
    suite.add("11_state", "repeated_mixed_30", format_cases(mixed_state * 3))

    suite.add("12_numeric", "overflow_boundaries", format_cases([
        [65535, 65537],
        [65537, 65539],
        [92681, 92683],
        [92683, 92684],
        [92683, 92685],
        [99999, 100000],
        [99991, 99999],
        [99989, 100000],
        [2, 99999],
        [3, 99998, 100000],
        [4, 99999],
        [5, 99999],
        [1000, 99999],
        [9999, 100000],
        [33333, 66667, 100000],
        [33333, 66666, 99999],
    ]))

    long_rng = random.Random(20261313)
    suite.add("13_long_run", "thirty_heavy_scattered", format_cases([
        sorted(long_rng.sample(range(50001, 100001), 29) + [50021]) for _ in range(30)
    ]))
    suite.add("13_long_run", "thirty_heavy_primes_band", format_cases([
        [99961 - 2 * shift + idx for idx in range(30)] for shift in range(30)
    ]))

    extreme_cases = []
    for idx in range(30):
        if idx % 2 == 0:
            extreme_cases.append([99999, 100000] * 15)
        else:
            extreme_cases.append([99971 - idx + offset for offset in range(30)])
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_cases))

    env_no_nl = "3\n2 2 4\n2 4 5\n3 11 12 13"
    suite.add("15_envelope", "no_trailing_nl", env_no_nl, raw=True, expected=oracle(env_no_nl))
    env_zeros = "4\n002 00004 00005\n0003 00011 00012 00013\n001 000001\n002 099999 100000\n"
    suite.add("15_envelope", "leading_zeros", env_zeros, raw=True, expected=oracle(env_zeros))
    env_crlf = "3\r\n2\t4\t5  \r\n\r\n3\t11  12\t13\r\n2\t2\t4\r\n"
    suite.add("15_envelope", "tabs_and_crlf", env_crlf, raw=True, expected=oracle(env_crlf))
    env_mixed = " \t 3 \r\n \r\n 002 \t 00099999 \t 00100000 \r\n 001 \t 00001 \r\n 003 \t 006 \t 010 \t 015"
    suite.add("15_envelope", "mixed_eof_ws", env_mixed, raw=True, expected=oracle(env_mixed))

    suite.skip(
        "16_recursion",
        "INTCOMB uses flat iterative residue-cycle DP over at most 30 integers per case with zero recursive calls.",
    )

    suite.add("17_memory", "max_residue_table", format_cases([
        [99999, 100000],
        [99998, 99999, 100000],
        [99996, 99999, 100000],
        [99995, 99997, 99999, 100000],
        [99990] + [99990 - 2 * k for k in range(1, 20)] + [99999],
        [100000] * 29 + [99999],
        [100000] * 28 + [99998, 99999],
        [100000] * 29 + [1],
    ]))

    suite.skip(
        "18_precision",
        "INTCOMB performs exact integer arithmetic with no floating-point values, rounding, or tolerance comparisons.",
    )

    suite.skip(
        "19_collision",
        "INTCOMB indexes a direct dense array quotTable by residue mod minValue with no hash table or map container.",
    )

    suite.add("20_heuristic_trap", "pairwise_gcd_and_order", format_cases([
        [6, 10, 15],
        [30, 42, 70, 105],
        [210, 330, 462, 770, 1155],
        [6, 9, 20],
        [12, 18, 20],
        [15, 20, 21],
        [100000, 99999, 2],
        [99998, 99996, 99994, 99992, 99990, 99988, 99986, 99999],
        [6 * k for k in range(1, 30)] + [35],
        [10, 15, 21, 35],
        [8, 12, 18, 27],
        [14, 21, 35, 10],
        [100, 150, 250, 99],
        [99990, 99980, 99970, 99960, 99950, 99999],
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
