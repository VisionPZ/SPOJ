# JBIRDS - Jeremías y sus loros (SPOJ)

<https://www.spoj.com/problems/JBIRDS/>

## Problem

Jeremiah has N parrots with known weights and two shoulders. Split the parrots into two groups so that the absolute difference between the group weights is as small as possible, and print that minimum imbalance.

| item | bound |
|---|---|
| N | 0 to 10000 |
| weight wi | 0 to 1000 |
| total weight | at most 10^7 |

Sample:

```
4
2 1 5 3
```

Output:

```
1
```

## Idea

A split is a subset S of the parrots on one shoulder; the imbalance is `|total - 2 * sum(S)|`, so it is enough to know which subset sums are reachable. A bitset `reachable` holds them, one bit per sum, updated with `reachable |= reachable << weight` for every parrot. Equal weights are grouped and split into binary chunks, so a group of c parrots costs O(log c) shifts instead of c, and all weights are divided by their gcd first to shrink the bitset.

## Why It Works

1. Every subset sum T corresponds to a split with imbalance `|total - 2T|`, so minimizing over reachable T is exactly the original problem.
2. After processing some parrots, bit s is set exactly when a subset of them sums to s; shifting by a weight w offers every old sum s as s + w, and OR keeps the old sums, which is the 0/1 knapsack update.
3. A group of c equal weights w can produce any multiple k*w with 0 <= k <= c; binary chunks 1, 2, 4, ..., r represent every k in that range, so the grouped update is exact.
4. Dividing all weights by g = gcd(wi) maps subset sums to g times the subset sums of the scaled weights, and the final answer is multiplied back by g.
5. The largest reachable sum not above half of the scaled total gives the best split, because `|total - 2T|` decreases as T approaches half from below and is symmetric above it.

| term | meaning |
|---|---|
| `reachable` | bitset of achievable subset sums |
| `limit` | largest sum reachable so far |
| `commonDivisor` | gcd of all weights |
| `scaledTotal` | total weight after dividing by the gcd |

## Code

```cpp
      const int take = std::min(chunk, remaining);
      const int shift = take * weight;
      const int wordShift = shift / 64;
      const int bitShift = shift % 64;
```

```cpp
          const std::uint64_t value = reachable[static_cast<std::size_t>(word)];
          reachable[static_cast<std::size_t>(word + wordShift)] |= value << bitShift;
          reachable[static_cast<std::size_t>(word + wordShift + 1)] |=
              value >> (64 - bitShift);
```

```cpp
  std::printf("%d\n", (scaledTotal - 2 * best) * commonDivisor);
```

The words above `limit / 64` are never touched, so each shift only costs the reachable prefix, not the whole 10^7-bit table.

## Complexity

| phase | time | space |
|---|---|---|
| reading and gcd | O(N) | O(N) |
| subset sums | O(groups * log N * S / 64) | O(S / 64) words |
| best split | O(S / 64) | O(1) |

| measure | Big O |
|---|---|
| time | O(N + D log N * S / 64) with D distinct weights and S the scaled total |
| space | O(N + S / 64) |
