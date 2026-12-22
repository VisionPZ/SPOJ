#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def fmt_time(sec):
    return f"{sec // 3600:02d}:{(sec % 3600) // 60:02d}:{sec % 60:02d}"


def parse_input(text):
    tokens = text.split()
    pos = 0
    agents = {}
    while pos < len(tokens):
        code = tokens[pos]
        if code == ".":
            break
        pos += 1
        hms = tokens[pos].split(":")
        pos += 1
        start = int(hms[0]) * 3600 + int(hms[1]) * 60 + int(hms[2])
        rooms = []
        while pos < len(tokens):
            r = int(tokens[pos])
            pos += 1
            if r == 0:
                break
            dur = int(tokens[pos])
            pos += 1
            rooms.append((r, dur))
        agents[code] = (start, rooms)
    return agents


def oracle_tick(text):
    agents_raw = parse_input(text)
    if not agents_raw:
        return ""
    codes = sorted(agents_raw.keys())
    state = {}
    room_busy_until = {}
    elev_busy_until = {}
    room_queues = {}
    elev_queues = {}
    logs = {c: [] for c in codes}
    entry_times = {}
    for c in codes:
        start, rooms = agents_raw[c]
        entry_times[c] = start
        state[c] = {
            "mode": "scheduled_entry",
            "ready": start,
            "rooms": rooms,
            "idx": 0,
            "floor": 1,
            "wait_start": None,
        }
    t = min(entry_times.values())
    active = len(codes)
    while active > 0:
        for c in codes:
            st = state[c]
            if st["mode"] == "scheduled_entry" and st["ready"] == t:
                logs[c].append(f"{fmt_time(t)} {fmt_time(t + 30)} Entry")
                st["mode"] = "transit_entry"
                st["ready"] = t + 30
            elif st["mode"] == "transit_entry" and st["ready"] == t:
                first_room = st["rooms"][0][0]
                if first_room // 100 == 1:
                    st["mode"] = "in_room_queue"
                    st["wait_start"] = t
                    room_queues.setdefault(first_room, []).append(c)
                else:
                    st["mode"] = "in_elev_queue"
                    st["wait_start"] = t
                    elev_queues.setdefault(1, []).append(c)
            elif st["mode"] == "in_room" and st["ready"] == t:
                room_num = st["rooms"][st["idx"]][0]
                st["idx"] += 1
                if st["idx"] >= len(st["rooms"]):
                    if st["floor"] == 1:
                        logs[c].append(f"{fmt_time(t)} {fmt_time(t + 30)} Exit")
                        st["mode"] = "done"
                        active -= 1
                    else:
                        logs[c].append(f"{fmt_time(t)} {fmt_time(t + 10)} Transfer from room {room_num:04d} to elevator")
                        st["mode"] = "to_elev"
                        st["ready"] = t + 10
                else:
                    nxt_room = st["rooms"][st["idx"]][0]
                    if nxt_room // 100 == st["floor"]:
                        logs[c].append(f"{fmt_time(t)} {fmt_time(t + 10)} Transfer from room {room_num:04d} to room {nxt_room:04d}")
                        st["mode"] = "to_room"
                        st["ready"] = t + 10
                    else:
                        logs[c].append(f"{fmt_time(t)} {fmt_time(t + 10)} Transfer from room {room_num:04d} to elevator")
                        st["mode"] = "to_elev"
                        st["ready"] = t + 10
            elif st["mode"] == "to_room" and st["ready"] == t:
                nxt_room = st["rooms"][st["idx"]][0]
                st["mode"] = "in_room_queue"
                st["wait_start"] = t
                room_queues.setdefault(nxt_room, []).append(c)
            elif st["mode"] == "to_elev" and st["ready"] == t:
                st["mode"] = "in_elev_queue"
                st["wait_start"] = t
                elev_queues.setdefault(st["floor"], []).append(c)
            elif st["mode"] == "in_elev" and st["ready"] == t:
                if st["idx"] >= len(st["rooms"]):
                    logs[c].append(f"{fmt_time(t)} {fmt_time(t + 30)} Exit")
                    st["mode"] = "done"
                    active -= 1
                else:
                    nxt_room = st["rooms"][st["idx"]][0]
                    st["floor"] = nxt_room // 100
                    logs[c].append(f"{fmt_time(t)} {fmt_time(t + 10)} Transfer from elevator to room {nxt_room:04d}")
                    st["mode"] = "to_room"
                    st["ready"] = t + 10

        for room_num in list(room_queues.keys()):
            q = room_queues[room_num]
            while q and room_busy_until.get(room_num, 0) <= t:
                q.sort()
                c = q.pop(0)
                st = state[c]
                if t > st["wait_start"]:
                    logs[c].append(f"{fmt_time(st['wait_start'])} {fmt_time(t)} Waiting in front of room {room_num:04d}")
                dur = st["rooms"][st["idx"]][1]
                logs[c].append(f"{fmt_time(t)} {fmt_time(t + dur)} Stay in room {room_num:04d}")
                room_busy_until[room_num] = t + dur
                if dur == 0:
                    st["idx"] += 1
                    if st["idx"] >= len(st["rooms"]):
                        if st["floor"] == 1:
                            logs[c].append(f"{fmt_time(t)} {fmt_time(t + 30)} Exit")
                            st["mode"] = "done"
                            active -= 1
                        else:
                            logs[c].append(f"{fmt_time(t)} {fmt_time(t + 10)} Transfer from room {room_num:04d} to elevator")
                            st["mode"] = "to_elev"
                            st["ready"] = t + 10
                    else:
                        nxt_room = st["rooms"][st["idx"]][0]
                        if nxt_room // 100 == st["floor"]:
                            logs[c].append(f"{fmt_time(t)} {fmt_time(t + 10)} Transfer from room {room_num:04d} to room {nxt_room:04d}")
                            st["mode"] = "to_room"
                            st["ready"] = t + 10
                        else:
                            logs[c].append(f"{fmt_time(t)} {fmt_time(t + 10)} Transfer from room {room_num:04d} to elevator")
                            st["mode"] = "to_elev"
                            st["ready"] = t + 10
                else:
                    st["mode"] = "in_room"
                    st["ready"] = t + dur
            if not q:
                del room_queues[room_num]

        if t % 5 == 0:
            for fl in list(elev_queues.keys()):
                q = elev_queues[fl]
                if q and elev_busy_until.get(fl, 0) <= t:
                    q.sort()
                    c = q.pop(0)
                    st = state[c]
                    if t > st["wait_start"]:
                        logs[c].append(f"{fmt_time(st['wait_start'])} {fmt_time(t)} Waiting in elevator queue")
                    elev_busy_until[fl] = t + 5
                    target_fl = 1 if st["idx"] >= len(st["rooms"]) else st["rooms"][st["idx"]][0] // 100
                    travel = abs(target_fl - fl) * 30
                    logs[c].append(f"{fmt_time(t)} {fmt_time(t + travel)} Stay in elevator")
                    st["floor"] = target_fl
                    st["mode"] = "in_elev"
                    st["ready"] = t + travel
                if not q:
                    del elev_queues[fl]

        next_t = None
        for c in codes:
            st = state[c]
            if st["mode"] in ("scheduled_entry", "transit_entry", "in_room", "to_room", "to_elev", "in_elev"):
                if next_t is None or st["ready"] < next_t:
                    next_t = st["ready"]
        for room_num, q in room_queues.items():
            if q:
                avail = max(t + 1, room_busy_until.get(room_num, 0))
                if next_t is None or avail < next_t:
                    next_t = avail
        for fl, q in elev_queues.items():
            if q:
                base = max(t + 1, elev_busy_until.get(fl, 0))
                avail = base if base % 5 == 0 else base + (5 - base % 5)
                if next_t is None or avail < next_t:
                    next_t = avail
        t = next_t

    out_parts = []
    for c in codes:
        out_parts.append(c + "\n" + "\n".join(logs[c]) + "\n")
    return "\n".join(out_parts)


