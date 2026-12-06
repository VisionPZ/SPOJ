#!/usr/bin/env python3
import os, math, random, sys

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

EPS = 1e-9

def sliding_max(points, tx, ty, r2):
    within = [(px, py) for px, py in points if (px-tx)**2 + (py-ty)**2 <= r2 + EPS]
    n = len(within)
    if n == 0:
        return 0
    angles = sorted([math.atan2(py-ty, px-tx) for px, py in within])
    doubled = angles + [a + 2.0 * math.pi for a in angles]
    best = 0
    right = 0
    for left in range(n):
        while right < len(doubled) and doubled[right] - doubled[left] <= math.pi + EPS:
            right += 1
        best = max(best, right - left)
    return best

def write_case(name, tx, ty, r, points):
    r2 = r * r
    ans = sliding_max(points, tx, ty, r2)
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{tx} {ty} {r}\n{len(points)}\n")
        for px, py in points:
            f.write(f"{px} {py}\n")
        f.write("0 0 -1.0\n")
    with open(f"out/{name}.out", "w") as f:
        f.write(f"{ans}\n")

tx, ty, r = 25, 25, 3.5
pts = [(25,28), (23,27), (27,27), (24,23), (26,23), (24,29), (26,29)]
ans = sliding_max(pts, tx, ty, r*r)
with open("in/1_sample.txt", "w") as f:
    f.write(f"{tx} {ty} {r}\n{len(pts)}\n")
    for px, py in pts:
        f.write(f"{px} {py}\n")
    tx2, ty2, r2 = 350, 200, 2.0
    pts2 = [(350,202), (350,199), (350,198), (348,200), (352,200)]
    ans2 = sliding_max(pts2, tx2, ty2, r2*r2)
    f.write(f"{tx2} {ty2} {r2}\n{len(pts2)}\n")
    for px, py in pts2:
        f.write(f"{px} {py}\n")
    tx3, ty3, r3 = 995, 995, 10.0
    pts3 = [(1000,1000), (999,998), (990,992), (1000,999)]
    ans3 = sliding_max(pts3, tx3, ty3, r3*r3)
    f.write(f"{tx3} {ty3} {r3}\n{len(pts3)}\n")
    for px, py in pts3:
        f.write(f"{px} {py}\n")
    f.write("100 100 -2.5\n")
with open("out/1_sample.out", "w") as f:
    f.write(f"{ans}\n{ans2}\n{ans3}\n")

write_case("2_edges_on_boundary", 10, 10, 5.0, [(10, 15)])
write_case("2_edges_collinear", 0, 0, 10.0, [(0, 3), (0, -5), (0, 8), (0, -2)])
write_case("2_edges_cluster", 0, 0, 10.0, [(3, 1), (4, 2), (5, 1), (4, -1)])
write_case("2_edges_opposite", 0, 0, 10.0, [(10, 0), (-10, 0), (0, 10)])
write_case("2_edges_outside", 0, 0, 1.0, [(10, 10), (20, 20)])

random.seed(42)
tx, ty, r = 500, 500, 350.0
pts = set()
while len(pts) < 150:
    px = random.randint(0, 1000)
    py = random.randint(0, 1000)
    dist_sq = (px-tx)**2 + (py-ty)**2
    if (px, py) != (tx, ty) and dist_sq <= r*r:
        pts.add((px, py))
pts_list = list(pts)[:150]
write_case("3_wide", tx, ty, float(r), pts_list)

for idx in range(3):
    tx = random.randint(100, 900)
    ty = random.randint(100, 900)
    r = random.uniform(20.0, 200.0)
    pts_set = set()
    attempts = 0
    while len(pts_set) < 100 and attempts < 5000:
        px = random.randint(0, 1000)
        py = random.randint(0, 1000)
        dist_sq = (px-tx)**2 + (py-ty)**2
        if (px, py) != (tx, ty) and dist_sq <= r*r:
            pts_set.add((px, py))
        attempts += 1
    pts_list = list(pts_set)
    write_case(f"4_random_{idx+1}", tx, ty, r, pts_list)

tx, ty, r = 500, 500, 350.0
random.seed(123)
pts_set = set()
while len(pts_set) < 150:
    px = random.randint(0, 1000)
    py = random.randint(0, 1000)
    dist_sq = (px-tx)**2 + (py-ty)**2
    if (px, py) != (tx, ty) and dist_sq <= r*r:
        pts_set.add((px, py))
pts_list = list(pts_set)[:150]
write_case("5_io", tx, ty, float(r), pts_list)