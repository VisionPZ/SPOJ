# ACPC10F — World of cubes (SPOJ)

<https://www.spoj.com/problems/ACPC10F/>

## Problem

A rectangular hall spans `[0, X] x [0, Y] x [0, Z]` with integer dimensions `1 <= X, Y, Z <= 10^9`.
Inside the hall sit `N` focal points (`1 <= N <= 50`) with integer coordinates.
We place one axis-aligned cube of side length `D` centered at each focal point.

Cubes may overlap and extend outside the hall.
Each test case ends with `0 0 0 0` and asks for `k. D`, where `k` starts at `1`.
Find the minimum positive integer `D` whose cubes cover the whole hall.

## Idea

Multiply the hall dimensions and focal coordinates by `2`.
A cube of side `D` centered at `(x, y, z)` then has integer radius `D` around `(2x, 2y, 2z)`.
This removes all half-integers when `D` is odd.

Binary search over `D` between exact integer bounds.
Each `isCovered(D)` check clips every cube to `[0, 2X] x [0, 2Y] x [0, 2Z]`.
Coordinate compression reduces each axis to at most `2N + 1 = 101` elementary intervals.

Two `uint64` masks store all covered `z`-intervals per `(x, y)` cell.
For each `x`-slice where a cube ends, the solver sweeps active cubes over `y` and ORs their `z`-masks.
An uncovered cell saves its quadrupled midpoint as a witness for later binary search steps.

## Why It Works

Because `X, Y, Z >= 1`, the closed hall is the closure of its open interior.
A finite union of closed cubes covers the hall if and only if it covers every open elementary cell.
Every compressed cell lies fully inside or fully outside each clipped cube.

The witness midpoint uses `2 * (lx + rx) / 2` in integer space so no rounding occurs.
If no cube contains that point at a candidate `D`, the candidate cannot cover the hall.

If no cube leaves between slice `s - 1` and slice `s`, the active cube set can only grow.
A covered slice `s - 1` therefore guarantees coverage on slice `s`, so the solver skips `s`.

The binary search lower bound combines exact 1D axis gaps and Chebyshev distances to all eight corners.
The upper bound takes the smallest single-cube side length that covers all three axes.
All arithmetic stays within signed 64-bit integers since doubled coordinates reach `4 * 10^9` and witness probes reach `8 * 10^9`.

## Code

The core predicate checks cached witnesses, compresses all three axes, and sweeps `x`-slices with 128-bit `z`-masks:

```nim
proc isCovered(diameter: int64): bool =
  for i in 0 ..< cubeCount:
    var lowVal = pointX[i] - diameter
    if lowVal < 0'i64:
      lowVal = 0'i64
    var highVal = pointX[i] + diameter
    if highVal > hallX:
      highVal = hallX
    cubeLx[i] = lowVal
    cubeRx[i] = highVal

    lowVal = pointY[i] - diameter
    if lowVal < 0'i64:
      lowVal = 0'i64
    highVal = pointY[i] + diameter
    if highVal > hallY:
      highVal = hallY
    cubeLy[i] = lowVal
    cubeRy[i] = highVal

    lowVal = pointZ[i] - diameter
    if lowVal < 0'i64:
      lowVal = 0'i64
    highVal = pointZ[i] + diameter
    if highVal > hallZ:
      highVal = hallZ
    cubeLz[i] = lowVal
    cubeRz[i] = highVal

  for w in 0 ..< witnessCount:
    let wx = witnessX[w]
    let wy = witnessY[w]
    let wz = witnessZ[w]
    var hit = false
    for i in 0 ..< cubeCount:
      if (cubeLx[i] shl 1) <= wx and wx <= (cubeRx[i] shl 1) and
         (cubeLy[i] shl 1) <= wy and wy <= (cubeRy[i] shl 1) and
         (cubeLz[i] shl 1) <= wz and wz <= (cubeRz[i] shl 1):
        hit = true
        break
    if not hit:
      return false
```

After compressing the clipped coordinates into `xCoords`, `yCoords`, and `zCoords`, each cube receives a 128-bit mask over `z`-intervals:

```nim
  for sliceX in 0 ..< xIntervalCount:
    if sliceX > 0 and not cubeLeftAtSlice[sliceX]:
      continue
    for sliceY in 0 ..< yIntervalCount:
      coverLo[sliceY] = 0'u64
      coverHi[sliceY] = 0'u64
    for i in 0 ..< cubeCount:
      if xStart[i] <= sliceX and sliceX < xEnd[i]:
        let maskLo = zMaskLo[i]
        let maskHi = zMaskHi[i]
        for sliceY in yStart[i] ..< yEnd[i]:
          coverLo[sliceY] = coverLo[sliceY] or maskLo
          coverHi[sliceY] = coverHi[sliceY] or maskHi
    for sliceY in 0 ..< yIntervalCount:
      let missingLo = fullZLo and (not coverLo[sliceY])
      let missingHi = fullZHi and (not coverHi[sliceY])
      if missingLo != 0'u64 or missingHi != 0'u64:
        let sliceZ = findUncoveredBit(missingLo, missingHi)
        recordWitness(
          xCoords[sliceX] + xCoords[sliceX + 1],
          yCoords[sliceY] + yCoords[sliceY + 1],
          zCoords[sliceZ] + zCoords[sliceZ + 1]
        )
        return false
  result = true
```

Each axis gap check enforces the minimum side length needed to cover `[0, limit]` along one coordinate:

```nim
proc maxGapBound(coords: var array[maxCoordSlots, int64]; count: int; limit: int64): int64 =
  let sortedCount = sortAndUnique(coords, count)
  var worstGap = coords[0]
  let rightGap = limit - coords[sortedCount - 1]
  if rightGap > worstGap:
    worstGap = rightGap
  for i in 0 ..< sortedCount - 1:
    let betweenGap = (coords[i + 1] - coords[i] + 1'i64) shr 1
    if betweenGap > worstGap:
      worstGap = betweenGap
  result = worstGap
```

## Complexity

The table below lists the worst-case time and space bounds per test case, where `M = max(X, Y, Z)`.

| Step | Time | Space |
| :--- | :--- | :--- |
| Initial bounds | `O(N^2)` | `O(N)` |
| Single `isCovered` check | `O(N^3)` bit operations | `O(N)` |
| Full binary search | `O(N^3 log M)` | `O(N)` |

Fixed-size arrays hold all coordinates and masks with zero heap allocation per test case.
