#!/usr/bin/env python3
import heapq
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent

PATIENT_HEADER = (
    " Patient          Operating Room          Recovery Room\n"
    " \x23  Name     Room\x23  Begin   End      Bed\x23  Begin    End\n"
    " ------------------------------------------------------\n"
)

FACILITY_HEADER = (
    "\nFacility Utilization\n"
    "Type  \x23 Minutes  % Used\n"
    "-------------------------\n"
)

SAMPLE_IN = (
    "5 12 07 5 15 10 16\n"
    "Jones\n28 140\n"
    "Smith\n120 200\n"
    "Thompson\n23 75\n"
    "Albright\n19 82\n"
    "Poucher\n133 209\n"
    "Comer\n74 101\n"
    "Perry\n93 188\n"
    "Page\n111 223\n"
    "Roggio\n69 122\n"
    "Brigham\n42 79\n"
    "Nute\n22 71\n"
    "Young\n38 140\n"
    "Bush\n26 121\n"
    "Cates\n120 248\n"
    "Johnson\n86 181\n"
    "White\n92 140\n"
)

SAMPLE_OUT = (
    " Patient          Operating Room          Recovery Room\n"
    " \x23  Name     Room\x23  Begin   End      Bed\x23  Begin    End\n"
    " ------------------------------------------------------\n"
    " 1  Jones      1    7:00    7:28      3    7:33    9:53\n"
    " 2  Smith      2    7:00    9:00      1    9:05   12:25\n"
    " 3  Thompson   3    7:00    7:23      2    7:28    8:43\n"
    " 4  Albright   4    7:00    7:19      1    7:24    8:46\n"
    " 5  Poucher    5    7:00    9:13      5    9:18   12:47\n"
    " 6  Comer      4    7:34    8:48      4    8:53   10:34\n"
    " 7  Perry      3    7:38    9:11      2    9:16   12:24\n"
    " 8  Page       1    7:43    9:34      6    9:39   13:22\n"
    " 9  Roggio     4    9:03   10:12      9   10:17   12:19\n"
    "10  Brigham    2    9:15    9:57      8   10:02   11:21\n"
    "11  Nute       3    9:26    9:48      7    9:53   11:04\n"
    "12  Young      5    9:28   10:06      3   10:11   12:31\n"
    "13  Bush       1    9:49   10:15     10   10:20   12:21\n"
    "14  Cates      3   10:03   12:03      8   12:08   16:16\n"
    "15  Johnson    2   10:12   11:38      4   11:43   14:44\n"
    "16  White      5   10:21   11:53      7   11:58   14:18\n"
    "\n"
    "Facility Utilization\n"
    "Type  \x23 Minutes  % Used\n"
    "-------------------------\n"
    "Room  1     165   29.68\n"
    "Room  2     248   44.60\n"
    "Room  3     258   46.40\n"
    "Room  4     162   29.14\n"
    "Room  5     263   47.30\n"
    "Bed   1     282   50.72\n"
    "Bed   2     263   47.30\n"
    "Bed   3     280   50.36\n"
    "Bed   4     282   50.72\n"
    "Bed   5     209   37.59\n"
    "Bed   6     223   40.11\n"
    "Bed   7     211   37.95\n"
    "Bed   8     327   58.81\n"
    "Bed   9     122   21.94\n"
    "Bed  10     121   21.76\n"
    "Bed  11       0    0.00\n"
    "Bed  12       0    0.00\n"
    "\n"
)


def parse_runs(text):
    tokens = text.split()
    cursor = 0
    runs = []
    while cursor < len(tokens):
        num_rooms = int(tokens[cursor]); cursor += 1
        num_beds = int(tokens[cursor]); cursor += 1
        start_hour = int(tokens[cursor]); cursor += 1
        transport = int(tokens[cursor]); cursor += 1
        room_prep = int(tokens[cursor]); cursor += 1
        bed_prep = int(tokens[cursor]); cursor += 1
        num_patients = int(tokens[cursor]); cursor += 1
        patients = []
        for _ in range(num_patients):
            name = tokens[cursor]; cursor += 1
            surg_min = int(tokens[cursor]); cursor += 1
            rec_min = int(tokens[cursor]); cursor += 1
            patients.append((name, surg_min, rec_min))
        runs.append((num_rooms, num_beds, start_hour, transport, room_prep, bed_prep, patients))
    return runs


