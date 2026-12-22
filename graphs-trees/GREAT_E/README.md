# GREAT_E — The Great Escape (SPOJ)

https://www.spoj.com/problems/GREAT_E/

## Problem

Each test case gives an undirected road network, a maximum wait time `M`, a start intersection `S`, and a target intersection `E`. Each street has a travel duration `Wij` and a closing time `Tij`, or `INF` if it never closes.

Find the largest positive integer wait time `t <= M` for a path from `S` to `E`. Every street on that path must be finished strictly before it closes.

Input begins with the number of test cases `T`. Each case starts with `N`, `R`, and `M`.

The next `R` lines list `Ri`, `Rj`, `Wij`, and `Tij`. The last line of each case gives `S` and `E`.

For each case `i`, print `Case #i: Primo can escape in X minute(s)` when a positive wait time `X` exists. Otherwise print `Case #i: Primo can't escape`.

The table shows the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| Intersections `N` | `1 <= N <= 100,000` |
| Streets `R` | `1 <= R <= 100,000` |
| Maximum wait `M` | `1 <= M <= 100,000` |
| Endpoints `Ri`, `Rj`, `S`, `E` | `0 <= id < N` |
| Duration `Wij` and deadline `Tij` | `1 <= Wij, Tij <= 500`, or `Tij = INF` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Every intersection has at least one neighbor, and `E` is reachable from `S` in the underlying graph.

Sample input:

```text
4
3 2 100
0 1 30 40
1 2 10 40
0 2
3 2 100
0 1 30 INF
1 2 10 INF
0 2
4 3 100
0 1 20 INF
1 2 40 INF
2 3 50 120
0 3
2 1 100
0 1 1 2
0 1
```

Sample output:

```text
Case #1: Primo can't escape
Case #2: Primo can escape in 100 minute(s)
Case #3: Primo can escape in 9 minute(s)
Case #4: Primo can't escape
```

## Idea

Think of working backward from the last appointment to find the latest time you can leave home. We run one breadth-first search over `INF` streets followed by one reverse max-heap Dijkstra from `E` to `S`. Each intersection stores the single latest valid departure time `latestTime` from that node to `E`.

A naive search tries every candidate wait time with binary search and repeats Dijkstra from `S` on each guess. Working backward collapses all future deadlines into one scalar per node and solves each graph in a single pass.

## Why It Works

1. Waiting at an intermediate intersection only raises arrival times on later streets and never helps an earlier deadline.
2. Every street traversal takes `Wij >= 1` minutes, so leaving `u` at time `a` reaches `v` at `a + Wij` strictly later.
3. Crossing street `(u, v)` stays valid when `a + Wij < Tij`, which equals `a + Wij <= Tij - 1`.
4. Combining the street limit with `v`'s own limit gives `a <= min(Tij - 1, latestTime[v]) - Wij`.
5. Every relaxation satisfies `candTime <= curTime`, so popping the largest `latestTime` from a max-heap finalizes each node on its first pop.
6. Nodes that reach `E` using only `INF` streets have `latestTime = infTime`, so a breadth-first search marks them first.
7. Any positive wait time cannot pass through a node with `latestTime <= 0`, so initializing other nodes to `0` prunes dead states safely.
8. When `S` finishes with `latestTime[S] > 0`, the answer is `min(M, latestTime[S])`.

The table maps each formula term to its meaning.

| Term | Meaning |
| --- | --- |
| `limitVal = rawDeadline - 1` | Latest allowed arrival time at either end of a closing street |
| `infTime` | Sentinel value for nodes that reach `E` across only `INF` streets |
| `effLimit` | Smaller of `curTime` and `edgeLimit[edgeIdx]` along the reversed edge |
| `candTime = effLimit - edgeWeight[edgeIdx]` | Latest valid departure time from `nextNode` through this street |
| `bestWait` | Final value `min(maxWait, latestTime[startNode])`, requiring `bestWait > 0` |

This table traces sample case 3 (`N = 4`, `R = 3`, `M = 100`, `S = 0`, `E = 3`).

| Step | Node | Street Used | `effLimit` | `candTime` |
| --- | --- | --- | --- | --- |
| Start | `3` | none | `infTime` | `infTime` |
| Seed | `2` | `2-3`, `w=50`, `limit=119` | `119` | `69` |
| Pop `2` | `1` | `1-2`, `w=40`, `limit=infTime` | `69` | `29` |
| Pop `1` | `0` | `0-1`, `w=20`, `limit=infTime` | `29` | `9` |

