# BT69 - Smallest K with N xor K > M (SPOJ)

<https://www.spoj.com/problems/BT69/>

## Problem

For each test case with integers N and M, print the smallest K such that
`N XOR K > M`.

| item | bound |
|---|---|
| cases T | up to 100 |
| N, M | 1 to 10^17 |

Sample:

```
4
3 5
3 2
69 696
696 96
```

Output:

```
4
0
640
0
```

## Idea

Write `X = N XOR K`. Then `K = X XOR N`, so the task is to minimize
`X XOR N` over all `X > M`. Every `X > M` has a highest bit `b` where it
differs from M: the bits above `b` copy M, M has 0 at `b`, X has 1 at `b`,
and the bits below `b` are free. Setting those free bits to N's bits makes
the low bits of K zero, which is the best choice for that `b`. That leaves
one candidate K per zero bit of M, and the answer is the smallest one.

## Why It Works

1. If `X > M`, let `b` be the highest bit where they differ; then `M_b = 0`,
   `X_b = 1`, and X's higher bits equal M's higher bits.
2. For that `b`, the higher bits of `K = X XOR N` and bit `b` are fixed, and
   choosing `X`'s lower bits equal to N's lower bits zeroes every lower bit
   of K, the minimum possible for this `b`.
3. Every `X > M` belongs to exactly one such `b`, so the minimum over all
   zero bits of M is the global minimum K.
4. Since M is below 2^57, bit 60 of M is always zero, so at least one
   candidate always exists.

## Code

```cpp
        for (int b = 0; b <= 60; ++b) {
            if ((m >> b) & 1ULL) continue;
```

```cpp
            unsigned long long low = (b == 0) ? 0ULL : ((1ULL << b) - 1ULL);
            unsigned long long high = m & ~((1ULL << (b + 1)) - 1ULL);
            unsigned long long x = high | (1ULL << b) | (n & low);
            unsigned long long k = x ^ n;
            if (k < best) best = k;
```

Every read is checked:

```cpp
        if (scanf("%llu %llu", &n, &m) != 2) return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(61) | O(1) |
| whole input | O(T * 61) | O(1) |