def fmt_clock(minutes):
    return f"{minutes // 60:2d}:{minutes % 60:02d}"


def format_run(num_rooms, num_beds, start_hour, patients, records, room_used, bed_used, last_rec_end):
    out = [PATIENT_HEADER]
    for idx, (name, _, _) in enumerate(patients):
        room_id, s_beg, s_end, bed_id, r_beg, r_end = records[idx]
        out.append(
            f"{idx + 1:2d}  {name:<8s}  {room_id:2d}   {fmt_clock(s_beg)}   {fmt_clock(s_end)}"
            f"     {bed_id:2d}   {fmt_clock(r_beg)}   {fmt_clock(r_end)}\n"
        )
    avail = last_rec_end - start_hour * 60
    out.append(FACILITY_HEADER)
    for r in range(1, num_rooms + 1):
        pct = (room_used[r] * 100.0 / avail) if avail > 0 else 0.0
        out.append(f"Room {r:2d} {room_used[r]:7d}  {pct:6.2f}\n")
    for b in range(1, num_beds + 1):
        pct = (bed_used[b] * 100.0 / avail) if avail > 0 else 0.0
        out.append(f"Bed  {b:2d} {bed_used[b]:7d}  {pct:6.2f}\n")
    out.append("\n")
    return "".join(out)


def tick_simulate_run(run, strict=True):
    num_rooms, num_beds, start_hour, transport, room_prep, bed_prep, patients = run
    total = len(patients)
    clock = start_hour * 60
    roster_head = 0
    done_recovery = 0
    last_rec_end = clock

    room_state = ["IDLE"] * (num_rooms + 1)
    room_timer = [0] * (num_rooms + 1)
    room_patient = [-1] * (num_rooms + 1)
    room_used = [0] * (num_rooms + 1)

    bed_state = ["IDLE"] * (num_beds + 1)
    bed_timer = [0] * (num_beds + 1)
    bed_patient = [-1] * (num_beds + 1)
    bed_used = [0] * (num_beds + 1)

    records = [[0, 0, 0, 0, 0, 0] for _ in range(total)]

    while done_recovery < total:
        if clock > 1440:
            if strict:
                raise ValueError("Simulation exceeded 24:00")
            return None

        for r in range(1, num_rooms + 1):
            if room_state[r] == "PREP" and room_timer[r] == clock:
                room_state[r] = "IDLE"

        for b in range(1, num_beds + 1):
            if bed_state[b] == "RECOVERY" and bed_timer[b] == clock:
                p = bed_patient[b]
                records[p][5] = clock
                last_rec_end = clock
                done_recovery += 1
                if bed_prep == 0:
                    bed_state[b] = "IDLE"
                else:
                    bed_state[b] = "PREP"
                    bed_timer[b] = clock + bed_prep

        for b in range(1, num_beds + 1):
            if bed_state[b] == "PREP" and bed_timer[b] == clock:
                bed_state[b] = "IDLE"

        for r in range(1, num_rooms + 1):
            if room_state[r] == "SURGERY" and room_timer[r] == clock:
                p = room_patient[r]
                records[p][2] = clock
                if room_prep == 0:
                    room_state[r] = "IDLE"
                else:
                    room_state[r] = "PREP"
                    room_timer[r] = clock + room_prep
                chosen_bed = 0
                for b in range(1, num_beds + 1):
                    if bed_state[b] == "IDLE":
                        chosen_bed = b
                        break
                if chosen_bed == 0:
                    if strict:
                        raise ValueError("No prepared recovery bed available")
                    return None
                records[p][3] = chosen_bed
                bed_patient[chosen_bed] = p
                if transport == 0:
                    records[p][4] = clock
                    bed_state[chosen_bed] = "RECOVERY"
                    bed_timer[chosen_bed] = clock + patients[p][2]
                    bed_used[chosen_bed] += patients[p][2]
                else:
                    bed_state[chosen_bed] = "TRANSIT"
                    bed_timer[chosen_bed] = clock + transport

        for b in range(1, num_beds + 1):
            if bed_state[b] == "TRANSIT" and bed_timer[b] == clock:
                p = bed_patient[b]
                records[p][4] = clock
                bed_state[b] = "RECOVERY"
                bed_timer[b] = clock + patients[p][2]
                bed_used[b] += patients[p][2]

        for r in range(1, num_rooms + 1):
            if roster_head < total and room_state[r] == "IDLE":
                p = roster_head
                roster_head += 1
                records[p][0] = r
                records[p][1] = clock
                room_state[r] = "SURGERY"
                room_patient[r] = p
                room_timer[r] = clock + patients[p][1]
                room_used[r] += patients[p][1]

        if done_recovery == total:
            break
        clock += 1

    if last_rec_end > 1440:
        if strict:
            raise ValueError("Recovery end exceeded 24:00")
        return None

    return format_run(num_rooms, num_beds, start_hour, patients, records, room_used, bed_used, last_rec_end)


