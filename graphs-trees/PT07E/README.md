# PT07E - Yet another computer network problem (SPOJ)

https://www.spoj.com/problems/PT07E/

## Problem

You get an undirected weighted graph with `N` computers and `M` possible wires.
Each wire connects `u` and `v` at cost `c`.
You must output a spanning tree while keeping the maximum vertex degree at or below `B`.

For case `i` with weight `w[i] = i`, let `C[i]` be total cost and `M[i]` be maximum degree.
A hidden limit `U[i]` caps degree: `M[i] > U[i]` gives score `4 * 10^9`.

If `M[i] <= B`, the score is `w[i] * C[i]`.
Otherwise, the score is `(w[i] + 10) * C[i] * M[i]`.

Print `C M` on the first line.
Then print `N - 1` lines, each holding one tree edge `u v`.

| Item | Value |
| --- | --- |
| Computers `N` | `1 <= N <= 10^4` |
| Wires `M` | `1 <= M <= 10^5` |
| Degree bound `B` | `1 <= B <= N` |
| Wire cost `c` | `1 <= c <= 20000` |
| Time limit | 1220 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
3 3 2
1 2 1
2 3 1
1 3 5
```

Sample output:

```
2 2
1 2
2 3
```

## Idea

The solver first removes self-loops and keeps only the cheapest wire between each vertex pair.
It runs Kruskal's algorithm using an 11-bit radix sort.
If the minimum spanning tree already satisfies `maxDeg <= B`, the solver prints it right away.

When the unconstrained tree violates `B`, the solver runs a fixed multi-phase search.
It tries degree-capped Kruskal, excess-biased Kruskal, and Lagrangian subgradient iterations on vertex multipliers.

If the degree still exceeds `B`, it applies witness-based degree reduction.
Finally, a Link-Cut Tree local search tests cheaper 1-swaps that respect the degree cap.

## Why It Works

1. Any tree with `M[i] <= B` avoids the `(w[i] + 10) * M[i]` penalty factor and stays below `U[i]`.
   So `isBetterTree` prefers feasible trees first, then lower cost.
   When no feasible tree is found, it prefers smaller maximum degree first, then lower cost.
2. Duplicate edges and self-loops never help a spanning tree.
   Deduplicating with a hash table keeps memory small and gives accurate vertex degrees.
3. Adding dual multipliers `lam[u] + lam[v]` to edge `(u, v)` raises the cost of overloaded hubs.
   Each iteration solves an unconstrained MST in one fast radix sort plus Kruskal pass.
   Running two-stage degree-capped Kruskal on the same sorted order often produces a feasible tree immediately.
4. Witness-based degree reduction splits the tree at vertices of degree `k` and `k - 1`.
   It searches for non-tree edges between safe components to cut the maximum degree without breaking connectivity.
5. Representing the tree with edge nodes in a Link-Cut Tree gives exact dynamic cycle queries.
   When both endpoints are below `degLimit`, the solver checks the heaviest edge on their path.
   When one endpoint equals `degLimit`, the solver checks only the path edge touching that endpoint.
6. Every phase uses fixed iteration counts derived from `N` and `M`.
   No clock checks drive stopping, so repeated runs produce identical output bytes.

| Variable | Meaning |
| --- | --- |
| `edgeU`, `edgeV`, `edgeC` | Deduplicated undirected edges and their minimum costs |
| `lam` | Lagrangian dual multipliers penalizing vertices above `degreeBound` |
| `lct` | Packed Link-Cut Tree nodes for vertices and active tree edges |
| `slotEdge` | Active tree edge index stored in each edge node slot |

## Code

Comparing two candidate spanning trees:

```nim
proc isBetterTree(costA: int64, degA: int, costB: int64, degB: int): bool =
  let okA = degA <= degreeBound
  let okB = degB <= degreeBound
  if okA != okB:
    return okA
  if okA:
    return costA < costB or (costA == costB and degA < degB)
  return degA < degB or (degA == degB and costA < costB)
```

Sorting edge indices with an 11-bit LSD radix sort:

```nim
proc radixSortEdges(order: var seq[int], keys: seq[int64], count: int) =
  if count <= 1:
    return
  var maxKey = 0'i64
  for idx in 0..<count:
    let k = keys[order[idx]]
    if k > maxKey:
      maxKey = k
  if maxKey <= 0:
    return
  var shift = 0
  while (maxKey shr shift) > 0:
    for b in 0..<RadixBuckets:
      radixCount[b] = 0
    for idx in 0..<count:
      let bucket = int((keys[order[idx]] shr shift) and RadixMask)
      inc radixCount[bucket]
    var sum = 0
    for b in 0..<RadixBuckets:
      let c = radixCount[b]
      radixCount[b] = sum
      sum += c
    for idx in 0..<count:
      let e = order[idx]
      let bucket = int((keys[e] shr shift) and RadixMask)
      radixTemp[radixCount[bucket]] = e
      inc radixCount[bucket]
    for idx in 0..<count:
      order[idx] = radixTemp[idx]
    shift += RadixBits
```

Finding the first tree edge from a saturated endpoint `u` toward `v`:

```nim
proc queryFirstEdgeNode(u, v: int): int =
  makeRoot(u)
  access(v)
  splay(u)
  pushDown(u)
  var cur = lct[u].ch1
  while true:
    pushDown(cur)
    if lct[cur].ch0 == 0:
      return cur
    cur = lct[cur].ch0
```

Link-Cut Tree 1-swap polish loop:

```nim
  while passIdx < maxPasses and improved:
    improved = false
    var swapsInPass = 0
    var maxTreeCost = 0
    for s in 0..<need:
      let c = edgeC[slotEdge[s]]
      if c > maxTreeCost:
        maxTreeCost = c
    for idx in 0..<edgeCount:
      let e = costOrder[idx]
      if inTree[e] != 0'u8:
        continue
      let c = edgeC[e]
      if c >= maxTreeCost:
        break
      let u = edgeU[e]
      let v = edgeV[e]
      let du = degs[u]
      let dv = degs[v]
      if du >= degLimit and dv >= degLimit:
        continue
      var outNode = 0
      if du >= degLimit:
        outNode = queryFirstEdgeNode(u, v)
      elif dv >= degLimit:
        outNode = queryFirstEdgeNode(v, u)
      else:
        outNode = queryMaxEdgeNode(u, v)
      if outNode > vertexCount:
        let outEdge = slotEdge[outNode - vertexCount - 1]
        if c < edgeC[outEdge]:
          swapTreeEdge(outNode, e, inTree, degs)
          improved = true
          inc swapsInPass
    inc passIdx
    if edgeCount > 50000 and swapsInPass < 16:
      break
```

## Complexity

Let `N` be the number of vertices, `M` be the number of input edges, and `E <= M` be unique edges.

- Input reading and deduplication: `O(M)` time and `O(M)` space.
- Each radix sort and Kruskal pass: `O(E * p + N)` time, where `p` is at most 3 passes.
- Each Link-Cut Tree polish pass: `O(E log N)` amortized time and `O(N)` extra space.
- Fixed iteration caps bound total runtime well inside the 1220 ms judge limit.
- Peak measured time on `N = 10000, M = 100000` is 228 ms under Nim 0.19.4 and 285 ms under Nim 2.4.2.
