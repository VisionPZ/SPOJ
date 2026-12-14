# PIRACON - Pyramid (SPOJ)

<https://www.spoj.com/problems/PIRACON/>

## Problem

A pyramid of level K is stacked from level-1 pyramids; the triangular gaps left on its four faces are filled with parts called Tringus. For each of T levels, print the total number of pieces (pyramids plus Tringus) and the number of Tringus, in the exact format:

```
Pyramid E. Nro# i: <total>
Tringus: <tringus>
```

| item | bound |
|---|---|
| cases T | up to 10^4 |
| level K | 1 to 10^6 |

Sample: levels 1 and 4 give `1 / 0` and `68 / 24`.

## Idea

The pyramid is a tetrahedron of side K. Layer k holds k^2 upright unit pyramids and (k-1)^2 inverted ones, so the pyramid count is

```
sum(k^2 + (k-1)^2) = (2K^3 + K) / 3
```

Each of the four faces is a triangle of side K with K(K-1)/2 inverted gaps, so the Tringus count is `4 * K(K-1)/2 = 2K(K-1)`. The total is the sum of both.

## Why It Works

1. Layers 1..K stack into a tetrahedron of side K; the cross-section at layer k is a triangle of side k containing k^2 upright and (k-1)^2 inverted unit pyramids.
2. Summing the two squares, `K(K+1)(2K+1)/6 + (K-1)K(2K-1)/6`, collapses to `(2K^3 + K)/3`.
3. A face of the tetrahedron is a triangular grid of side K: every inverted triangle is a gap between upright pyramids, giving K(K-1)/2 gaps per face and 2K(K-1) Tringus on four faces.
4. The total is `(2K^3 + K)/3 + 2K(K-1) = (2K^3 + 6K^2 - 5K)/3`, and every term is exact in signed 64-bit integers for K up to 10^6.

## Code

```cpp
    long long pyramids = k * (2 * k * k + 1) / 3;
    long long tringus = 2 * k * (k - 1);
```

```cpp
    std::printf("Pyramid E. Nro# %d: %lld\n", index, pyramids + tringus);
    std::printf("Tringus: %lld\n", tringus);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(T) | O(1) |