def heap_event_oracle(run):
    num_rooms, num_beds, start_hour, transport, room_prep, bed_prep, patients = run
    total = len(patients)
    start_min = start_hour * 60
    events = []
    free_rooms = list(range(1, num_rooms + 1))
    heapq.heapify(free_rooms)
    free_beds = list(range(1, num_beds + 1))
    heapq.heapify(free_beds)

    room_used = [0] * (num_rooms + 1)
    bed_used = [0] * (num_beds + 1)
    records = [[0, 0, 0, 0, 0, 0] for _ in range(total)]
    waiting = list(range(total))
    wait_idx = 0
    last_rec_end = start_min

    EVENT_ROOM_READY = 0
    EVENT_BED_READY = 1
    EVENT_REC_END = 2
    EVENT_SURG_END = 3
    EVENT_ASSIGN_OR = 4

    heapq.heappush(events, (start_min, EVENT_ASSIGN_OR, 0, 0))

    while events:
        now, kind, aux1, aux2 = heapq.heappop(events)
        if kind == EVENT_ROOM_READY:
            heapq.heappush(free_rooms, aux1)
            heapq.heappush(events, (now, EVENT_ASSIGN_OR, 0, 0))
        elif kind == EVENT_BED_READY:
            heapq.heappush(free_beds, aux1)
        elif kind == EVENT_REC_END:
            bed_id, pat_id = aux1, aux2
            records[pat_id][5] = now
            if now > last_rec_end:
                last_rec_end = now
            heapq.heappush(events, (now + bed_prep, EVENT_BED_READY, bed_id, 0))
        elif kind == EVENT_SURG_END:
            room_id, pat_id = aux1, aux2
            records[pat_id][2] = now
            heapq.heappush(events, (now + room_prep, EVENT_ROOM_READY, room_id, 0))
            bed_id = heapq.heappop(free_beds)
            records[pat_id][3] = bed_id
            r_beg = now + transport
            r_end = r_beg + patients[pat_id][2]
            records[pat_id][4] = r_beg
            bed_used[bed_id] += patients[pat_id][2]
            heapq.heappush(events, (r_end, EVENT_REC_END, bed_id, pat_id))
        elif kind == EVENT_ASSIGN_OR:
            while wait_idx < total and free_rooms:
                room_id = heapq.heappop(free_rooms)
                pat_id = waiting[wait_idx]
                wait_idx += 1
                records[pat_id][0] = room_id
                records[pat_id][1] = now
                s_dur = patients[pat_id][1]
                room_used[room_id] += s_dur
                heapq.heappush(events, (now + s_dur, EVENT_SURG_END, room_id, pat_id))

    return format_run(num_rooms, num_beds, start_hour, patients, records, room_used, bed_used, last_rec_end)


def oracle(text):
    return "".join(tick_simulate_run(run) for run in parse_runs(text))


def serialize_runs(runs):
    blocks = []
    for num_rooms, num_beds, start_hour, transport, room_prep, bed_prep, patients in runs:
        lines = [f"{num_rooms} {num_beds} {start_hour:02d} {transport} {room_prep} {bed_prep} {len(patients)}"]
        for name, surg_min, rec_min in patients:
            lines.append(name)
            lines.append(f"{surg_min} {rec_min}")
        blocks.append("\n".join(lines) + "\n")
    return "\n".join(blocks)


def write_case(case_name, runs):
    in_text = serialize_runs(runs)
    out_text = "".join(tick_simulate_run(run) for run in runs)
    (ROOT / "in" / f"{case_name}.txt").write_text(in_text)
    (ROOT / "out" / f"{case_name}.out").write_text(out_text)


