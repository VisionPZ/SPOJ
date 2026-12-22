# DIST2 — Jimmy's Travel Plan (SPOJ)

https://www.spoj.com/problems/DIST2/

## Problem

You are given an undirected multigraph of cities and paths, followed by pairs of cities.
For each query pair, report the shortest distance and the count of distinct shortest routes when the distance is at most two.

The first line holds the number of test cases.
Each test case starts with city count `N` and path count `M`, followed by `M` undirected edge pairs `(A, B)` numbered `1` to `N`.
Parallel paths count as distinct, and a blank line separates test cases.

Next comes query count `Q` and `Q` pairs `(A, B)`.
For each test case, print `Case #k:` first, then one line per query.
Print `d c` when shortest distance `d` is `0`, `1`, or `2`, or `The pair of cities are not connected or too far away.` otherwise.

The table below lists the problem limits.

| Parameter | Limit |
| :--- | :--- |
| Cities `N` | `N <= 100000` |
| Paths `M` | `M <= 200000` |
| Queries `Q` | `Q <= 100000` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

A query can reach up to `100000 * 100000 = 10^10` length-two routes, so counts need 64-bit integers.

Sample input:

```
2
5 7
1 2
2 3
3 4
4 5
2 5
2 4
1 2
4
1 4
1 2
5 3
5 4

2 0
2
1 1
1 2
```

Sample output:

```
Case #1:
2 2
1 2
2 2
1 1
Case #2:
0 1
The pair of cities are not connected or too far away.
```

## Idea

Merge duplicate roads into one weighted road, then group every query under its busier endpoint so you scan the quieter one.
This works like two people comparing contact lists.
The larger list goes on a table once, and the smaller list checks each entry against it.

The program uses offline degree-ranked batching with a stamp array (an integer mark that avoids clearing memory between groups) and a per-group answer cache.
Each distinct undirected edge is loaded into the table at most once, and each non-adjacent query scans only its lower-degree endpoint.
A naive per-query scan of both endpoints wastes work on hubs and repeats identical heavy pairs.

## Why It Works

1. Self-loops never create a shortest route between distinct cities and never beat distance `0` for identical cities, so dropping them preserves every answer.
2. Parallel edges between cities `u` and `v` combine into one simple edge whose weight equals their multiplicity `w(u, v)`.
3. Every length-two route between non-adjacent cities `u` and `v` passes through a common neighbor `m`, contributing `w(u, m) * w(v, m)` distinct routes.
4. Ordering each query as `(lowDegRank, highDegRank)` with `highDegRank` smaller (higher degree) guarantees the scanned side never exceeds the table side.
5. Remapping cities by decreasing simple degree packs busy cities and shared hubs into low indices, keeping active `nbrState` lookups inside small CPU cache lines.
6. Caching answered `(lowDegRank, highDegRank)` pairs inside the active stamp answers duplicate queries in constant time.
7. Computing `matchFlag * edge.weight * neighborEntry.weight` without a branch removes branch mispredictions when roughly half the neighbors match.

Each term in the shortest-route rule maps to one case below.

| Case | Condition | Distance | Route Count |
| :--- | :--- | :--- | :--- |
| Same city | `u = v` | `0` | `1` |
| Direct edge | `w(u, v) > 0` | `1` | `w(u, v)` |
| Two-step path | `w(u, v) = 0` and `sum > 0` | `2` | `sum w(u, m) * w(v, m)` |
| Too far | `w(u, v) = 0` and `sum = 0` | none | far message |

The sum runs over every common neighbor `m`, and counts use `int64` because `(M / 2)^2 = 10^10` exceeds 32-bit integers.

Worked example on Sample 1 (`N = 5`, `M = 7`, after merging `(1, 2)` twice to weight `2`):

