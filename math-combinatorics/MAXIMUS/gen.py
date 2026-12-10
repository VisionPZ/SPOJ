#!/usr/bin/env python3
import os
import random
import math

def compute_f(max_n):
    is_prime = bytearray(b'\x01') * (max_n + 1)
    if max_n >= 2:
        is_prime[2] = 1
    is_prime[0] = 0
    is_prime[1] = 0
    limit = int(math.isqrt(max_n))
    for i in range(2, limit + 1):
        if is_prime[i]:
            step = i
            start = i * i
            for j in range(start, max_n + 1, step):
                is_prime[j] = 0
    is_prime[1] = 1
    f = [0] * (max_n + 1)
    f[1] = 2
    plateau = 7
    for n in range(2, max_n + 1):
        if n == 2:
            c = 3
        elif n % 2 == 1 and not is_prime[n]:
            c = 2 * f[n - 2] + 3
        elif n >= 3 and n % 2 == 0 and not is_prime[n - 1] and (n - 1) % 2 == 1:
            c = 2 * f[n - 2] + 3
            plateau = c
        else:
            c = plateau
        f[n] = 2 * f[n - 1] + c
    return f

def solve_brute(n):
    from collections import deque
    start = ((1 << n) - 1, 0, 0)
    goal = (0, 0, (1 << n) - 1)
    q = deque()
    q.append((start, 0))
    visited = {start}
    prime_flags = [False] * (n + 1)
    prime_flags[1] = True
    for i in range(2, n + 1):
        ip = True
        for j in range(2, int(math.isqrt(i)) + 1):
            if i % j == 0:
                ip = False
                break
        prime_flags[i] = ip
    while q:
        state, dist = q.popleft()
        c0, c1, c2 = state
        sets = [c0, c1, c2]
        for idx in range(3):
            if not sets[idx]:
                continue
            max_army = sets[idx].bit_length()
            if prime_flags[max_army]:
                target_idx = (idx + 1) % 3
            else:
                target_idx = (idx + 2) % 3
            target = sets[target_idx]
            if target.bit_length() > max_army:
                continue
            new_sets = list(sets)
            new_sets[idx] = sets[idx] & ~(1 << (max_army - 1))
            new_sets[target_idx] = sets[target_idx] | (1 << (max_army - 1))
            new_state = tuple(new_sets)
            if new_state == goal:
                return dist + 1
            if new_state not in visited:
                visited.add(new_state)
                q.append((new_state, dist + 1))
    return None

def oracle(text):
    tokens = text.split()
    numbers = [int(x) for x in tokens]
    max_n = max(n for n in numbers if n > 0)
    f = compute_f(max_n)
    answer_list = []
    for n in numbers:
        if n == 0:
            continue
        answer_list.append(str(f[n]))
    return '\n'.join(answer_list) + '\n'

def write_test(name, cases):
    input_text = '\n'.join(str(c) for c in cases) + '\n0\n'
    with open('in/' + name + '.txt', 'w') as f:
        f.write(input_text)
    with open('out/' + name + '.out', 'w') as f:
        f.write(oracle(input_text))

assert oracle('1\n') == '2\n'
assert oracle('1\n2\n') == '2\n7\n'
assert oracle('1\n2\n3\n4\n') == '2\n7\n21\n49\n'
assert oracle('100\n') == '1299510268586153115889930564780511199231\n'
for n in range(1, 11):
    fast = compute_f(n)[n]
    expected = solve_brute(n)
    assert fast == expected, f'FAIL n={n}: fast={fast} bfs={expected}'

os.makedirs('in', exist_ok=True)
os.makedirs('out', exist_ok=True)

write_test('1_sample', [1, 2, 3, 4, 100])
write_test('2_edges', [1, 2, 3, 4, 5, 6, 7, 8, 4999, 5000, 1])
write_test('3_wide', [1, 5000])
rng = random.Random(20261201)
write_test('4_random', [rng.randint(1, 5000) for _ in range(30)])
write_test('5_io', [rng.randint(1, 5000) for _ in range(101)])