sample_runs = parse_runs(SAMPLE_IN)
assert len(sample_runs) == 1
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert heap_event_oracle(sample_runs[0]) == SAMPLE_OUT

edge_runs = [
    (1, 1, 0, 0, 0, 0, [("A", 1, 1)]),
    (1, 1, 23, 5, 10, 10, [("Midnight", 25, 30)]),
    (4, 6, 8, 5, 15, 10, [
        ("Alpha", 40, 60),
        ("Beta", 20, 50),
        ("Gamma", 50, 70),
        ("Delta", 20, 50),
        ("Echo", 25, 40),
        ("Foxtrot", 25, 40),
    ]),
    (3, 6, 7, 10, 5, 15, [
        ("One", 30, 40),
        ("Two", 30, 40),
        ("Three", 30, 40),
        ("Four", 50, 20),
        ("Five", 51, 20),
        ("Six", 55, 20),
    ]),
    (2, 4, 6, 5, 10, 10, [
        ("TiePrepA", 20, 15),
        ("TiePrepB", 20, 16),
        ("NextOne", 20, 30),
        ("NextTwo", 21, 30),
    ]),
    (2, 4, 1, 0, 0, 0, [
        ("HalfEven", 1, 799),
        ("Quarter", 3, 100),
    ]),
]

for edge_run in edge_runs:
    assert tick_simulate_run(edge_run) == heap_event_oracle(edge_run)


def make_random_name(rng):
    length = rng.randint(1, 8)
    first = chr(ord("A") + rng.randint(0, 25))
    rest = "".join(chr(ord("a") + rng.randint(0, 25)) for _ in range(length - 1))
    return first + rest


def sample_valid_run(rng, min_patients=1, max_patients=100, fixed_shape=None):
    while True:
        if fixed_shape is not None:
            num_rooms, num_beds, num_patients = fixed_shape
        else:
            num_rooms = rng.randint(1, 10)
            num_beds = rng.randint(max(2, num_rooms), 30)
            num_patients = rng.randint(min_patients, max_patients)
        start_hour = rng.randint(0, 10)
        transport = rng.randint(0, 15)
        room_prep = rng.randint(0, 20)
        bed_prep = rng.randint(0, 20)
        waves = max(1, (num_patients + num_rooms - 1) // num_rooms)
        budget = max(10, (1380 - start_hour * 60 - transport) // (waves + 1))
        max_surg = max(5, min(90, budget - room_prep))
        bed_ratio = max(1, num_beds // num_rooms)
        max_rec = max(5, min(140, max_surg * bed_ratio - transport - bed_prep + 10))
        patients = [
            (make_random_name(rng), rng.randint(1, max_surg), rng.randint(1, max_rec))
            for _ in range(num_patients)
        ]
        candidate = (num_rooms, num_beds, start_hour, transport, room_prep, bed_prep, patients)
        if tick_simulate_run(candidate, strict=False) is not None:
            return candidate


def build():
    (ROOT / "in").mkdir(exist_ok=True)
    (ROOT / "out").mkdir(exist_ok=True)

    (ROOT / "in" / "1_sample.txt").write_text(SAMPLE_IN)
    (ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUT)

    write_case("2_edges", edge_runs)

    rng = random.Random(20261129)
    wide_runs = [
        sample_valid_run(rng, fixed_shape=(10, 30, 100)) for _ in range(6)
    ] + [
        sample_valid_run(rng, fixed_shape=(1, 30, 100)),
        sample_valid_run(rng, fixed_shape=(10, 30, 1)),
    ]
    for wide_run in wide_runs[:2]:
        assert tick_simulate_run(wide_run) == heap_event_oracle(wide_run)
    write_case("3_wide", wide_runs)

    random_runs = [sample_valid_run(rng, 5, 100) for _ in range(40)]
    for rnd_run in random_runs[:10]:
        assert tick_simulate_run(rnd_run) == heap_event_oracle(rnd_run)
    write_case("4_random", random_runs)

    io_runs = [sample_valid_run(rng, fixed_shape=(10, 30, 100)) for _ in range(300)]
    write_case("5_io", io_runs)


if __name__ == "__main__":
    build()
