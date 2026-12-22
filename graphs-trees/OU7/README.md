# OU7 — Fone Frequencies (SPOJ)

https://www.spoj.com/problems/OU7/

## Problem

Each test case places up to 12 phone towers on a plane, and two towers interfere when their distance is at most 20. Assign an integer frequency to each tower so interfering pairs differ by at least 2, using as few distinct frequencies as possible.

Input repeats test cases until a line with `0`. Each case gives `n`, the tower count, followed by `2n` coordinates `x1 y1 x2 y2 ... xn yn`.

For each case numbered from `1`, print one line:

`The towers in case n can be covered in f frequencies.`

This table lists the stated constraints and judge limits.

| Item | Limit |
| --- | --- |
| Towers per case `n` | `1 <= n <= 12` |
| Neighbors per tower | at most `4` |
| Interference threshold | Euclidean distance `<= 20` |
| Frequency gap for neighbors | at least `2` |
| End marker | `n = 0` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The small tower cap lets an exact graph coloring solver finish quickly per case.

Sample input:

```text
5
0 0 5 7.5 1 -3 10.75 -20.1 12.01 -22
6
0 1 19 0 38 1 38 21 19 22 0 21
0
```

Sample output:

```text
The towers in case 1 can be covered in 3 frequencies.
The towers in case 2 can be covered in 2 frequencies.
```

## Idea

Think of seating noisy neighbors at the fewest dinner tables, then giving each table an even number so any two tables sit at least 2 apart.

Because doubling every color label turns any gap of `1` into a gap of `2`, the fewest distinct frequencies equals the chromatic number (minimum vertex colors with no matching neighbor pair). We check `1` color (no edges) and `2` colors (bipartite breadth-first search), then test `3, 4, ...` with minimum-remaining-values backtracking (always coloring the most constrained tower next).

Testing every assignment naively tries `k^n` choices, which grows to `5^12` instead of pruning dead branches at once. This exact search solves every legal tower map with minimal work.

## Why It Works

1. Any legal frequency assignment gives distinct integers to every nearby pair, so it is a proper vertex coloring of the interference graph.
2. Any proper `k`-coloring yields a legal frequency assignment by multiplying each color index `0 .. k - 1` by `2`.
3. Two towers interfere when `(x1 - x2)^2 + (y1 - y2)^2 <= 400`, which avoids square roots.
4. Storing decimal coordinates as integer floor plus fractional part (up to `8` fractional digits) lets `diffWithinLimit` subtract large coordinates exactly without floating-point cancellation.
5. For inputs with exponents or more than `8` fractional digits, `isNear` falls back to `float64` squared distance.
6. In `canColorWithLimit`, picking the uncolored tower with the fewest open colors detects dead ends early and breaks ties by highest degree.
7. Limiting unused colors to `usedColors` skips symmetric relabelings that produce the same partition.

This table maps each key symbol to its role in the algorithm.

| Symbol | Role |
| --- | --- |
| `nearRadiusSq` | Squared interference distance limit (`400`) |
| `diffWithinLimit` | Exact integer difference check rejecting gaps above `21` |
| `isNear` | Exact scaled-integer or fallback `float64` edge test |
| `isTwoColorable` | Breadth-first check across every connected component |
| `neighborColorMask` | Bitmask of colors already assigned to a tower's neighbors |
| `canColorWithLimit` | Backtracking feasibility test for `colorLimit` colors |

Together, these pieces keep both the geometry test and the coloring search exact.

Consider sample case `1` with five towers: `0:(0,0)`, `1:(5,7.5)`, `2:(1,-3)`, `3:(10.75,-20.1)`, and `4:(12.01,-22)`.

This table lists every pair's squared distance against the limit `400`.

| Pair | `dx` | `dy` | `dx^2 + dy^2` | Near |
| --- | --- | --- | --- | --- |
| `(0, 1)` | `-5` | `-7.5` | `81.25` | Yes |
| `(0, 2)` | `-1` | `3` | `10` | Yes |
| `(0, 3)` | `-10.75` | `20.1` | `519.5725` | No |
| `(0, 4)` | `-12.01` | `22` | `628.2401` | No |
| `(1, 2)` | `4` | `10.5` | `126.25` | Yes |
| `(1, 3)` | `-5.75` | `27.6` | `794.8225` | No |
| `(1, 4)` | `-7.01` | `29.5` | `919.3901` | No |
| `(2, 3)` | `-9.75` | `17.1` | `387.4725` | Yes |
| `(2, 4)` | `-11.01` | `19` | `482.2201` | No |
| `(3, 4)` | `-1.26` | `1.9` | `5.1976` | Yes |

Towers `0`, `1`, and `2` form a triangle, so `isTwoColorable` returns `false` and at least `3` colors are needed.

