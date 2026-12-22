# RELBOARD — Relative Board (SPOJ)

<https://www.spoj.com/problems/RELBOARD/>

## Problem

You are given an `N x N` matrix `A` holding six relation codes between positive integers `T1` through `TN`. Assign each position a positive integer value so every matrix rule holds and the largest assigned value is minimal.

The six codes describe every pair `(i, j)`:

| Code | Rule |
|---|---|
| `0` | `Ti = Tj` |
| `1` | `Ti < Tj` |
| `-1` | `Ti > Tj` |
| `2` | `Ti <= Tj` |
| `-2` | `Ti >= Tj` |
| `3` | `Ti != Tj` |

The statement guarantees that at least one valid sequence exists. Your score equals `Max(T)`, and smaller scores are better.

| Item | Bound |
|---|---|
| Matrix size `N` | `2 <= N <= 1000` |
| Cell values | `{-2, -1, 0, 1, 2, 3}` |
| Output values | positive integers |
| Judge limit | `1000 ms`, `50000 B` source |

The sample input:

```
6
 0  1  1  1  2  2
-2  0  1  0  2  2
-2 -1  0  3  0  1
-2 -2  3  0  1  1
-1 -2  0 -1  0  1
-1 -2 -1 -1 -1  0
```

The sample output with score `4`:

```
4
1 2 3 2 3 4
```

## Idea

Imagine stacking plates into numbered levels so every rule holds between pairs of plates. First merge nodes forced to be equal into supernodes, then repeatedly peel off the next valid level as a single chain.

After peeling finishes, local passes pull nodes toward lower or higher levels, swap non-blocking neighbors, and shrink triples of levels into two via `2-SAT`. A naive search branches over all assignments, while chain peeling and `2-SAT` finish within a fraction of a second.

## Why It Works

Every matrix entry sets a relation between every pair of distinct supernodes. No pair is unconstrained.

1. Any cycle of weak `<=` rules forces every node in that cycle to share one value, so Tarjan's SCC algorithm merges them safely.
2. When `u <= v` and `u != v` both hold, `u < v` is forced, so bitset closure promotes all implied strict edges.
3. Because no pair is missing, any valid bottom layer must be a chain under `<=` with a unique maximum node `v`.
4. Removing a maximal eligible chain `down(v)` that has no weak `<=` edges leaving it never increases the optimal height.
5. On any three consecutive levels, packing those nodes into two levels is exact `2-SAT` with no constraints leaving the window.

The core terms in the solver:

| Term | Meaning |
|---|---|
| `hasseIn` / `hasseOut` | transitive reduction edges of the weak `<=` order |
| `ltMinIn` / `ltMinOut` | minimal strict edges needed to block ineligible nodes |
| `hassePredSum` | running sum giving the unique live predecessor when `inHasse == 1` |
| `isForcedChain` | checks whether an eligible chain has no weak outgoing edges |
| `checkTwoColorable` | encodes a subset of supernodes as a `2-SAT` instance for two levels |

On the sample input, SCC contraction groups `{2, 4}` and `{3, 5}`, leaving four supernodes `{1} < {2, 4} < {3, 5} < {6}`. That yields `1 2 3 2 3 4` with score `4`.

## Code

**Walking a maximal eligible chain.** Because every eligible node has at most one live Hasse predecessor, walking `hassePredSum` collects the entire bottom chain directly.

```nim
proc collectChain(node: int): int {.inline.} =
  var lenCount = 0
  var curr = node
  while true:
    peel.chainNodes[lenCount] = curr
    inc lenCount
    if peel.inHasse[curr] == 0:
      break
    curr = peel.hassePredSum[curr]
  result = lenCount
```

**Detecting an exact forced peel.** A maximal eligible chain with no weak outgoing Hasse edge to remaining nodes outside the chain can be assigned immediately.

```nim
proc isForcedChain(graph: GraphData, topNode: int): bool =
  inc peel.chainStamp
  let stamp = peel.chainStamp
  let chainLen = collectChain(topNode)
  workUnits += chainLen * 2 + 4
  for idx in 0..<chainLen:
    peel.chainStampArr[peel.chainNodes[idx]] = stamp
  for idx in 0..<chainLen:
    let currNode = peel.chainNodes[idx]
    for succNode in graph.hasseOut[currNode]:
      if peel.alive[succNode] and peel.chainStampArr[succNode] != stamp:
        if not testBit(graph.ltTrans[currNode], succNode):
          return false
  return true
```

**Two-level `2-SAT` check.** Every strict edge fixes both nodes, every weak edge adds one implication, and every not-equal edge forces opposite colors.

```nim
proc checkTwoColorable(nodesCount: int, nodes: array[MaxNodes, int], assignOut: var array[MaxNodes, int]): bool =
  satInit(nodesCount * 2)
  for idxA in 0..<nodesCount:
    let u = nodes[idxA]
    for idxB in (idxA + 1)..<nodesCount:
      let v = nodes[idxB]
      if testBit(fwdGraph.ltTrans[u], v):
        satAddEdge((idxA shl 1) or 1, idxA shl 1)
        satAddEdge(idxB shl 1, (idxB shl 1) or 1)
      elif testBit(fwdGraph.leTrans[u], v):
        satAddEdge((idxA shl 1) or 1, (idxB shl 1) or 1)
        satAddEdge(idxB shl 1, idxA shl 1)
      elif testBit(fwdGraph.neqAdj[u], v):
        satAddEdge(idxA shl 1, (idxB shl 1) or 1)
        satAddEdge(idxB shl 1, (idxA shl 1) or 1)
        satAddEdge((idxA shl 1) or 1, idxB shl 1)
        satAddEdge((idxB shl 1) or 1, idxA shl 1)
  return satSolve(assignOut, nodesCount)
```

Nodes enter `windowNodes` in topological order, so `idxA < idxB` guarantees `u < v` with no reverse `le` or `lt` edges.

## Complexity

The matrix has `N^2` entries, and `M <= N` is the number of contracted supernodes. Bitset rows hold `W = ceil(M / 64)` 64-bit words.

| Phase | Time | Space |
|---|---|---|
| Bulk input and graph build | `O(N^2)` | `O(N * W)` |
| Tarjan SCC contraction | `O(N^2)` | `O(N)` |
| Transitive closure and Hasse build | `O(M^2 * W)` | `O(M * W)` |
| Multi-start chain peeling | bounded deterministic budget | `O(M)` |
| Layer tighten, swap, and `2-SAT` windows | bounded deterministic budget | `O(M^2)` worst case |
| Small exact DFS (`M <= 120`) | capped at `120000` nodes | `O(M^2)` |

The overall asymptotic bounds across `N` nodes:

| Measure | Big O |
|---|---|
| Time | `O(N^2 + N^3 / 64)` preprocessing plus bounded search |
| Space | `O(N^2 / 64)` bitsets and `O(N^2)` edge pool cap |

A naive backtracking search grows exponentially in `N`, while bitset peeling and `2-SAT` compression handle `N = 1000` well inside the one-second limit.
