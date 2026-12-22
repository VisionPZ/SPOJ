# CODESPTI — Repairing Roads (SPOJ)

https://www.spoj.com/problems/CODESPTI/

## Problem

You receive a tree (connected graph with no cycles) of `N` cities and `N - 1` two-way roads. Find the smallest number of robots needed to repair every road once, where each robot moves only to an adjacent unrepaired road sharing a city.

**Input:** An integer `T` gives the number of test cases. Each case starts with city count `N`, followed by `N - 1` pairs `ai bi` for roads between cities `0` and `N - 1`.

**Output:** Print one line per test case with the minimum number of robots.

The table below lists the statement bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 20` |
| Cities per case `N` | `1 <= N <= 10000` |
| City indices `ai, bi` | `0 <= ai, bi < N` |
| Time limit | `100 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

All test cases fit in small integers, while the tight `100 ms` clock demands linear time and fast I/O.

**Sample input:**

```text
3
4
0 1
0 2
0 3
6
0 1
1 2
2 3
2 4
4 5
7
0 1
1 2
2 3
2 4
4 5
3 6
```

**Sample output:**

```text
1
1
2
```

## Idea

Think of each road as a spare pipe segment at a hub: free segments splice into any open line. The algorithm roots the tree at city `0` and runs an iterative bottom-up greedy pass with three states (`edgeFree`, `edgeOpen`, `edgeClosed`).

Every city processes each child road once in constant time, giving `O(N)` work per test case. A naive search over all road orderings in the line graph (a graph whose vertices represent roads) takes exponential time. Bottom-up state merging finds the exact minimum in one linear pass.

## Why It Works

Rooting the tree at city `0` lets each non-root city classify the single road leading to its parent city.

1. All roads at one city form a clique (every pair shares that city), so any two can sit adjacent in a route.
2. An `edgeFree` child road touches nothing below it, so it splices into any route crossing the parent city for free.
3. An `edgeOpen` child road holds one route end below it, so pairing two `edgeOpen` children merges two routes into one.
4. A child road with state `edgeClosed` already sits inside a finished route from below and accepts no more connections at the parent city.
5. At a non-root city with no `edgeOpen` children, all `edgeFree` children chain together through the parent road into one `edgeOpen` route.
6. At a non-root city with `openCount >= 1` open children, pairing them consumes `openCount shr 1` robots and splices every `edgeFree` child inside a route.
7. An odd `openCount` sends one end up as `edgeOpen`. An even `openCount` splices the parent road between a pair as `edgeClosed`.

The table below maps each child count at a city to the resulting robot increment and parent-edge state.

| Role | `openCount` | `freeCount` | Robots added | Parent edge state |
| :--- | :--- | :--- | :--- | :--- |
| Non-root | `0` | `0` | `0` | `edgeFree` |
| Non-root | `0` | `>= 1` | `0` | `edgeOpen` |
| Non-root | odd (`>= 1`) | any | `openCount shr 1` | `edgeOpen` |
| Non-root | even (`>= 2`) | any | `openCount shr 1` | `edgeClosed` |
| Root | `0` | `0` | `0` | none |
| Root | `0` | `>= 1` | `1` | none |
| Root | `>= 1` | any | `(openCount + 1) shr 1` | none |

When `N = 1`, zero roads exist, so the program returns `0` immediately without building the graph.

The trace below walks the third sample case in reverse BFS order `[0, 1, 2, 3, 4, 6, 5]`.

| City | Parent | `freeCount` | `openCount` | Robots added | Running total | Parent edge state |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `5` | `4` | `0` | `0` | `0` | `0` | `edgeFree` |
| `6` | `3` | `0` | `0` | `0` | `0` | `edgeFree` |
| `4` | `2` | `1` | `0` | `0` | `0` | `edgeOpen` |
| `3` | `2` | `1` | `0` | `0` | `0` | `edgeOpen` |
| `2` | `1` | `0` | `2` | `1` | `1` | `edgeClosed` |
| `1` | `0` | `0` | `0` | `0` | `1` | `edgeFree` |
| `0` (root) | none | `1` | `0` | `1` | `2` | none |

City `2` splices road `(1, 2)` between branches `3` and `4`. Road `(0, 1)` stays alone for the second robot.

## Code

Bulk input reads stdin in fixed chunks and appends raw bytes into one string.

```nim
proc loadAllInput() =
  while true:
    let gotBytes = stdin.readBuffer(addr readChunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + gotBytes)
    copyMem(addr inputData[prevLength], addr readChunk[0], gotBytes)
```

Chunked reads avoid one syscall per line and keep line endings harmless. It costs `O(B)` time and space for `B` input bytes.

The hand scanner parses non-negative integers directly from the input buffer.