Coloring towers `0..4` as `(0, 1, 2, 0, 1)` and doubling produces frequencies `(0, 2, 4, 0, 2)`, which separates every near pair by at least `2`.

Note on numeric guards: `maxExactWhole` is `10^17` and `maxExactScale` is `8`. With `abs(diffX) <= 20 * 10^8` and `abs(diffY) <= 20 * 10^8`, the sum `diffX * diffX + diffY * diffY` is at most `8 * 10^18`, which fits inside signed `int64`.

## Code

Buffered I/O layer — reads stdin in `256 KiB` chunks and writes formatted answers in one output buffer.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0
```

- Loop count equals total input bytes divided by `inputBufSize` (`262144`).
- `flushOutput` runs before `outputPos + flushMargin` exceeds `outputBufSize` and once at program exit.
- Cost is amortized `O(1)` per input and output byte.

Exact coordinate test — compares squared Euclidean distance against `nearRadiusSq` without square roots or cancellation.

```nim
proc diffWithinLimit(firstVal, secondVal: int64; diffOut: var int64): bool =
  if firstVal >= secondVal:
    let gap = cast[uint64](firstVal) - cast[uint64](secondVal)
    if gap > 21'u64:
      return false
    diffOut = int64(gap)
  else:
    let gap = cast[uint64](secondVal) - cast[uint64](firstVal)
    if gap > 21'u64:
      return false
    diffOut = -int64(gap)
  return true

proc isNear(firstTower, secondTower: TowerCoord): bool =
  if firstTower.exactOk and secondTower.exactOk:
    var wholeDiffX = 0'i64
    var wholeDiffY = 0'i64
    if not diffWithinLimit(firstTower.wholeX, secondTower.wholeX, wholeDiffX):
      return false
    if not diffWithinLimit(firstTower.wholeY, secondTower.wholeY, wholeDiffY):
      return false
    let scaleX = if firstTower.scaleX > secondTower.scaleX: firstTower.scaleX else: secondTower.scaleX
    let scaleY = if firstTower.scaleY > secondTower.scaleY: firstTower.scaleY else: secondTower.scaleY
    let commonScale = if scaleX > scaleY: scaleX else: scaleY
    let scaleFactor = pow10Table[commonScale]
    let firstFracX = firstTower.fracX * pow10Table[commonScale - firstTower.scaleX]
    let secondFracX = secondTower.fracX * pow10Table[commonScale - secondTower.scaleX]
    let firstFracY = firstTower.fracY * pow10Table[commonScale - firstTower.scaleY]
    let secondFracY = secondTower.fracY * pow10Table[commonScale - secondTower.scaleY]
    let diffX = wholeDiffX * scaleFactor + (firstFracX - secondFracX)
    let diffY = wholeDiffY * scaleFactor + (firstFracY - secondFracY)
    let maxCoordDiff = nearRadius * scaleFactor
    if diffX > maxCoordDiff or diffX < -maxCoordDiff:
      return false
    if diffY > maxCoordDiff or diffY < -maxCoordDiff:
      return false
    let distSq = diffX * diffX + diffY * diffY
    let limitSq = nearRadiusSq * scaleFactor * scaleFactor
    return distSq <= limitSq
  let diffX = firstTower.floatX - secondTower.floatX
  let diffY = firstTower.floatY - secondTower.floatY
  return diffX * diffX + diffY * diffY <= float64(nearRadiusSq)
```

- Using `cast[uint64]` prevents signed overflow when subtracting extreme opposite-sign coordinates.
- Checking `diffX` and `diffY` against `maxCoordDiff` keeps both squared terms safely inside `int64`.
- Cost is `O(1)` per tower pair.

Fast two-coloring check — tests whether every connected component is bipartite.

```nim
proc isTwoColorable(towerCount: int): bool =
  for towerIdx in 0 ..< towerCount:
    towerColor[towerIdx] = -1
  for startIdx in 0 ..< towerCount:
    if towerColor[startIdx] >= 0:
      continue
    var headIdx = 0
    var tailIdx = 0
    towerColor[startIdx] = 0
    bfsQueue[tailIdx] = startIdx
    inc tailIdx
    while headIdx < tailIdx:
      let curIdx = bfsQueue[headIdx]
      inc headIdx
      let nextColor = towerColor[curIdx] xor 1
      for adjIdx in 0 ..< towerDegree[curIdx]:
        let otherIdx = neighbors[curIdx][adjIdx]
        if towerColor[otherIdx] < 0:
          towerColor[otherIdx] = nextColor
          bfsQueue[tailIdx] = otherIdx
          inc tailIdx
        elif towerColor[otherIdx] != nextColor:
          return false
  return true
