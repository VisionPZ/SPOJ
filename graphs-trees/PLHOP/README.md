# PLHOP — Plane Hopping (SPOJ)

<https://www.spoj.com/problems/PLHOP/>

## Problem

Given N cities and an N×N matrix A where A[i][j] is the cost of a direct flight from city i to city j, find the cheapest path from every city i to every city j that uses at least K flights. Output the N×N matrix of these minimum costs.

**Input:**
First line: T — number of test cases. For each case: line `K N`, then N lines each with N integers — the cost matrix.

**Output:** For each test case, a line `Region #i:` followed by N lines of the answer matrix. A blank line separates test cases.

| Property | Value |
|---|---|
| T | ≤ 20 |
| N | ≤ 50 |
| K | ≤ 10⁹ |
| Ticket cost | ≤ 100 |
| Output value | fits in 64‑bit signed |

Sample:
```
1
3 2
10 5
5 10

Region #1:
20 15
15 20
```

## Idea

Think of the cost matrix as a table of edge weights in a complete directed graph. The shortest path that uses at least K edges is the cheapest way to fly K times to any city, then take the cheapest onward route from that city to the destination.

The first part (exactly K flights) is computed by raising the cost matrix to the K‑th power in **min‑plus algebra**: multiplication means (A ⊗ B)[i][j] = min over k of A[i][k] + B[k][j]. This is the same as matrix multiplication with addition replaced by taking the minimum.

The second part (any number of onward flights) is the **all‑pairs shortest path** closure of the original matrix, computed by the Floyd‑Warshall algorithm with zeros on the diagonal.

Multiplying the K‑th min‑plus power by the closure gives the answer: the cheapest path from i to j with at least K flights is min over w of (A^K[i][w] + shortestPath[w][j]).

## Why It Works

1. A path with at least K edges can be split at the K‑th flight: the first K edges go from i to some city w, and the remaining edges go from w to j.
2. The cheapest first K edges from i to w is exactly A^K[i][w] in min‑plus algebra, where multiplication converges to the minimum over all intermediate cities.
3. The cheapest onward route from w to j using any number of edges (including 0) is the all‑pairs shortest path, which Floyd‑Warshall computes in O(N³).
4. Taking the minimum over all intermediate cities w produces the global optimum. Any longer route (more than K+N edges) repeats a city and can be shortened without increasing cost, so the split at K edges is sufficient.

| Term | Meaning |
|---|---|
| A[i][j] | direct flight cost from i to j |
| A^K | min‑plus K‑th power — cheapest path using exactly K edges |
| FW[i][j] | Floyd‑Warshall distance — cheapest path using any number of edges (0 if i=j) |
| answer[i][j] | min_w (A^K[i][w] + FW[w][j]) |

Worked example for the sample (N=2, K=3, A = [[10,5],[5,10]]):
- A² = [[10,15],[15,10]] (min‑plus: A²[0][0]=min(10+10,5+5)=10, A²[0][1]=min(10+5,5+10)=15)
- A³ = A² ⊗ A = [[20,15],[15,20]]
- FW with zeros on diagonal: [[0,5],[5,0]]
- answer = A³ ⊗ FW: [0][0]=min(20+0,15+5)=20, [0][1]=min(20+5,15+0)=15

The cheapest path from 0 to 1 with ≥3 flights is 0→1→0→1 at cost 5+5+5=15.

## Code

```cpp
void minPlusMultiply(ll A[MAXN][MAXN], ll B[MAXN][MAXN], ll C[MAXN][MAXN]) {
  ll tmp[MAXN][MAXN];
  for (int i = 0; i < N; i++) {
    for (int j = 0; j < N; j++) {
      ll best = INF;
      for (int k = 0; k < N; k++) {
        ll val = A[i][k] + B[k][j];
        if (val < best) best = val;
      }
      tmp[i][j] = best;
    }
  }
  for (int i = 0; i < N; i++)
    for (int j = 0; j < N; j++)
      C[i][j] = tmp[i][j];
}
```

Min‑plus multiply: three nested loops over the N×N matrices. The inner loop picks the minimum sum over the middle index k.

```cpp
void minPlusPower(ll base[MAXN][MAXN], int exp, ll result[MAXN][MAXN]) {
  ll cur[MAXN][MAXN];
  for (int i = 0; i < N; i++)
    for (int j = 0; j < N; j++)
      cur[i][j] = base[i][j];
  bool started = false;
  while (exp > 0) {
    if (exp & 1) {
      if (!started) {
        for (int i = 0; i < N; i++)
          for (int j = 0; j < N; j++)
            result[i][j] = cur[i][j];
        started = true;
      } else {
        minPlusMultiply(result, cur, result);
      }
    }
    minPlusMultiply(cur, cur, cur);
    exp >>= 1;
  }
}
```

Binary exponentiation in min‑plus algebra. Squares the current matrix each iteration, multiplies into the result when the exponent bit is set.

```cpp
void floydWarshall(ll dist[MAXN][MAXN]) {
  for (int k = 0; k < N; k++)
    for (int i = 0; i < N; i++)
      for (int j = 0; j < N; j++)
        if (dist[i][k] + dist[k][j] < dist[i][j])
          dist[i][j] = dist[i][k] + dist[k][j];
}
```

Standard Floyd‑Warshall. The diagonal is set to 0 before calling to allow zero‑edge stays.

```cpp
    minPlusPower(matA, K, matPower);
    for (int i = 0; i < N; i++)
      for (int j = 0; j < N; j++)
        matFW[i][j] = matA[i][j];
    for (int i = 0; i < N; i++)
      matFW[i][i] = 0;
    floydWarshall(matFW);
    minPlusMultiply(matPower, matFW, matAns);
```

The main computation per test case: power, closure, then one final multiply.

## Complexity

| Phase | Cost | Details |
|---|---|---|
| Min‑plus exponentiation | O(N³ log K) | log K ≈ 30 iterations, each an N×N min‑plus multiply |
| Floyd‑Warshall | O(N³) | N = 50, three nested loops |
| Final multiply | O(N³) | one min‑plus multiply |
| **Total per case** | **O(N³ log K)** | ≈ 125 000 × 30 = 3.75 million operations |

Naive enumeration of every path would be exponential. Min‑plus exponentiation reduces the problem to repeating one cubic matrix operation, making K up to 10⁹ harmless.