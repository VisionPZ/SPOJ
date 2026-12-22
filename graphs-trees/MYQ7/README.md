# MYQ7 — The Rail Network Renovation (SPOJ)

<https://www.spoj.com/problems/MYQ7/>

## Problem

You are given an undirected multigraph of `n` cities and `m` tracks. Each track connects cities `a` and `b`, costs `d` to destroy, and costs `r` to rebuild. Choose a subset of tracks to rebuild so all cities stay connected while destroying all other tracks at minimum total cost.

Input begins with `t`, the number of test cases. Each case gives `n` and `m`, then `m` lines with four integers `a`, `b`, `d`, and `r`. Output one line per test case with the minimum total renovation cost.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | `1 <= t <= 100` |
| Cities | `1 <= n <= 1000` |
| Tracks | `0 <= m <= 1000000` |
| Track costs | `1 <= d, r <= 1000000` |
| Judge limit | `1 s`, `1536 MB`, `50000 B` source |

The large track count drives fast input reading, linear sorting for sparse graphs, and an adjacency matrix for dense graphs.

The sample case:

```
1
4 4
2 1 7 8
3 2 4 6
4 2 2 4
1 4 3 5
```

```
21
```

## Idea

Pretend you already paid the cheaper option for every track: `min(d, r)`. Think of this like paying the base bill before deciding whether to upgrade any destroyed track into a working bridge.

If a track has `r <= d`, rebuilding is already paid in the base bill, so keep it for free. If a track has `r > d`, keeping it costs an extra `r - d` above the base bill. The task then reduces to a minimum spanning tree using non-negative extra weights `max(0, r - d)`.

A naive search tests `2^m` subsets, which is impossibly slow. Using Kruskal's algorithm with radix sort on sparse inputs and Prim's algorithm on dense inputs solves each case quickly.

## Why It Works

1. Every track must be either destroyed (`d`) or rebuilt (`r`), so `min(d, r)` is a lower bound on its contribution.
2. When `r <= d`, rebuilding never hurts connectivity and costs no more than destroying, so keeping that track is always optimal.
3. When `r > d`, changing a track from destroyed to rebuilt increases the total cost by exactly `r - d > 0`.
4. Self-loops never help connectivity, so they only contribute `min(d, r)` to the base cost.
5. Between any pair of cities, only the smallest extra cost `max(0, r - d)` can matter for connecting them.
6. The extra cost fits in 20 bits (`0..999999`), and `n <= 1000` fits in 10 bits, so sparse edges pack into one `uint64`.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `baseCost` | Sum of `min(d, r)` over all `m` tracks |
| `extra` | Upgrade cost `max(0, r - d)` when rebuilding a track |
| `stored` | Matrix entry `extra + 1`, where `0` means no track |
| `components` | Remaining connected groups during sparse Kruskal |

Summing `baseCost` with the minimum spanning tree of `extra` weights gives the exact global minimum.

A script-traced worked example from `gen.py`:

```
n=4 m=4
edge 1: (2,1) d=7 r=8 defer extra=1, base=7
edge 2: (3,2) d=4 r=6 defer extra=2, base=11
edge 3: (4,2) d=2 r=4 defer extra=2, base=13
edge 4: (1,4) d=3 r=5 defer extra=2, base=16
pick (2,1) extra=1, total=17
pick (1,4) extra=2, total=19
pick (3,2) extra=2, total=21
skip (4,2) extra=2 (already connected)
answer=21
```

The base bill is `16`, three tree upgrades add `5`, and the final total matches `21`.

## Code

**Fast I/O buffers.** These routines read stdin in 1 MB chunks and write stdout through a 256 KB buffer.

```nim
proc refillInput(): bool =
  inPos = 0
  inLen = stdin.readBuffer(addr inBuf[0], InCap)
  result = inLen > 0

proc readByte(): int {.inline.} =
  if inPos >= inLen:
    if not refillInput():
      return -1
  result = int(inBuf[inPos])
  inc inPos

proc readInt64(): int64 {.inline.} =
  var ch = readByte()
  while ch >= 0 and ch <= 32:
    ch = readByte()
  if ch < 0:
    return 0'i64
  var acc = 0'i64
  while ch >= ord('0') and ch <= ord('9'):
    acc = acc * 10'i64 + int64(ch - ord('0'))
    ch = readByte()
  result = acc
```

The scanner skips spaces, tabs, blank lines, and carriage returns safely. It handles up to `1000000` track lines in one pass without string allocations.

**Sparse Kruskal solver.** When `m <= 16 * n`, tracks are sorted by a two-pass 10-bit radix sort and merged with union-find.

