# HELPCOMM — Help Your Commander (SPOJ)

https://www.spoj.com/problems/HELPCOMM/

## Problem

A battlefield has `N` strategic points (point `1` is the base) connected by `M` directed routes, each with a positive integer distance `W`. Routes are bombed and removed, new routes are discovered and added, and the commander asks for the shortest distance from point `1` to point `V`.

The input contains multiple test cases, ending when `N = M = 0`. Each test case starts with `N` and `M`, then `M` lines of `U V W`, then `Q`, then `Q` commands:

- `R U V`: remove the directed route from `U` to `V`.
- `I U V W`: add a directed route from `U` to `V` with distance `W` (or replace its distance if present).
- `P V`: print the shortest distance from `1` to `V`, or `-1` if unreachable.

Print a blank line after each test case.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Strategic points (`N`) | `2 <= N <= 1,000` |
| Initial routes (`M`) | `1 <= M <= 10,000` |
| Queries / updates (`Q`) | `1 <= Q <= 1,000` |
| Route distance (`W`) | `1 <= W <= 100` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50,000 B` |

The sample input and output follow verbatim.

```text
3 3
1 2 2
2 3 3
1 3 4
5
P 3
R 2 3
P 3
I 2 3 1
P 3

0 0
```

```text
4
4
3
```

## Idea

Maintain a single-source shortest-path tree (SPT) rooted at point `1` and repair it lazily only when a `P` query asks for an answer. Deleting a route that is not part of the tree, or adding a route that does not beat the current distance, changes nothing at all.

When a tree edge is bombed or made heavier, first check the target node's incoming routes for another parent that gives the exact same distance. If none exists, invalidate only that node's subtree in the SPT, re-seed it from surviving safe nodes, and run a small Dijkstra pass using a binary min-heap.

Maintaining both outgoing and incoming adjacency lists with `O(1)` lookup matrices lets updates run in constant time and avoids recomputing Dijkstra from scratch across alternating updates and queries.

## Why It Works

Because every route distance satisfies `W >= 1`, any shortest-path tree edge `(p, v)` satisfies `dist[p] < dist[v]`. That strict inequality guarantees three properties:

1. If a tree edge `(p, v)` is removed or worsened and another incoming edge `(q, v)` still satisfies `dist[q] + w(q, v) == dist[v]`, then `dist[q] < dist[v]`. Node `q` cannot lie in `v`'s subtree, so re-parenting `v` to `q` preserves an acyclic SPT with unchanged distances.
2. When an invalidated node has no equal-cost parent, every node whose ancestor chain in the old SPT reaches an orphan is marked `state = 2` (invalidated), while every other reachable node keeps `state = 1` (safe). Every safe node retains a valid shortest path through safe nodes using live edges.
3. Resetting invalidated nodes to infinity, seeding them from incoming edges out of safe nodes, seeding any improved `(u, v)` edges recorded since the last query, and draining the min-heap restores exact shortest distances for every vertex in the live graph.

Between two `P` queries, mixed batches of `R` and `I` updates modify the live graph immediately and queue only candidate orphans and candidate improvements. If an edge is inserted and then deleted before the next `P` query, the live lookup skips it cleanly. If a `P` query arrives with no graph changes since the previous query, the answer prints in `O(1)`.

This table traces the sample `3 3` graph with edges `(1,2,2)`, `(2,3,3)`, `(1,3,4)`.

| Step | Action | SPT State | Output |
| :--- | :--- | :--- | :--- |
| 1 | `P 3` | Initial Dijkstra: `dist=[0, 2, 4]`, `parent=[0, 1, 1]` | `4` |
| 2 | `R 2 3` | Non-tree edge removed; tree unchanged | - |
| 3 | `P 3` | `dist` already valid, answered in `O(1)` | `4` |
| 4 | `I 2 3 1` | `dist[2] + 1 = 3 < dist[3]`; queued as improvement | - |
| 5 | `P 3` | Heap relaxes `(2,3)` to `dist[3] = 3`, `parent[3] = 2` | `3` |

## Code

Bulk input reads stdin in `64 KiB` chunks and parses unsigned integers and uppercase command letters without allocating per line.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

`setEdge` and `removeEdge` keep `outAdj`, `inAdj`, `outPos`, and `inPos` synchronized in `O(1)` via swap-remove. Positions are stored 1-based in `uint16` so `zeroMem` marks every cell absent in one sweep.

```nim
proc removeEdge(u, v: int): int =
  let outKey = u * stride + v
  let idx1 = int(outPos[outKey])
  if idx1 == 0:
    return 0
  let pos0 = idx1 - 1
  let prev = int(outAdj[u][pos0]) shr maxWeightShift
  let lastOut = outAdj[u].len - 1
  if pos0 != lastOut:
    let movedOut = outAdj[u][lastOut]
    outAdj[u][pos0] = movedOut
    let mv = int(movedOut) and nodeMask
    outPos[u * stride + mv] = uint16(pos0 + 1)
  outAdj[u].setLen(lastOut)
  outPos[outKey] = 0'u16
```

Distances (`<= 99,900`) and node IDs (`<= 1,000`) pack into one `int32` inside the binary heap using `heapShift = 11`. `syncDistances` checks queued orphans for equal-cost replacements before marking subtrees iteratively with `pathStack`.

```nim
    for idx in 1 .. nodeCount:
      if int(dist[idx]) == infDist:
        state[idx] = 2'u8
      elif state[idx] == 0'u8:
        pathStack.setLen(0)
        var cur = idx
        while cur != 0 and state[cur] == 0'u8:
          pathStack.add int32(cur)
          cur = int(parent[cur])
        let resolved = if cur == 0: 2'u8 else: state[cur]
        for sIdx in 0 ..< pathStack.len:
          state[int(pathStack[sIdx])] = resolved
```

The main loop answers queries directly from `dist[v]` after `syncDistances()`, appends a blank line after each test case, and flushes output in `256 KiB` blocks with one final flush before exit.

## Complexity

Let `N` be the number of nodes, `M` the number of live edges (`M <= 11,000`), and `Q` the number of operations in a test case.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Graph reset per test case | `O(N^2)` (zeroed `uint16` matrices) | `O(N^2)` (~4 MB max) |
| Initial Dijkstra | `O((N + M) log N)` | `O(N + M)` |
| Update (`R` or `I`) | `O(1)` | `O(1)` |
| Query (`P`) when unchanged | `O(1)` | `O(1)` |
| Query (`P`) worst-case repair | `O((N + M) log N)` | `O(N + M)` |
| Output buffer | `O(Q)` | `O(256 KiB)` |

In practice, non-tree deletions and non-improving insertions skip Dijkstra completely, and equal-cost re-parenting resolves tree breaks in `O(deg_in(v))`. Total memory stays around `4 MB`, well under the `1536 MB` limit.
