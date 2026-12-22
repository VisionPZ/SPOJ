# SWERC14G — Playing with Geometry (SPOJ)

Problem: https://www.spoj.com/problems/SWERC14G/

## Problem

You receive two simple rectilinear polygons (axis-aligned, non-self-intersecting shapes with no collinear edges) drawn on integer grids. Each grid line holds at most one edge, and you slide edges left or down to remove empty grid lines before rotating the result by 90 degrees clockwise any number of times. Decide whether both polygons become the same permutomino (a rectilinear polygon with one edge on every grid line inside its bounding square).

Input has two lines, one per polygon. Each line starts with an even vertex count followed by counterclockwise coordinates starting at the leftmost vertex on the bottom edge. Output `yes` if the two shapes can match, or `no` otherwise.

This table lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Vertices per polygon | Even integer, 4 to 500 |
| Vertex coordinates | Integers, 0 to 3000 |
| Edge rule | At most one edge per grid line, no collinear edges |
| Orientation | Counterclockwise, bottom-leftmost vertex first |
| Bounding box | Bottom-left corner at (0, 0) |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Every valid polygon with `n` vertices compresses to a square grid of `n / 2` horizontal and `n / 2` vertical lines.

Sample 1 input:

```text
16 3 0 8 0 8 1 12 1 12 3 10 3 10 5 9 5 9 12 6 12 6 8 5 8 5 10 0 10 0 6 3 6
16 1 0 2 0 2 1 3 1 3 2 12 2 12 4 7 4 7 6 9 6 9 9 6 9 6 8 0 8 0 3 1 3
```

Sample 1 output:

```text
yes
```

Sample 2 input:

```text
10 3 0 4 0 4 2 1 2 1 3 2 3 2 4 0 4 0 1 3 1
10 0 0 4 0 4 3 5 3 5 6 3 6 3 2 1 2 1 4 0 4
```

Sample 2 output:

```text
no
```

## Idea

Think of sliding empty slats out of a Venetian blind until every remaining slat touches its neighbor. Rank-compress each polygon's distinct `x` and `y` coordinates into `0 .. k - 1`, where `k = n / 2`, then compare the first polygon against all four 90-degree clockwise turns of the second. Each turn takes `O(n)` work, while skipping flips preserves orientation and avoids building a full 2D grid.

A naive grid-rasterization check allocates up to `k * k` cells per polygon and scans each row across crossings. Comparing compressed boundary vertex sequences directly runs in `O(n log n)` or `O(n^1.5)` for at most 500 vertices with zero heap tables. The trick reduces geometry transformations to exact integer sorting and four cyclic array comparisons.

## Why It Works

1. Each polygon has at most one vertical edge per `x` line and one horizontal edge per `y` line, so `k = n / 2` distinct `x` values and `k` distinct `y` values exist.
2. Sliding edges left or down while keeping relative order never changes which grid lines hold edges, so the unique permutomino replaces each coordinate with its sorted rank.
3. Because compression preserves strict order and equality, edge order, simplicity, and counterclockwise orientation stay intact.
4. Rotating a polygon by 90 degrees clockwise around the center of `[0, k - 1] x [0, k - 1]` maps `(x, y)` to `(y, k - 1 - x)` and keeps counterclockwise vertex order.
5. Every rotation leaves one unique minimum `(y, x)` vertex on the bottom edge, so shifting both lists to that corner aligns them in one canonical starting point.
6. Two permutominos match only if their vertex counts match and one of the four rotated sequences equals the first polygon vertex for vertex.
7. Reflections (flips) reverse vertex order, so never reversing the array rejects mirror images automatically.

This table summarizes every formula used by the program.

| Step | Formula | Role |
| --- | --- | --- |
| Grid order | `k = n / 2` | Distinct `x` lines and distinct `y` lines |
| Max grid index | `m = k - 1` | Upper bound of compressed square |
| Rank compression | `x -> rank(x)`, `y -> rank(y)` | Deletes empty grid lines in order |
| 90-degree CW turn | `(x, y) -> (y, m - x)` | Rotates around `(m / 2, m / 2)` |
| Start vertex | `min (y, x)` | Leftmost vertex on bottom edge |

