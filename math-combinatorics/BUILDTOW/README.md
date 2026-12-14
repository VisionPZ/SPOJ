# BUILDTOW - Build the Tower (SPOJ)

<https://www.spoj.com/problems/BUILDTOW/>

## Problem

A tower of N cuboids is stacked, each 1 unit high with a square base. The top cuboid has side 1, the next has side 2, and every cuboid below has a side equal to the sum of the sides of the two cuboids above it. The grant is the tower volume modulo 1000000007.

| item | bound |
|---|---|
| cases T | up to 20 |
| N | up to 10^18 |

The sides are 1, 2, 3, 5, 8, ...: the Fibonacci numbers F(2), F(3), F(4), ... with F(1) = F(2) = 1. The cuboid k has side L(k) = F(k+1) and volume L(k)^2.

Sample:

```
2
5
10
```

Output:

```
103
12815
```

## Idea

The volume is `sum of F(k+1)^2 for k = 1..N`. The classic identity `sum of F(j)^2 for j = 1..M` equals `F(M) * F(M+1)`, so the volume is `F(N+1) * F(N+2) - 1`. Compute the two Fibonacci values modulo 1000000007 with fast doubling in O(log N), then multiply. The judge's expected output keeps the dollar sign shown in the statement, so each line is printed as `$` followed by the grant.

## Why It Works

1. `F(M) * F(M+1)` telescopes the square sum: `F(M) * F(M+1) - F(M-1) * F(M) = F(M)^2`, and the base case M = 1 gives 1.
2. Shifting the index by one removes the first term `F(1)^2 = 1`, leaving `F(N+1) * F(N+2) - 1`.
3. Fast doubling uses `F(2k) = F(k) * (2F(k+1) - F(k))` and `F(2k+1) = F(k)^2 + F(k+1)^2`, so each bit of N costs O(1) modular operations.
4. Every intermediate value stays below 1000000007, so products fit in signed 64-bit and the result is exact modulo the grant bound.

| term | meaning |
|---|---|
| `index` | the Fibonacci index, at most 10^18 + 2 |
| `MOD` | the grant modulus 1000000007 |
| `first`, `second` | F(N+1) and F(N+2) modulo MOD |

## Code

The doubling step, with the even and odd branches:

```cpp
  long long even = half * ((2 * halfNext % MOD) - half + MOD) % MOD;
  long long odd = (half * half % MOD + halfNext * halfNext % MOD) % MOD;
```

The volume identity applied per test case:

```cpp
    std::printf("$%lld\n", (first * second % MOD - 1 + MOD) % MOD);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(log N) | O(log N) recursion, about 60 frames |

| measure | Big O |
|---|---|
| time | logarithmic in N |
| space | O(log N) stack, O(1) otherwise |
