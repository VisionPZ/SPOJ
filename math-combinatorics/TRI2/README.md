# TRI2 — Yet Another Counting Problem (SPOJ)

https://www.spoj.com/problems/TRI2/

## Problem

You have an integer-length wire of length `n`. Cut it into one or more ordered pieces and fold each piece into a triangle with integer sides so that all triangles are similar (same shape). Count the distinct ordered sequences of triangles modulo `1000000007`.

Each line of input holds one integer `n` until end of file. Output one line `Case k: answer` per input line, where `k` starts at `1`.

This table lists the problem bounds and judge limits.

| Parameter | Value |
| --- | --- |
| Wire length `n` | `1 <= n <= 5000000` |
| Modulus | `1000000007` |
| Time limit | `7s` |
| Memory limit | `1536MB` |
| Source limit | `512B` |

The small source limit favors a compact sieve that answers each query in constant time.

Sample input:

```
1
2
3
4
5
6
8
9
10
11
12
15
19
20
100
1000
```

Sample output:

```
Case 1: 0
Case 2: 0
Case 3: 1
Case 4: 0
Case 5: 1
Case 6: 2
Case 7: 1
Case 8: 6
Case 9: 3
Case 10: 4
Case 11: 10
Case 12: 25
Case 13: 10
Case 14: 16
Case 15: 525236
Case 16: 523080925
```

## Idea

Group every valid plan by its smallest similar triangle, like sorting coins by base denomination before counting ordered sums. Every similarity class has a unique primitive integer triangle (side lengths share greatest common divisor `1`) with perimeter `p`. If `g(p)` is the number of primitive triangles with perimeter `p`, then each one contributes `2^(n/p - 1)` ordered plans whenever `p` divides `n`.

The program computes `g(p)` and the final answer table `ans[n]` for all `n <= 5000000` in one forward divisor sieve. Enumerating every triangle separately for each query would repeat work across shared divisors and run much slower. One pass over multiples fills both tables once, so every input line finishes in `O(1)` time.

## Why It Works

1. Every integer triangle `(a, b, c)` scales a unique primitive integer triangle `(a0, b0, c0)` by a positive integer `k`.
2. Two plans belong to the same similarity class if and only if they share the same primitive triangle `(a0, b0, c0)`.
3. For a fixed primitive triangle of perimeter `p`, valid cuts correspond to ordered positive integer tuples `(k1, ..., km)` with sum `n / p`.
4. The number of ordered compositions (positive integer sums where order matters) of `q = n / p` is `2^(q - 1)`.
5. Let `T(p)` count all non-congruent integer triangles of perimeter `p`. By Alcuin's formula, `T(p) = floor(((p + 3*(p mod 2))^2 + 24) / 48)`.
6. Each integer triangle of perimeter `m` scales some primitive triangle whose perimeter `p` divides `m`, so `T(m) = sum over p | m of g(p)`.
7. Subtracting each finalized `g(p)` from `dp[m].prim` for all proper multiples `m = 2p, 3p, ...` recovers `g(m)` by inclusion-exclusion (Mobius inversion).
8. Because `w` doubles at each multiple `m = k*p`, the loop adds `g(p) * 2^(k - 1)` directly into `dp[m].ans` without a power table.

This table defines every term used by the sieve.

| Term | Meaning |
| --- | --- |
| `T(p)` | Non-congruent integer triangles with perimeter `p` |
| `g(p)` | Primitive integer triangles with perimeter `p` |
| `dp[m].prim` | Running sum of subtracted `-g(p)` values for proper divisors `p < m` |
| `w` | Current power `2^(m/p - 1) mod 1000000007` |
| `dp[m].ans` | Total valid plans for wire length `m` modulo `1000000007` |

Every update stays inside `[0, 1000000006]` and avoids 64-bit overflow because `g * w < (10^9 + 7)^2 < 2^63`.

Here is the worked trace for `n = 12` over all divisors `p` of `12`.

| Divisor `p` | `T(p)` | `g(p)` | Primitive triangles | `q = 12/p` | `2^(q-1)` | Contribution |
| --- | --- | --- | --- | --- | --- | --- |
| `1` | `0` | `0` | none | `12` | `2048` | `0` |
| `2` | `0` | `0` | none | `6` | `32` | `0` |
| `3` | `1` | `1` | `(1,1,1)` | `4` | `8` | `8` |
| `4` | `0` | `0` | none | `3` | `4` | `0` |
| `6` | `1` | `0` | none | `2` | `2` | `0` |
| `12` | `3` | `2` | `(2,5,5), (3,4,5)` | `1` | `1` | `2` |

Summing the contributions gives `8 + 0 + 2 = 10`, matching sample case `11`.

## Code

Constants and interleaved state table — keeps `prim` and `ans` adjacent in memory for each length `0..5000000`.

```cpp
#include <cstdio>
const int lim=5000001,mod=1000000007;
struct{int prim,ans;}dp[lim];
```

Interleaving both fields inside one array halves cache misses during the strided multiple loop. Zero-initialization leaves `dp[1].ans`, `dp[2].ans`, and `dp[4].ans` equal to `0`.

Forward divisor sieve — finalizes `g` at perimeter `p`, updates `dp[p].ans`, and pushes contributions to every multiple `m`.

```cpp
 for(int p=3;p<lim;++p){
  long long s=p+(p&1)*3,g=(dp[p].prim+(s*s+24)/48)%mod,w=2;
  dp[p].ans+=g;if(dp[p].ans>=mod)dp[p].ans-=mod;
  for(int m=p+p;m<lim;m+=p){
   if((dp[m].prim-=g)<0)dp[m].prim+=mod;
   dp[m].ans=(dp[m].ans+g*w)%mod;
   if((w+=w)>=mod)w-=mod;
  }
 }
```

The inner loop starts at `m = p + p` because `p` itself uses `w = 1` and must not subtract from `dp[p].prim`. Adding `s*s+24` in 64-bit arithmetic prevents overflow since `s <= 5000002` gives `s^2 <= 2.5e13`. Doubling `w` replaces a separate power-of-two array and keeps the source compact.

Input and output loop — reads integers until EOF and prints each cached answer with its case index.

```cpp
 int len,tc=0;
 while(~scanf("%d",&len))printf("Case %d: %d\n",++tc,dp[len].ans);
```

`scanf` skips blank lines, spaces, tabs, and CRLF endings, and parses leading zeros in base `10`. The bitwise complement `~scanf(...)` stops cleanly when `scanf` returns `EOF` (`-1`).

## Complexity

This table summarizes time and space cost for `N = 5000000` and `Q` input queries.

| Phase | Time | Space |
| --- | --- | --- |
| Table sieve | `O(N log N)` | `O(N)` |
| Query loop | `O(Q)` | `O(1)` |
| Total | `O(N log N + Q)` | `O(N)` |

The harmonic sum `sum(N / p)` performs about `7.7e7` inner iterations across `~40 MB` of static memory. A naive per-query triangle enumerator costs `O(n^2)` per test case and cannot finish within the time limit.
