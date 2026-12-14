# ADADUNG - Ada and Manure (SPOJ)

<https://www.spoj.com/problems/ADADUNG/>

## Problem

Count the ways to seed N distinct types of grain into N distinct places so that no type stays in its original place, modulo 1000000007.

| item | bound |
|---|---|
| cases T | up to 100000 |
| N | up to 10000000 |
| modulus | 1000000007 |

Sample input:

```
5
2
3
10
100
666
```

Output:

```
1
2
1334961
944828409
769756093
```

## Idea

The answer for N is the derangement number D(N). Grain 1 has N-1 allowed places; if it takes the place of grain k, then either grain k takes place 1, leaving a derangement of N-2 grains, or it does not, which is a derangement of N-1 objects. So D(N) = (N-1) * (D(N-1) + D(N-2)) with D(1) = 0 and D(2) = 1. Read every query, precompute the table up to the largest N, then answer each query with one lookup.

## Why It Works

1. Grain 1 cannot stay in place 1, so it has exactly N-1 targets.
2. After grain 1 moves to place k, grain k either returns to place 1 (the remaining N-2 grains form any derangement) or avoids place 1 as well (the remaining N-1 grains form any derangement).
3. Every derangement falls into exactly one of the two branches, so D(N) = (N-1) * (D(N-1) + D(N-2)) counts each placement once.
4. The recurrence is evaluated bottom-up modulo 1000000007, and the product is below 2^54, so 64-bit arithmetic is exact before the reduction.

## Code

```cpp
  for (std::uint32_t n = 2; n <= largest; n++) {
    std::uint64_t sum = static_cast<std::uint64_t>(derangement[n - 1]) + derangement[n - 2];
    derangement[n] = static_cast<std::uint32_t>(sum * (n - 1) % kMod);
  }
```

```cpp
    while (digitCount > 0) output[outputLength++] = digits[--digitCount];
    output[outputLength++] = '\n';
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(max N) | O(max N) |
| per query | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(max N + T) |
| space | O(max N) |
