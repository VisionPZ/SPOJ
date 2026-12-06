#!/usr/bin/env python3
import random
import os

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def solve_one(angles_hundredths):
    sorted_angles = sorted(angles_hundredths)
    max_gap = 0
    for i in range(1, len(sorted_angles)):
        gap = sorted_angles[i] - sorted_angles[i - 1]
        if gap > max_gap:
            max_gap = gap
    wrap_gap = (sorted_angles[0] + 36000) - sorted_angles[-1]
    if wrap_gap > max_gap:
        max_gap = wrap_gap
    span = 36000 - max_gap
    return (span * 12 + 99) // 100

angles = [23100, 12300, 7500, 34000, 16500]
with open("in/1_sample.txt", "w") as f:
    f.write("1\n5\n")
    f.write("CasaLoma 231.0\n")
    f.write("OntarioParliament 123.0\n")
    f.write("SkyDome 75.0\n")
    f.write("RoyalYorkHotel 340.0\n")
    f.write("PearsonAirport 165.0\n")
with open("out/1_sample.out", "w") as f:
    f.write(f"{solve_one(angles)}\n")

with open("in/2_edges.txt", "w") as f:
    f.write("6\n")
    f.write("2\n")
    f.write("LandmarkA 180.0\n")
    f.write("LandmarkB 180.0\n")
    f.write("2\n")
    f.write("North 0.0\n")
    f.write("South 180.0\n")
    f.write("2\n")
    f.write("AlmostNorth 0.01\n")
    f.write("AlmostWest 359.99\n")
    f.write("3\n")
    f.write("Point0 0.0\n")
    f.write("Point120 120.0\n")
    f.write("Point240 240.0\n")
    f.write("2\n")
    f.write("NorthPole 0.0\n")
    f.write("EastPoint 90.0\n")
    f.write("2\n")
    f.write("LandmarkA 1.5\n")
    f.write("LandmarkB 358.5\n")

with open("out/2_edges.out", "w") as f:
    cases = [
        [18000, 18000],
        [0, 18000],
        [1, 35999],
        [0, 12000, 24000],
        [0, 9000],
        [150, 35850],
    ]
    for c in cases:
        f.write(f"{solve_one(c)}\n")

with open("in/3_wide.txt", "w") as f:
    f.write("2\n")
    f.write("1000\n")
    for i in range(1000):
        angle = 360.0 * i / 1000.0
        f.write(f"Landmark{i} {angle:.2f}\n")
    f.write("1000\n")
    for i in range(1000):
        angle = 360.0 * i / 1000.0
        f.write(f"Landmark{i} {angle:.2f}\n")

with open("out/3_wide.out", "w") as f:
    angles1 = [36000 * i // 1000 for i in range(1000)]
    f.write(f"{solve_one(angles1)}\n")
    f.write(f"{solve_one(angles1)}\n")

random.seed(42)
with open("in/4_random.txt", "w") as f:
    f.write("5\n")
    all_cases = []
    for _ in range(5):
        n = random.randint(2, 1000)
        f.write(f"{n}\n")
        chosen = random.sample(sorted(range(36000)), min(n, 36000))
        chosen.sort()
        angles_h = []
        for idx, val in enumerate(chosen):
            deg = val / 100.0
            f.write(f"Landmark{idx} {deg:.2f}\n")
            angles_h.append(val)
        all_cases.append(angles_h)

with open("out/4_random.out", "w") as f:
    for c in all_cases:
        f.write(f"{solve_one(c)}\n")

with open("in/5_io.txt", "w") as f:
    f.write("10\n")
    all_cases = []
    for _ in range(10):
        n = 1000
        f.write(f"{n}\n")
        chosen = random.sample(sorted(range(36000)), n)
        chosen.sort()
        angles_h = []
        for idx, val in enumerate(chosen):
            deg = val / 100.0
            f.write(f"Landmark{idx} {deg:.2f}\n")
            angles_h.append(val)
        all_cases.append(angles_h)

with open("out/5_io.out", "w") as f:
    for c in all_cases:
        f.write(f"{solve_one(c)}\n")