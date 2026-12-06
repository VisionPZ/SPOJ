import os
import random


def simulate_fenwick(n):
    bit = [0] * (n + 2)

    def update(idx, delta):
        while idx <= n:
            bit[idx] += delta
            idx += idx & -idx

    def prefix_sum(idx):
        total = 0
        while idx > 0:
            total += bit[idx]
            idx -= idx & -idx
        return total

    for i in range(1, n + 1):
        update(i, 1)

    result = [0] * (n + 1)
    remaining = n
    ahead = 1

    for card_value in range(1, n + 1):
        ahead = (ahead + card_value) % remaining
        if ahead == 0:
            ahead = remaining
        remaining -= 1

        lo, hi = 0, n
        while hi - lo > 1:
            mid = (lo + hi) >> 1
            if prefix_sum(mid) >= ahead:
                hi = mid
            else:
                lo = mid
        result[hi] = card_value
        update(hi, -1)

    return result[1:]


def brute_forward_small(n):
    deck = list(range(1, n + 1))
    dealt = []
    for step in range(1, n + 1):
        for _ in range(step):
            deck.append(deck.pop(0))
        dealt.append(deck.pop(0))
    return dealt


assert simulate_fenwick(4) == [2, 1, 4, 3]
assert simulate_fenwick(5) == [3, 1, 4, 5, 2]
assert simulate_fenwick(1) == [1]
assert simulate_fenwick(2) == [2, 1]

for n in range(1, 100):
    sim = simulate_fenwick(n)
    fwd = brute_forward_small(n)
    order = [0] * n
    for pos, val in enumerate(sim):
        order[val - 1] = pos + 1
    assert order == fwd, f"Mismatch at n={n}: {sim}"


def emit(name, cases):
    in_lines = [str(len(cases))]
    out_lines = []
    for n in cases:
        in_lines.append(str(n))
        permutation = simulate_fenwick(n)
        out_lines.append(" ".join(str(x) for x in permutation))
    with open(os.path.join("in", f"{name}.txt"), "w", encoding="utf-8") as fin:
        fin.write("\n".join(in_lines) + "\n")
    with open(os.path.join("out", f"{name}.out"), "w", encoding="utf-8") as fout:
        fout.write("\n".join(out_lines) + "\n")


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    emit("1_sample", [4, 5])

    edges = [1, 2, 3, 100, 19999, 20000]
    emit("2_edges", edges)

    emit("3_wide", [15000, 20000])

    rng = random.Random(20261202)
    rand_ns = [rng.randint(1, 20000) for _ in range(8)]
    emit("4_random", rand_ns)

    emit("5_io", [20000] * 5)


if __name__ == "__main__":
    main()