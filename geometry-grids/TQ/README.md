# TQ — Triangles and Quadrangle (SPOJ)

https://www.spoj.com/problems/TQ/

## Problem

Each test case gives two triangles and one simple four-vertex polygon (a quadrangle) with positive area. Decide if the two triangles can tile the quadrangle without overlap under shifting, rotation, and flipping.

The input starts with the test count `T`, followed by `10` coordinate lines per case. Lines `1–3` list triangle one, lines `4–6` list triangle two, and lines `7–10` list the quadrangle in clockwise or counter-clockwise order. Output `Case #k: Yes` or `Case #k: No` for each `1`-based case index `k`.

This table lists the input bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `T < 1000` |
| Integer coordinates `x`, `y` | `abs(x), abs(y) < 15000` |
| Polygons | Positive area, simple quadrangle |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every case runs in constant time on `10` points, so total runtime stays well inside the `1 s` budget.

Sample input:

```text
2
0 0
0 1
1 0
0 0
0 1
1 0
-1 0
0 0
1 0
0 1
0 0
-1 1
1 0
0 0
0 1
1 0
-1 0
0 0
1 0
0 1
```

Sample output:

```text
Case #1: Yes
Case #2: No
```

## Idea

Think of cutting a paper quadrangle into two triangles with a single straight scissor cut. There are only three geometric shapes left after dropping any straight (`180°`) corner: a triangle, a convex quadrangle, or a dented (concave) quadrangle.

For a convex quadrangle, try both diagonals and compare sorted squared side lengths. For a dented quadrangle, try the one inside diagonal and both straight edge extensions from the dented corner using exact scaled integers (`128`-bit products). For a triangle, try gluing the two triangles along every equal-length side where two adjacent angles sum to `180°`.

Comparing squared lengths with exact integers avoids floating-point rounding and handles flipping automatically.

## Why It Works

1. Any non-overlapping tiling of a polygon by two triangles splits them along one shared straight segment `S` on a separating line.
2. Each triangle must meet that line along one full side (`e1` and `e2`), with both third corners on opposite sides of the line.
3. If `e1` and `e2` match fully, the union has `4` corners (diagonal cut) or `3` corners (triangle cut).
4. If `e1` and `e2` share one endpoint with one side shorter, one angle sum must equal `180°` to leave `4` corners, forming a dented quadrangle.
5. Partial overlap without a shared endpoint always leaves `6` true corners, so it never forms a triangle or quadrangle.
6. Two triangles match under shifting, rotation, and flipping (congruence) if and only if their sorted triples of squared side lengths are equal.
7. Scaling the ray-intersection point by its positive denominator `denom` keeps every squared distance an exact integer inside `128`-bit unsigned arithmetic.

This table summarizes the geometric terms used in the code.

| Term | Meaning |
| :--- | :--- |
| `crossVal` | Signed area twice over, negative for a right turn |
| `dotVal` | Dot product encoding the cosine of an interior angle |
| `distSq` | Exact squared Euclidean distance between two integer points |
| `cornerCount` | True corners remaining after removing `180°` vertices |
| `reflexIndex` | Index of the unique dented corner with angle above `180°` |
| `denom`, `numer` | Exact fraction parts for a ray-edge intersection parameter |
| `U128` | Two-word (`hi`, `lo`) unsigned `128`-bit integer |

Every formula operates on exact integers, so near-collinear shapes and large coordinates never suffer rounding error.

### Worked Example

Take `T1 = (0,0), (1,0), (0,1)`, `T2 = (0,0), (2,0), (0,-1)`, and dented quadrangle `Q = (0,1), (0,-1), (2,0), (1,0)`. After orienting counter-clockwise, the unique dented corner is `v0 = (1,0)` with neighbors `v1 = (2,0)`, `v2 = (0,-1)`, and `v3 = (0,1)`.

Extend edge `v1 -> v0` along `u = (-1, 0)`. It meets `v2 -> v3` (`w = (0, 2)`) at `numer = 1`, `denom = 2`. That gives scaled cut `cut = (0/2, 0/2) = (0,0)` and `denomSq = 4`.

- `pieceA` squared lengths scaled by `4`: `[4, 4, 8]`.
- `pieceB` squared lengths scaled by `4`: `[4, 16, 20]`.
- `T1` squared lengths `[1, 1, 2]` scaled by `4`: `[4, 4, 8]` (matches `pieceA`).
- `T2` squared lengths `[1, 4, 5]` scaled by `4`: `[4, 16, 20]` (matches `pieceB`).

The case prints `Yes` even though no diagonal of `Q` creates `T1` and `T2`.

## Code

Role: exact `128`-bit unsigned multiplication and addition for scaled squared distances.