def make_visit(code, start_sec, items):
    lines = [f"{code} {fmt_time(start_sec)}"]
    for room, dur in items:
        lines.append(f"{room:04d} {dur}")
    lines.append("0")
    return "\n".join(lines)


def build_case(visits):
    return "\n".join(visits) + ("\n.\n" if visits else ".\n")


SAMPLE = """A 10:00:00
0101 100
0110 50
0202 90
0205 50
0
B 10:01:00
0105 100
0201 5
0205 200
0
.
"""

sample_out = oracle_tick(SAMPLE)
assert sample_out.startswith("A\n10:00:00 10:00:30 Entry\n")
assert "10:05:40 10:07:40 Waiting in front of room 0205\n" in sample_out
assert "10:03:20 10:03:25 Waiting in elevator queue\n" in sample_out
assert sample_out.endswith("10:08:20 10:08:50 Exit\n")
assert not sample_out.endswith("\n\n")
assert oracle_tick(".\n") == ""
assert "00:00:30 00:00:31 Stay in room 0101\n00:00:31 00:01:01 Exit\n" in oracle_tick("A 00:00:00\n0101 1\n0\n.\n")

ALL_100_ROOMS = [fl * 100 + rm for fl in range(1, 11) for rm in range(1, 11)]
ALL_CODES = [chr(ord("A") + idx) for idx in range(26)]

