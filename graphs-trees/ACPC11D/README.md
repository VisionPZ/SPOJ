# ACPC11D — Dice on a Board (SPOJ)

https://www.spoj.com/problems/ACPC11D/

## Problem

You roll a six-faced die across a grid from a starting cell `S` to a target cell `T`.
Each face holds a unique digit from `1` to `6`.
Each board cell is `.`, `S`, `T`, or a digit from `0` to `9`.

The input starts with `T`, the number of test cases.
Each test case gives `N`, `M`, and a six-digit permutation for the initial die faces.
The face order is right, left, back, front, top, and bottom.

Moving to an adjacent cell flips the die onto the face on that side.
If the new bottom digit matches the cell digit, the score increases by their sum.
Otherwise, the score decreases by their sum.

Entering `T` does not change the score.
You cannot enter `.`, re-enter `S`, leave `T`, or step outside the board.
Print `Impossible` if `T` is unreachable, `Infinity` if the score grows without bound, or the maximum score.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 200` |
| Board size `N, M` | `1 <= N, M <= 10` |
| Time limit | 808 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
3
4 4
123456
S789
0987
789.
09.T
3 6
153462
S16521
.46324
.....T
4 4
623451
S6T.
....
....
....
```

Sample output:

```
Impossible
Infinity
12
```

## Idea

Model each position as a state `(cell, orientation)`.
A cube has 24 reachable rotations from any starting permutation, so each board yields at most 2400 states.
Compute the 24 face permutations and their four transitions once before reading any test case.

Prune the state graph to vertices reachable from `S` that can also reach `T`.
Any positive cycle inside this active subgraph produces `Infinity`.
When no positive cycle exists, the maximum score from `S` to `T` in this subgraph is the answer.

## Why It Works

1. Rotating a cube permutes its six face slots without depending on the digits painted on them.
   Mapping `bottomFace[o] = initFaces[orientPerms[o][5]]` handles all 720 input permutations, including non-standard dice.
2. In the problem example, `136425` rolled right becomes `256431`.
   The transition `(top, bottom, back, front, left, right)` reproduces that exact permutation.
3. A forward BFS marks every state reachable from `S` in `reachFromStart`.
   A reverse BFS from all 24 orientations on `T` marks every state that can reach `T` in `reachToTarget`.
   If `startState` is not in `reachToTarget`, no valid path exists and the program prints `Impossible`.
4. Keeping only vertices in both sets ensures every remaining cycle lies on some valid walk from `S` to `T`.
   Positive cycles cut off from `T` or unreachable from `S` are ignored.
5. Every edge weight is in `[-15, 12]`.
   If no active edge has weight above `0`, a max-heap Dijkstra run finds the longest path directly.
6. Otherwise, queue-based relaxation maintains a shortest-path tree of active states.
   Whenever edge `u -> v` improves `dist[v]`, the solver disassembles `v`'s old subtree and removes its nodes from the queue.
   Finding `u` inside `v`'s old subtree proves a positive cycle exists on an active walk, returning `Infinity`.
7. Disassembling stale subtrees keeps `dist[child] = dist[parent] + weight(parent, child)` true for every tree edge.
   Zero-weight cycles never satisfy `nd > dist[v]`, so they cannot cause a false `Infinity`.

| Term | Meaning |
| --- | --- |
| `orientPerms` | The 24 rotations of face slot indices `0..5` |
| `orientTrans` | Next orientation index for each `(orientation, direction)` pair |
| `bottomFace` | Die digit currently facing down in orientation `o` |
| `isActive` | True when a state is reachable from `S` and can reach `T` |
| `disassembleSubtree` | Clears stale descendants of `v` and checks whether `u` is among them |

## Code

Precomputed cube rotations for the four grid directions:

```nim
proc rotatePerm(perm: array[6, int]; dir: int): array[6, int] {.inline.} =
  case dir
  of 0:
    result = [perm[4], perm[5], perm[2], perm[3], perm[1], perm[0]]
  of 1:
    result = [perm[5], perm[4], perm[2], perm[3], perm[0], perm[1]]
  of 2:
    result = [perm[0], perm[1], perm[4], perm[5], perm[3], perm[2]]
  else:
    result = [perm[0], perm[1], perm[5], perm[4], perm[2], perm[3]]
```

Subtree disassembly and positive-cycle detection:

```nim
proc disassembleSubtree(rootNode, forbiddenNode: int): bool =
  var top = 0
  var child = firstChild[rootNode]
  firstChild[rootNode] = -1
  while child != -1:
    let nextChild = nextSibling[child]
    prevSibling[child] = -1
    nextSibling[child] = -1
    treeParent[child] = -1
    subStack[top] = child
    top += 1
    child = nextChild
  while top > 0:
    top -= 1
    let cur = subStack[top]
    if cur == forbiddenNode:
      return true
    inTree[cur] = false
    qRemove(cur)
    var sub = firstChild[cur]
    firstChild[cur] = -1
    while sub != -1:
      let nextSub = nextSibling[sub]
      prevSibling[sub] = -1
      nextSibling[sub] = -1
      treeParent[sub] = -1
      subStack[top] = sub
      top += 1
      sub = nextSub
  return false
```

Relaxation loop inside the active subgraph:

```nim
  while qHead != -1:
    let u = qPopFront()
    let du = dist[u]
    var e = activeAdjHead[u]
    while e != -1:
      let v = activeAdjTo[e]
      let nd = du + activeAdjWeight[e]
      if (not seenDist[v]) or nd > dist[v]:
        if v == startState or u == v:
          return "Infinity"
        if inTree[v]:
          if disassembleSubtree(v, u):
            return "Infinity"
          detachNode(v)
        seenDist[v] = true
        dist[v] = nd
        inTree[v] = true
        attachNode(u, v)
        qPushBack(v)
      e = activeAdjNext[e]
```

## Complexity

Let `C = N * M <= 100`, `V = 24 * C <= 2400`, and `E <= 4 * V <= 9600`.

- Graph build and both BFS passes take `O(V + E)` time per test case.
- When no active edge is positive, Dijkstra runs in `O((V + E) log V)` time.
- With positive edges, subtree-disassembly relaxation takes `O(V * E)` in the worst case and finishes quickly on grid graphs.
- Static arrays use `O(V + E)` memory across all test cases with no per-case heap allocations.
