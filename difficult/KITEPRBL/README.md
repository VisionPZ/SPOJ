# KITEPRBL — Bob and his new kite factory (SPOJ)

<https://www.spoj.com/problems/KITEPRBL/>

## Problem

Given a simple polygon representing a kite and a list of candidate hole points, compute three values per test case. Report the paper area needed to cover the kite, the count of holes strictly inside it, and whether the kite is convex. The sample prints twice the geometric polygon area, matching the two sides of a covered kite.

Input starts with `T`, the number of test cases. Each case gives `X`, then `X` vertex pairs in order, then `N`, then `N` hole pairs. Output prints one line per case: area with three decimal digits, valid hole count, and `1` for convex or `0` for non-convex.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases (`T`) | positive integer |
| Kite vertices (`X`) | `X < 200` |
| Candidate holes (`N`) | `N < 20000` |
| Time limit | `100 ms` |
| Memory limit | `1536 MB` |

The tight `100 ms` limit makes per-hole edge scanning risky when `N` is near `20000`.

The sample case:

```
1
6
0 0
5 0
4 2
5 4
0 4
1 2
3
1 1
1 2
5 2
```

```
32.000 1 0
```

## Idea

Slice the kite into horizontal bands like a layered cake, and binary search each band once per hole. Cross products compute the doubled area (shoelace sum), test convexity from consecutive turn signs, and sort active edges left to right inside each band.

Each hole costs `O(log X)` steps instead of checking all `X` edges. A naive scan repeats up to `200` edge checks for every hole.

## Why It Works

Four facts keep the geometry exact and fast.

1. Shifting every vertex by `(-minX, -minY)` preserves area, turns, and containment while shrinking coordinate magnitudes.
2. The shoelace sum gives twice the polygon area directly, matching the sample output `32.000` for either winding order.
3. A simple polygon is convex when no two consecutive turns have opposite non-zero signs, working for both clockwise and counter-clockwise input.
4. No polygon vertex lies strictly inside a horizontal band `[slabY[k], slabY[k + 1])`, so edges crossing that band never intersect and stay sorted left to right.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `doubleArea` | absolute shoelace sum `|sum(x_i * y_{i+1} - x_{i+1} * y_i)|` |
| `turn` | consecutive edge cross product deciding convex (`1`) or dented (`0`) |
| `slabY` | sorted unique vertex y-coordinates dividing the kite into bands |
| `side` | cross product `deltaX * (queryY - lowY) - deltaY * (queryX - lowX)` |
| `edgesToLeft` | active band edges strictly left of the hole; odd count means inside |

Integer cases avoid floating-point rounding completely, while decimal inputs switch to a scaled epsilon ray-cast.

A script-traced worked example on the sample kite:

```
=== AREA (shoelace) ===
(0,0) -> (5,0): 0*0 - 5*0 = +0  (sum=0)
(5,0) -> (4,2): 5*2 - 4*0 = +10  (sum=10)
(4,2) -> (5,4): 4*4 - 5*2 = +6  (sum=16)
(5,4) -> (0,4): 5*4 - 0*4 = +20  (sum=36)
(0,4) -> (1,2): 0*2 - 1*4 = -4  (sum=32)
(1,2) -> (0,0): 1*0 - 0*2 = +0  (sum=32)
abs(sum) = 32 -> 32.000
=== CONVEXITY (consecutive turns) ===
at (5,0): turn = +10
at (4,2): turn = -4
at (5,4): turn = +10
at (0,4): turn = +10
at (1,2): turn = -4
at (0,0): turn = +10
both positive and negative turns appear -> convex = 0
=== SLABS ===
distinct y levels: [0, 2, 4]
slab [0, 2): (0, 0)->(1, 2) (x=0.50), (5, 0)->(4, 2) (x=4.50)
slab [2, 4): (1, 2)->(0, 4) (x=0.50), (4, 2)->(5, 4) (x=4.50)
=== HOLES ===
(1, 1): slab [0, 2), sides=[-1, 7], leftCount=1 -> inside
(1, 2): slab [2, 4), hits vertex -> outside
(5, 2): slab [2, 4), sides=[-8, -2], leftCount=2 -> outside
```

The trace matches the sample output `32.000 1 0`: area `32.000`, one interior hole, and non-convex shape.

## Code

**Bulk input and integer/float scanner.** Reads stdin in 64 KiB chunks into one string and parses tokens without splitting allocations.

```nim
proc readAllStdin(): string =
  result = newStringOfCap(1 shl 18)
  var chunk = newString(readChunkBytes)
  while true:
    let gotCount = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if gotCount <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + gotCount)
    copyMem(addr result[oldLen], addr chunk[0], gotCount)
```

The loop stops when `readBuffer` returns zero bytes or less at EOF. Copying raw chunks avoids per-line syscall overhead and handles missing trailing newlines. Total cost is linear in the input byte count.