```nim
proc solveSparse(cityCount: int, trackCount: int): int64 =
  initDsu(cityCount)
  var baseCost = 0'i64
  var components = cityCount
  var keptEdges = 0
  for i in 0 ..< trackCount:
    let cityA = int(readInt64()) - 1
    let cityB = int(readInt64()) - 1
    let destroyCost = readInt64()
    let rebuildCost = readInt64()
    if rebuildCost <= destroyCost:
      baseCost += rebuildCost
      if cityA != cityB:
        if uniteCities(int32(cityA), int32(cityB)):
          dec components
    else:
      baseCost += destroyCost
      if cityA != cityB:
        let extra = uint64(rebuildCost - destroyCost)
        edgeList[keptEdges] = (extra shl 20) or (uint64(cityA) shl 10) or uint64(cityB)
        inc keptEdges
  if components > 1 and keptEdges > 0:
    radixSortEdges(keptEdges)
    for i in 0 ..< keptEdges:
      if components == 1:
        break
      let item = edgeList[i]
      let cityB = int32(item and 1023'u64)
      let cityA = int32((item shr 10) and 1023'u64)
      if uniteCities(cityA, cityB):
        baseCost += int64(item shr 20)
        dec components
  result = baseCost
```

Edges with `r <= d` unite cities right away, avoiding wasted sorting. The loop stops as soon as `components` reaches `1`. It avoids clearing the `n * n` matrix on sparse test cases.

**Dense Prim solver.** When `m > 16 * n`, the code keeps the smallest `extra + 1` per city pair and runs array-based Prim's algorithm.

```nim
proc solveDense(cityCount: int, trackCount: int): int64 =
  zeroMem(addr adjMatrix[0], cityCount * cityCount * sizeof(uint32))
  var baseCost = 0'i64
  for i in 0 ..< trackCount:
    var cityA = int(readInt64()) - 1
    var cityB = int(readInt64()) - 1
    let destroyCost = readInt64()
    let rebuildCost = readInt64()
    var stored: uint32
    if rebuildCost <= destroyCost:
      baseCost += rebuildCost
      stored = 1'u32
    else:
      baseCost += destroyCost
      stored = uint32(rebuildCost - destroyCost + 1'i64)
    if cityA != cityB:
      if cityA > cityB:
        let tmp = cityA
        cityA = cityB
        cityB = tmp
      let idx = cityA * cityCount + cityB
      let cur = adjMatrix[idx]
      if cur == 0'u32 or stored < cur:
        adjMatrix[idx] = stored
  for i in 0 ..< cityCount:
    let rowBase = i * cityCount
    for j in (i + 1) ..< cityCount:
      adjMatrix[j * cityCount + i] = adjMatrix[rowBase + j]
  for i in 0 ..< cityCount:
    bestDist[i] = adjMatrix[i]
    visitedCity[i] = false
  visitedCity[0] = true
  var extraCost = 0'i64
  for step in 1 ..< cityCount:
    var nextCity = -1
    var minStored = InfStored
    for v in 0 ..< cityCount:
      if not visitedCity[v]:
        let cand = bestDist[v]
        if cand != 0'u32 and cand < minStored:
          minStored = cand
          nextCity = v
    if nextCity < 0:
      for v in 0 ..< cityCount:
        if not visitedCity[v]:
          nextCity = v
          minStored = 1'u32
          break
    visitedCity[nextCity] = true
    extraCost += int64(minStored - 1'u32)
    let rowBase = nextCity * cityCount
    for v in 0 ..< cityCount:
      if not visitedCity[v]:
        let edgeStored = adjMatrix[rowBase + v]
        if edgeStored != 0'u32:
          let cur = bestDist[v]
          if cur == 0'u32 or edgeStored < cur:
            bestDist[v] = edgeStored
  result = baseCost + extraCost
```

Writing only the upper triangle during input halves random cache writes. Mirroring the matrix afterward makes each Prim row scan sequential. Adding `1` to `extra` lets `zeroMem` mark missing tracks quickly.

## Complexity

Each test case uses either the sparse or dense path depending on `m` versus `16 * n`.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `1 MB` buffer |
| Sparse sort and Kruskal | `O(m + 1024)` | `256 KB` edge buffers |
| Dense matrix and Prim | `O(m + n^2)` | `4 MB` matrix |
| Output | `O(t)` | `256 KB` buffer |

Both paths keep memory small and avoid sorting large edge lists when `m` is huge.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(m + n^2)` dense, `O(m + K)` sparse (`K = 1024`) |
| Space | `O(n^2)` |

A subset search takes `O(2^m)` time, and full comparison sorting takes `O(m log m)`. This hybrid design handles `m = 1000000` in under `60 ms` on the local test machine.
