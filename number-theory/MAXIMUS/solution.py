#!/usr/bin/env python3
import sys
import math

def compute(max_n):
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

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    nums = [int(x) for x in data]
    max_n = max(nums)
    f = compute(max_n)
    out_lines = []
    for n in nums:
        if n == 0:
            break
        out_lines.append(str(f[n]))
    sys.stdout.write('\n'.join(out_lines))
    sys.stdout.write('\n')

if __name__ == '__main__':
    main()