MAX_INPUT_CASE = build_case([
    make_visit(code, idx * 3, [(room, 100 + ((idx * 17 + room) % 400)) for room in ALL_100_ROOMS])
    for idx, code in enumerate(reversed(ALL_CODES))
])
MAX_OUTPUT_CASE = build_case([
    make_visit(code, 0, [(room, 25 + ((idx * 7 + room) % 120)) for room in ALL_100_ROOMS])
    for idx, code in enumerate(reversed(ALL_CODES))
])

max_in_bytes = len(MAX_INPUT_CASE.encode("utf-8"))
max_out_text = oracle_tick(MAX_OUTPUT_CASE)
max_out_bytes = len(max_out_text.encode("utf-8"))

suite = Suite(
    "DEPARTJ",
    oracle_tick,
    ROOT,
    level=2,
    max_input_bytes=max_in_bytes,
    max_output_bytes=max_out_bytes,
)

suite.add("01_sample", "sample", SAMPLE, expected=sample_out, raw=True)

suite.add("02_tiny", "empty", ".\n", expected="", raw=True)
suite.add("02_tiny", "one_agent_f1", build_case([make_visit("A", 0, [(101, 1)])]))
suite.add("02_tiny", "one_agent_f2", build_case([make_visit("A", 0, [(201, 1)])]))
suite.add("02_tiny", "one_agent_f1_f2", build_case([make_visit("Z", 3600, [(101, 5), (201, 5)])]))
suite.add("02_tiny", "zero_stay", build_case([make_visit("A", 100, [(101, 0), (201, 0)])]))

suite.add("03_boundary", "floor1_all_rooms", build_case([make_visit("A", 60, [(100 + r, 10) for r in range(1, 11)])]))
suite.add("03_boundary", "high_floors", build_case([make_visit("A", 60, [(901, 10), (909, 10), (1001, 10), (1010, 10)])]))
suite.add("03_boundary", "elev_mod5_edges", build_case([
    make_visit(chr(65 + k), k, [(201, 15)]) for k in range(5)
]))
suite.add("03_boundary", "late_day_finish", build_case([
    make_visit("A", 86399 - 61, [(101, 1)])
]))
suite.add("03_boundary", "all_26_one_room", build_case([
    make_visit(c, 0, [(101, 10)]) for c in ALL_CODES
]))
suite.add("03_boundary", "code_z_before_a", build_case([
    make_visit("Z", 100, [(101, 30), (202, 20)]),
    make_visit("A", 100, [(101, 30), (202, 20)]),
]))

suite.add("04_structured", "reverse_26_input", build_case([
    make_visit(c, i * 2, [(101, 10), (201, 10)]) for i, c in enumerate(reversed(ALL_CODES))
]))
suite.add("04_structured", "staggered_5s_elev", build_case([
    make_visit(ALL_CODES[i], i * 5, [(301, 20), (501, 20)]) for i in range(10)
]))
suite.add("04_structured", "same_time_elev_pileup", build_case([
    make_visit(ALL_CODES[i], 3600, [(201, 10), (401, 10), (601, 10)]) for i in range(10)
]))
suite.add("04_structured", "alternating_up_down", build_case([
    make_visit("A", 0, [(101, 5), (501, 5)]),
    make_visit("B", 0, [(501, 5), (601, 5)]),
    make_visit("C", 130, [(501, 5)]),
    make_visit("D", 132, [(502, 5)]),
]))
suite.add("04_structured", "same_floor_chain", build_case([
    make_visit(ALL_CODES[i], i, [(300 + r, 5) for r in range(1, 11)]) for i in range(10)
]))
suite.add("04_structured", "disjoint_floors", build_case([
    make_visit(ALL_CODES[i], 1000, [((i + 1) * 100 + 1, 50)]) for i in range(9)
]))

