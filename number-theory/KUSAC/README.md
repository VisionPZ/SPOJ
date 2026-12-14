# KUSAC - Sausages (SPOJ)

<https://www.spoj.com/problems/KUSAC/>

## Problem

N equal sausages must be shared among M tasters, each receiving exactly the same amount. Cut sausages with a knife so that the total number of cuts is minimal, and print that minimum. Input is one line with N and M.

| item | bound |
|---|---|
| N sausages | 1 to 100 |
| M tasters | 1 to 100 |
| input | one line, two integers |

Sample:

```
2 6
```

Output:

```
4
```

The other statement examples are `3 4` giving `3` and `6 2` giving `0`.

## Idea

Lay the N sausages end to end on a line of length N. Each taster needs a piece of length N/M, so cutting at positions k*N/M for k = 1..M-1 divides the line into M equal shares. A cut at an integer position needs no knife: it is already a boundary between two sausages. With g = gcd(N, M), exactly g-1 of those M-1 positions are integers, so M-g cuts suffice. A counting argument over the pieces shows no division can do better, hence the answer is M - gcd(N, M).

## Why It Works

1. Construction: the M-1 interior positions k*N/M split the line into M shares of length N/M. Position k*N/M is an integer exactly when M divides k*N, and there are g-1 such k in 1..M-1, so g-1 cuts are skipped and M-g are made.
2. Lower bound: model a division as a bipartite multigraph between the N sausages and the M tasters, one edge per final piece. Sausage nodes have total weight 1, taster nodes total N/M, and the number of edges is N plus the number of cuts.
3. In a connected component with s sausages and t tasters, s = t*N/M. Writing N = g*a and M = g*b with gcd(a, b) = 1, this forces s = a*k and t = b*k, so every component holds at least a sausages and there are at most g components.
4. A connected component with s+t vertices has at least s+t-1 edges, so the whole graph has at least N+M-g edges. Cuts = edges - N >= M-g.
5. The construction meets the bound, so the minimum is exactly M - gcd(N, M).

| term | meaning |
|---|---|
| `sausages` | N, the number of sausages |
| `tasters` | M, the number of tasters |
| `g` | gcd(N, M) |

## Code

```cpp
  if (std::scanf("%d %d", &sausages, &tasters) != 2) return 0;
```

```cpp
  std::printf("%d\n", tasters - std::gcd(sausages, tasters));
```

## Complexity

| phase | time | space |
|---|---|---|
| one input | O(log min(N, M)) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic, the cost of one gcd |
| space | constant |
