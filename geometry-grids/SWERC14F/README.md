# SWERC14F — City Park (SPOJ)

Problem URL: https://www.spoj.com/problems/SWERC14F/

## Problem

The park contains non-overlapping axis-aligned rectangular stones.
Two stones belong to the same surface when they touch along an edge or at a corner.
Find the largest total area among all connected surfaces.

Input starts with `N`, the number of stones.
Each of the next `N` lines gives four integers `X Y W H`: the lower-left corner `(X, Y)`, width `W`, and height `H`.
Output prints a single integer: the maximum surface area.

These constraints bound every valid input and judge run.

| Item | Value |
| --- | --- |
| Number of stones `N` | `0 < N <= 50000` |
| Stone dimensions `W, H` | `0 < W, H <= 500` |
| Corner coordinates | 32-bit signed integers |
| Surface total area | 32-bit signed integer |
| Overlap between stones | Zero intersection area |
| Time limit | `1s` (`1000 ms`) |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input lists eight stones with edge and corner contacts.

```text
8
14 1 2 2
16 9 1 5
11 3 5 2
3 4 2 5
5 9 3 2
21 3 2 8
13 2 1 1
13 8 3 5
```

The sample output prints the area of the largest connected surface.

```text
20
```

## Idea

Sort stone edges by line coordinate like sliding tiles into labeled slots along each row and column.
Whenever two intervals on the same vertical or horizontal line meet, merge their groups with a disjoint-set union (a fast group tracker).
This handles each stone in `O(1)` radix-sort passes instead of checking all `N^2` pairs of stones.

Comparing every pair takes `2.5 * 10^9` checks at `N = 50000`, which misses the `1s` limit.
Two short line sweeps catch every edge touch and every corner touch in linear time.

## Why It Works

1. Stones do not overlap in area, so any contact point lies on the boundary of both stones.
2. Because `W` and `H` are positive, a vertical edge cannot cross the interior of a horizontal edge without positive overlap.
   Therefore, every touching pair shares either a vertical line `x` or a horizontal line `y` where both stones have an edge.
3. On one fixed line, two closed intervals `[lo, hi]` overlap when `lo_next <= max_hi_seen`.
   The point `(line, lo_next)` lies inside both the current stone and the stone owning `max_hi_seen`.
4. Keeping the stone with the largest `hi` seen so far connects every chain of overlapping intervals on that line.
5. Mapping signed `int32` coordinates with `xor 0x80000000` turns signed order into unsigned order without overflow.
6. Packing `(lineCoord, lowEnd)` into one `uint64` lets a four-pass 16-bit radix sort order all `2N` events in `O(N)` time.
7. Storing component areas in `int64` prevents any intermediate overflow during merges.

This table maps each event field to its role during a sweep.

| Field | Role |
| --- | --- |
| `sortKey` upper 32 bits | Ordered vertical line `x` or horizontal line `y` |
| `sortKey` lower 32 bits | Ordered interval start (`bottomY` or `leftX`) |
| `highEnd` | Ordered interval end (`topY` or `rightX`) |
| `stoneId` | Index of the stone owning this edge |

This worked trace shows every merge on the sample input.

| Sweep | Line | Merged stones | Overlap interval |
| --- | --- | --- | --- |
| Vertical | `x = 5` | `(3, 4)` | `[9, 9]` |
| Vertical | `x = 14` | `(0, 6)` | `[2, 3]` |
| Vertical | `x = 16` | `(0, 2)` | `[3, 3]` |
| Vertical | `x = 16` | `(7, 1)` | `[9, 13]` |
| Horizontal | `y = 3` | `(2, 6)` | `[13, 14]` |
| Horizontal | `y = 3` | `(2, 0)` | `[14, 16]` |
| Horizontal | `y = 9` | `(3, 4)` | `[5, 5]` |

The resulting surfaces are `{3, 4}` with area `16`, `{7, 1}` with area `20`, `{0, 2, 6}` with area `15`, and `{5}` with area `16`.
The maximum area is `20`.

## Code

Flipping the sign bit preserves signed 32-bit order inside unsigned 64-bit keys.

```nim
proc toOrderedUint32(coord: int32): uint32 {.inline.} =
  cast[uint32](coord) xor signBitMask

proc packEventKey(lineCoord, lowEnd: int32): uint64 {.inline.} =
  (uint64(toOrderedUint32(lineCoord)) shl 32) or uint64(toOrderedUint32(lowEnd))
```

Negative coordinates sort before zero and positive coordinates with one unsigned comparison.
Packing avoids multi-field branches inside the sort loop.
Both functions run in constant time per edge.

