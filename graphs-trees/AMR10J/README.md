# AMR10J — Mixing Chemicals (SPOJ)

<https://www.spoj.com/problems/AMR10J/>

## Problem

There are `N` chemicals numbered `0` to `N - 1` (`2 <= N <= 100`) and `K` distinct boxes (`2 <= K <= 1000`).
For each chemical `i`, mixing `i` and `C[i]` causes an explosion (`0 <= C[i] < N`, `C[i] != i`).

Each of the `T <= 50` test cases asks for the number of safe assignments of chemicals to boxes.
Two chemicals that explode together cannot share a box.
Print each count modulo `1,000,000,007`.

## Idea

Model each conflict as an undirected edge `{i, C[i]}` and count proper `K`-colorings of the resulting graph.
In the directed graph `i -> C[i]`, every vertex has out-degree `1` and no self-loops.
Each connected component is therefore a functional component with a unique directed cycle of length `L >= 2`.

When `L = 2`, the two directed edges form one undirected edge, so the component is a tree.
When `L >= 3`, the undirected component is a single cycle of length `L` with trees attached to cycle vertices.
The table below lists how each part contributes to the coloring count.

| Graph part | Coloring factor | Reason |
| :--- | :--- | :--- |
| Directed cycle of length `L` | `(K - 1)^L + (-1)^L * (K - 1)` | Proper `K`-colorings of `C_L` (equals `K * (K - 1)` when `L = 2`) |
| Each non-cycle vertex | `K - 1` | Parent toward the cycle forbids one color |
| Separate components | Product of component factors | Independent choices across components |

Multiplying all cycle factors by `(K - 1)^(N - sum(L))` gives the total modulo `1,000,000,007`.

## Why It Works

For any simple cycle `C_L`, deletion-contraction gives `P(C_L, K) = P(P_L, K) - P(C_{L-1}, K)`.
A path of `L` vertices has `K * (K - 1)^(L - 1)` proper `K`-colorings.
Induction from `P(C_2, K) = K*(K-1)` yields `P(C_L, K) = (K-1)^L + (-1)^L*(K-1)`.

For a `2`-cycle, the undirected graph is a single edge `{u, v}`, and the same formula evaluates to `K * (K - 1)`.
Every vertex outside all cycles has a unique path to its component's cycle.
Rooting each attached tree at its cycle vertex fixes the root color first, leaving `K - 1` choices for every remaining vertex.

The cycle detection loop walks forward from each unvisited vertex and stamps nodes with the walk ID `mark`.
If the walk hits a node already stamped with `mark`, it closes a new cycle whose length is `depth - stepIndex[node]`.

```nim
    if visitStamp[node] == mark:
      let cycleLen = depth - stepIndex[node]
      nonCycleCount -= cycleLen
      var cycleWays = powBase[cycleLen]
      if (cycleLen and 1) == 0:
        cycleWays = (cycleWays + base) mod modValue
      else:
        cycleWays = (cycleWays - base + modValue) mod modValue
      ways = (ways * cycleWays) mod modValue
```

If the walk hits a node with a smaller positive stamp, that component was already processed and contributes no new cycle.
Every vertex receives a nonzero stamp once, so each cycle counts once.
Subtracting `base` adds `modValue` before taking `mod modValue`, keeping all intermediate values non-negative.

## Code

The solver precomputes powers of `K - 1` up to `N`, walks each functional component once, and multiplies the cycle factors.
After the loop finishes, it multiplies by `powBase[nonCycleCount]` for all vertices outside cycles.

```nim
proc solveCase(chemicalCount, boxCount: int, conflict: seq[int]): int64 =
  let base = int64(boxCount - 1)
  var powBase = newSeq[int64](chemicalCount + 1)
  powBase[0] = 1'i64
  for step in 1..chemicalCount:
    powBase[step] = (powBase[step - 1] * base) mod modValue
  var visitStamp = newSeq[int](chemicalCount)
  var stepIndex = newSeq[int](chemicalCount)
  var ways = 1'i64
  var nonCycleCount = chemicalCount
  for start in 0..<chemicalCount:
    if visitStamp[start] != 0:
      continue
    let mark = start + 1
    var node = start
    var depth = 0
    while visitStamp[node] == 0:
      visitStamp[node] = mark
      stepIndex[node] = depth
      inc depth
      node = conflict[node]
    if visitStamp[node] == mark:
      let cycleLen = depth - stepIndex[node]
      nonCycleCount -= cycleLen
      var cycleWays = powBase[cycleLen]
      if (cycleLen and 1) == 0:
        cycleWays = (cycleWays + base) mod modValue
      else:
        cycleWays = (cycleWays - base + modValue) mod modValue
      ways = (ways * cycleWays) mod modValue
  result = (ways * powBase[nonCycleCount]) mod modValue
```

## Complexity

Precomputing `powBase` takes `O(N)` time per test case.
Each vertex enters the inner `while` loop at most once, so cycle detection also takes `O(N)` time per test case.
Total time across `T` cases is `O(T * N)` with `O(N)` extra memory for the arrays.
