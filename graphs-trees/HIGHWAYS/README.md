# HIGHWAYS — Highways (SPOJ)

<https://www.spoj.com/problems/HIGHWAYS/>

## Problem

Given an undirected weighted graph of cities and highways, find the minimum travel time from start city `s` to target city `t`, or output `NONE` if unreachable.

Input starts with case count, then each case gives `n`, `m`, `s`, `t` followed by `m` edges `(u, v, w)`. Output prints one integer or `NONE` per test case.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| cities `n` | `2 <= n <= 100 000` |
| highways `m` | `1 <= m <= 100 000` |
| travel time `w` | `1 <= w <= 1000` |
| judge limits | 1 s, 1536 MB |

One flat-array Dijkstra run settles each sparse graph well under the 1 s limit.

Sample in, sample out:

```
2
4 2 1 4
1 2 5
3 4 5
4 4 1 4
1 2 5
2 3 5
3 4 5
4 2 6
```

```
NONE
11
```

## Idea

Always expand the unvisited city with the smallest known travel time, like ripples spreading fastest along short highways until the first ripple reaches `t`.

The algorithm is Dijkstra's shortest-path search stored in flat forward-star edge arrays and a custom binary min-heap. Reusing all arrays across test cases avoids dynamic per-vertex vector allocations.

Checking all paths or running Bellman-Ford relaxes `m` edges up to `n` rounds (`O(n * m)`), which times out at `n = m = 100 000`.

## Why It Works

Two facts ensure correctness and speed.

1. Every edge weight is positive (`w >= 1`), so the first time `curCity` leaves the min-heap with `curDist == dist[curCity]`, `curDist` is final.
2. Stopping as soon as `curCity == endCity` exits early without draining the rest of the heap.

This table lists the flat-graph arrays.

| array | role |
|---|---|
| `headEdge` | index of first edge leaving each city (`-1` if none) |
| `edgeTo`, `edgeWeight`, `edgeNext` | linked half-edges stored contiguously |
| `heapDist`, `heapNode` | binary min-heap entries |

Trace the second sample (`1 -> 2` cost 5, `2 -> 4` cost 6):

```
pop (0, 1)  -> push (5, 2)
pop (5, 2)  -> push (10, 3), push (11, 4)
pop (10, 3) -> 10 + 5 >= 11 (skip)
pop (11, 4) -> curCity == endCity -> answer 11
```

Skipping stale heap entries (`if curDist != dist[curCity]: continue`) avoids decrease-key bookkeeping while keeping heap depth logarithmic.

## Code

**Binary min-heap.** Pair arrays `heapDist` and `heapNode` grow once and reset `heapLen = 0` per case.

```nim
proc heapPush(heapDist: var seq[int64], heapNode: var seq[int], heapLen: var int, dist: int64, node: int) =
  if heapLen >= heapDist.len:
    heapDist.add dist
    heapNode.add node
  else:
    heapDist[heapLen] = dist
    heapNode[heapLen] = node
  var idx = heapLen
  heapLen = heapLen + 1
  while idx > 0:
    let parent = (idx - 1) shr 1
    if heapDist[parent] <= heapDist[idx]:
      break
    swap(heapDist[parent], heapDist[idx])
    swap(heapNode[parent], heapNode[idx])
    idx = parent
```

Each push and pop swaps at most `log2(2m)` levels with zero object allocations.

**Dijkstra sweep.** Forward-star links walk every neighbor of `curCity` until `endCity` pops.

```nim
  while heapLen > 0:
    var curDist = 0'i64
    var curCity = 0
    heapPop(heapDist, heapNode, heapLen, curDist, curCity)
    if curCity == endCity:
      break
    if curDist != dist[curCity]:
      continue
    var cursor = headEdge[curCity]
    while cursor != -1:
      let nextCity = edgeTo[cursor]
      let candDist = curDist + int64(edgeWeight[cursor])
      if candDist < dist[nextCity]:
        dist[nextCity] = candDist
        heapPush(heapDist, heapNode, heapLen, candDist, nextCity)
      cursor = edgeNext[cursor]
```

Using `unreachableDist = 1_000_000_000_000'i64` exceeds any simple path (`10^5 * 10^3 = 10^8`), cleanly separating `NONE` from valid times.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| graph build | `O(n + m)` array writes | `O(n + m)` reusable arrays |
| Dijkstra search | `O((n + m) log m)` | `O(m)` heap arrays |
| output write | one write per 128 KiB block | 128 KiB |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O((n + m) log m)` per case |
| space | `O(n + m + input bytes)` |

Unweighted BFS does not handle differing edge weights, and Bellman-Ford costs `O(n * m)` worst case instead of `O((n + m) log m)`.
