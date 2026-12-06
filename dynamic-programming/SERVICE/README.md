# SERVICE — Mobile Service (SPOJ)

<https://www.spoj.com/problems/SERVICE/>

## Problem

A company has three mobile staff who serve requests at different towns, one at a time. Each request names a town, and one staff must go there. All three staff start at towns 1, 2, and 3. No two staff may be in the same town at the same time. A table gives the travel cost between every pair of towns. Find the minimum total cost to serve all requests in order.

Input: the first integer gives the number of test cases. Each case starts with `M` (town count) and `N` (request count), then an `M` by `M` cost matrix (each row on its own line), then a line of N request towns. Output: one integer per test case, the minimum total travel cost.

| Item | Bound |
| --- | --- |
| Towns M | up to 200 |
| Requests N | up to 1000 |
| Test cases | unspecified, likely few |
| Judge limit | 3000 ms, 1536 MB |

The request count and town count make a direct search over all `3^N` assignments impossible.

## Idea

Keep two staff positions in the DP state and infer the third from the last request. After serving the `k`-th request, one staff is necessarily at the request's town. The other two are some pair `(a, b)`. The DP stores the minimum cost for each `(a, b)` after each request.

Starting from three known positions, each transition tries sending one of the three staff to the next request and records the new pair of free staff. The DP array is `M×M`, and every request updates all entries. The cost is `O(N × M²)` — 40 million operations at the limits, which C++ finishes in well under a second.

Choosing which staff moves eliminates the third dimension of the state space. Without the observation the state would be `M³`, or 8 million entries per step — still feasible but wasteful.

## Why It Works

1. After request `k` is served, one staff stands at `req[k]`. The other two occupy some towns `a` and `b`, all three distinct.
2. A DP state `dp[a][b]` records the minimum cost to reach that configuration. The third position is `req[k-1]` (the last request that was just served).
3. From `(a, b)` with the third at `prev = req[k-1]`, serving the next request `cur = req[k]` moves one of the three:
   - Move `a → cur`: new pair `(prev, b)`, cost adds `cost[a][cur]`.
   - Move `b → cur`: new pair `(a, prev)`, cost adds `cost[b][cur]`.
   - Move `prev → cur`: new pair `(a, b)`, cost adds `cost[prev][cur]`.
4. A transition is valid only when every pair in the new triple is distinct.
5. Starting from initial positions `(0, 1, 2)`, the first request seeds three initial states. After the last request, the answer is the smallest `dp[a][b]` where `a`, `b` and `req[n-1]` are distinct.

## Code

**Bulk input.** The program reads all test-case parameters and the cost matrix with `scanf`.

```cpp
int cost[200][200];
int req[1000];
int dp[200][200];
int ndp[200][200];
```

Three 200×200 arrays: the cost table, and two DP layers for rolling the state across requests.

**Initialization.** Three initial states, one per staff who serves the first request.

```cpp
dp[1][2] = cost[0][req[0]];
dp[0][2] = cost[1][req[0]];
dp[0][1] = cost[2][req[0]];
```

Each row states which staff moved — the third index is the staff that stayed or moved.

**DP step.** For each remaining request, evaluate every valid pair and try three moves.

```cpp
for (int a = 0; a < m; ++a) {
 for (int b = 0; b < m; ++b) {
  int v = dp[a][b];
  if (v >= INF) continue;
  if (a == b || a == prev || b == prev) continue;
  int na, nb, nc;
  na = prev; nb = b; nc = a;
  if (na != nb && na != cur && nb != cur) {
   int& t = ndp[na][nb];
   if (v + cost[nc][cur] < t) t = v + cost[nc][cur];
  }
  na = a; nb = prev; nc = b;
  if (na != nb && na != cur && nb != cur) {
   int& t = ndp[na][nb];
   if (v + cost[nc][cur] < t) t = v + cost[nc][cur];
  }
  na = a; nb = b; nc = prev;
  if (na != nb && na != cur && nb != cur) {
   int& t = ndp[na][nb];
   if (v + cost[nc][cur] < t) t = v + cost[nc][cur];
  }
 }
}
```

`nc` is the staff who moves. The pair `(na, nb)` becomes the two free staff after the move, with `cur` as the third.

**Answer.** Scan the final DP layer for the minimum value respecting the distinctness rule.

```cpp
for (int i = 0; i < m; ++i)
 for (int j = 0; j < m; ++j)
  if (i != j && i != last && j != last && dp[i][j] < ans)
   ans = dp[i][j];
```

## Complexity

| Phase | Time | Space |
| --- | --- | --- |
| Input | O(M² + N) | O(M²) for cost, O(N) for requests |
| DP step | O(N × M²) | O(M²) for two DP layers |
| Answer | O(M²) | none |
| Total | O(N × M²) | O(M² + N) |

At `M=200` and `N=1000`, the DP visits 40 million states. Each state does three constant-time comparisons. C++ with `-O2` runs this in about 50 ms on modern hardware against the 3000 ms limit.

Without the observation that the third staff position is determined by the last request, the DP would be `O(N × M³)` — 8 billion operations, far above the limit.