Leaving `0` at `t = 9` reaches `3` at `t = 119 < 120`, so `9` is the maximum valid wait time.

## Code

The `readAllStdin` helper pulls all input bytes into one buffer with `readBuffer`.

```nim
proc readAllStdin(): string =
  var inputData = newString(readChunkBytes)
  var inputLen = 0
  while true:
    let freeBytes = inputData.len - inputLen
    if freeBytes < readChunkBytes:
      var growBytes = inputData.len
      if growBytes < readChunkBytes:
        growBytes = readChunkBytes
      inputData.setLen(inputData.len + growBytes)
    let gotBytes = stdin.readBuffer(addr inputData[inputLen], readChunkBytes)
    if gotBytes <= 0:
      break
    inputLen += gotBytes
  inputData.setLen(inputLen)
  result = inputData
```

It doubles capacity before a chunk read so total growth stays linear. Returning one trimmed string avoids line-by-line reads and handles missing trailing newlines.

The `readDeadline` helper reads either an `INF` marker or a numeric deadline.

```nim
proc readDeadline(inputData: string, scanPos: var int): int64 =
  skipSpaces(inputData, scanPos)
  let dataLen = inputData.len
  if scanPos < dataLen and (inputData[scanPos] == 'I' or inputData[scanPos] == 'i'):
    while scanPos < dataLen and inputData[scanPos] > ' ':
      inc scanPos
    return infTime
  result = readInt64(inputData, scanPos)
```

It skips ASCII whitespace so tabs, blank lines, and CRLF endings parse identically. Returning `infTime` keeps every edge deadline in one `int64` array.

The `solveCase` procedure runs the `INF` breadth-first search before seeding the max-heap.

```nim
  while queueHead < queueTail:
    let curNode = bfsQueue[queueHead]
    inc queueHead
    var edgeIdx = headEdge[curNode]
    while edgeIdx != -1:
      if edgeLimit[edgeIdx] == infTime:
        let nextNode = edgeTo[edgeIdx]
        if latestTime[nextNode] < infTime:
          latestTime[nextNode] = infTime
          if nextNode == startNode:
            return maxWait
          bfsQueue[queueTail] = nextNode
          inc queueTail
      edgeIdx = edgeNext[edgeIdx]
```

This loop marks every node that reaches `targetNode` without any closing street. Finding `startNode` here returns `maxWait` without touching the heap.

The main Dijkstra loop relaxes each street backward from the finalized node with the largest `latestTime`.

```nim
  while heapSize > 0:
    var curNode = 0
    var curTime = 0'i64
    heapPop(curNode, curTime)
    if curTime != latestTime[curNode]:
      continue
    if curNode == startNode:
      if curTime < maxWait:
        return curTime
      return maxWait
    var edgeIdx = headEdge[curNode]
    while edgeIdx != -1:
      let nextNode = edgeTo[edgeIdx]
      var effLimit = curTime
      let curLimit = edgeLimit[edgeIdx]
      if curLimit < effLimit:
        effLimit = curLimit
      let candTime = effLimit - edgeWeight[edgeIdx]
      if candTime > latestTime[nextNode]:
        latestTime[nextNode] = candTime
        heapPush(nextNode, candTime)
      edgeIdx = edgeNext[edgeIdx]
```

The stale check skips outdated heap entries without a separate visited array. Because `candTime <= curTime`, popping `startNode` returns the exact optimum clamped to `maxWait`.

Output writing collects formatted lines in `outputBuffer` and flushes in 256 KiB chunks.

```nim
    outputBuffer.add("Case #")
    outputBuffer.add($caseIdx)
    if bestWait > 0:
      outputBuffer.add(": Primo can escape in ")
      outputBuffer.add($bestWait)
      outputBuffer.add(" minute(s)\n")
    else:
      outputBuffer.add(": Primo can't escape\n")
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
```

Testing `bestWait > 0` matches sample case 4, where zero wait time prints `Primo can't escape`. Resetting the buffer with `setLen(0)` reuses memory across all cases.

## Complexity

The table reports time and space for each phase on one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(N + R)` | `O(input bytes)` |
| Build flat adjacency lists | `O(N + R)` | `O(N + R)` |
| `INF` breadth-first search | `O(N + R)` | `O(N)` |
| Reverse max-heap Dijkstra | `O((N + R) log N)` | `O(N + R)` |
| Buffered output | `O(1)` per case | `O(flushBlockBytes)` |
| Total per case | `O((N + R) log N)` | `O(N + R)` |

One reverse pass replaces `O(log M)` forward Dijkstra runs, removing the `log M` factor entirely.
