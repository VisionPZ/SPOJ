import datetime, os, random


def oracle(time_text):
    hour_str, minute_str = time_text.split(":")
    current = datetime.datetime(2026, 12, 31, int(hour_str), int(minute_str))
    midnight = datetime.datetime(2027, 1, 1, 0, 0)
    return int((midnight - current).total_seconds()) // 60


assert oracle("23:45") == 15
assert oracle("21:30") == 150
assert oracle("00:01") == 1439
assert oracle("23:59") == 1


def write(name, times):
    with open(f"in/{name}.txt", "w") as f:
        f.write("".join(f"{t}\n" for t in times) + "00:00\n")
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(f"{oracle(t)}\n" for t in times))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", ["23:45", "21:30", "00:01"])

write("2_edges", ["00:01", "00:59", "01:00", "12:00", "23:00", "23:59"])

all_minutes = [f"{h:02d}:{m:02d}" for h in range(24) for m in range(60) if h > 0 or m > 0]
write("3_wide", all_minutes)

rng = random.Random(20261128)
rnd = [rng.choice(all_minutes) for _ in range(1000)]
write("4_random", rnd)

io_cases = [all_minutes[i % len(all_minutes)] for i in range(40000)]
write("5_io", io_cases)

print("generated", len(rnd), "random times")
