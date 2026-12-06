import os
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

SAMPLE_IN = """1
9 4
1
1
1
3
2
2
1
3
1
"""

SAMPLE_OUT = """5
"""

def oracle(n, k, arr):
    inf = 10**9
    low = min(0, sum(a for a in arr if a < 0))
    high = sum(abs(a) for a in arr)
    while low < high:
        mid = (low + high) // 2
        pref = [0] * (n + 1)
        for i in range(n):
            pref[i + 1] = pref[i] + arr[i]
        dp_min = [inf] * (n + 1)
        dp_max = [-inf] * (n + 1)
        dp_min[0] = 0
        dp_max[0] = 0
        for i in range(1, n + 1):
            for j in range(i):
                if pref[i] - pref[j] <= mid:
                    if dp_min[j] + 1 < dp_min[i]:
                        dp_min[i] = dp_min[j] + 1
                    if dp_max[j] + 1 > dp_max[i]:
                        dp_max[i] = dp_max[j] + 1
        if dp_min[n] <= k <= dp_max[n]:
            high = mid
        else:
            low = mid + 1
    return low


def write_case(name, cases, answers):
    lines = []
    for (n, k, arr) in cases:
        lines.append(f"{n} {k}\n")
        for v in arr:
            lines.append(f"{v}\n")
    inp = f"{len(cases)}\n" + "".join(lines)
    with open(f"in/{name}.txt", "w") as fh:
        fh.write(inp)
    with open(f"out/{name}.out", "w") as fh:
        fh.write("".join(str(a) + "\n" for a in answers))


with open("in/1_sample.txt", "w") as fh:
    fh.write(SAMPLE_IN)
with open("out/1_sample.out", "w") as fh:
    fh.write(SAMPLE_OUT)

assert oracle(9, 4, [1, 1, 1, 3, 2, 2, 1, 3, 1]) == 5
assert oracle(4, 2, [5, 5, 5, 5]) == 10
assert oracle(4, 4, [-3, -5, 2, 1]) == 2
assert oracle(3, 1, [10, 20, 30]) == 60
assert oracle(3, 3, [10, 20, 30]) == 30

rng = random.Random(42)

edge_cases = []
edge_cases.append((1, 1, [-5]))
edge_cases.append((5, 3, [3, 3, 3, 3, 3]))
edge_cases.append((5, 2, [-1, -2, -3, -4, -5]))
edge_cases.append((5, 1, [1, 2, 3, 4, 5]))
edge_cases.append((5, 5, [1, 2, 3, 4, 5]))
edge_cases.append((6, 3, [5, -5, 5, -5, 5, -5]))
edge_cases.append((4, 2, [0, 0, 0, 0]))
edge_cases.append((4, 2, [30000, -30000, 30000, -30000]))

write_case("2_edges", edge_cases,
           [oracle(n, k, a) for n, k, a in edge_cases])

wide_cases = []
n_good = 200
wide_cases.append((n_good, n_good, [rng.randint(-100, 100) for _ in range(n_good)]))
wide_cases.append((n_good, 1, [rng.randint(-100, 100) for _ in range(n_good)]))
wide_cases.append((n_good, n_good // 2, [rng.randint(-100, 100) for _ in range(n_good)]))
wide_cases.append((n_good, 5, [rng.randint(1, 100) for _ in range(n_good)]))
wide_cases.append((n_good, 10, [rng.randint(-100, -1) for _ in range(n_good)]))

write_case("3_wide", wide_cases,
           [oracle(n, k, a) for n, k, a in wide_cases])

random_cases = []
for _ in range(20):
    n = rng.randint(5, 50)
    k = rng.randint(1, n)
    arr = [rng.randint(-30000, 30000) for _ in range(n)]
    random_cases.append((n, k, arr))
write_case("4_random", random_cases,
           [oracle(n, k, a) for n, k, a in random_cases])

io_cases = []
for _ in range(4):
    n = 1000
    k = rng.randint(1, n)
    arr = [rng.randint(-30000, 30000) for _ in range(n)]
    io_cases.append((n, k, arr))
write_case("5_io", io_cases,
           [oracle(n, k, a) for n, k, a in io_cases])