```nim
proc nextInt(): int {.inline.} =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var value = 0
  while scanPos < dataLength:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  value
```

Skipping bytes at or below ASCII `32` handles spaces, tabs, CRLF, and blank lines without splitting tokens. Leading zeros and missing trailing newlines parse cleanly in `O(digits)` time.

Buffered output collects lines and writes in `256 KiB` blocks with one final flush.

```nim
proc flushOutput() {.inline.} =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendLine(value: int) {.inline.} =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
```

Reusing `outputBuffer` via `setLen(0)` avoids repeated allocations and caps buffer memory at `flushBlockBytes`.

The graph builder loads each tree into flat forward-star arrays hoisted outside the test-case loop.

```nim
  let cityCount = nextInt()
  if cityCount <= 1:
    return 0
  for cityIndex in 0 ..< cityCount:
    headEdge[cityIndex] = -1'i32
    parentCity[cityIndex] = -1'i32
  var edgeCount = 0'i32
  for _ in 1 ..< cityCount:
    let firstCity = nextInt()
    let secondCity = nextInt()
    edgeTarget[int(edgeCount)] = int32(secondCity)
    nextEdge[int(edgeCount)] = headEdge[firstCity]
    headEdge[firstCity] = edgeCount
    inc edgeCount
    edgeTarget[int(edgeCount)] = int32(firstCity)
    nextEdge[int(edgeCount)] = headEdge[secondCity]
    headEdge[secondCity] = edgeCount
    inc edgeCount
```

Resetting only `0 ..< cityCount` prevents stale state from earlier cases without clearing the whole array. Storing `2 * (cityCount - 1)` directed edges keeps construction strictly `O(N)`.

Iterative breadth-first search records parent pointers and a top-down visit order from city `0`.

```nim
  var orderSize = 1
  bfsOrder[0] = 0'i32
  parentCity[0] = 0'i32
  var queueIndex = 0
  while queueIndex < orderSize:
    let city = int(bfsOrder[queueIndex])
    inc queueIndex
    var edgeIndex = int(headEdge[city])
    while edgeIndex != -1:
      let neighbor = int(edgeTarget[edgeIndex])
      if parentCity[neighbor] == -1'i32:
        parentCity[neighbor] = int32(city)
        bfsOrder[orderSize] = int32(neighbor)
        inc orderSize
      edgeIndex = int(nextEdge[edgeIndex])
```

An explicit queue prevents stack overflow on a `10000`-city path. Setting `parentCity[0] = 0` stops the traversal from revisiting the root through any neighbor.

The reverse loop walks `bfsOrder` bottom-up, counts child states, and applies the exact merge rule.

```nim
  var robotCount = 0
  for orderIndex in countdown(orderSize - 1, 0):
    let city = int(bfsOrder[orderIndex])
    let parent = int(parentCity[city])
    var freeCount = 0
    var openCount = 0
    var edgeIndex = int(headEdge[city])
    while edgeIndex != -1:
      let neighbor = int(edgeTarget[edgeIndex])
      if neighbor != parent:
        let childState = edgeState[neighbor]
        if childState == edgeFree:
          inc freeCount
        elif childState == edgeOpen:
          inc openCount
      edgeIndex = int(nextEdge[edgeIndex])
    if orderIndex == 0:
      if openCount == 0:
        if freeCount > 0:
          inc robotCount
      else:
        robotCount += (openCount + 1) shr 1
    else:
      if openCount == 0:
        if freeCount == 0:
          edgeState[city] = edgeFree
        else:
          edgeState[city] = edgeOpen
      else:
        robotCount += openCount shr 1
        if (openCount and 1) != 0:
          edgeState[city] = edgeOpen
        else:
          edgeState[city] = edgeClosed
  robotCount
```

Using `edgeState` only after processing all children guarantees no uninitialized state is read. The loop visits every undirected road twice total, keeping its cost `O(N)`.

## Complexity

The table below gives time and space per phase for `T` cases, total cities `S = sum(N)`, and input size `B` bytes.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input and scan | `O(B)` | `O(B)` |
| Build flat adjacency arrays | `O(S)` | `O(max N)` |
| Iterative BFS order | `O(S)` | `O(max N)` |
| Bottom-up state merge | `O(S)` | `O(max N)` |
| Buffered output | `O(T)` | `O(flushBlockBytes)` |
| **Total** | **`O(B + S)`** | **`O(B + max N + flushBlockBytes)`** |

In Big O terms, the solver runs in linear time `O(B + S)` and linear input memory with constant working memory per city.

A naive minimum path cover search over the line graph explores subsets of roads and grows exponentially with `N`. One linear pass over flat arrays stays well inside the `100 ms` limit.
