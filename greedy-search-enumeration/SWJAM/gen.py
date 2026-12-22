#!/usr/bin/env python3
from fractions import Fraction
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_datasets(text):
    tokens = text.split()
    pos = 0
    datasets = []
    while pos < len(tokens):
        n = int(tokens[pos])
        pos += 1
        if n == 0:
            break
        swimmers = []
        for _ in range(n):
            t = int(tokens[pos])
            c = int(tokens[pos + 1])
            pos += 2
            swimmers.append((t, c))
        datasets.append(swimmers)
    return datasets


def format_datasets(datasets, line_end="\n", sep=" ", leading_zero=False,
                    trailing_space=False, blank_between=False):
    lines = []
    for idx, swimmers in enumerate(datasets):
        if blank_between and idx > 0:
            lines.append("")
        n_text = f"{len(swimmers):03d}" if leading_zero else str(len(swimmers))
        lines.append(n_text + (" " if trailing_space else ""))
        for t, c in swimmers:
            t_text = f"{t:04d}" if leading_zero else str(t)
            c_text = f"{c:04d}" if leading_zero else str(c)
            lines.append(f"{t_text}{sep}{c_text}" + (" " if trailing_space else ""))
    end_text = "00" if leading_zero else "0"
    lines.append(end_text + (" " if trailing_space else ""))
    return line_end.join(lines) + line_end


def physics_oracle_dataset(swimmers):
    lanes = [[], []]
    initial = sorted(((t, 2 * c) for t, c in swimmers), key=lambda x: x[0])
    for sid, (pace, rem) in enumerate(initial):
        lanes[0].append([Fraction(0), pace, rem, sid])
    for lane in lanes:
        for idx in range(len(lane)):
            if idx == 0:
                lane[idx][0] = Fraction(0)
    now = Fraction(0)
    while lanes[0] or lanes[1]:
        lane_speeds = [[], []]
        dt = None
        for d in (0, 1):
            lane = lanes[d]
            if not lane:
                continue
            speeds = [Fraction(1, s[1]) for s in lane]
            for i in range(1, len(lane)):
                if lane[i][0] == lane[i - 1][0] and speeds[i] > speeds[i - 1]:
                    speeds[i] = speeds[i - 1]
            lane_speeds[d] = speeds
            t_end = (Fraction(1) - lane[0][0]) / speeds[0]
            if dt is None or t_end < dt:
                dt = t_end
            for i in range(1, len(lane)):
                gap = lane[i - 1][0] - lane[i][0]
                if gap > 0 and speeds[i] > speeds[i - 1]:
                    t_catch = gap / (speeds[i] - speeds[i - 1])
                    if t_catch < dt:
                        dt = t_catch
        now += dt
        entering = [[], []]
        for d in (0, 1):
            lane = lanes[d]
            speeds = lane_speeds[d]
            remaining = []
            for s, spd in zip(lane, speeds):
                s[0] += spd * dt
                if s[0] == 1:
                    s[2] -= 1
                    if s[2] > 0:
                        entering[1 - d].append([Fraction(0), s[1], s[2], s[3]])
                else:
                    remaining.append(s)
            lanes[d] = remaining
        for d in (0, 1):
            if entering[d]:
                entering[d].sort(key=lambda x: (x[1], x[3]))
                lanes[d].extend(entering[d])
    assert now.denominator == 1
    return int(now)


def event_oracle_dataset(swimmers):
    pq = []
    lane_last = [0, 0]
    order = 0
    for pace, laps in sorted(swimmers, key=lambda x: x[0]):
        arr = max(pace, lane_last[0])
        lane_last[0] = arr
        heapq.heappush(pq, (arr, 0, order, pace, laps * 2))
        order += 1
    last_time = 0
    while pq:
        now = pq[0][0]
        last_time = now
        arriving = [[], []]
        while pq and pq[0][0] == now:
            _, lane, _, pace, rem = heapq.heappop(pq)
            if rem > 1:
                arriving[lane].append((pace, rem - 1))
        for lane in (0, 1):
            if not arriving[lane]:
                continue
            target = 1 - lane
            arriving[lane].sort(key=lambda x: x[0])
            for pace, rem in arriving[lane]:
                arr = now + pace
                if lane_last[target] > arr:
                    arr = lane_last[target]
                lane_last[target] = arr
                heapq.heappush(pq, (arr, target, order, pace, rem))
                order += 1
    return last_time


