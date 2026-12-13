# BADXOR - Bad XOR (SPOJ)

<https://www.spoj.com/problems/BADXOR/>

## Problem

Given an array A of N elements and an array B of M elements, a subset of A is bad when its XOR equals some value of B. Count the good subsets modulo 100000007.

| item | bound |
|---|---|
| cases T | up to 20 |
| N, M | 0 to 1000 |
| values | 0 to 1000 |

Sample:

```
2
2 3
1 2
0 1 2
1 3
1
0 1 2
```

Output:

```
Case 1: 1
Case 2: 0
```

## Idea

Subset XOR is a linear map over GF(2) from the N positions of A to 10-bit values. Its image is the span of A, of rank r. Every value in the span is hit by exactly `2^(N-r)` subsets and every value outside it by none, so the answer is `2^N - |B ∩ span| * 2^(N-r)`.

## Why It Works

1. The map is linear, so the kernel has dimension N-r and each reachable XOR has exactly `2^(N-r)` preimages.
2. A value of B is reachable iff it reduces to zero against the XOR basis of A, which is the span membership test.
3. Bad subsets are exactly those whose XOR lies in B, giving `|B ∩ span| * 2^(N-r)`.
4. The empty subset has XOR 0, which the formula already counts as bad when 0 is in B.

| term | meaning |
|---|---|
| `basis` | XOR basis of A, one vector per bit |
| `rank` | dimension r of the span |
| `blocked` | number of B values inside the span |
| `perValue` | `2^(N-r)` subsets per reachable XOR |

## Code

```cpp
int reduce(int value, const int* basis) {
  for (int bit = kBits - 1; bit >= 0; bit--) {
    if (((value >> bit) & 1) == 0) continue;
    if (basis[bit] == 0) return value;
    value ^= basis[bit];
  }
  return 0;
}
```

```cpp
    long long total = powerOfTwo(n);
    long long perValue = powerOfTwo(n - rank);
    long long good = (total - static_cast<long long>(blocked) * perValue) % kMod;
    if (good < 0) good += kMod;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O((N+M)·10) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input, 10 bits per element |
| space | O(1), a ten-element basis |