suite.add("05_adversarial", "seniority_cut_room", build_case([
    make_visit("C", 0, [(101, 500)]),
    make_visit("B", 10, [(101, 50)]),
    make_visit("A", 200, [(101, 50)]),
]))
suite.add("05_adversarial", "seniority_cut_elev", build_case([
    make_visit("D", 0, [(201, 10)]),
    make_visit("C", 1, [(202, 10)]),
    make_visit("B", 2, [(203, 10)]),
    make_visit("A", 4, [(204, 10)]),
]))
suite.add("05_adversarial", "multi_wave_cut", build_case([
    make_visit("E", 0, [(101, 200), (201, 200), (301, 200)]),
    make_visit("D", 5, [(101, 100), (201, 100), (301, 100)]),
    make_visit("C", 50, [(101, 80), (201, 80), (301, 80)]),
    make_visit("B", 100, [(101, 60), (201, 60), (301, 60)]),
    make_visit("A", 150, [(101, 40), (201, 40), (301, 40)]),
]))
suite.add("05_adversarial", "exact_handoff", build_case([
    make_visit("B", 0, [(101, 100)]),
    make_visit("A", 100, [(101, 50)]),
    make_visit("C", 100, [(101, 50)]),
]))
suite.add("05_adversarial", "elev_same_floor_competing", build_case([
    make_visit("A", 0, [(201, 10), (501, 10)]),
    make_visit("B", 0, [(202, 10), (101, 10)]),
    make_visit("C", 0, [(203, 10), (401, 10)]),
    make_visit("D", 0, [(204, 10)]),
]))