**Exact horizontal-band query.** Finds the band holding `queryY`, rejects vertices and horizontal edges on `slabY[slabIdx]`, then binary searches the sorted edges.

```nim
proc isPointStrictlyInsideFast(
  queryX, queryY: int64,
  slabY: seq[int64],
  edgeFlat: seq[IntEdge],
  edgeOffsets, edgeCounts: seq[int],
  forbFlat: seq[IntInterval],
  forbOffsets, forbCounts: seq[int]
): bool =
  let slabIdx = findSlabIndex(slabY, queryY)
  if slabIdx < 0:
    return false
  if queryY == slabY[slabIdx] and forbCounts[slabIdx] > 0:
    if isForbiddenOnLine(forbFlat, forbOffsets[slabIdx], forbCounts[slabIdx], queryX):
      return false
  let
    startIdx = edgeOffsets[slabIdx]
    count = edgeCounts[slabIdx]
  if count == 0:
    return false
  var
    leftIndex = 0
    rightIndex = count - 1
    edgesToLeft = 0
  while leftIndex <= rightIndex:
    let
      midIndex = (leftIndex + rightIndex) shr 1
      edge = edgeFlat[startIdx + midIndex]
      side = edge.deltaX * (queryY - edge.lowY) - edge.deltaY * (queryX - edge.lowX)
    if side == 0:
      return false
    elif side < 0:
      edgesToLeft = midIndex + 1
      leftIndex = midIndex + 1
    else:
      rightIndex = midIndex - 1
  result = (edgesToLeft and 1) == 1
```

Checking `forbFlat` catches perimeter hits along horizontal edges and vertices before edge search starts. Orientation guarantees `edge.deltaY > 0`, so `side == 0` always means the hole lies on an edge. The binary search ends with `edgesToLeft` in `O(log X)` integer operations.

**Exact 128-bit area accumulator.** Adds each signed shoelace term into separate positive and negative 128-bit totals so large coordinates never overflow.

```nim
proc addSignedProduct(positiveSum, negativeSum: var UInt128, first, second: int64) =
  if first == 0 or second == 0:
    return
  let product = mulU64(absI64(first), absI64(second))
  if (first < 0) != (second < 0):
    addU128(negativeSum, product)
  else:
    addU128(positiveSum, product)
```

Separating positive and negative sums removes signed overflow across up to `200` vertices. Calling `absI64` handles every 64-bit integer cleanly. Each edge adds two constant-time calls.

**Slab edge sorting.** Orders active edges inside one band by their exact x-coordinate at the doubled band midpoint `midSumY`.

```nim
proc sortSlabEdgesFast(slabEdges: var seq[IntEdge], midSumY: int64) =
  slabEdges.sort(proc (first, second: IntEdge): int =
    let
      numFirst = uint64(2'i64 * first.lowX * first.deltaY + first.deltaX * (midSumY - 2'i64 * first.lowY))
      denFirst = uint64(2'i64 * first.deltaY)
      numSecond = uint64(2'i64 * second.lowX * second.deltaY + second.deltaX * (midSumY - 2'i64 * second.lowY))
      denSecond = uint64(2'i64 * second.deltaY)
    result = cmpU128(mulU64(numFirst, denSecond), mulU64(numSecond, denFirst))
  )
```

Comparing fractions via `mulU64` avoids division and floating-point drift on near-parallel edges. Shifting vertices into `[0, 10^9]` keeps every numerator non-negative. Sorting all bands takes `O(X^2 log X)` in the worst comb shape.

**Buffered output flushing.** Writes accumulated lines only when the buffer reaches 256 KiB or when all cases finish.

```nim
proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if forceFlush or outputBuffer.len >= flushBlockBytes:
    if outputBuffer.len > 0:
      stdout.write outputBuffer
      outputBuffer.setLen(0)
```

Reusing one string via `setLen(0)` avoids repeated allocations and per-case write syscalls. Passing `forceFlush = true` after the loop guarantees every trailing line appears. Memory stays capped at `flushBlockBytes`.

## Complexity

Let `X` be the vertex count and `N` be the hole count for one test case.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Area and convexity | `O(X)` | `O(X)` |
| Band build and sort | `O(X^2 log X)` | `O(X^2)` |
| Hole queries (integer) | `O(N log X)` | `O(1)` extra |
| Output | `O(output bytes)` | `O(flushBlockBytes)` |

Decimal fallback uses an `O(X * N)` ray-cast only when floating-point tokens appear.

The overall asymptotic bounds per integer test case:

| Measure | Big O |
|---|---|
| Time | `O(X^2 log X + N log X)` |
| Space | `O(X^2 + N)` |

A naive per-hole edge scan takes `O(X * N)` time, which grows about `25` times slower on maximum-size kites. Horizontal bands turn the query loop into fast binary searches inside the `100 ms` limit.