def oracle(text):
    datasets = parse_datasets(text)
    if not datasets:
        return ""
    return "\n".join(str(event_oracle_dataset(ds)) for ds in datasets) + "\n"


def cross_check_oracles():
    samples = [
        [(10, 30), (15, 20)],
        [(2, 6), (7, 2), (8, 2)],
        [(2, 4), (7, 2), (8, 2), (18, 1)],
        [(1, 3), (3, 2), (5, 1), (7, 2)],
        [(2, 5), (2, 3), (4, 4), (6, 2), (9, 1)],
        [(1, 4), (5, 2), (2, 3), (8, 1)],
    ]
    for ds in samples:
        a = physics_oracle_dataset(ds)
        b = event_oracle_dataset(ds)
        assert a == b, f"oracle mismatch on {ds}: physics={a} event={b}"
    rng = random.Random(998244353)
    for _ in range(30):
        n = rng.randint(1, 6)
        ds = [(rng.randint(1, 10), rng.randint(1, 4)) for _ in range(n)]
        a = physics_oracle_dataset(ds)
        b = event_oracle_dataset(ds)
        assert a == b, f"oracle mismatch on {ds}: physics={a} event={b}"


SAMPLE_TEXT = (
    "2 \n"
    "10 30 \n"
    "15 20 \n"
    "2 \n"
    "10 240 \n"
    "15 160 \n"
    "3 \n"
    "2 6 \n"
    "7 2 \n"
    "8 2 \n"
    "4 \n"
    "2 4 \n"
    "7 2 \n"
    "8 2 \n"
    "18 1 \n"
    "0\n"
)


def make_random_block(rng, per_seed):
    mode = rng.randrange(4)
    if mode == 0:
        count = rng.randint(2, 6)
        datasets = []
        for _ in range(count):
            n = rng.randint(1, 20)
            datasets.append([(rng.randint(1, 300), rng.randint(1, 250)) for _ in range(n)])
        return format_datasets(datasets)
    if mode == 1:
        count = rng.randint(3, 8)
        datasets = []
        for _ in range(count):
            n = rng.randint(2, 15)
            datasets.append([(rng.randint(1, 25), rng.randint(1, 30)) for _ in range(n)])
        return format_datasets(datasets)
    if mode == 2:
        n = rng.randint(20, 50)
        lo = rng.randint(1, 200)
        hi = min(300, lo + rng.randint(5, 80))
        datasets = [[(rng.randint(lo, hi), rng.randint(1, 250)) for _ in range(n)]]
        return format_datasets(datasets)
    count = rng.randint(2, 5)
    datasets = []
    for _ in range(count):
        n = rng.randint(3, 12)
        base = rng.choice([1, 2, 10, 50, 200])
        spread = rng.choice([1, 2, 5, 20, 100])
        ds = [(min(300, base + rng.randint(0, spread)), rng.randint(1, 100)) for _ in range(n)]
        datasets.append(ds)
    return format_datasets(datasets)


def build_max_input_text():
    datasets = []
    for k in range(250):
        base = 300 - (k % 5)
        ds = [(base, 250) for _ in range(50)]
        datasets.append(ds)
    return format_datasets(datasets)


def build_max_output_text():
    datasets = [[(300, 250)] for _ in range(2000)]
    return format_datasets(datasets)


