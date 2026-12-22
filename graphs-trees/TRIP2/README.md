# TRIP2 — A Famous King’s Trip (SPOJ)

https://www.spoj.com/problems/TRIP2/

## Problem

You are given a simple undirected graph of cities and bidirectional roads. Remove exact two roads so the remaining graph is connected and admits a closed tour that traverses every remaining road once and visits every city at least once.

Multiple test cases follow until end of file. Each test case starts with `n` and `m` (`1 <= n, m <= 200000`). The next `m` lines list edges `(a, b)` numbered `1` to `m`, with `1 <= a, b <= n`, `a != b`, and no duplicate edges.

For each case, print `Case k: YES` followed by the two removed edge indices `X Y` (`X < Y`), or print `Case k: NO`. If multiple valid pairs exist, pick the lexicographically smallest `(X, Y)`.

This table lists the stated limits for the problem.

| Limit | Value |
| --- | --- |
| Cities (`n`) | `1 <= n <= 200000` |
| Roads (`m`) | `1 <= m <= 200000` |
| Input format | Multiple cases until EOF |
| Time limit | 10 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

A single case with `n = 4, m = 6` has four cities of degree 3.

```text
4 6
1 2
1 3
1 4
2 3
2 4
3 4
```

Output matches the example format verbatim.

```text
Case 1: YES
1 6
```

## Idea

Think of crossing out two lines on a street map so every intersection ends up with an even number of streets still attached. Degree parity (even or odd edge count) narrows the answer to at most three edge pairs or the common neighbors of two odd cities.

A connected graph has a closed Eulerian tour (a loop crossing every edge once) if and only if every city has even degree. Because the graph is simple, removing two distinct edges flips the parity of either four cities or two cities. So the algorithm inspects only those two cases, checks connectivity without rebuilding the graph per candidate, and runs in `O(n + m)` time per case.

Checking all `m * (m - 1) / 2` pairs takes `O(m^3)` time, which fails for `m = 200000`. Checking degree parity and graph cuts drops the total work to linear time.

## Why It Works

1. Any valid graph after two deletions has even degree at least 2 at every city, so `m >= n + 2` is required.
2. Two distinct edges in a simple graph cannot share both endpoints. If they are disjoint, they flip four odd cities. If they share a middle city `midCity`, they flip two odd cities `startCity` and `targetCity` while keeping `midCity`'s parity unchanged.
3. With four odd cities, there are at most three ways to pair them with existing edges. A breadth-first search checks each sorted pair and keeps the first one that keeps all `n` cities connected.
4. With two odd cities, any bridge (an edge whose removal splits the graph) leaves an odd degree sum on each side. Each side then contains at least one odd city, separating `startCity` and `targetCity`. So the graph must be connected and bridge-free.
5. In a bridge-free graph rooted by depth-first search at `startCity`, deleting `(startCity, midCity)` and `(midCity, targetCity)` disconnects the graph in only two cases. First, `degree[midCity] == 2`, which isolates `midCity`. Second, `midCity` is a cut vertex (removing it splits the graph), `targetCity` lies in the same ancestor component as `startCity`, and `midCity` has only two edges into that ancestor component.

This table defines the depth-first search terms used to test each common neighbor `midCity`.

| Term | Meaning |
| --- | --- |
| `tin[city]` | Discovery order from `startCity` |
| `low[city]` | Lowest `tin` reachable from `city`'s subtree via one back-edge |
| `upTo[child]` | Edges between `parent[child]` and `child`'s subtree |
| `sepEdges[city]` | Total `upTo[child]` over children with `low[child] >= tin[city]` |
| `onPathChild[city]` | Child of `city` on the tree path to `targetCity`, or `0` |

Subtracting `sepEdges[midCity]` from `degree[midCity]` gives the exact count of edges between `midCity` and `startCity`'s component.

### Worked Example

Consider the sample input with `n = 4` and `m = 6`. Every city has degree 3, so the odd list is `[1, 2, 3, 4]`.

This table checks the three disjoint pairings of those four odd cities.

| Pairing | Edge indices | Remaining graph |
| --- | --- | --- |
| `(1, 2)` and `(3, 4)` | `(1, 6)` | 4-cycle `1-3-2-4-1`, connected |
| `(1, 3)` and `(2, 4)` | `(2, 5)` | 4-cycle `1-2-3-4-1`, connected |
| `(1, 4)` and `(2, 3)` | `(3, 4)` | 4-cycle `1-2-4-3-1`, connected |

All three keep the graph connected, so the lexicographically smallest pair `(1, 6)` wins.

Now consider an eight-city graph with two odd cities `1` and `3`, where `degree[2] = 4` and edges are `(1,2),(2,3),(3,4),(4,1),(2,5),(5,6),(6,2),(1,7),(7,8),(8,3)`. City `2` is a cut vertex with separated triangle `{5, 6}`, so `sepEdges[2] = 2`. City `3` stays in city `1`'s component via path `1-7-8-3`, and `degree[2] - sepEdges[2] = 4 - 2 = 2`. Deleting `(1, 2)` and `(2, 3)` splits off `{2, 5, 6}`, so the answer is `NO`.

## Code

Bulk input reads stdin once into a single string and scans unsigned integers by index. This avoids stream overhead and handles blank lines, tabs, leading zeros, and missing final newlines. Cost is `O(input bytes)`.

