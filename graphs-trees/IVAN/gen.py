#!/usr/bin/env python3
import os
import random

def solve_dp(arr1, arr2):
    len1 = len(arr1)
    len2 = len(arr2)
    prefix1 = [0] * (len1 + 1)
    for i in range(1, len1 + 1):
        prefix1[i] = prefix1[i-1] + arr1[i-1]
    prefix2 = [0] * (len2 + 1)
    for j in range(1, len2 + 1):
        prefix2[j] = prefix2[j-1] + arr2[j-1]

    table = [[0] * (len2 + 1) for _ in range(len1 + 1)]
    for j in range(1, len2 + 1):
        table[1][j] = (arr1[0] - 1) * (prefix2[j] - j)
    for i in range(1, len1 + 1):
        table[i][1] = (arr2[0] - 1) * (prefix1[i] - i)

    col_best = [0] * (len2 + 1)
    for i in range(2, len1 + 1):
        b1i = arr1[i-1] - 1
        best_row = table[i-1][1] - b1i * (prefix2[1] - 1)
        for j in range(2, len2 + 1):
            b2j = arr2[j-1] - 1
            t1 = b1i * (prefix2[j] - j) + best_row

            if i == 2:
                col_best[j-1] = table[1][j-1] - b2j * (prefix1[1] - 1)
            else:
                col_best[j-1] = min(col_best[j-1],
                    table[i-1][j-1] - b2j * (prefix1[i-1] - (i-1)))
            t2 = b2j * (prefix1[i] - i) + col_best[j-1]

            table[i][j] = t1 if t1 < t2 else t2

            if j < len2:
                best_row = min(best_row,
                    table[i-1][j] - b1i * (prefix2[j] - j))
    return table[len1][len2]

def brute_force(arr1, arr2):
    len1 = len(arr1)
    len2 = len(arr2)
    prefix1 = [0] * (len1 + 1)
    for i in range(1, len1 + 1):
        prefix1[i] = prefix1[i-1] + arr1[i-1]
    prefix2 = [0] * (len2 + 1)
    for j in range(1, len2 + 1):
        prefix2[j] = prefix2[j-1] + arr2[j-1]
    INF = 10**30
    table = [[INF] * (len2 + 1) for _ in range(len1 + 1)]
    table[0][0] = 0
    for i in range(1, len1 + 1):
        for j in range(1, len2 + 1):
            best = INF
            for k in range(0, j):
                val = table[i-1][k] + (arr1[i-1] - 1) * (prefix2[j] - prefix2[k] - (j - k))
                if val < best:
                    best = val
            for k in range(0, i):
                val = table[k][j-1] + (prefix1[i] - prefix1[k] - (i - k)) * (arr2[j-1] - 1)
                if val < best:
                    best = val
            table[i][j] = best
    return table[len1][len2]

def oracle(text):
    lines = text.strip().split('\n')
    parts = lines[0].split()
    len1 = int(parts[0])
    len2 = int(parts[1])
    arr1 = [int(x) for x in lines[1].split()]
    arr2 = [int(x) for x in lines[2].split()]
    result = solve_dp(arr1, arr2)
    return str(result) + '\n'

assert solve_dp([1,2,3], [1,2]) == 2

for _ in range(50):
    n1 = random.randint(1, 6)
    n2 = random.randint(1, 6)
    a1 = [random.randint(1, 10) for _ in range(n1)]
    a2 = [random.randint(1, 10) for _ in range(n2)]
    fast = solve_dp(a1, a2)
    brute = brute_force(a1, a2)
    assert fast == brute, f'FAIL: {a1} {a2} fast={fast} brute={brute}'

os.makedirs('in', exist_ok=True)
os.makedirs('out', exist_ok=True)

def write_test(name, data):
    with open('in/' + name + '.txt', 'w') as f:
        f.write(data)
    with open('out/' + name + '.out', 'w') as f:
        f.write(oracle(data))

write_test('1_sample', '3 2\n1 2 3\n1 2\n')
write_test('2_edges', '1 1\n5\n3\n1 5\n10\n1 2 3 4 5\n5 1\n1 2 3 4 5\n10\n1 1\n1\n1\n2000 2000\n' +
    ' '.join(str((i % 10) + 1) for i in range(2000)) + '\n' +
    ' '.join(str((i % 10) + 1) for i in range(2000)) + '\n')

write_test('3_wide', '2000 1\n' +
    ' '.join(str((i % 1000) + 1) for i in range(2000)) + '\n5\n')
write_test('4_random', '100 150\n' +
    ' '.join(str(random.randint(1, 1000)) for _ in range(100)) + '\n' +
    ' '.join(str(random.randint(1, 1000)) for _ in range(150)) + '\n')
write_test('5_io', '2000 2000\n' +
    ' '.join(str((i % 1000) + 1) for i in range(2000)) + '\n' +
    ' '.join(str((i % 1000) + 1) for i in range(2000)) + '\n')