#!/usr/bin/env python3
import os, random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

case_idx = 1

def next_case():
    global case_idx
    case_idx += 1
    return case_idx - 1

def solve_kadane3d(a, x, y, z):
    best = -10**18
    ans = (0,0,0,0,0,0)
    for x1 in range(x):
        temp = [[0]*z for _ in range(y)]
        for x2 in range(x1, x):
            for j in range(y):
                for k in range(z):
                    temp[j][k] += a[x2][j][k]
            for y1 in range(y):
                col = [0]*z
                for y2 in range(y1, y):
                    cur = 0
                    start = 0
                    for k in range(z):
                        col[k] += temp[y2][k]
                        cur += col[k]
                        if cur > best:
                            best = cur
                            ans = (x1+1, y1+1, start+1, x2+1, y2+1, k+1)
                        if cur < 0:
                            cur = 0
                            start = k + 1
    return best, ans

def write_case(name, x, y, z, a):
    n = next_case()
    best, (x1,y1,z1,x2,y2,z2) = solve_kadane3d(a, x, y, z)
    lines = ["1", f"{x} {y} {z}"]
    for i in range(x):
        for j in range(y):
            lines.append(' '.join(str(a[i][j][k]) for k in range(z)))
    inp = '\n'.join(lines) + '\n'
    with open(f"in/{n}_{name}.txt", "w") as f:
        f.write(inp)
    out = f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    with open(f"out/{n}_{name}.out", "w") as f:
        f.write(out)
    print(f"{n}_{name}: max={best}")
    return best

x=y=z=5
data = [
    [1,1,1,1,1, 1,1,1,1,1, 1,1,1,1,1, 1,1,1,1,1, 1,1,1,1,1],
    [-1,-1,-10,-1,-1, -1,-1,-10,-1,-1, -1,-1,-10,-1,-1, -1,-1,-10,-1,-1, -1,-1,-10,-1,-1],
    [20,2,2,2,20, 20,2,2,2,20, 20,2,2,2,20, 20,2,2,2,20, 20,2,2,2,20],
    [5,5,5,5,5, 5,5,5,5,5, 1,1,1,1,1, 1,1,1,1,1, 1,1,1,1,1],
    [-10,10,-10,10,-10, -10,10,-10,10,-10, -10,10,-10,10,-10, -10,10,-10,10,-10, -10,10,-10,10,-10],
]
a = [[[data[i][j*z + k] for k in range(z)] for j in range(y)] for i in range(x)]
best = write_case("sample", x, y, z, a)
assert best == 295, f"got {best} expected 295"

x=y=z=5
a = [[[10 for _ in range(z)] for _ in range(y)] for _ in range(x)]
write_case("edges_allpos", x, y, z, a)

a = [[[-5 for _ in range(z)] for _ in range(y)] for _ in range(x)]
write_case("edges_allneg", x, y, z, a)

a = [[[0 for _ in range(z)] for _ in range(y)] for _ in range(x)]
write_case("edges_zeros", x, y, z, a)

a = [[[-100 for _ in range(z)] for _ in range(y)] for _ in range(x)]
for i in range(2, 4):
    for j in range(2, 4):
        for k in range(2, 4):
            a[i][j][k] = 50
write_case("edges_block", x, y, z, a)

x=y=z=5
a = [[[(1 if (i+j+k) % 2 == 0 else -1) for k in range(z)] for j in range(y)] for i in range(x)]
write_case("edges_alternating", x, y, z, a)

x=y=z=50
a = [[[-1 for _ in range(z)] for _ in range(y)] for _ in range(x)]
for i in range(x//4, 3*x//4):
    for j in range(y//4, 3*y//4):
        for k in range(z//4, 3*z//4):
            a[i][j][k] = 10
write_case("wide_large", x, y, z, a)

rng = random.Random(42)
for sz in [5, 10]:
    x=y=z=sz
    a = [[[rng.randint(-100, 100) for _ in range(z)] for _ in range(y)] for _ in range(x)]
    write_case(f"random{sz}", x, y, z, a)

x=y=z=50
a = [[[rng.randint(-10000, 10000) for _ in range(z)] for _ in range(y)] for _ in range(x)]
write_case("io", x, y, z, a)