```

- Outer loop visits every component so disconnected graphs cannot skip an odd cycle.
- Returns `false` at the first edge joining two towers of the same color.
- Cost is `O(V + E)` with `V <= 12` and `E <= 24`.

Minimum-remaining-values backtracking — checks whether a graph accepts a proper coloring with `colorLimit` colors.

```nim
proc canColorWithLimit(towerCount, colorLimit, coloredCount, usedColors: int): bool =
  if coloredCount == towerCount:
    return true
  let fullColorMask = (1 shl colorLimit) - 1
  var chosenIdx = -1
  var chosenAvailMask = 0
  var minOptionCount = colorLimit + 1
  var chosenDegree = -1
  for towerIdx in 0 ..< towerCount:
    if towerColor[towerIdx] >= 0:
      continue
    let availMask = fullColorMask and (not neighborColorMask[towerIdx])
    let optionCount = countBits(availMask)
    if optionCount == 0:
      return false
    if optionCount < minOptionCount or
       (optionCount == minOptionCount and towerDegree[towerIdx] > chosenDegree):
      minOptionCount = optionCount
      chosenDegree = towerDegree[towerIdx]
      chosenIdx = towerIdx
      chosenAvailMask = availMask
      if optionCount == 1:
        break
  let maxTryColor = if usedColors < colorLimit: usedColors else: colorLimit - 1
  let deg = towerDegree[chosenIdx]
  var savedMasks: array[maxTowers, int]
  for colorVal in 0 .. maxTryColor:
    let colorBit = 1 shl colorVal
    if (chosenAvailMask and colorBit) == 0:
      continue
    towerColor[chosenIdx] = colorVal
    for adjIdx in 0 ..< deg:
      let otherIdx = neighbors[chosenIdx][adjIdx]
      savedMasks[adjIdx] = neighborColorMask[otherIdx]
      neighborColorMask[otherIdx] = neighborColorMask[otherIdx] or colorBit
    let nextUsed = if colorVal == usedColors: usedColors + 1 else: usedColors
    if canColorWithLimit(towerCount, colorLimit, coloredCount + 1, nextUsed):
      return true
    for adjIdx in 0 ..< deg:
      let otherIdx = neighbors[chosenIdx][adjIdx]
      neighborColorMask[otherIdx] = savedMasks[adjIdx]
    towerColor[chosenIdx] = -1
  return false
```

- Saving each neighbor's prior `neighborColorMask` avoids clearing a bit still forbidden by another neighbor.
- Capping `colorVal` at `usedColors` eliminates duplicate permutations of unused color indices.
- Returning immediately on `optionCount == 0` cuts dead branches before recursing.

Case solver — builds the interference graph and returns the smallest valid color count.

```nim
proc solveCase(towerCount: int): int =
  for towerIdx in 0 ..< towerCount:
    towerDegree[towerIdx] = 0
  var edgeCount = 0
  for firstIdx in 0 ..< towerCount:
    for secondIdx in firstIdx + 1 ..< towerCount:
      if isNear(towers[firstIdx], towers[secondIdx]):
        neighbors[firstIdx][towerDegree[firstIdx]] = secondIdx
        inc towerDegree[firstIdx]
        neighbors[secondIdx][towerDegree[secondIdx]] = firstIdx
        inc towerDegree[secondIdx]
        inc edgeCount
  if edgeCount == 0:
    return 1
  if isTwoColorable(towerCount):
    return 2
  for colorLimit in 3 ..< towerCount:
    for towerIdx in 0 ..< towerCount:
      towerColor[towerIdx] = -1
      neighborColorMask[towerIdx] = 0
    if canColorWithLimit(towerCount, colorLimit, 0, 0):
      return colorLimit
  return towerCount
```

- Handles zero-edge and bipartite graphs in linear time before launching backtracking.
- Stops at the first feasible `colorLimit`, falling back to `towerCount` if no smaller count works.

## Complexity

This table summarizes time and space cost per phase for a case with `n` towers (`n <= 12`).

| Phase | Time | Space |
| --- | --- | --- |
| Read coordinates | `O(input bytes)` | `O(1)` (`256 KiB` buffer) |
| Build interference graph | `O(n^2)` | `O(n^2)` fixed arrays |
| Edge-free and 2-coloring checks | `O(n + E)` | `O(n)` |
| Backtracking for `k >= 3` | Worst-case `O(k^n)`, strongly pruned | `O(n^2)` recursion stack |
| Buffered output | `O(output bytes)` | `O(1)` (`256 KiB` buffer) |
| Total per case | `O(n^2 + pruned k^n)` | `O(1)` fixed memory |

A naive brute-force search tries every assignment of `k` colors to all `n` towers without pruning or symmetry breaking. With `n <= 12` and degree at most `4`, pruning and minimum-remaining-values ordering resolve each case almost instantly inside constant memory.