def make_random_block(rng, per_seed):
    agent_count = rng.randint(2, 26)
    chosen = rng.sample(ALL_CODES, agent_count)
    rng.shuffle(chosen)
    rooms_per_agent = max(1, per_seed // agent_count)
    base_time = rng.randint(0, 36000)
    spread = rng.choice([0, 5, 20, 120, 600])
    floor_cap = rng.choice([3, 5, 9, 10])
    room_cap = rng.choice([3, 5, 9, 10])
    pool = [fl * 100 + rm for fl in range(1, floor_cap + 1) for rm in range(1, room_cap + 1)]
    visits = []
    for code in chosen:
        count = rng.randint(1, min(len(pool), max(1, rooms_per_agent)))
        rooms = sorted(rng.sample(pool, count))
        start_sec = base_time + (rng.randint(0, spread) if spread > 0 else 0)
        items = [(room, rng.randint(1, 120)) for room in rooms]
        visits.append(make_visit(code, start_sec, items))
    return build_case(visits)


suite.random_cases(make_random_block, seeds=32, per_seed=200)


def make_exhaustive():
    cases = []
    offsets = [0, 1, 5]
    idx = 0
    for oa in offsets:
        for ob in offsets:
            for oc in offsets:
                visits = [
                    make_visit("C", oc, [(201, 7)]),
                    make_visit("B", ob, [(201, 7)]),
                    make_visit("A", oa, [(201, 7)]),
                ]
                cases.append((f"e{idx:02d}_{oa}_{ob}_{oc}", build_case(visits)))
                idx += 1
    return cases


suite.exhaustive_cases(make_exhaustive)

suite.add("08_max_input", "max_26x100", MAX_INPUT_CASE)
suite.add("09_max_output", "max_contention_26x100", MAX_OUTPUT_CASE, expected=max_out_text, raw=True)

suite.add("10_format", "blank_lines_spaces",
          "\n  B   01:00:00  \n\n   0101   10  \n  0205    20\n  0  \n\n  A  01:00:00\n  0101  15\n  0\n\n.\n\n")
suite.add("10_format", "single_spaced_reverse", build_case([
    make_visit("M", 500, [(102, 5), (304, 15)]),
    make_visit("D", 495, [(102, 10), (304, 10)]),
]))

suite.add("11_state", "room_isolation", build_case([
    make_visit("A", 0, [(101, 10), (102, 10), (201, 10), (202, 10), (901, 10), (909, 10)]),
    make_visit("B", 0, [(101, 10), (102, 10), (201, 10), (202, 10), (901, 10), (909, 10)]),
    make_visit("C", 1000, [(101, 10), (201, 10), (901, 10)]),
]))
suite.add("11_state", "zero_stay_mixed", build_case([
    make_visit("A", 10, [(101, 0), (102, 5), (201, 0)]),
    make_visit("B", 10, [(101, 5), (102, 0), (201, 5)]),
    make_visit("C", 10, [(101, 0), (102, 0), (201, 0)]),
]))

suite.add("12_numeric", "full_day_stay", build_case([
    make_visit("A", 0, [(101, 86339)]),
]))
suite.add("12_numeric", "midnight_boundaries", build_case([
    make_visit("A", 3595, [(101, 60)]),
    make_visit("B", 35995, [(101, 60)]),
    make_visit("C", 85000, [(101, 50), (1010, 50)]),
]))
suite.add("12_numeric", "max_elev_span", build_case([
    make_visit("A", 0, [(101, 1), (1010, 1)]),
    make_visit("B", 0, [(1010, 1)]),
]))

suite.add("13_long_run", "all_26_peak_wave", build_case([
    make_visit(code, idx % 5, [(room, 1 + ((idx + room) % 30)) for room in ALL_100_ROOMS])
    for idx, code in enumerate(ALL_CODES)
]))
suite.add("13_long_run", "all_26_heavy_stays", build_case([
    make_visit(code, idx * 4, [(room, 50 + ((idx * 13 + room) % 200)) for room in ALL_100_ROOMS])
    for idx, code in enumerate(ALL_CODES)
]))

suite.add("14_extreme", "all_max_combined", build_case([
    make_visit(code, idx % 5, [(room, 80 + ((idx * 11 + room) % 220)) for room in ALL_100_ROOMS])
    for idx, code in enumerate(reversed(ALL_CODES))
]))

crlf_text = SAMPLE.replace("\n", "\r\n")
suite.add("15_envelope", "crlf", crlf_text, expected=sample_out, raw=True)
no_nl_text = "A 02:00:00\n0101 10\n0205 20\n0\n."
suite.add("15_envelope", "no_trailing_nl", no_nl_text, expected=oracle_tick(no_nl_text), raw=True)
tabs_text = "\tB\t01:00:00\t\n\t0101\t\t20\t\n\t0\t\n\tA\t01:00:00\t\n\t0101\t\t20\t\n\t0\t\n\t.\t\n"
suite.add("15_envelope", "tabs_and_spaces", tabs_text, expected=oracle_tick(tabs_text), raw=True)
leading_zeros_text = "A 00:00:00\n0101 00050\n0205 00005\n0\n.\n"
suite.add("15_envelope", "leading_zeros", leading_zeros_text, expected=oracle_tick(leading_zeros_text), raw=True)

suite.skip("16_recursion", "The simulation loops iteratively over at most 26 agents and 100 rooms with zero recursive calls.")
suite.add("17_memory", "full_table_26x100", build_case([
    make_visit(code, idx * 2, [(room, 1 + (room % 10)) for room in ALL_100_ROOMS])
    for idx, code in enumerate(ALL_CODES)
]))
suite.skip("18_precision", "All timestamps, durations, and elevator intervals are exact integers with no floating-point arithmetic.")
suite.skip("19_collision", "Agents are indexed directly by A-Z letter (0..25) and rooms directly by code with no hash container.")
suite.add("20_heuristic_trap", "fifo_vs_seniority", build_case([
    make_visit("Z", 0, [(101, 200), (201, 150)]),
    make_visit("M", 5, [(101, 20), (201, 20)]),
    make_visit("B", 10, [(101, 20), (201, 20)]),
    make_visit("A", 12, [(101, 20), (201, 20)]),
]))

report = suite.write()
print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")