| Step | Data | Result |
| :--- | :--- | :--- |
| Unique edges | `(1,2):2, (2,3):1, (2,4):1, (2,5):1, (3,4):1, (4,5):1` | 6 simple edges |
| Simple degrees | `1:1, 2:4, 3:2, 4:3, 5:2` | city `2` is busiest |
| Degree ranks | `2->0, 4->1, 3->2, 5->3, 1->4` | lower rank means higher degree |
| Query `(1, 4)` | `low=1 (rank 4)`, `high=4 (rank 1)`, via `2: 2*1` | `2 2` |
| Query `(1, 2)` | `low=1 (rank 4)`, `high=2 (rank 0)`, direct edge | `1 2` |
| Query `(5, 3)` | `low=5 (rank 3)`, `high=3 (rank 2)`, via `2: 1*1, 4: 1*1` | `2 2` |
| Query `(5, 4)` | `low=5 (rank 3)`, `high=4 (rank 1)`, direct edge | `1 1` |

Every query matches the sample output byte for byte.

## Code

Bulk input reader (`readAllStdin`) pulls the full stream once in 256 KiB chunks.

```nim
proc readAllStdin(): string =
  result = newStringOfCap(initialInputCap)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)
```

`initialInputCap` reserves 1 MiB up front so growth stays linear.
`bytesRead <= 0` stops cleanly at EOF with or without a trailing newline.
Total cost is `O(input bytes)`.

Digit scanner (`nextInt`) reads non-negative integers straight from the buffer without allocating tokens.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value
```

Skipping non-digits handles blank lines, tabs, extra spaces, and `CRLF` endings automatically.
`firstDigitValue` equals `48` (ASCII `'0'`).
Total cost is `O(input bytes)`.

Edge compression merges parallel edges and drops self-loops in linear time.

```nim
    var uniqCount = 0
    for lowCity in 1 .. cityCount:
      let startPos = int(bucketHead[lowCity])
      let endPos = int(bucketHead[lowCity + 1])
      for scanIdx in startPos ..< endPos:
        let highCity = int(bucketTargets[scanIdx])
        if seenStamp[highCity] != int32(lowCity):
          seenStamp[highCity] = int32(lowCity)
          seenEdgeIdx[highCity] = int32(uniqCount)
          uniqLeft[uniqCount] = int32(lowCity)
          uniqRight[uniqCount] = int32(highCity)
          uniqWeight[uniqCount] = 1
          inc degree[lowCity]
          inc degree[highCity]
          inc uniqCount
        else:
          inc uniqWeight[int(seenEdgeIdx[highCity])]
```

Bucketed by `lowCity`, each canonical edge `(lowCity, highCity)` visits `seenStamp[highCity]` using `lowCity` as the stamp.
This avoids clearing `seenStamp` inside the loop and avoids sorting edges.
Cost is `O(N + M)`.

Counting sort assigns rank `0` to the highest-degree city and higher ranks to quieter cities.

```nim
    var rankCursor = 0'i32
    for degVal in countdown(maxDeg, 0):
      let bucketLen = degBucket[degVal]
      degBucket[degVal] = rankCursor
      rankCursor += bucketLen

    for city in 1 .. cityCount:
      let cityDeg = int(degree[city])
      degRank[city] = degBucket[cityDeg]
      inc degBucket[cityDeg]
```

Scanning `maxDeg` down to `0` keeps the permutation stable and linear.
All hubs land at the front of `nbrState` for cache locality.
Cost is `O(N + maxDeg)`.

Query batching routes each query to its lower-rank (higher-degree) endpoint and skips identical pairs.

```nim
    for qIdx in 0 ..< queryCount:
      let rawFirst = nextInt(inputData, scanPos)
      let rawSecond = nextInt(inputData, scanPos)
      if rawFirst == rawSecond:
        queryAnsDist[qIdx] = 0
        queryAnsCount[qIdx] = 1
        queryRight[qIdx] = -1
      else:
        var lowDegRank = degRank[rawFirst]
        var highDegRank = degRank[rawSecond]
        if lowDegRank < highDegRank:
          swap(lowDegRank, highDegRank)
        queryLeft[qIdx] = lowDegRank
        queryRight[qIdx] = highDegRank
        inc qBucketHead[int(highDegRank)]
