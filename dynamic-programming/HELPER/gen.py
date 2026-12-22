#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MINUTES_PER_DAY = 1440
MINUTES_PER_HOUR = 60
MAX_INPUT_BYTES = 8859
MAX_OUTPUT_BYTES = 2104

SAMPLE_1 = """3 3 4
calculus
algebra
history
58 23 15
00:00-08:15
08:20-08:35
09:30-10:25
19:00-19:45
calculus 1 09:36 100
english 4 21:15 5000
history 1 19:50 50
"""

SAMPLE_2 = """2 2 1
matan
codeforces
1 2
00:00-08:00
09:00-09:00
12:00-12:00
18:00-18:00
codeforces 1 08:04 2
matan 1 08:02 1
"""

SAMPLE_3 = """2 2 1
matan
codeforces
2 2
00:00-08:00
09:00-09:00
12:00-12:00
18:00-18:00
codeforces 1 08:04 2
matan 1 08:03 1
"""


def fmt_time(minute_of_day: int) -> str:
    return f"{minute_of_day // MINUTES_PER_HOUR:02d}:{minute_of_day % MINUTES_PER_HOUR:02d}"


def parse_hm(token: str) -> int:
    hour_text, min_text = token.split(":")
    return int(hour_text) * MINUTES_PER_HOUR + int(min_text)


def parse_instance(text: str):
    tokens = text.split()
    pos = 0
    m = int(tokens[pos]); pos += 1
    n = int(tokens[pos]); pos += 1
    k = int(tokens[pos]); pos += 1
    names = tokens[pos:pos + m]; pos += m
    durs = [int(tokens[pos + i]) for i in range(m)]; pos += m
    subj_dur = dict(zip(names, durs))
    busy = [False] * MINUTES_PER_DAY
    for _ in range(4):
        seg = tokens[pos]; pos += 1
        left, right = seg.split("-")
        lo = parse_hm(left)
        hi = parse_hm(right)
        for minute in range(lo, hi + 1):
            busy[minute] = True
    free_minutes = [minute for minute in range(MINUTES_PER_DAY) if not busy[minute]]
    free_prefix = [0] * (MINUTES_PER_DAY + 1)
    running = 0
    for minute in range(MINUTES_PER_DAY):
        free_prefix[minute] = running
        if not busy[minute]:
            running += 1
    free_prefix[MINUTES_PER_DAY] = running
    students = []
    for idx in range(1, n + 1):
        subj = tokens[pos]; pos += 1
        day = int(tokens[pos]); pos += 1
        tm = parse_hm(tokens[pos]); pos += 1
        pay = int(tokens[pos]); pos += 1
        students.append((idx, subj, day, tm, pay))
    assert pos == len(tokens)
    return m, n, k, subj_dur, free_minutes, free_prefix, students


def build_tasks(subj_dur, free_minutes, free_prefix, students, k):
    w = len(free_minutes)
    tasks = []
    for student_idx, subj, day, tm, pay in students:
        dur = subj_dur.get(subj)
        if dur is None or pay <= 0 or day < 1 or day > k:
            continue
        deadline = (day - 1) * w + free_prefix[tm]
        if dur <= deadline:
            tasks.append((deadline, student_idx, dur, pay))
    tasks.sort(key=lambda item: (item[0], item[1]))
    return tasks


def verify_schedule(output_text: str, free_minutes, students, subj_dur):
    lines = output_text.strip().splitlines()
    profit = int(lines[0])
    count = int(lines[1])
    assert len(lines) == 2 + count
    w = len(free_minutes)
    by_idx = {s[0]: s for s in students}
    busy_set = set(range(MINUTES_PER_DAY)) - set(free_minutes)
    total_pay = 0
    prev_end_global = -1
    seen = set()
    for line in lines[2:]:
        parts = line.split()
        assert len(parts) == 5
        idx = int(parts[0])
        sd = int(parts[1])
        sm = parse_hm(parts[2])
        ed = int(parts[3])
        em = parse_hm(parts[4])
        assert idx not in seen
        seen.add(idx)
        _, subj, exam_day, exam_min, pay = by_idx[idx]
        assert subj in subj_dur
        assert sm not in busy_set and em not in busy_set
        start_global = (sd - 1) * MINUTES_PER_DAY + sm
        end_global = (ed - 1) * MINUTES_PER_DAY + em
        exam_global = (exam_day - 1) * MINUTES_PER_DAY + exam_min
        assert start_global > prev_end_global
        assert start_global <= end_global
        assert end_global < exam_global
        start_work = (sd - 1) * w + sum(1 for x in free_minutes if x < sm)
        end_work = (ed - 1) * w + sum(1 for x in free_minutes if x < em)
        assert end_work - start_work + 1 == subj_dur[subj]
        prev_end_global = end_global
        total_pay += pay
    assert total_pay == profit