```nim
proc readAllInput(): string =
  result = newStringOfCap(flushBlockBytes * 4)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    result.add lineBuffer
    result.add '\n'

proc nextInt(inputData: string, scanPos: var int, parsedValue: var int32): bool =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    scanPos += 1
  if scanPos >= totalLen:
    return false
  var accum = 0
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code < firstDigitValue or code > lastDigitValue:
      break
    accum = accum * 10 + (code - firstDigitValue)
    scanPos += 1
  parsedValue = int32(accum)
  return true
```

Output accumulates into one growable string and flushes every 256 KiB (`1 shl 18`) plus once at exit. This keeps memory bounded and avoids per-line writes. Cost is `O(output bytes)`.

```nim
proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len >= flushBlockBytes or (forceFlush and outputBuffer.len > 0):
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendAnswer(outputBuffer: var string, caseIndex: int, possible: bool,
                  firstEdge: int32, secondEdge: int32) =
  outputBuffer.add "Case "
  outputBuffer.add $caseIndex
  if possible:
    outputBuffer.add ": YES\n"
    outputBuffer.add $firstEdge
    outputBuffer.add ' '
    outputBuffer.add $secondEdge
    outputBuffer.add '\n'
  else:
    outputBuffer.add ": NO\n"
  flushBuffer(outputBuffer, false)
```

For four odd cities, the solver records at most six edges inside the odd set and tests up to three sorted pairings. A stamped breadth-first search skips clearing the visited array across runs. Cost is `O(n + m)`.

```nim
  for candIdx in 0 ..< candCount:
    if isConnectedWithoutPair(state, vertexCount, candFirst[candIdx], candSecond[candIdx]):
      bestFirst = candFirst[candIdx]
      bestSecond = candSecond[candIdx]
      return true
  return false
```

For two odd cities, an iterative depth-first search avoids call-stack overflow on a 200000-city chain. It detects bridges, tracks `activeChild[nextCity]` for each back-edge, and sums `sepEdges[parCity]` for separated subtrees. Cost is `O(n + m)`.

```nim
  while stackTop >= 0:
    let curCity = state.stackNodes[stackTop]
    let halfIdx = state.curEdge[curCity]
    if halfIdx == noEdge:
      stackTop -= 1
      if curCity != startCity:
        let parCity = state.parent[curCity]
        if state.low[curCity] < state.low[parCity]:
          state.low[parCity] = state.low[curCity]
        if state.low[curCity] > state.tin[parCity]:
          hasBridge = true
          break
        if state.low[curCity] >= state.tin[parCity]:
          state.hasSepChild[parCity] = true
          state.sepEdges[parCity] += state.upTo[curCity]
      continue
    state.curEdge[curCity] = state.edgeNext[halfIdx]
    if halfIdx == state.parentHalfEdge[curCity]:
      continue
    let nextCity = state.edgeTo[halfIdx]
    if state.tin[nextCity] == 0:
      timer += 1
      state.tin[nextCity] = timer
      state.low[nextCity] = timer
      state.parent[nextCity] = curCity
      state.parentHalfEdge[nextCity] = halfIdx xor 1
      state.activeChild[curCity] = nextCity
      state.upTo[nextCity] = 1
      visitedCount += 1
      stackTop += 1
      state.stackNodes[stackTop] = nextCity
    elif state.tin[nextCity] < state.tin[curCity]:
      if state.tin[nextCity] < state.low[curCity]:
        state.low[curCity] = state.tin[nextCity]
      let childCity = state.activeChild[nextCity]
      state.upTo[childCity] += 1
```

After checking connectivity and bridges, the loop marks neighbors of `startCity` and walks neighbors of `targetCity`. Each common neighbor is tested in `O(1)` time without touching the rest of the graph. Cost is `O(degree[startCity] + degree[targetCity])`.

```nim
  halfIdx = state.head[targetCity]
  while halfIdx != noEdge:
    let midCity = state.edgeTo[halfIdx]
    let firstId = state.edgeFromStart[midCity]
    if firstId != 0:
      let secondId = (halfIdx shr 1) + 1
      var valid = true
      if state.degree[midCity] == 2:
        valid = false
      elif state.hasSepChild[midCity]:
        let pathChild = state.onPathChild[midCity]
        let targetInUp = (pathChild == noCity) or (state.low[pathChild] < state.tin[midCity])
        if targetInUp and (state.degree[midCity] - state.sepEdges[midCity] == 2):
          valid = false
      if valid:
        var lowId = firstId
        var highId = secondId
        if lowId > highId:
          swap(lowId, highId)
        if lowId < bestFirst or (lowId == bestFirst and highId < bestSecond):
          bestFirst = lowId
          bestSecond = highId
    halfIdx = state.edgeNext[halfIdx]
```

## Complexity

This table summarizes time and space cost for each phase of one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Read input and build adjacency lists | `O(n + m)` | `O(n + m)` |
| Four-odd check (at most 3 BFS runs) | `O(n + m)` | `O(n)` |
| Two-odd iterative DFS and neighbor scan | `O(n + m)` | `O(n)` |
| Buffered output | `O(1)` per case | `O(1)` block |
| Total per case | `O(n + m)` | `O(n + m)` |

Testing every edge pair with a fresh connectivity search would take `O(m^2 (n + m))` time, while this approach stays linear.