A four-pass 16-bit radix sort orders all `2N` boundary events without worst-case slowdowns.

```nim
  for passIdx in 0 .. 3:
    let shiftBits = passIdx * 16
    for bucket in 0 ..< radixBuckets:
      counts[bucket] = 0
    for idx in 0 ..< eventCount:
      let bucket = int((events[idx].sortKey shr shiftBits) and uint64(radixMask))
      inc(counts[bucket])
    var runningOffset = 0
    for bucket in 0 ..< radixBuckets:
      let bucketSize = counts[bucket]
      counts[bucket] = runningOffset
      runningOffset = runningOffset + bucketSize
    for idx in 0 ..< eventCount:
      let bucket = int((events[idx].sortKey shr shiftBits) and uint64(radixMask))
      let destIdx = counts[bucket]
      scratch[destIdx] = events[idx]
      counts[bucket] = destIdx + 1
    swap(events, scratch)
```

The loop runs four passes, so `events` holds the final sorted slice after the last swap.
Small inputs up to `64` events switch to insertion sort so they skip zeroing `65536` buckets.
Total cost is `O(N + 65536)` per sweep.

Path halving and union by rank keep disjoint-set merges iterative and nearly constant time.

```nim
proc findRoot(parent: var seq[int32], startNode: int32): int32 {.inline.} =
  var node = startNode
  while parent[node] != node:
    let nextNode = parent[node]
    parent[node] = parent[nextNode]
    node = nextNode
  return node

proc unionComponents(parent: var seq[int32], compArea: var seq[int64], compRank: var seq[int32], firstNode, secondNode: int32) {.inline.} =
  var rootA = findRoot(parent, firstNode)
  var rootB = findRoot(parent, secondNode)
  if rootA == rootB:
    return
  if compRank[rootA] < compRank[rootB]:
    swap(rootA, rootB)
  parent[rootB] = rootA
  compArea[rootA] = compArea[rootA] + compArea[rootB]
  if compRank[rootA] == compRank[rootB]:
    inc(compRank[rootA])
```

No recursion occurs, so even a 50000-stone chain uses constant stack space.
Merging adds `compArea[rootB]` into `compArea[rootA]` once per distinct pair of groups.
Each call runs in amortized `O(alpha(N))` time.

One linear scan over sorted boundary events merges every overlapping interval pair on each line.

```nim
  for idx in 1 ..< eventCount:
    let curCoord = events[idx].sortKey shr 32
    let curStart = uint32(events[idx].sortKey and 0xFFFFFFFF'u64)
    let curEnd = events[idx].highEnd
    let curStone = events[idx].stoneId
    if curCoord == activeCoord and curStart <= activeMaxEnd:
      unionComponents(parent, compArea, compRank, activeStone, curStone)
      if curEnd > activeMaxEnd:
        activeMaxEnd = curEnd
        activeStone = curStone
    else:
      activeCoord = curCoord
      activeMaxEnd = curEnd
      activeStone = curStone
```

Checking `curStart <= activeMaxEnd` with `<=` ensures single-point corner contacts merge.
When `curEnd` extends past `activeMaxEnd`, `activeStone` updates so later intervals connect to the new reach.
The scan touches each event once for `O(N)` work.

Bulk reads and buffered output keep input and output overhead minimal.

```nim
proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let gotBytes = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + gotBytes)
    copyMem(addr result[prevLen], addr chunk[0], gotBytes)
```

`nextInt64` skips whitespace and carriage returns while parsing optional minus and plus signs.
Output goes through a `1 shl 18` byte buffer with a final flush at the end.

## Complexity

This table summarizes time and space cost for each phase and the full program.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and integer scan | `O(L)` for `L` input bytes | `O(L + N)` |
| Build and sort `2N` vertical events | `O(N + B)` for `B = 65536` | `O(N + B)` |
| Sweep vertical events | `O(N * alpha(N))` | `O(N)` |
| Build and sort `2N` horizontal events | `O(N + B)` | `O(N + B)` |
| Sweep horizontal events | `O(N * alpha(N))` | `O(N)` |
| Scan component roots for max area | `O(N)` | `O(1)` |
| Total | `O(L + N + B)` | `O(L + N + B)` |

Here `alpha(N)` is the inverse Ackermann function, which stays at most `4` for `N <= 50000`.
Naive all-pairs checking takes `O(N^2)` time, around `2.5 * 10^9` comparisons at maximum `N`.

Two radix-sorted boundary sweeps replace quadratic checking with a fast linear pass.
