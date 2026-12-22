#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite

TANK = 200
HALF = 100
INF = 10**18


def parse_cases(text):
    cases = []
    cur_dist = None
    cur_stations = []
    for raw_line in text.splitlines():
        nums = list(map(int, raw_line.split()))
        if not nums:
            continue
        if len(nums) == 1:
            if cur_dist is not None:
                cases.append((cur_dist, cur_stations))
            cur_dist = nums[0]
            cur_stations = []
        else:
            if cur_dist is None:
                continue
            for i in range(0, len(nums) - 1, 2):
                pos = nums[i]
                price = nums[i + 1]
                if 0 <= pos <= cur_dist:
                    cur_stations.append((pos, price))
    if cur_dist is not None:
        cases.append((cur_dist, cur_stations))
    return cases


def greedy_single(dist, raw_stations):
    if dist < 0:
        return "Impossible"
    if dist == 0:
        return "0"
    merged = {}
    for pos, price in raw_stations:
        if pos not in merged or price < merged[pos]:
            merged[pos] = price
    stops = sorted(merged.items())
    stops.append((dist + HALF, 0))

    cur_pos = 0
    fuel = HALF
    cost = 0
    idx = 0

    if stops[0][0] == 0:
        first_price = stops[0][1]
        idx = 1
        while idx < len(stops):
            gap = stops[idx][0] - cur_pos
            if gap > TANK:
                return "Impossible"
            cheaper = None
            j = idx
            while j < len(stops) and stops[j][0] - cur_pos <= TANK:
                if stops[j][1] < first_price:
                    cheaper = stops[j][0] - cur_pos
                    break
                j += 1
            if cheaper is not None:
                if fuel < cheaper:
                    buy = cheaper - fuel
                    cost += buy * first_price
                    fuel += buy
            else:
                buy = TANK - fuel
                cost += buy * first_price
                fuel = TANK
            break

    while idx < len(stops):
        pos, price = stops[idx]
        gap = pos - cur_pos
        if gap > fuel:
            return "Impossible"
        fuel -= gap
        cur_pos = pos
        if pos == dist + HALF:
            return str(cost)
        cheaper = None
        j = idx + 1
        while j < len(stops) and stops[j][0] - cur_pos <= TANK:
            if stops[j][1] < price:
                cheaper = stops[j][0] - cur_pos
                break
            j += 1
        if cheaper is not None:
            if fuel < cheaper:
                buy = cheaper - fuel
                cost += buy * price
                fuel += buy
        else:
            buy = TANK - fuel
            cost += buy * price
            fuel = TANK
        idx += 1

    return "Impossible"


def dp_single(dist, raw_stations):
    if dist < 0:
        return "Impossible"
    stations = sorted(raw_stations, key=lambda x: x[0])
    dp = [INF] * (TANK + 1)
    dp[HALF] = 0
    cur = 0
    for pos, price in stations:
        gap = pos - cur
        if gap > TANK:
            return "Impossible"
        ndp = [INF] * (TANK + 1)
        for f in range(TANK - gap + 1):
            ndp[f] = dp[f + gap]
        for f in range(1, TANK + 1):
            if ndp[f - 1] < INF:
                cand = ndp[f - 1] + price
                if cand < ndp[f]:
                    ndp[f] = cand
        dp = ndp
        cur = pos
    final_gap = dist - cur
    if final_gap > HALF:
        return "Impossible"
    best = min(dp[HALF + final_gap : TANK + 1])
    if best >= INF:
        return "Impossible"
    return str(best)


def greedy_oracle(text):
    return "".join(greedy_single(d, st) + "\n" for d, st in parse_cases(text))


def dp_reference(text):
    return "".join(dp_single(d, st) + "\n" for d, st in parse_cases(text))


def fmt(dist, stations, sep=" ", line_end="\n"):
    lines = [str(dist)]
    for pos, price in stations:
        lines.append(f"{pos}{sep}{price}")
    return line_end.join(lines) + line_end


def check_oracles(text):
    g = greedy_oracle(text)
    d = dp_reference(text)
    assert g == d, f"oracle mismatch: greedy={g!r} dp={d!r} input={text[:120]!r}"
    return g