Every step uses exact integers within `0 .. 3000`, so rounding and overflow never occur.

On Sample 1 (`n = 16`, `k = 8`, `m = 7`), sorting distinct coordinates removes empty grid lines:

```text
xs1 = [0, 3, 5, 6, 8, 9, 10, 12]
ys1 = [0, 1, 3, 5, 6, 8, 10, 12]
c1  = [(1, 0), (4, 0), (4, 1), (7, 1), (7, 2), (6, 2), (6, 3), (5, 3), (5, 7), (3, 7), (3, 5), (2, 5), (2, 6), (0, 6), (0, 4), (1, 4)]

xs2 = [0, 1, 2, 3, 6, 7, 9, 12]
ys2 = [0, 1, 2, 3, 4, 6, 8, 9]
c2  = [(1, 0), (2, 0), (2, 1), (3, 1), (3, 2), (7, 2), (7, 4), (5, 4), (5, 5), (6, 5), (6, 7), (4, 7), (4, 6), (0, 6), (0, 3), (1, 3)]
```

Rotating `c2` by 90 degrees clockwise four times and shifting to the minimum `(y, x)` vertex yields:

```text
rot=0 start=0  match=False first4=[(1, 0), (2, 0), (2, 1), (3, 1)]
rot=1 start=5  match=False first4=[(2, 0), (4, 0), (4, 2), (5, 2)]
rot=2 start=10 match=False first4=[(1, 0), (3, 0), (3, 1), (7, 1)]
rot=3 start=13 match=True  first4=[(1, 0), (4, 0), (4, 1), (7, 1)]
```

After three clockwise turns, all 16 vertices align with `c1`, so the output is `yes`.

## Code

Bulk input reader: reads all of stdin into one string in `64 KiB` chunks using `readBuffer`.

```nim
proc readAllStdin(): string =
  var chunk = newString(readChunkBytes)
  result = ""
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = result.len
    result.setLen(prevLength + bytesRead)
    copyMem(addr result[prevLength], addr chunk[0], bytesRead)
```

Loop runs once per chunk until EOF. Reading raw bytes handles CRLF, extra spaces, blank lines, and missing trailing newlines cleanly. Cost is linear in input bytes.

Hand integer scanner: extracts non-negative integers by advancing `scanPos` across `inputData`.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len:
    let digitCode = int(inputData[scanPos])
    if digitCode >= firstDigitValue and digitCode <= lastDigitValue:
      break
    inc scanPos
  var value = 0
  while scanPos < inputData.len:
    let digitCode = int(inputData[scanPos])
    if digitCode < firstDigitValue or digitCode > lastDigitValue:
      break
    value = value * 10 + (digitCode - firstDigitValue)
    inc scanPos
  return value
```

The first loop skips whitespace, including tabs and blank lines, and the second parses digits without allocating token strings. Values stay non-negative per constraints, so no minus branch is needed. Cost is linear in bytes scanned.

Coordinate compression: sorts each axis with Shell sort, deduplicates, and maps vertices to ranks.

```nim
proc compressPolygon(
  points: var array[maxVertexCount, Point],
  vertexCount: int
) =
  var sortedX: array[maxVertexCount, int]
  var sortedY: array[maxVertexCount, int]
  for i in 0 ..< vertexCount:
    sortedX[i] = points[i].x
    sortedY[i] = points[i].y
  sortValues(sortedX, vertexCount)
  sortValues(sortedY, vertexCount)
  let uniqueCountX = uniqueSorted(sortedX, vertexCount)
  let uniqueCountY = uniqueSorted(sortedY, vertexCount)
  for i in 0 ..< vertexCount:
    points[i].x = findRank(sortedX, uniqueCountX, points[i].x)
    points[i].y = findRank(sortedY, uniqueCountY, points[i].y)