```

`queryRight[qIdx] = -1` keeps self-queries out of the adjacency pass.
Swapping whenever `lowDegRank < highDegRank` guarantees `(u, v)` and `(v, u)` share the same bucket and cache key.
Cost is `O(Q)`.

Batch evaluation stamps `highDegRank`'s neighbors once, checks the cache and direct edge, and counts two-step paths branchlessly.

```nim
      for edgePos in highStart ..< highEnd:
        let edge = adjEdges[edgePos]
        nbrState[int(edge.target)] = NeighborStamp(stamp: activeStamp, weight: edge.weight)
      for qPos in qStart ..< qEnd:
        let qIdx = int(qBucketIds[qPos])
        let lowDegRank = int(queryLeft[qIdx])
        if pairCache[lowDegRank].stamp == activeStamp:
          queryAnsDist[qIdx] = pairCache[lowDegRank].dist
          queryAnsCount[qIdx] = pairCache[lowDegRank].count
        elif nbrState[lowDegRank].stamp == activeStamp:
          let directCount = int64(nbrState[lowDegRank].weight)
          pairCache[lowDegRank] = CacheEntry(stamp: activeStamp, dist: 1, count: directCount)
          queryAnsDist[qIdx] = 1
          queryAnsCount[qIdx] = directCount
        else:
          var routeTotal = 0'i64
          let lowStart = int(adjHead[lowDegRank])
          let lowEnd = int(adjHead[lowDegRank + 1])
          for edgePos in lowStart ..< lowEnd:
            let edge = adjEdges[edgePos]
            let neighborEntry = nbrState[int(edge.target)]
            let matchFlag = int64(ord(neighborEntry.stamp == activeStamp))
            routeTotal += matchFlag * int64(edge.weight) * int64(neighborEntry.weight)
          if routeTotal > 0:
            pairCache[lowDegRank] = CacheEntry(stamp: activeStamp, dist: 2, count: routeTotal)
            queryAnsDist[qIdx] = 2
            queryAnsCount[qIdx] = routeTotal
          else:
            pairCache[lowDegRank] = CacheEntry(stamp: activeStamp, dist: -1, count: 0)
            queryAnsDist[qIdx] = -1
            queryAnsCount[qIdx] = 0
```

`activeStamp = int32(highDegRank + 1)` lets `nbrState` and `pairCache` reset implicitly for every group.
Multiplying by `matchFlag` stays in `int64` so counts up to `10^10` never overflow and half-hit graphs avoid branch stalls.
Each group loads its neighbors once and scans only `lowDegRank`.

Buffered output (`outputBuffer`) appends answers and flushes in 256 KiB blocks.

```nim
    for qIdx in 0 ..< queryCount:
      let shortestDist = queryAnsDist[qIdx]
      if shortestDist >= 0:
        outputBuffer.add($shortestDist)
        outputBuffer.add(' ')
        outputBuffer.add($queryAnsCount[qIdx])
        outputBuffer.add('\n')
      else:
        outputBuffer.add(farMessage)
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)
```

Reusing `outputBuffer` via `setLen(0)` caps output memory near `256 KiB` even on 5.4 MB outputs.
One final flush after the test-case loop writes any remaining bytes.
Cost is `O(output bytes)`.

## Complexity

Every phase runs linearly except the distinct non-adjacent query intersections, which stay bounded by `O(Q * sqrt(M))`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Edge compression | `O(N + M)` | `O(N + M)` |
| Degree ranking and CSR build | `O(N + M)` | `O(N + M)` |
| Query batching and dedup | `O(N + Q)` | `O(N + Q)` |
| Distinct two-step intersections | `O(M + sum deg(low)) <= O(Q * sqrt(M))` | `O(N)` |
| Buffered output | `O(output bytes)` | `O(1)` (`256 KiB` block) |
| Total per test case | `O(N + M + Q * sqrt(M))` | `O(N + M + Q)` |

Consider `k` vertices sharing edges within `M` across distinct non-adjacent pairs.
Their smaller-degree sum peaks near `k ~ sqrt(2Q)` at roughly `Q * sqrt(M)` simple lookups.
Naive per-query intersection without deduplication or degree ordering spends `O(deg(u) + deg(v))` on every repeated or leaf-to-hub query, which can hit `Q * N` work.

Takeaway: merge parallel roads once, stamp the busier endpoint once, and scan only the quieter side with 64-bit branchless counting.