def format_output(profit: int, chosen_tasks, free_minutes) -> str:
    w = len(free_minutes)
    out_lines = [str(profit), str(len(chosen_tasks))]
    work_cursor = 0
    for deadline, student_idx, dur, pay in chosen_tasks:
        start_idx = work_cursor
        end_idx = work_cursor + dur - 1
        work_cursor += dur
        sd = start_idx // w + 1
        sm = free_minutes[start_idx % w]
        ed = end_idx // w + 1
        em = free_minutes[end_idx % w]
        out_lines.append(f"{student_idx} {sd} {fmt_time(sm)} {ed} {fmt_time(em)}")
    return "\n".join(out_lines) + "\n"


def pareto_solve_tasks(tasks):
    frontier = [(0, 0, 0)]
    for pos, (deadline, student_idx, dur, pay) in enumerate(tasks):
        bit = 1 << pos
        shifted = []
        for t, p, mask in frontier:
            nt = t + dur
            if nt <= deadline:
                shifted.append((nt, p + pay, mask | bit))
            else:
                break
        if not shifted:
            continue
        merged = []
        i = 0
        j = 0
        len_f = len(frontier)
        len_s = len(shifted)
        best_p = -1
        while i < len_f or j < len_s:
            if j >= len_s or (i < len_f and frontier[i][0] < shifted[j][0]):
                cand = frontier[i]
                i += 1
            elif i >= len_f or shifted[j][0] < frontier[i][0]:
                cand = shifted[j]
                j += 1
            else:
                a = frontier[i]
                b = shifted[j]
                i += 1
                j += 1
                if b[1] > a[1]:
                    cand = b
                elif a[1] > b[1]:
                    cand = a
                else:
                    cand = a if a[2] < b[2] else b
            if cand[1] > best_p:
                merged.append(cand)
                best_p = cand[1]
        frontier = merged
    best_t, best_p, best_mask = frontier[-1]
    chosen = [tasks[pos] for pos in range(len(tasks)) if (best_mask >> pos) & 1]
    return best_p, best_t, chosen


def brute_solve_tasks(tasks):
    best_key = (0, 0, 0)
    best_mask = 0
    count = len(tasks)
    for mask in range(1, 1 << count):
        total_t = 0
        total_p = 0
        ok = True
        for pos in range(count):
            if (mask >> pos) & 1:
                deadline, _, dur, pay = tasks[pos]
                total_t += dur
                if total_t > deadline:
                    ok = False
                    break
                total_p += pay
        if ok:
            key = (total_p, -total_t, -mask)
            if key > best_key:
                best_key = key
                best_mask = mask
    chosen = [tasks[pos] for pos in range(count) if (best_mask >> pos) & 1]
    return best_key[0], -best_key[1], chosen


def oracle(text: str) -> str:
    m, n, k, subj_dur, free_minutes, free_prefix, students = parse_instance(text)
    if not free_minutes:
        return "0\n0\n"
    tasks = build_tasks(subj_dur, free_minutes, free_prefix, students, k)
    if not tasks:
        return "0\n0\n"
    profit, _, chosen = pareto_solve_tasks(tasks)
    result = format_output(profit, chosen, free_minutes)
    verify_schedule(result, free_minutes, students, subj_dur)
    return result


def make_case(subjects, durations, segments, students, k) -> str:
    lines = [f"{len(subjects)} {len(students)} {k}"]
    lines.extend(subjects)
    lines.append(" ".join(str(x) for x in durations))
    for lo, hi in segments:
        lines.append(f"{fmt_time(lo)}-{fmt_time(hi)}")
    for subj, day, tm, pay in students:
        lines.append(f"{subj} {day} {fmt_time(tm)} {pay}")
    return "\n".join(lines) + "\n"