def main():
    cross_check_oracles()
    max_in_text = build_max_input_text()
    max_out_text = build_max_output_text()
    max_in_bytes = len(max_in_text.encode("utf-8"))
    max_out_bytes = len(oracle(max_out_text).encode("utf-8"))
    suite = Suite(
        "SWJAM",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )
    suite.sample(SAMPLE_TEXT)
    assert oracle(SAMPLE_TEXT) == "600\n4800\n36\n40\n"

    suite.add("02_tiny", "single_min", format_datasets([[(1, 1)]]))
    suite.add("02_tiny", "single_slow_one", format_datasets([[(300, 1)]]))
    suite.add("02_tiny", "single_fast_max", format_datasets([[(1, 250)]]))
    suite.add("02_tiny", "pair_equal", format_datasets([[(5, 3), (5, 3)]]))
    suite.add("02_tiny", "pair_reverse", format_datasets([[(10, 2), (2, 5)]]))
    suite.add("02_tiny", "triple_stagger", format_datasets([[(1, 4), (4, 1), (5, 1)]]))

    suite.add("03_boundary", "max_n_min_tc", format_datasets([[(1, 1) for _ in range(50)]]))
    suite.add("03_boundary", "max_n_max_tc", format_datasets([[(300, 250) for _ in range(50)]]))
    suite.add("03_boundary", "catchup_minus_one", format_datasets([[(10, 10), (19, 5), (20, 5)]]))
    suite.add("03_boundary", "catchup_exact", format_datasets([[(10, 10), (20, 5), (30, 4)]]))
    suite.add("03_boundary", "catchup_plus_one", format_datasets([[(10, 10), (21, 5), (31, 4)]]))
    suite.add("03_boundary", "both_ends_sync", format_datasets([
        [(2, 20), (4, 10), (6, 7), (8, 5)],
        [(3, 18), (6, 9), (9, 6), (12, 4)],
    ]))

    suite.add("04_structured", "sorted_asc", format_datasets([[(i * 5, 20) for i in range(1, 21)]]))
    suite.add("04_structured", "sorted_desc", format_datasets([[(i * 5, 20) for i in range(20, 0, -1)]]))
    suite.add("04_structured", "all_equal_diff_c", format_datasets([[(17, i * 5) for i in range(1, 51)]]))
    suite.add("04_structured", "dup_pairs", format_datasets([[(i * 3, 12) for i in range(1, 16) for _ in range(2)]]))
    suite.add("04_structured", "alternating", format_datasets([
        [(1 if i % 2 == 0 else 200, 50) for i in range(50)]
    ]))
    suite.add("04_structured", "inverse_c_t", format_datasets([
        [(i + 1, 51 - i) for i in range(50)]
    ]))

    primes = [
        2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
        73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151,
        157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229,
    ]
    suite.add("05_adversarial", "one_blocker_49_fast", format_datasets([
        [(300, 250)] + [(i + 1, 250) for i in range(49)]
    ]))
    suite.add("05_adversarial", "cascade_chain", format_datasets([
        [(251 + i, 250) for i in range(50)]
    ]))
    suite.add("05_adversarial", "prime_paces", format_datasets([
        [(p, 250) for p in primes]
    ]))
    suite.add("05_adversarial", "fast_multi_block", format_datasets([
        [(1, 250), (200, 50), (201, 50), (202, 50), (299, 100), (300, 100)]
    ]))
    suite.add("05_adversarial", "finish_mid_group", format_datasets([
        [(1, 12), (5, 1), (10, 2), (10, 1), (15, 2), (20, 1)]
    ]))
    suite.add("05_adversarial", "one_to_fifty", format_datasets([
        [(i + 1, 250) for i in range(50)]
    ]))

    suite.random_cases(make_random_block, seeds=36, per_seed=1)

    ex_pairs = []
    for t1 in (1, 2, 3):
        for t2 in (1, 2, 3):
            for c1 in (1, 2):
                for c2 in (1, 2):
                    ex_pairs.append([(t1, c1), (t2, c2)])
    suite.add("07_exhaustive", "all_n2_small", format_datasets(ex_pairs))
    ex_triples = []
    for t1 in (1, 2, 3):
        for t2 in (1, 2, 3):
            for t3 in (1, 2, 3):
                ex_triples.append([(t1, 2), (t2, 2), (t3, 2)])
    suite.add("07_exhaustive", "all_n3_t123", format_datasets(ex_triples))

    suite.add("08_max_input", "max_250x50", max_in_text)
    suite.add("09_max_output", "max_2000_single", max_out_text)

    suite.add("10_format", "blank_and_tabs", format_datasets(
        [[(10, 30), (15, 20)], [(2, 6), (7, 2), (8, 2)]],
        sep="\t  ",
        trailing_space=True,
        blank_between=True,
    ))
    suite.add("10_format", "leading_spaces", "  2\n   10    30  \n\t15\t20\n\n  0  \n")

    state_datasets = []
    for idx in range(20):
        if idx % 2 == 0:
            state_datasets.append([(251 + i, 25) for i in range(50)])
        else:
            state_datasets.append([(1, 1)])
    suite.add("11_state", "alt_heavy_tiny", format_datasets(state_datasets))

    suite.add("12_numeric", "max_answer", format_datasets([[(300, 250), (300, 250)]]))
    suite.add("12_numeric", "near_max_answers", format_datasets([
        [(299, 250), (300, 249)],
        [(300, 249), (299, 250)],
        [(1, 250), (300, 250)],
        [(293, 247)],
    ]))

    long_datasets = []
    for idx in range(80):
        if idx % 4 == 0:
            long_datasets.append([(300, 250) for _ in range(50)])
        elif idx % 4 == 1:
            long_datasets.append([(150 if i < 25 else 300, 250) for i in range(50)])
        elif idx % 4 == 2:
            long_datasets.append([(100 + (i % 5) * 50, 250) for i in range(50)])
        else:
            long_datasets.append([(200 + (i % 10) * 10, 250) for i in range(50)])
    suite.add("13_long_run", "repeated_max_mix", format_datasets(long_datasets))

    extreme_datasets = [
        [(251 + i, 250) for i in range(50)],
        [(300 - i, 250) for i in range(50)],
        [(p, 250) for p in primes],
        [(1 if i == 0 else 250 + i, 250) for i in range(50)],
        [(i + 1, 250) for i in range(49)] + [(300, 250)],
    ]
    suite.add("14_extreme", "combined_maxima", format_datasets(extreme_datasets))

    crlf_body = format_datasets(
        [[(10, 30), (15, 20)], [(2, 4), (7, 2), (8, 2), (18, 1)]],
        line_end="\r\n",
        sep="\t",
        leading_zero=True,
        trailing_space=True,
    ).rstrip("\r\n")
    suite.add("15_envelope", "crlf_tabs_zeros_eof", crlf_body, expected=oracle(crlf_body), raw=True)

    suite.skip("16_recursion", "the simulation is a flat iterative discrete-event loop with fixed 64-slot queues and no recursion")
    suite.skip("17_memory", "at most 50 swimmers exist per dataset; two fixed 64-entry lane arrays hold the entire state")
    suite.skip("18_precision", "all paces, lap counts, and event timestamps are exact integers bounded by 150000 with no division")
    suite.skip("19_collision", "no hashing, maps, or keyed containers are used; swimmers sit in two FIFO ring-buffer lane queues")

    suite.add("20_heuristic_trap", "naive_max_too_small", format_datasets([
        [(1, 10), (20, 2), (21, 2)],
        [(2, 6), (7, 2), (8, 2)],
    ]))
    suite.add("20_heuristic_trap", "indirect_blocking", format_datasets([
        [(20, 3), (2, 10), (10, 4)],
        [(30, 2), (1, 15), (5, 5), (15, 3)],
    ]))
    suite.add("20_heuristic_trap", "reorder_matters", format_datasets([
        [(1, 5), (10, 5), (2, 5)],
        [(2, 8), (6, 4), (12, 2), (3, 7)],
    ]))

    report = suite.write()
    print(
        f"SWJAM suite written: level={report['suite_level']} "
        f"cases={report['case_count']} unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