```nim
proc mulU64(leftVal, rightVal: uint64): U128 =
  let leftLo = leftVal and 0xFFFFFFFF'u64
  let leftHi = leftVal shr 32
  let rightLo = rightVal and 0xFFFFFFFF'u64
  let rightHi = rightVal shr 32
  let part0 = leftLo * rightLo
  let part1 = leftLo * rightHi
  let part2 = leftHi * rightLo
  let part3 = leftHi * rightHi
  let mid = (part0 shr 32) + (part1 and 0xFFFFFFFF'u64) + (part2 and 0xFFFFFFFF'u64)
  result.lo = (part0 and 0xFFFFFFFF'u64) or (mid shl 32)
  result.hi = part3 + (part1 shr 32) + (part2 shr 32) + (mid shr 32)
```

- Splits each `64`-bit operand into `32`-bit halves so every partial product stays below `2^64`.
- Prevents overflow when comparing scaled distances up to `5.8e27`.
- Runs in constant time with no heap allocation.

Role: test one straight edge extension from the dented corner against the two given triangles.

```nim
proc matchConcaveExtension(
  reflexPt, rayStart, segStart, segEnd: Point,
  firstSides, secondSides: array[3, int64]
): bool =
  let dirUx = reflexPt.x - rayStart.x
  let dirUy = reflexPt.y - rayStart.y
  let dirWx = segEnd.x - segStart.x
  let dirWy = segEnd.y - segStart.y
  var denom = dirWx * dirUy - dirWy * dirUx
  var numer = (rayStart.x - segStart.x) * dirUy - (rayStart.y - segStart.y) * dirUx
  if denom == 0:
    return false
  if denom < 0:
    denom = -denom
    numer = -numer
  if numer <= 0 or numer >= denom:
    return false
  let cutX = segStart.x * denom + dirWx * numer
  let cutY = segStart.y * denom + dirWy * numer
  let denomSq = uint64(denom) * uint64(denom)
  let pieceA = scaledSidesFromCut(cutX, cutY, denom, reflexPt, segEnd)
  let pieceB = scaledSidesFromCut(cutX, cutY, denom, rayStart, segStart)
  let scaledFirst = scaleTriSides(firstSides, denomSq)
  let scaledSecond = scaleTriSides(secondSides, denomSq)
  if scaledFirst == pieceA and scaledSecond == pieceB:
    return true
  if scaledFirst == pieceB and scaledSecond == pieceA:
    return true
  return false
```

- Keeps the cut point inside the open opposite segment by checking `0 < numer < denom`.
- Avoids division by scaling every triangle side by `denomSq`.
- Runs in constant time per dented-corner extension.

Role: check whether two adjacent angles sum to `180°` using exact cosine comparison.

```nim
proc angleSumStraight(firstDot, secondDot, firstAdjSq, secondAdjSq: int64): bool =
  if firstDot == 0 and secondDot == 0:
    return true
  let oppositeSigns = (firstDot > 0 and secondDot < 0) or (firstDot < 0 and secondDot > 0)
  if not oppositeSigns:
    return false
  let leftProd = mulU64(uint64(firstDot * firstDot), uint64(secondAdjSq))
  let rightProd = mulU64(uint64(secondDot * secondDot), uint64(firstAdjSq))
  return leftProd == rightProd
```

- Tests `cos(alpha) = -cos(beta)` without square roots or inverse trig.
- Avoids `64`-bit overflow via `mulU64` because `dot^2 * adjSq` reaches `5.8e27`.
- Runs in constant time per matched edge orientation.

Role: check whether gluing the two triangles along equal sides forms a target triangle.

```nim
proc canFormTriangle(
  firstTri, secondTri: array[3, Point],
  targetSides: array[3, int64]
): bool =
  for firstOpp in 0..2:
    let firstA = firstTri[(firstOpp + 1) mod 3]
    let firstB = firstTri[(firstOpp + 2) mod 3]
    let firstP = firstTri[firstOpp]
    let firstEdgeSq = distSq(firstA, firstB)
    for secondOpp in 0..2:
      let secondA = secondTri[(secondOpp + 1) mod 3]
      let secondB = secondTri[(secondOpp + 2) mod 3]
      let secondQ = secondTri[secondOpp]
      if distSq(secondA, secondB) != firstEdgeSq:
        continue
      for firstFlip in 0..1:
        let u1 = if firstFlip == 0: firstA else: firstB
        let v1 = if firstFlip == 0: firstB else: firstA
        let firstDot = dotVal(u1, v1, firstP)
        let firstAdjSq = distSq(u1, firstP)
        let firstRemSq = distSq(v1, firstP)
        for secondFlip in 0..1:
          let u2 = if secondFlip == 0: secondA else: secondB
          let v2 = if secondFlip == 0: secondB else: secondA
          let secondDot = dotVal(u2, v2, secondQ)
          let secondAdjSq = distSq(u2, secondQ)
          let secondRemSq = distSq(v2, secondQ)
          if angleSumStraight(firstDot, secondDot, firstAdjSq, secondAdjSq):
            if sidesMatchGluedTriangle(firstRemSq, secondRemSq, firstAdjSq, secondAdjSq, targetSides):
              return true
  return false
```