```

Every loop stops at `vertexCount` (`<= 500`) inside fixed stack arrays, avoiding heap allocations and any hardcoded coordinate ceiling. Deduplication handles repeated endpoints so each grid line receives one rank.

Rotation and canonical comparison: turns `sourcePoints` 90 degrees clockwise around the square center and checks shifted equality.

```nim
proc rotateClockwise(
  sourcePoints: array[maxVertexCount, Point],
  targetPoints: var array[maxVertexCount, Point],
  vertexCount: int
) =
  let maxGridIndex = vertexCount div 2 - 1
  for i in 0 ..< vertexCount:
    targetPoints[i].x = sourcePoints[i].y
    targetPoints[i].y = maxGridIndex - sourcePoints[i].x

proc samePolygon(
  firstPoints: array[maxVertexCount, Point],
  firstStart: int,
  secondPoints: array[maxVertexCount, Point],
  secondStart: int,
  vertexCount: int
): bool =
  var firstIndex = firstStart
  var secondIndex = secondStart
  for i in 0 ..< vertexCount:
    if firstPoints[firstIndex].x != secondPoints[secondIndex].x or
        firstPoints[firstIndex].y != secondPoints[secondIndex].y:
      return false
    inc firstIndex
    if firstIndex == vertexCount:
      firstIndex = 0
    inc secondIndex
    if secondIndex == vertexCount:
      secondIndex = 0
  return true
```

`maxGridIndex` is `n / 2 - 1` because each grid axis holds exactly `n / 2` edges. `samePolygon` wraps indices with a branch instead of `mod` and stops on the first mismatch. Total work is `O(n)` per turn.

Main driver and buffered writer: checks vertex counts, tests four rotations, and flushes `outputBuffer` in `256 KiB` blocks with a final flush.

```nim
proc main() =
  let inputData = readAllStdin()
  var scanPos = 0
  var firstPoints: array[maxVertexCount, Point]
  var secondPoints: array[maxVertexCount, Point]
  var nextPoints: array[maxVertexCount, Point]
  let firstCount = readPolygon(inputData, scanPos, firstPoints)
  let secondCount = readPolygon(inputData, scanPos, secondPoints)
  var outputBuffer = ""
  if firstCount != secondCount:
    writeAnswer(outputBuffer, "no\n")
  else:
    compressPolygon(firstPoints, firstCount)
    compressPolygon(secondPoints, secondCount)
    let firstStart = findStartIndex(firstPoints, firstCount)
    var matched = false
    for turnIndex in 0 ..< quarterTurnCount:
      let secondStart = findStartIndex(secondPoints, secondCount)
      if samePolygon(firstPoints, firstStart, secondPoints, secondStart, firstCount):
        matched = true
        break
      if turnIndex + 1 < quarterTurnCount:
        rotateClockwise(secondPoints, nextPoints, secondCount)
        for i in 0 ..< secondCount:
          secondPoints[i] = nextPoints[i]
    if matched:
      writeAnswer(outputBuffer, "yes\n")
    else:
      writeAnswer(outputBuffer, "no\n")
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Different vertex counts exit immediately with `no` because neither line removal nor rotation changes vertex count. Checking `findStartIndex` on both shapes handles rotated input starts without shifting arrays. The final flush emits any buffered output before exit.

## Complexity

This table gives time and space cost per phase for `n` vertices and input size `B` bytes.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(B)` | `O(B + n)` |
| Sort and compress both axes | `O(n^1.5)` worst-case Shell sort | `O(n)` |
| Deduplicate and binary-search ranks | `O(n log n)` | `O(n)` |
| Four rotations and equality checks | `O(n)` | `O(n)` |
| Buffered output | `O(1)` | `O(1)` buffer cap (`256 KiB`) |
| Total | `O(B + n^1.5)` | `O(B + n)` |

For `n <= 500` and `B <= 9984`, every phase fits in fixed stack arrays and finishes in well under one millisecond. A naive 2D grid comparison uses `O(n^2)` time and `O(n^2)` memory to build and rotate the full polyomino matrix.