def rand_subjects(rng: random.Random, count: int, min_len=1, max_len=12):
    seen = set()
    out = []
    while len(out) < count:
        ln = rng.randint(min_len, max_len)
        name = "".join(rng.choice(string.ascii_lowercase) for _ in range(ln))
        if name not in seen:
            seen.add(name)
            out.append(name)
    return out


def rand_segments(rng: random.Random, tight=False):
    if tight:
        return [(0, 0), (2, 2), (4, 4), (6, 6)]
    while True:
        pts = sorted(rng.sample(range(0, MINUTES_PER_DAY), 8))
        s0, e0, s1, e1, s2, e2, s3, e3 = pts
        if e0 + 1 < s1 and e1 + 1 < s2 and e2 + 1 < s3 and e3 < MINUTES_PER_DAY:
            return [(s0, e0), (s1, e1), (s2, e2), (s3, e3)]


def gen_name(idx: int, length: int) -> str:
    chars = []
    val = idx
    for _ in range(length):
        chars.append(chr(ord("a") + (val % 26)))
        val //= 26
    return "".join(reversed(chars))


def run_self_checks():
    assert oracle(SAMPLE_1) == "150\n2\n1 1 08:16 1 09:29\n3 1 10:26 1 10:40\n"
    assert oracle(SAMPLE_2) == "3\n2\n2 1 08:01 1 08:01\n1 1 08:02 1 08:03\n"
    assert oracle(SAMPLE_3) == "2\n1\n1 1 08:01 1 08:02\n"
    rng = random.Random(424242)
    for _ in range(40):
        cnt = rng.randint(1, 10)
        tasks = []
        for idx in range(1, cnt + 1):
            dur = rng.randint(1, 6)
            dl = rng.randint(dur, dur + 12)
            pay = rng.randint(1, 5)
            tasks.append((dl, idx, dur, pay))
        tasks.sort(key=lambda item: (item[0], item[1]))
        assert pareto_solve_tasks(tasks) == brute_solve_tasks(tasks)


