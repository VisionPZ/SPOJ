# ACAB — Police Business (SPOJ)

<https://www.spoj.com/problems/ACAB/>

## Problem

The input is a connected road map of cities and bidirectional roads. Cops keep arriving in cities and on roads, and each report toggles that place. For a criminal trip from city a to city b, count the cities or roads where one cop would block every route. Name the k-th such place in order of distance from a.

The first line holds N and M. The next M lines hold the two endpoints of each road. A single line holds Q, then Q query lines follow:

| Query | Meaning |
|---|---|
| `1 n` | toggle the cop in city n |
| `2 e` | toggle the cop on road e |
| `3 a b` | how many cities can block the trip a to b |
| `4 a b` | how many roads can block the trip a to b |
| `5 a b k` | the k-th blockable city, ordered by distance from a |
| `6 a b k` | the k-th blockable road, ordered by distance from a |

Types 3 to 6 each print one line. Type 5 or 6 prints -1 when k is larger than the number of blockable places. A place with a cop is never blockable, and a road's distance is the smaller distance of its endpoints.

| Item | Bound |
|---|---|
| Cities N | 1 to 100000 |
| Roads M | N to 100000 |
| Queries Q | 1 to 200000 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

N and Q drive the design: every query must be answered in logarithmic time.

Sample input:

```
9 10
1 2
1 3
2 4
2 5
4 5
4 6
3 7
3 8
7 8
8 9
10
3 6 9
4 6 9
5 6 9 2
6 6 9 2
1 2
5 6 9 2
2 1
6 6 9 2
1 2
5 6 9 2
```

Sample output:

```
5
4
2
1
1
2
2
```

## Idea

Picture the map as a highway network and the blockable places as the single junctions that every route from a to b must cross. A clerk with the map would erase one city and re-check the trip, then repeat for each candidate.

The aha moment: a city is blockable when it is a cut vertex on the a-b path of the block-cut tree. A road is blockable when it is a bridge on the a-b path of the bridge tree.

The algorithm has three parts. Tarjan's DFS builds the biconnected components and marks the bridges. The block-cut tree joins each city to the components that contain it, and the bridge tree shrinks each 2-edge-connected component to one node. Each query is then a tree path query, answered with an Euler tour, a Fenwick tree and binary lifting.

Each toggle costs O(log N), each count costs O(log N), and each k-th lookup costs O(log² N).

The naive way is slower because it re-checks connectivity per candidate. One BFS costs O(N + M), and trying every city turns one query into O(N(N + M)) work.

The takeaway: separating places are tree nodes on a path, so the graph questions become path-rank questions.

## Why It Works

1. Removing city c disconnects a from b exactly when c lies on every a-b path, and the statement excludes a and b themselves.
2. In the block-cut tree, every a-b path passes through the same sequence of cut vertices, and each one separates a from b.
3. A road blocks the trip exactly when it is a bridge on every a-b path. The bridge tree carries the road questions the same way.
4. Along either tree path, the distance from a strictly increases, so path order is distance order and the stated tie-break never triggers.
5. An Euler tour turns "add one to a node" into a range update over that node's subtree. A Fenwick point query then reads the number of active nodes from the root to v.
6. A path count is `pref(a) + pref(b) - 2*pref(lca) + active(lca)`, because the lca prefix is subtracted twice.
7. The k-th active node from a is the highest ancestor whose prefix reaches `pref(a) - k + 1`, found by binary lifting.

| Term | Meaning |
|---|---|
| `pref(v)` | active separating nodes on the root path to v |
| `pref(a) + pref(b) - 2*pref(l)` | path nodes with the lca counted twice |
| `+ active(l)` | count the lca once |
| `need = pref(a) - k + 1` | prefix value that the k-th active node from a must reach |

The shipped program prints `5 4 2 1 1 2 2` on the sample. The first query asks which cities separate 6 from 9:

| City | Distance from 6 | Rank on the path |
|---|---|---|
| 4 | 1 | first |
| 2 | 2 | second |
| 1 | 3 | third |
| 3 | 4 | fourth |
| 8 | 5 | fifth |

Each rank matches its distance, so the k-th answer is a rank lookup on the path.

## Code

The input layer reads all of stdin once and parses integers with a hand scanner.

```
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

Tarjan's loop pops one biconnected component when a child's low value reaches the parent's entry time.

```
        if low[v] >= tin[p]:
          let blockId = blockCut.len
          blockCut.add @[]
          let stamp = blockId + 1
          let stopEdge = parentArc[v] shr 1
          while true:
            let e = edgeStack[edgeStack.len - 1]
            edgeStack.setLen edgeStack.len - 1
            let x = roadFrom[e]
            let y = roadTo[e]
            if mark[x] != stamp:
              mark[x] = stamp
              blockCut[blockId].add x
              blockCut[x].add blockId
            if mark[y] != stamp:
              mark[y] = stamp
              blockCut[blockId].add y
              blockCut[y].add blockId
            if e == stopEdge:
              break
```

A toggle updates the subtree range, so a point query reads the active count on the root path.

```
proc setVal(s: var TreeSolver, x: int, newVal: int) =
  let delta = newVal - s.val[x]
  if delta == 0:
    return
  s.val[x] = newVal
  s.fw.add(s.tin[x] + 1, delta)
  s.fw.add(s.tout[x] + 2, -delta)
```

The count is two prefix reads plus the lca correction.

```
proc countNodes(s: TreeSolver, a: int, b: int): int =
  let l = s.lca(a, b)
  s.pref(a) + s.pref(b) - 2 * s.pref(l) + s.val[l]
```

The k-th lookup climbs while the prefix still reaches the needed rank.

```
  let upCount = pa - pl + s.val[l]
  if k <= upCount:
    let need = pa - k + 1
    var x = a
    var j = s.LOG - 1
    while j >= 0:
      let c = s.up[j][x]
      if s.depth[c] >= s.depth[l] and s.pref(c) >= need:
        x = c
      dec j
    return x
```

Non-bridge roads merge their endpoints, and each bridge becomes one edge of the bridge tree.

```
for i in 0..<roadCount:
  if isBridge[i]:
    let a = componentId[roadFrom[i]]
    let b = componentId[roadTo[i]]
    bridgeTree[a].add b
    bridgeTree[b].add a
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Tarjan decomposition | O(N + M) | O(N + M) |
| Tree build and lifting | O((N + M) log N) | O((N + M) log N) |
| Each toggle | O(log N) | O(1) |
| Each count query | O(log N) | O(1) |
| Each k-th query | O(log² N) | O(1) |
| Total | O((N + M) log N + Q log² N) | O((N + M) log N) |

The total is O((N + M) log N + Q log² N) time and O((N + M) log N) space. A per-candidate BFS answers one query in O(N(N + M)), which is far past the limit at these bounds.