- Tries at most `3 * 3 * 2 * 2 = 36` edge-and-endpoint alignments.
- Verifies both the `180°` angle sum and all three resulting side lengths.
- Handles cases where the sample quadrangle's `180°` vertex does not match the cut point.

Role: classify the quadrangle after area filtering and dispatch to the matching shape check.

```nim
proc canFormQuad(
  firstTri, secondTri: array[3, Point],
  quadInput: array[4, Point]
): bool =
  var quad = quadInput
  let signedTwice = crossVal(quad[0], quad[1], quad[2]) + crossVal(quad[0], quad[2], quad[3])
  let quadAreaTwice = if signedTwice < 0: -signedTwice else: signedTwice
  if triangleAreaTwice(firstTri) + triangleAreaTwice(secondTri) != quadAreaTwice:
    return false
  if signedTwice < 0:
    swap(quad[1], quad[3])
  var corners: array[4, Point]
  var cornerCount = 0
  for idx in 0..3:
    let prevPt = quad[(idx + 3) mod 4]
    let currPt = quad[idx]
    let nextPt = quad[(idx + 1) mod 4]
    if crossVal(prevPt, currPt, nextPt) != 0:
      corners[cornerCount] = currPt
      inc cornerCount
  let firstSides = triangleSidesSq(firstTri)
  let secondSides = triangleSidesSq(secondTri)
  if cornerCount == 3:
    var targetTri: array[3, Point]
    targetTri[0] = corners[0]
    targetTri[1] = corners[1]
    targetTri[2] = corners[2]
    let targetSides = triangleSidesSq(targetTri)
    return canFormTriangle(firstTri, secondTri, targetSides)
  var reflexIndex = -1
  for idx in 0..3:
    let prevPt = corners[(idx + 3) mod 4]
    let currPt = corners[idx]
    let nextPt = corners[(idx + 1) mod 4]
    if crossVal(prevPt, currPt, nextPt) < 0:
      reflexIndex = idx
      break
  if reflexIndex == -1:
    let diag0A = triangleSidesSq([corners[0], corners[1], corners[2]])
    let diag0B = triangleSidesSq([corners[0], corners[2], corners[3]])
    if samePair(firstSides, secondSides, diag0A, diag0B):
      return true
    let diag1A = triangleSidesSq([corners[1], corners[2], corners[3]])
    let diag1B = triangleSidesSq([corners[1], corners[3], corners[0]])
    return samePair(firstSides, secondSides, diag1A, diag1B)
  let v0 = corners[reflexIndex]
  let v1 = corners[(reflexIndex + 1) mod 4]
  let v2 = corners[(reflexIndex + 2) mod 4]
  let v3 = corners[(reflexIndex + 3) mod 4]
  let diagA = triangleSidesSq([v0, v1, v2])
  let diagB = triangleSidesSq([v0, v2, v3])
  if samePair(firstSides, secondSides, diagA, diagB):
    return true
  if matchConcaveExtension(v0, v1, v2, v3, firstSides, secondSides):
    return true
  if matchConcaveExtension(v0, v3, v2, v1, firstSides, secondSides):
    return true
  return false
```

- Filters mismatched areas first, then reverses clockwise quads to counter-clockwise order.
- Drops any `180°` corner before checking `cornerCount == 3`, convex diagonals, or dented splits.
- Runs in constant time per test case.

Role: read all input once, parse signed integers without allocations, and flush buffered output.

```nim
proc nextInt(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var negative = false
  if scanPos < dataLen:
    let firstCode = ord(inputData[scanPos])
    if firstCode == minusCharCode:
      negative = true
      inc scanPos
    elif firstCode == plusCharCode:
      inc scanPos
  var value: int64 = 0
  while scanPos < dataLen:
    let digitVal = ord(inputData[scanPos]) - digitZeroCode
    if digitVal < 0 or digitVal > 9:
      break
    value = value * 10 + int64(digitVal)
    inc scanPos
  if negative:
    return -value
  return value
```

- Skips blank lines, spaces, tabs, and carriage returns while keeping minus and plus signs.
- Scans digits directly by index instead of allocating token strings.
- Runs in `O(input bytes)` total across the whole file.

## Complexity

This table gives the time and memory cost of each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read and integer scan | `O(T)` | `O(input bytes)` |
| Shape classification and exact checks | `O(T)` | `O(1)` |
| Buffered output write | `O(T)` | `O(min(output bytes, 256 KiB))` |
| Total | `O(T)` | `O(input bytes)` |

A brute-force rigid-motion search over continuous rotation angles would risk precision errors and extra cost, whereas exact integer geometry decides every case in constant steps.
