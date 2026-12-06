#!/usr/bin/env python3
import os, random, heapq

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def solve_one(n, k, p, seq):
    next_pos = [p + 1] * (n + 1)
    next_use = [0] * (p + 2)
    for i in range(p, 0, -1):
        car = seq[i - 1]
        next_use[i] = next_pos[car]
        next_pos[car] = i
    next_use[p + 1] = p + 1
    on_floor = [False] * (n + 1)
    floor_count = 0
    fetches = 0
    heap = []
    for i in range(1, p + 1):
        car = seq[i - 1]
        if on_floor[car]:
            heapq.heappush(heap, (-next_use[i], car))
            continue
        fetches += 1
        if floor_count == k:
            while True:
                _, evict = heapq.heappop(heap)
                if on_floor[evict]:
                    on_floor[evict] = False
                    break
        else:
            floor_count += 1
        on_floor[car] = True
        heapq.heappush(heap, (-next_use[i], car))
    return fetches

seq = [1, 2, 3, 1, 3, 1, 2]
ans = solve_one(3, 2, 7, seq)
with open("in/1_sample.txt", "w") as f:
    f.write("1\n3 2 7\n" + "\n".join(str(x) for x in seq) + "\n")
with open("out/1_sample.out", "w") as f:
    f.write(f"{ans}\n")

seq = list(range(1, 11))
ans = solve_one(10, 1, 10, seq)
with open("in/2_edges.txt", "w") as f:
    f.write("1\n10 1 10\n" + "\n".join(str(x) for x in seq) + "\n")
with open("out/2_edges.out", "w") as f:
    f.write(f"{ans}\n")

seq = [3] * 10
ans = solve_one(5, 2, 10, seq)
with open("in/2_edges_2.txt", "w") as f:
    f.write("1\n5 2 10\n" + "\n".join(str(x) for x in seq) + "\n")
with open("out/2_edges_2.out", "w") as f:
    f.write(f"{ans}\n")

seq = [5, 3, 1, 4, 2, 6, 8, 7, 9, 10]
ans = solve_one(10, 2, 10, seq)
with open("in/2_edges_3.txt", "w") as f:
    f.write("1\n10 2 10\n" + "\n".join(str(x) for x in seq) + "\n")
with open("out/2_edges_3.out", "w") as f:
    f.write(f"{ans}\n")

seq = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
ans = solve_one(5, 2, 10, seq)
with open("in/2_edges_4.txt", "w") as f:
    f.write("1\n5 2 10\n" + "\n".join(str(x) for x in seq) + "\n")
with open("out/2_edges_4.out", "w") as f:
    f.write(f"{ans}\n")

random.seed(42)
n, k, p = 100000, 50000, 500000
seq = [random.randint(1, n) for _ in range(p)]
ans = solve_one(n, k, p, seq)
with open("in/3_wide.txt", "w") as f:
    f.write(f"1\n{n} {k} {p}\n" + "\n".join(str(x) for x in seq) + "\n")
with open("out/3_wide.out", "w") as f:
    f.write(f"{ans}\n")

random.seed(99)
n, k, p = 100000, 1, 500000
seq = [random.randint(1, n) for _ in range(p)]
ans = solve_one(n, k, p, seq)
with open("in/3_wide_2.txt", "w") as f:
    f.write(f"1\n{n} {k} {p}\n" + "\n".join(str(x) for x in seq) + "\n")
with open("out/3_wide_2.out", "w") as f:
    f.write(f"{ans}\n")

t = 3
random.seed(12345)
answers = []
lines = [str(t)]
for _ in range(t):
    n = random.randint(10, 1000)
    k = random.randint(1, n)
    p = random.randint(10, 5000)
    seq = [random.randint(1, n) for _ in range(p)]
    ans = solve_one(n, k, p, seq)
    answers.append(str(ans))
    lines.append(f"{n} {k} {p}")
    lines.extend(str(x) for x in seq)
with open("in/4_random.txt", "w") as f:
    f.write("\n".join(lines) + "\n")
with open("out/4_random.out", "w") as f:
    f.write("\n".join(answers) + "\n")

t = 16
random.seed(777)
answers = []
lines = [str(t)]
for _ in range(t):
    n = random.randint(1, 100)
    k = random.randint(1, n)
    p = random.randint(100, 1000)
    seq = [random.randint(1, n) for _ in range(p)]
    ans = solve_one(n, k, p, seq)
    answers.append(str(ans))
    lines.append(f"{n} {k} {p}")
    lines.extend(str(x) for x in seq)
with open("in/5_io.txt", "w") as f:
    f.write("\n".join(lines) + "\n")
with open("out/5_io.out", "w") as f:
    f.write("\n".join(answers) + "\n")