def main():
    run_self_checks()
    suite = Suite(
        "HELPER",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_1)
    suite.add("01_sample", "s2", SAMPLE_2)
    suite.add("01_sample", "s3", SAMPLE_3)

    suite.add("02_tiny", "min_solvable", make_case(
        ["a"], [1], [(0, 0), (2, 2), (4, 4), (6, 6)], [("a", 1, 3, 1)], 1))
    suite.add("02_tiny", "exam_midnight", make_case(
        ["a"], [1], [(1, 1), (3, 3), (5, 5), (7, 7)], [("a", 1, 0, 100)], 1))
    suite.add("02_tiny", "unknown_subject", make_case(
        ["a"], [1], [(0, 0), (2, 2), (4, 4), (6, 6)], [("b", 1, 100, 1000)], 1))
    suite.add("02_tiny", "zero_pay", make_case(
        ["a"], [1], [(0, 0), (2, 2), (4, 4), (6, 6)], [("a", 1, 100, 0)], 1))
    suite.add("02_tiny", "no_free_time", make_case(
        ["a"], [1], [(0, 359), (360, 719), (720, 1079), (1080, 1439)], [("a", 1, 1439, 1000)], 1))
    suite.add("02_tiny", "exact_exam_min_fail", make_case(
        ["a"], [1], [(0, 0), (2, 2), (4, 4), (6, 6)], [("a", 1, 1, 50)], 1))

    suite.add("03_boundary", "strict_before_ok", make_case(
        ["math"], [5], [(0, 10), (20, 30), (40, 50), (60, 70)], [("math", 1, 16, 100)], 1))
    suite.add("03_boundary", "strict_before_eq_fail", make_case(
        ["math"], [5], [(0, 10), (20, 30), (40, 50), (60, 70)], [("math", 1, 15, 100)], 1))
    suite.add("03_boundary", "cross_all_segments", make_case(
        ["phy"], [20], [(0, 1), (4, 5), (8, 9), (12, 13)], [("phy", 1, 30, 777)], 1))
    suite.add("03_boundary", "cross_30_days", make_case(
        ["long"], [1000], [(0, 359), (361, 719), (721, 1079), (1081, 1408)], [("long", 30, 1439, 1000000)], 30))
    suite.add("03_boundary", "all_zero_pay_max", make_case(
        [gen_name(i, 4) for i in range(100)], [1] * 100,
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(gen_name(i, 4), 30, 1439, 0) for i in range(100)], 30))
    suite.add("03_boundary", "all_midnight_fail", make_case(
        [gen_name(i, 4) for i in range(100)], [1000] * 100,
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(gen_name(i, 4), 1, 0, 1000000) for i in range(100)], 30))
    suite.add("03_boundary", "last_minute_only", make_case(
        ["x"], [30], [(0, 359), (360, 719), (720, 1079), (1080, 1438)], [("x", 30, 1439, 999)], 30))
    suite.add("03_boundary", "single_min_before_midnight", make_case(
        ["x"], [1], [(0, 359), (360, 719), (720, 1079), (1080, 1438)], [("x", 1, 1439, 5)], 1))

    segs_std = [(0, 480), (500, 520), (720, 760), (1100, 1140)]
    subjs_10 = [gen_name(i, 3) for i in range(10)]
    durs_10 = [10 * (i + 1) for i in range(10)]
    suite.add("04_structured", "sorted_deadlines", make_case(
        subjs_10, durs_10, segs_std,
        [(subjs_10[i], 1 + i, 1000, 100 + i * 50) for i in range(10)], 15))
    suite.add("04_structured", "reverse_deadlines", make_case(
        subjs_10, durs_10, segs_std,
        [(subjs_10[i], 15 - i, 1000, 100 + i * 50) for i in range(10)], 15))
    suite.add("04_structured", "equal_deadlines", make_case(
        subjs_10, [15, 25, 35, 45, 55, 65, 75, 85, 95, 105], segs_std,
        [(subjs_10[i], 1, 700, (i + 1) * 37) for i in range(10)], 2))
    suite.add("04_structured", "equal_pay_dur", make_case(
        ["same"], [30], segs_std,
        [("same", 1 + (i % 5), 600 + (i // 5) * 20, 500) for i in range(25)], 10))
    suite.add("04_structured", "alternating", make_case(
        ["fast", "slow"], [10, 80], segs_std,
        [("fast" if i % 2 == 0 else "slow", 1 + i // 4, 600 + (i % 4) * 180, 100 if i % 2 == 0 else 650) for i in range(24)], 10))
    suite.add("04_structured", "clustered_days", make_case(
        ["a", "b", "c"], [50, 120, 210], segs_std,
        [(["a", "b", "c"][i % 3], [1, 15, 30][i % 3], 1200, 200 + i * 40) for i in range(30)], 30))

    primes_dur = [401, 409, 419, 421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503, 509, 521,
                  523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601, 607, 613, 617, 619, 631, 641, 643, 647,
                  653, 659, 661, 673, 677, 683, 691, 701, 709, 719]
    suite.add("05_adversarial", "coprime_dense", make_case(
        [gen_name(i, 3) for i in range(50)], primes_dur,
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(gen_name(i, 3), 2 + (i % 29), 1400, 10000 + i * 137) for i in range(50)], 30))
    suite.add("05_adversarial", "tight_chain_swap", make_case(
        [gen_name(i, 3) for i in range(30)], [100 + i * 7 for i in range(30)],
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(gen_name(i, 3), 1 + i // 4, 300 + (i % 4) * 300, 1000 + (30 - i) * 97) for i in range(30)], 10))
    suite.add("05_adversarial", "same_subj_staggered", make_case(
        ["algo"], [17], [(0, 0), (2, 2), (4, 4), (6, 6)],
        [("algo", 1, 10 + i * 10, 500 + (i * 73) % 400) for i in range(100)], 2))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        m = rng.randint(1, 30)
        n = rng.randint(1, min(60, per_seed))
        k = rng.randint(1, 30)
        subjs = rand_subjects(rng, m, 1, 10)
        durs = [rng.randint(1, 300) for _ in range(m)]
        segs = rand_segments(rng, tight=(rng.random() < 0.3))
        students = []
        for _ in range(n):
            if rng.random() < 0.12:
                subj = "zzzunknown"
            else:
                subj = rng.choice(subjs)
            day = rng.randint(1, k)
            tm = rng.randint(0, MINUTES_PER_DAY - 1)
            pay = 0 if rng.random() < 0.08 else rng.randint(1, 1000000)
            students.append((subj, day, tm, pay))
        return make_case(subjs, durs, segs, students, k)

    suite.random_cases(make_random_block, seeds=32, per_seed=60)

    def make_exhaustive():
        items = []
        idx = 0
        for d1, d2 in itertools.product((1, 2), repeat=2):
            for dl1, dl2 in itertools.product((1, 2, 3), repeat=2):
                text = make_case(
                    ["sa", "sb"], [d1, d2],
                    [(0, 0), (10, 10), (20, 20), (30, 30)],
                    [("sa", 1, dl1, 3), ("sb", 1, dl2, 5)], 1)
                items.append((f"e{idx:02d}", text))
                idx += 1
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_subjs = [gen_name(i, 32) for i in range(100)]
    max_input_text = make_case(
        max_subjs, [1000] * 100,
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(max_subjs[i], 30, 1439, 1000000) for i in range(100)], 30)
    assert len(max_input_text.encode("utf-8")) == MAX_INPUT_BYTES
    suite.add("08_max_input", "exact_8859", max_input_text)

    max_out_subjs = ["big"] + [gen_name(i, 3) for i in range(99)]
    max_out_durs = [999] + [1] * 99
    max_out_segs = [(0, 358), (360, 718), (720, 1078), (1080, 1331)]
    max_out_students = [("big", 30, 1439, 1000000)] + [(max_out_subjs[i + 1], 30, 1439, 1000000) for i in range(99)]
    max_out_text = make_case(max_out_subjs, max_out_durs, max_out_segs, max_out_students, 30)
    max_out_bytes = len(oracle(max_out_text).encode("utf-8"))
    assert max_out_bytes == MAX_OUTPUT_BYTES, f"got {max_out_bytes}"
    suite.add("09_max_output", "exact_2104", max_out_text)

    fmt_blank = "\n\n" + SAMPLE_1.replace("\n", "\n\n")
    suite.add("10_format", "blank_lines", fmt_blank)
    fmt_spaces = "\n".join("   " + line + "   " for line in SAMPLE_1.splitlines()) + "\n"
    suite.add("10_format", "spare_spaces", fmt_spaces)
    suite.add("10_format", "crlf", SAMPLE_1.replace("\n", "\r\n"), expected=oracle(SAMPLE_1), raw=True)

    suite.add("11_state", "mixed_unknown_zero", make_case(
        ["a", "b"], [10, 20], [(0, 5), (10, 15), (20, 25), (30, 35)],
        [("x", 1, 100, 9999), ("a", 1, 100, 0), ("a", 1, 100, 50), ("y", 1, 200, 9999), ("b", 1, 200, 0), ("b", 1, 200, 60)], 1))
    suite.add("11_state", "duplicate_students", make_case(
        ["dup"], [7], [(0, 0), (2, 2), (4, 4), (6, 6)],
        [("dup", 1, 50, 123) for _ in range(20)], 1))

    suite.add("12_numeric", "max_profit_1e8", make_case(
        ["p"], [1], [(0, 0), (2, 2), (4, 4), (6, 6)],
        [("p", 30, 1439, 1000000) for _ in range(100)], 30))
    suite.add("12_numeric", "sum_dur_gt_cap", make_case(
        [gen_name(i, 3) for i in range(100)], [1000] * 100,
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(gen_name(i, 3), 30, 1439, 999000 + i * 10) for i in range(100)], 30))
    suite.add("12_numeric", "one_big_vs_many", make_case(
        ["big", "sm"], [100, 1], [(0, 0), (2, 2), (4, 4), (6, 6)],
        [("big", 1, 108, 1000000)] + [("sm", 1, 108, 10001) for _ in range(99)], 1))
    suite.add("12_numeric", "tie_min_time", make_case(
        ["a", "b"], [5, 10], [(0, 0), (2, 2), (4, 4), (6, 6)],
        [("b", 1, 50, 100), ("a", 1, 50, 100)], 1))

    rng_long = random.Random(900001)
    suite.add("13_long_run", "full_cap_1", make_case(
        [gen_name(i, 3) for i in range(100)], [rng_long.randint(500, 999) for _ in range(100)],
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(gen_name(i, 3), 30, 1439, rng_long.randint(900000, 1000000)) for i in range(100)], 30))
    suite.add("13_long_run", "full_cap_2", make_case(
        [gen_name(i, 3) for i in range(100)], [rng_long.randint(300, 1000) for _ in range(100)],
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(gen_name(i, 3), rng_long.randint(15, 30), 1439, rng_long.randint(1, 1000000)) for i in range(100)], 30))

    suite.add("14_extreme", "all_max_combined", make_case(
        [gen_name(i, 32) for i in range(100)], [1 + i * 10 for i in range(100)],
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(gen_name(i, 32), 1 + (i % 30), 1439, 1000000 - i) for i in range(100)], 30))

    suite.add("15_envelope", "no_trailing_nl", SAMPLE_1.rstrip("\n"), expected=oracle(SAMPLE_1), raw=True)
    suite.add("15_envelope", "crlf_no_nl", SAMPLE_1.rstrip("\n").replace("\n", "\r\n"), expected=oracle(SAMPLE_1), raw=True)
    suite.add("15_envelope", "tabs_spaces", SAMPLE_1.replace(" ", "\t  "), expected=oracle(SAMPLE_1), raw=True)
    suite.add("15_envelope", "leading_zeros", """003 003 004
calculus
algebra
history
0058 0023 0015
00:00-08:15
08:20-08:35
09:30-10:25
19:00-19:45
calculus 001 09:36 000100
english 004 21:15 005000
history 001 19:50 000050
""")

    suite.skip(
        "16_recursion",
        "No graphs, trees, or nested expressions appear in the statement; the schedule DP is purely iterative with n <= 100 and k <= 30."
    )

    suite.add("17_memory", "max_dp_table", make_case(
        [gen_name(i, 32) for i in range(100)], [1000] * 100,
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(gen_name(i, 32), 30, 1439, 500000 + i * 1000) for i in range(100)], 30))

    suite.skip(
        "18_precision",
        "All durations, timestamps, day indices, and profits in the statement are exact integers with no floating-point or rounding rules."
    )

    prefix_names = ["a" * 30 + chr(ord("a") + i // 26) + chr(ord("a") + i % 26) for i in range(100)]
    suite.add("19_collision", "shared_prefix_30", make_case(
        prefix_names, [10 + i for i in range(100)],
        [(0, 0), (2, 2), (4, 4), (6, 6)],
        [(prefix_names[i], 30, 1439, 1000 + i * 17) for i in range(100)], 30))

    suite.add("20_heuristic_trap", "greedy_profit_fails", make_case(
        ["big", "sm"], [6, 3], [(0, 0), (2, 2), (4, 4), (6, 6)],
        [("big", 1, 10, 100), ("sm", 1, 10, 60), ("sm", 1, 10, 60)], 1))
    suite.add("20_heuristic_trap", "greedy_edf_fails", make_case(
        ["early", "late"], [5, 5], [(0, 0), (2, 2), (4, 4), (6, 6)],
        [("early", 1, 10, 10), ("late", 1, 11, 100)], 1))
    suite.add("20_heuristic_trap", "greedy_ratio_fails", make_case(
        ["hi", "lo"], [10, 6], [(0, 0), (2, 2), (4, 4), (6, 6)],
        [("hi", 1, 16, 100), ("lo", 1, 16, 55), ("lo", 1, 16, 55)], 1))
    suite.add("20_heuristic_trap", "greedy_shortest_fails", make_case(
        ["short", "long"], [2, 5], [(0, 0), (2, 2), (4, 4), (6, 6)],
        [("short", 1, 10, 10), ("short", 1, 10, 10), ("long", 1, 10, 100)], 1))

    suite.write()


if __name__ == "__main__":
    main()
