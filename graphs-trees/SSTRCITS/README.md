# SSTRCITS — Sister cities (SPOJ)

Problem URL: https://www.spoj.com/problems/SSTRCITS/

## Problem

You receive at most $T \le 10$ test cases. Each case gives $N < 400$ cities, $R < 10000$ two-way roads, and a target $K < 400$.

Every pair of cities has a unique trail without repeated roads, so the road network is a forest. Count ways to choose $K$ pairwise disjoint roads modulo $100000007$.

## Idea

Choosing $K$ sister-city pairs is identical to counting matchings of size $K$ in a tree or forest. Use tree knapsack dynamic programming on each connected component, then combine components with polynomial convolution.

For each vertex $u$, track two arrays indexed by the matching size $j$ inside its subtree:

- `dpFree[u][j]` counts matchings where $u$ has no chosen edge to a child.
- `dpUsed[u][j]` counts matchings where $u$ connects to one child.

Run BFS from each unvisited root to build a topological order. Merge every child into its parent in reverse order, keeping all counts modulo $100000007$.

## Why It Works

Each edge in a valid matching connects a parent and child in the rooted BFS tree. Two states at each vertex prevent choosing two edges incident to the same city.

When merging child `child` into parent `par`, edge `(par, child)` adds one pair only when both endpoints are free. Otherwise skip the edge, and accept either child state.

Reverse BFS order guarantees each child finishes before merging into its parent. It avoids recursion entirely, handles deep paths safely, and skips any duplicate or non-tree edge automatically.

The number of pairs inside any subtree of size $s$ cannot exceed $\lfloor s / 2 \rfloor$. Capping both loops at $\lfloor s / 2 \rfloor$ bounds merges and avoids `int64` overflow since $400 \cdot (10^8 + 7)^2 < 2^{63}$.

Combining component root polynomials with the same convolution handles disconnected forests as well as single trees. Return `1` for $K = 0$ and `0` for $K > \lfloor N / 2 \rfloor$.

## Code

The core loop runs iterative BFS on each component and merges subtrees in reverse order using bounded knapsack DP:

```nim
    for i in countdown(ordLen - 1, 1):
      let child = order[i]
      let par = parent[child]
      let maxPar = min(limit, subSize[par] div 2)
      let maxChild = min(limit, subSize[child] div 2)
      let newSize = subSize[par] + subSize[child]
      let newMax = min(limit, newSize div 2)
      let pBase = par * stride
      let cBase = child * stride

      for k in 0 .. newMax:
        tmpFree[k] = 0'i64
        tmpUsed[k] = 0'i64

      for a in 0 .. maxPar:
        let pFree = dpFree[pBase + a]
        let pUsed = dpUsed[pBase + a]
        let bLimit = min(maxChild, limit - a)
        for b in 0 .. bLimit:
          let cFree = dpFree[cBase + b]
          let cUsed = dpUsed[cBase + b]
          var cTot = cFree + cUsed
          if cTot >= ModVal:
            cTot -= ModVal
          let ab = a + b
          tmpFree[ab] += pFree * cTot
          tmpUsed[ab] += pUsed * cTot
          if ab + 1 <= limit:
            tmpUsed[ab + 1] += pFree * cFree

      for k in 0 .. newMax:
        dpFree[pBase + k] = tmpFree[k] mod ModVal
        dpUsed[pBase + k] = tmpUsed[k] mod ModVal
      subSize[par] = newSize
```

After each component finishes, its root totals convolve into the running `ways` polynomial for the whole forest:

```nim
    let rBase = root * stride
    let compMax = min(limit, subSize[root] div 2)
    let newWaysMax = min(limit, waysMax + compMax)
    for k in 0 .. newWaysMax:
      nextWays[k] = 0'i64
    for a in 0 .. waysMax:
      let wa = ways[a]
      if wa == 0'i64:
        continue
      let bLimit = min(compMax, limit - a)
      for b in 0 .. bLimit:
        var cTot = dpFree[rBase + b] + dpUsed[rBase + b]
        if cTot >= ModVal:
          cTot -= ModVal
        nextWays[a + b] += wa * cTot
    for k in 0 .. newWaysMax:
      ways[k] = nextWays[k] mod ModVal
    waysMax = newWaysMax
```

## Complexity

The table reports time and space costs per test case for $N$ cities, $R$ roads, and target $K$.

| Phase | Time | Space |
| --- | --- | --- |
| Read graph | $O(N + R)$ | $O(N + R)$ |
| BFS ordering | $O(N + R)$ | $O(N)$ |
| Tree knapsack merges | $O(N \cdot \min(K, N))$ | $O(N \cdot \min(K, N))$ |
| Component convolution | $O(N \cdot \min(K, N))$ | $O(\min(K, N))$ |

Each pair of distinct vertices merges once in the lowest common ancestor, so total merge work stays $O(N^2)$ per case. With $T \le 10$ and $N < 400$, execution takes about 2 ms.