def main():
    sample = (
        "500\n"
        "100 999\n"
        "150 888\n"
        "200 777\n"
        "300 999\n"
        "400 1009\n"
        "450 1019\n"
        "500 1399\n"
    )
    assert check_oracles(sample) == "450550\n"
    assert check_oracles("0\n") == "0\n"
    assert check_oracles("1\n") == "Impossible\n"
    assert check_oracles("10000\n" + "\n".join(f"{p} 2000" for p in range(100, 10001, 100)) + "\n") == "20000000\n"

    suite = Suite(
        "AVDM",
        check_oracles,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=1106,
        max_output_bytes=11,
    )

    suite.sample(sample)

    suite.add("02_tiny", "zero_no_station", "0\n")
    suite.add("02_tiny", "zero_with_station", "0\n0 500\n")
    suite.add("02_tiny", "one_no_station", "1\n")
    suite.add("02_tiny", "one_at_zero", "1\n0 42\n")
    suite.add("02_tiny", "one_at_end", "1\n1 42\n")
    suite.add("02_tiny", "two_mid_station", "2\n1 10\n")
    suite.add("02_tiny", "hundred_at_end", "100\n100 1\n")
    suite.add("02_tiny", "hundred_one_at_end", "101\n101 1\n")

    suite.add("03_boundary", "d100_no_station", "100\n")
    suite.add("03_boundary", "d100_at_zero_free", "100\n0 0\n")
    suite.add("03_boundary", "d100_at_zero_max", "100\n0 2000\n")
    suite.add("03_boundary", "gap_exact_200", fmt(300, [(0, 100), (200, 50)]))
    suite.add("03_boundary", "gap_201_fail", fmt(301, [(0, 100), (201, 50)]))
    suite.add("03_boundary", "start_gap_100_ok", fmt(200, [(100, 50)]))
    suite.add("03_boundary", "start_gap_101_fail", fmt(200, [(101, 50)]))
    suite.add("03_boundary", "end_gap_100_ok", fmt(300, [(0, 10), (200, 20)]))
    suite.add("03_boundary", "end_gap_101_fail", fmt(301, [(0, 10), (200, 20)]))
    suite.add("03_boundary", "d200_at_zero_only", fmt(200, [(0, 500)]))

    suite.add("04_structured", "inc_prices", fmt(500, [(i * 50, 100 + i * 50) for i in range(11)]))
    suite.add("04_structured", "dec_prices", fmt(500, [(i * 50, 1500 - i * 50) for i in range(11)]))
    suite.add("04_structured", "equal_prices", fmt(600, [(i * 100, 777) for i in range(7)]))
    suite.add("04_structured", "dup_pos_dec", fmt(300, [(100, 900), (100, 300), (100, 500), (200, 200)]))
    suite.add("04_structured", "dup_pos_inc", fmt(300, [(100, 250), (100, 900), (200, 400), (200, 800)]))
    suite.add("04_structured", "alternating", fmt(1000, [(i * 50, 100 if i % 2 == 0 else 1900) for i in range(21)]))
    suite.add("04_structured", "stations_past_d", fmt(300, [(100, 500), (200, 600), (350, 1), (400, 1)]))
    suite.add("04_structured", "unsorted_stations", fmt(500, [(400, 1009), (100, 999), (500, 1399), (200, 777), (150, 888), (450, 1019), (300, 999)]))

    suite.add("05_adversarial", "sawtooth_100", fmt(9900, [(i * 100, 2000 if i % 3 == 0 else (10 if i % 3 == 1 else 1500)) for i in range(100)]))
    suite.add("05_adversarial", "all_at_zero_100", fmt(100, [(0, 2000 - i * 10) for i in range(100)]))
    suite.add("05_adversarial", "all_at_end_100", fmt(100, [(100, 2000 - i * 10) for i in range(100)]))
    suite.add("05_adversarial", "late_gap_fail", fmt(10000, [(i * 100, 500) for i in range(98)] + [(10000, 500)]))
    suite.add("05_adversarial", "only_past_d", fmt(200, [(201 + i, 1) for i in range(50)]))
    suite.add("05_adversarial", "fail_before_cheap", fmt(500, [(100, 1999), (301, 1), (400, 1), (500, 1)]))
    suite.add("05_adversarial", "unsorted_reverse_100", fmt(10000, [(i * 100, 100 + (i % 7) * 50) for i in range(100, 0, -1)]))

    def make_random(rng, _per_seed):
        mode = rng.randint(0, 4)
        if mode == 0:
            dist = rng.randint(0, 10000)
            count = rng.randint(0, 100)
            positions = sorted(rng.randint(0, dist) for _ in range(count)) if dist > 0 else [0] * count
            stations = [(p, rng.randint(0, 2000)) for p in positions]
        elif mode == 1:
            dist = rng.randint(100, 10000)
            count = rng.randint(1, 100)
            cur = 0
            stations = []
            for _ in range(count):
                step = rng.randint(0, min(200, dist - cur))
                cur += step
                stations.append((cur, rng.randint(0, 2000)))
                if cur == dist and rng.random() < 0.2:
                    break
        elif mode == 2:
            dist = rng.randint(50, 5000)
            count = rng.randint(1, 100)
            positions = sorted(rng.randint(0, dist + 300) for _ in range(count))
            stations = [(p, rng.randint(0, 2000)) for p in positions]
        elif mode == 3:
            dist = rng.randint(1, 1000)
            count = rng.randint(1, 60)
            pool = sorted({rng.randint(0, dist) for _ in range(max(1, count // 3))})
            positions = sorted(rng.choice(pool) for _ in range(count))
            stations = [(p, rng.randint(0, 2000)) for p in positions]
        else:
            dist = rng.randint(200, 10000)
            cur = rng.randint(0, 100)
            stations = []
            while cur <= dist and len(stations) < 100:
                stations.append((cur, rng.randint(1, 2000)))
                cur += rng.randint(50, 220)
        return fmt(dist, stations)

    suite.random_cases(make_random, seeds=32, per_seed=1)

    def make_exhaustive():
        items = []
        for dist in (1, 2):
            for p0 in (None, 1, 2):
                for p1 in (None, 1, 2):
                    stations = []
                    if p0 is not None:
                        stations.append((0, p0))
                    if p1 is not None:
                        stations.append((dist, p1))
                    if not stations:
                        continue
                    label = f"d{dist}_s0_{p0}_sd_{p1}"
                    items.append((label, fmt(dist, stations)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_100 = fmt(10000, [(10000, 2000 - i) for i in range(100)])
    max_in_feasible = fmt(10000, [(100 * i, 1000 + (i % 10) * 100) for i in range(1, 101)])
    suite.add("08_max_input", "all_10000_2000", max_in_100)
    suite.add("08_max_input", "feasible_100_max_d", max_in_feasible)

    suite.add("09_max_output", "impossible_11b", fmt(10000, [(0, 1000), (201, 1000)]))
    suite.add("09_max_output", "max_cost_20000000", fmt(10000, [(i * 100, 2000) for i in range(1, 101)]))

    suite.add("10_format", "blank_lines", "\n\n500\n\n100   999\n\n 150\t888 \n200 777\n300 999\n400 1009\n450 1019\n500 1399\n\n")
    suite.add("10_format", "indented_multi_space", "   300   \n  100     400  \n  200     200  \n")
    suite.add("10_format", "multi_pairs_per_line", "500\n100 999 150 888\n200 777 300 999\n400 1009 450 1019 500 1399\n")

    suite.add("11_state", "start_zero_cheap", fmt(400, [(0, 10), (0, 2000), (200, 50), (400, 2000)]))
    suite.add("11_state", "dup_end_cheap", fmt(250, [(50, 500), (150, 600), (250, 1900), (250, 5)]))
    suite.add("11_state", "multi_case_blank_sep", sample + "\n" + fmt(1, []) + "\n" + fmt(0, []) + "\n" + fmt(300, [(0, 100), (200, 50)]))
    suite.add("11_state", "multi_case_tight_eof", fmt(200, [(100, 50)]) + fmt(200, [(101, 50)]) + sample)

    suite.add("12_numeric", "all_free_10000", fmt(10000, [(i * 100, 0) for i in range(1, 101)]))
    suite.add("12_numeric", "near_max_9999", fmt(9999, [(i * 100, 1999) for i in range(1, 100)] + [(9999, 1999)]))
    suite.add("12_numeric", "free_start_and_max", fmt(10000, [(0, 0)] + [(i * 100, 2000) for i in range(1, 101)]))

    suite.add("13_long_run", "dense_100_chain_a", fmt(10000, [(i * 100, (i * 137) % 2001) for i in range(1, 101)]))
    suite.add("13_long_run", "dense_100_chain_b", fmt(9900, [(i * 100, (1999 - i * 17) % 2001) for i in range(100)]))

    suite.add("14_extreme", "combined_maxima", fmt(10000, [(0, 2000)] + [(i * 102, 2000) for i in range(1, 98)] + [(10000, 2000), (10000, 1999)]))

    suite.add("15_envelope", "crlf", sample.replace("\n", "\r\n"), raw=True, expected="450550\n")
    suite.add("15_envelope", "no_eof_newline", sample.rstrip("\n"), raw=True, expected="450550\n")
    suite.add("15_envelope", "tabs_leading_zeros", "000500\n00100\t00999\n00150\t00888\n00200\t00777\n00300\t00999\n00400\t01009\n00450\t01019\n00500\t01399\n")

    suite.skip("16_recursion", "Statement is a flat 1D route of at most 100 stations along one line with no tree or recursive graph structure.")
    suite.skip("17_memory", "Tank capacity is fixed at 200 litres and at most 100 stations exist, so DP memory is a constant 201 int64 entries.")
    suite.skip("18_precision", "Statement guarantees all inputs are integers and prices are integer tenths of a cent, so no floating-point arithmetic occurs.")
    suite.skip("19_collision", "Route stations are given in non-decreasing integer distance order up to 10000 and indexed by fuel 0..200 with no hashing.")

    suite.add("20_heuristic_trap", "fill_full_overpays", fmt(400, [(100, 1000), (150, 10), (300, 2000)]))
    suite.add("20_heuristic_trap", "buy_min_next_overpays", fmt(300, [(100, 10), (200, 2000), (300, 2000)]))
    suite.add("20_heuristic_trap", "ignore_end_reserve", fmt(300, [(100, 10), (200, 100), (300, 2000)]))
    suite.add("20_heuristic_trap", "first_dup_trap", fmt(250, [(50, 1000), (50, 1), (200, 2000)]))
    suite.add("20_heuristic_trap", "fill_half_fails", fmt(400, [(0, 500), (199, 500), (398, 500)]))

    suite.write()


if __name__ == "__main__":
    main()
