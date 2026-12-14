# GS - Going to School (SPOJ)

<https://www.spoj.com/problems/GS/>

## Problem

A town has N junctions joined by N-1 roads, so the roads form a tree. Every road has a preferred value c. Standing at a junction that is not the destination, the walker takes each incident road with probability proportional to its preferred value. Given the house junction st and the school junction en, find the expected number of roads walked to reach the school, printed with exactly 5 decimals.

| item | bound |
|---|---|
| test cases T | up to 20 |
| junctions N | 1 to 15 |
| preferred values | 1 to 100 |

Sample:

```
1
3 2 3
1 2 1
2 3 1
```

Output:

```
3.00000
```

## Idea

Let E[u] be the expected number of roads from junction u to the school. The school is absorbing, so E[en] = 0, and for every other junction

```
E[u] = 1 + sum over roads (u,v) of ( c(u,v) / total(u) ) * E[v]
```

This is a linear system with at most N-1 unknowns (every junction except en). It is solved with Gaussian elimination over doubles, using partial pivoting, and the answer is E[st].

## Why It Works

1. Every step costs one road, and afterwards the walk restarts from the chosen neighbour, which gives the first-step equation above (law of total expectation).
2. The transition probabilities out of u sum to 1, so each equation is a standard absorbing random walk system.
3. On a finite connected tree the school is reached with probability 1, so the system has a unique finite solution for every non-destination junction.
4. Partial pivoting keeps the elimination numerically stable for the tiny maximum size of 15, and 5-decimal rounding of the double solution is far below the judge precision.

| term | meaning |
|---|---|
| `wsum[u]` | total preferred value of the roads incident to u |
| `a[r][c]` | coefficient of E[c] in the equation for junction r |
| `x[r]` | solved expected value |

## Code

The equations, one row per junction except the school:

```cpp
        for (int i = 1; i <= n; ++i) {
            if (i == en) continue;
            a[idx[i]][idx[i]] = 1.0;
            a[idx[i]][m] = 1.0;
        }
        for (int i = 0; i < n - 1; ++i) {
            int u = eu[i], v = ev[i];
            if (u != en && v != en) {
                a[idx[u]][idx[v]] -= (double)ec[i] / (double)wsum[u];
                a[idx[v]][idx[u]] -= (double)ec[i] / (double)wsum[v];
            }
        }
```

Elimination with the largest pivot:

```cpp
            int piv = col;
            double best = std::fabs(a[col][col]);
            for (int r = col + 1; r < m; ++r) {
                double val = std::fabs(a[r][col]);
                if (val > best) {
                    best = val;
                    piv = r;
                }
            }
```

Back substitution and the answer for the house junction:

```cpp
        for (int r = m - 1; r >= 0; --r) {
            double s = a[r][m];
            for (int c = r + 1; c < m; ++c) s -= a[r][c] * x[c];
            x[r] = s / a[r][r];
        }
        printf("%.5f\n", x[idx[st]]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N^3) | O(N^2) |

| measure | Big O |
|---|---|
| time | cubic in N, at most 15^3 per case |
| space | O(N^2) for the matrix |
