#!/usr/bin/env python3
import os
import random
import sys

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def bomb_index_ref(s):
    n = len(s)
    res = []
    i = 0
    while i + 1 < n:
        if s[i] == '0':
            res.append('0')
            res.append(s[i+1:])
            return ''.join(res)
        if s[i:i+2] == '11':
            res.append('1')
            for j in range(i+1, n):
                res.append('1' if s[j] == '0' else '0')
            return ''.join(res)
        res.append('1')
        res.append('1')
        i += 2
    if i < n:
        res.append(s[i])
    return ''.join(res)

def bomb_order_bruteforce(N):
    ships = list(range(1 << N))
    order = []
    def strat(lo, hi):
        size = hi - lo
        if size <= 2:
            for i in range(lo, hi):
                order.append(i)
            return
        mid = lo + size // 2
        qtr = size // 4
        for i in range(lo, mid):
            order.append(i)
        for i in range(hi - 1, hi - qtr - 1, -1):
            order.append(i)
        strat(mid, hi - qtr)
    strat(0, len(ships))
    return order

def make_binary(x, N):
    return format(x, '0{}b'.format(N))

def random_binary_string(N):
    return ''.join(random.choice('01') for _ in range(N))

def verify_small():
    for N in range(1, 11):
        order = bomb_order_bruteforce(N)
        ship_to_bomb = [0] * len(order)
        for bomb_idx, ship in enumerate(order):
            ship_to_bomb[ship] = bomb_idx
        for ship in range(1 << N):
            s = make_binary(ship, N)
            expected_bomb = make_binary(ship_to_bomb[ship], N)
            actual_bomb = bomb_index_ref(s)
            if expected_bomb != actual_bomb:
                print("MISMATCH N={} ship={} expected={} got={}".format(
                    N, s, expected_bomb, actual_bomb))
                return False
    return True

if not verify_small():
    print("VERIFICATION FAILED")
    sys.exit(1)
print("Verification passed for N=1..8")

random.seed(42)
test_cases = []

test_cases.append(("1_sample", 3, ["000", "001", "010", "011", "111", "110", "100", "101"]))

tc_edges = []
for N in [1]:
    for ship in range(1 << N):
        tc_edges.append(make_binary(ship, N))
test_cases.append(("2_edges_n1", N, tc_edges))

tc_edges2 = []
for ship in range(1 << 2):
    tc_edges2.append(make_binary(ship, 2))
test_cases.append(("2_edges_n2", 2, tc_edges2))

tc_single = []
for N in [1, 2, 3, 5]:
    ships = [0, (1 << N) - 1, 1 << (N - 1)]
    if N >= 2:
        ships.append((1 << (N - 1)) + (1 << (N - 2)) - 1)
    for ship in ships:
        if ship < (1 << N):
            tc_single.append(make_binary(ship, N))
test_cases.append(("2_edge_singles", 0, tc_single))

for N in [1, 2, 3, 4]:
    tc_wide = [make_binary(s, N) for s in range(1 << N)]
    test_cases.append(("3_wide_n{}".format(N), N, tc_wide))

tc_random = []
for _ in range(30):
    N = random.randint(1, 100)
    tc_random.append(random_binary_string(N))
test_cases.append(("4_random", 0, tc_random))

tc_io = []
for _ in range(50):
    N = 30000
    tc_io.append(random_binary_string(N))
test_cases.append(("5_io", 30000, tc_io))

for name, N, cases in test_cases:
    in_path = "in/{}.txt".format(name)
    out_path = "out/{}.out".format(name)
    with open(in_path, "w") as f:
        if name.startswith("1_sample") or N > 0:
            f.write("{}\n".format(len(cases)))
        else:
            f.write("{}\n".format(len(cases)))
        for c in cases:
            f.write("{}\n".format(c))
    with open(out_path, "w") as f:
        out_lines = []
        for c in cases:
            out_lines.append(bomb_index_ref(c))
        f.write("\n".join(out_lines))

print("Generated {} test files".format(len(test_cases)))