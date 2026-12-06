import os
import random


def count_excellent_oracle(contestants):
    n = len(contestants)
    count = 0
    for i in range(n):
        ai, bi, ci = contestants[i]
        excellent = True
        for j in range(n):
            if i == j:
                continue
            aj, bj, cj = contestants[j]
            if aj < ai and bj < bi and cj < ci:
                excellent = False
                break
        if excellent:
            count += 1
    return count


def count_excellent_bit(contestants):
    sorted_by_a = sorted(contestants, key=lambda x: x[0])
    n = len(contestants)
    bit = [10**9] * (n + 2)

    def update(pos, val):
        idx = pos
        while idx <= n:
            if val < bit[idx]:
                bit[idx] = val
            idx += idx & -idx

    def query(pos):
        idx = pos
        res = 10**9
        while idx > 0:
            if bit[idx] < res:
                res = bit[idx]
            idx -= idx & -idx
        return res

    excellent = 0
    for a, b, c in sorted_by_a:
        min_c = query(b)
        if c < min_c:
            excellent += 1
        update(b, c)
    return excellent


for trial in range(50):
    rng = random.Random(20261201 + trial)
    n = rng.randint(1, 100)
    a_vals = rng.sample(range(1, n + 1), n)
    b_vals = rng.sample(range(1, n + 1), n)
    c_vals = rng.sample(range(1, n + 1), n)
    contestants = list(zip(a_vals, b_vals, c_vals))
    assert count_excellent_oracle(contestants) == count_excellent_bit(contestants)

assert count_excellent_bit([(1, 2, 3), (2, 3, 1), (3, 1, 2)]) == 3
assert count_excellent_bit([(1, 1, 1)]) == 1
assert count_excellent_bit([(1, 1, 2), (2, 2, 1)]) == 2
assert count_excellent_bit([(1, 3, 1), (2, 1, 2), (3, 2, 3)]) == 2
assert count_excellent_bit([(2, 2, 2), (1, 1, 1)]) == 1


def gen_permutation(rng, n):
    return rng.sample(range(1, n + 1), n)


def gen_contestants_from_seed(n, seed):
    rng = random.Random(seed)
    a = gen_permutation(rng, n)
    b = gen_permutation(rng, n)
    c = gen_permutation(rng, n)
    return list(zip(a, b, c))


def emit(name, case_list):
    in_lines = []
    out_lines = []
    in_lines.append(str(len(case_list)))
    for contestants in case_list:
        in_lines.append(str(len(contestants)))
        for a, b, c in contestants:
            in_lines.append(f"{a} {b} {c}")
        out_lines.append(str(count_excellent_bit(contestants)))
    with open(os.path.join("in", f"{name}.txt"), "w", encoding="utf-8") as fin:
        fin.write("\n".join(in_lines) + "\n")
    with open(os.path.join("out", f"{name}.out"), "w", encoding="utf-8") as fout:
        fout.write("\n".join(out_lines) + "\n")


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)
    rng = random.Random(20261201)

    emit("1_sample", [[(1, 2, 3), (2, 3, 1), (3, 1, 2)]])

    edges = [
        [(1, 1, 1)],
        [(1, 2, 3), (2, 1, 1)],
        [(1, 1, 2), (2, 2, 1)],
        [(1, 3, 2), (2, 1, 3), (3, 2, 1)],
        [(3, 2, 1), (2, 1, 3), (1, 3, 2)],
        [(1, 2, 3), (2, 3, 1), (3, 1, 2)],
    ]
    emit("2_edges", edges)

    rand_cases = [gen_contestants_from_seed(10000, 20260301 + i) for i in range(4)]
    emit("3_wide", rand_cases)

    io_cases = [gen_contestants_from_seed(100000, 20261210 + i) for i in range(3)]
    emit("4_random", io_cases)

    emit("5_io", [gen_contestants_from_seed(100000, 20261220)])


if __name__ == "__main__":
    main()