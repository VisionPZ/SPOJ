# TAP2014D — Fractal domino (SPOJ)

https://www.spoj.com/problems/TAP2014D/

## Problem

You receive an `N x N` grid with some occupied cells and a recursion order `K`. A regular domino (order `0`) is a `1 x 2` horizontal or `2 x 1` vertical piece. A fractal domino of order `K > 0` replaces each of its two cells with a copy of the grid, then covers that double grid with order `K - 1` fractal dominoes. Assuming every valid covering and every piece of the same orientation and order are equally likely, find the expected fraction of order-`0` dominoes that are vertical.

**Input:** An integer `T`, then `T` test cases. Each case gives `N` and `K` on one line, followed by `N` lines of `N` integers (`1` for occupied, `0` for free). The board always has at least one valid covering and is never fully occupied.

**Output:** One line per case with the expected vertical fraction rounded to exactly 5 decimal places.

The table lists the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| Test cases (`T`) | `1 <= T <= 200` |
| Board size (`N`) | `2 <= N <= 8` |
| Fractal order (`K`) | `0 <= K <= 10^9` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample asks for the vertical share on a `4 x 4` board with two middle cells blocked at order `2`.

```text
Input:
1
4 2
0 0 0 0
0 1 1 0
0 0 0 0
0 0 0 0

Output:
0.50750
```

## Idea

Think of nested tile orders like a two-color copying machine: each horizontal tile copies a fixed blend of smaller horizontal and vertical tiles, and each vertical tile copies another fixed blend. Because every fractal piece of the same order contains the same number of order-`0` dominoes, the vertical fraction depends only on three single-layer boards: the base board `B` (`N x N`), two copies placed side by side `H` (`N x 2N`), and two copies stacked vertically `V` (`2N x N`). Broken-profile dynamic programming (a row-by-row bitmask scan along the frontier) counts coverings and total vertical pieces on `B`, `V`, and the transpose of `H` in exact `int64` arithmetic, then a closed-form two-state recurrence advances the fraction to order `K` in constant time.

A naive recursive expansion visits every nested piece and blows up exponentially with `K`. This reduction turns `K = 10^9` into one algebraic step.

## Why It Works

1. Every fractal domino of order `k` holds the exact same number of order-`0` dominoes. If `B` has `F` free cells, then `B` uses `F / 2` order-`k` pieces, and each order-`k` piece contains `F^k` order-`0` pieces regardless of orientation.
2. Independent uniform choice of sub-pieces makes the outer covering of `B`, `H`, or `V` uniform over regular domino coverings. Let `p_B`, `p_H`, and `p_V` be the expected vertical fractions of regular domino coverings on `B`, `H`, and `V`.
3. Let `h(k)` and `v(k)` be the expected order-`0` vertical fractions inside a horizontal and a vertical fractal domino of order `k`. At `k = 0`, `h(0) = 0` and `v(0) = 1`.
4. Each step applies the same two-by-two transition matrix: `h(k) = (1 - p_H) * h(k - 1) + p_H * v(k - 1)` and `v(k) = (1 - p_V) * h(k - 1) + p_V * v(k - 1)`. The board answer is `ans(K) = (1 - p_B) * h(K) + p_B * v(K)`.
5. Subtracting the two equations yields `v(k) - h(k) = r^k` where `r = p_V - p_H`. Summing the geometric series gives `h(K) = p_H * (1 - r^K) / (1 - r)` and `v(K) = h(K) + r^K`.
6. Transposing `H` turns it into a `2N x N` board `HT` whose width is still `N <= 8`. Every vertical domino in `HT` corresponds to a horizontal domino in `H`, so `p_H = 1 - p_HT`.
7. The maximum `2N x N` board is an empty `16 x 8` grid with `540,061,286,536,921` coverings and `17,602,594,599,423,416` summed vertical pieces. That exceeds `float64` exact integer range (`2^53`), so the DP stores counts in `int64` (`<= 9.22e18`) without loss.

The table maps each formula term to its meaning in the program.

| Term | Program name | Role |
| --- | --- | --- |
| `p_H` | `horizToVert` | Probability a piece inside `H` is vertical |
| `1 - p_H` | `stayHoriz` | Probability a piece inside `H` stays horizontal |
| `1 - p_V` | `vertToHoriz` | Probability a piece inside `V` flips to horizontal |
| `p_V` | `stayVert` | Probability a piece inside `V` stays vertical |
| `1 - r` | `sumFlip` | Sum `p_H + (1 - p_V)` computed without cancellation |
| `1 + r` | `sumStay` | Sum `(1 - p_H) + p_V` computed without cancellation |

Both `sumFlip` and `sumStay` add two non-negative probabilities, which prevents subtraction error near `r = 1` or `r = -1`.

The table traces the sample `4 x 4` board (`F = 14`, `D_B = 7`, `D_H = D_V = 14`) from exact DP counts through `K = 2`.

| Board or order | Value | Result |
| --- | --- | --- |
| `B` (`4 x 4`) | `ways = 6`, `vsum = 22`, `total = 42` | `p_B = 0.523810` |
| `H` (`4 x 8`) | `ways = 89`, `vsum = 596`, `total = 1246` | `p_H = 0.478331` |
| `V` (`8 x 4`) | `ways = 52`, `vsum = 390`, `total = 728` | `p_V = 0.535714` |
| `k = 0` | `h(0) = 0.000000`, `v(0) = 1.000000` | `ans(0) = 0.523810` |
| `k = 1` | `h(1) = 0.478331`, `v(1) = 0.535714` | `ans(1) = 0.508389` |
| `k = 2` | `h(2) = 0.505779`, `v(2) = 0.509072` | `ans(2) = 0.507504 -> 0.50750` |

Two iterations already pull the vertical share close to the stationary balance `0.50741` and match the sample output `0.50750`.

**Rounding and cancellation notes:** When `sumFlip <= 0.5`, `log1p(-sumFlip)` and `expm1` compute `1 - r^K` without cancellation even for `K = 10^9`. When `sumStay <= 0.5`, the code evaluates the even power `evenOrder = orderCount - (orderCount and 1)` first and applies one non-negative matrix step if `orderCount` is odd. When `|r| < 0.5`, direct `pow` finishes cleanly and values with `orderCount >= 64` vanish below `2^-64`. The exact `sumFlip == 0` and `sumStay == 0` branches guard against `log1p(-1)`. Output uses C `snprintf` with `%.5f` (IEEE 754 round-half-to-even).

## Code

Bulk input and hand integer scanner: reads stdin once in `64 KiB` chunks and skips separators (spaces, tabs, blank lines, and `CRLF`).

```nim
proc readAllInput(): string =
  result = ""
  var totalBytes = 0
  while true:
    result.setLen(totalBytes + readChunkBytes)
    let bytesRead = readBuffer(stdin, addr result[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  result.setLen(totalBytes)

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc(scanPos)
  return parsedValue
```

Loop runs in `O(inputBytes)`. Only non-negative integers appear in the statement, so no sign branch is needed.

Broken-profile DP: counts valid coverings (`waysTable`) and summed vertical dominoes (`vertTable`) on any board up to `16 x 8`.

```nim
proc solveBoard(
  grid: var GridBuffer,
  rowCount: int,
  colCount: int
): tuple[waysCount: int64, verticalSum: int64] =
  let maskCount = 1 shl colCount
  let topBit = 1 shl (colCount - 1)
  var waysTable: array[2, array[maxMaskCount, int64]]
  var vertTable: array[2, array[maxMaskCount, int64]]
  var currIdx = 0
  waysTable[currIdx][0] = 1'i64
  for rowIdx in 0 ..< rowCount:
    for colIdx in 0 ..< colCount:
      let nextIdx = currIdx xor 1
      for mask in 0 ..< maskCount:
        waysTable[nextIdx][mask] = 0'i64
        vertTable[nextIdx][mask] = 0'i64
      let isOccupied = grid[rowIdx][colIdx] != 0'u8
      let canRight = (colIdx + 1 < colCount) and (grid[rowIdx][colIdx + 1] == 0'u8)
      let canDown = (rowIdx + 1 < rowCount) and (grid[rowIdx + 1][colIdx] == 0'u8)
      for mask in 0 ..< maskCount:
        let currWays = waysTable[currIdx][mask]
        if currWays == 0'i64:
          continue
        let currVert = vertTable[currIdx][mask]
        let cellFilled = (mask and 1) != 0
        if cellFilled or isOccupied:
          if not (cellFilled and isOccupied):
            let nextMask = mask shr 1
            waysTable[nextIdx][nextMask] += currWays
            vertTable[nextIdx][nextMask] += currVert
        else:
          if canRight and (mask and 2) == 0:
            let nextMask = (mask shr 1) or 1
            waysTable[nextIdx][nextMask] += currWays
            vertTable[nextIdx][nextMask] += currVert
          if canDown:
            let nextMask = (mask shr 1) or topBit
            waysTable[nextIdx][nextMask] += currWays
            vertTable[nextIdx][nextMask] += currVert + currWays
      currIdx = nextIdx
  return (waysTable[currIdx][0], vertTable[currIdx][0])
```

Bit `0` of `mask` tracks the current cell and bit `1` tracks the cell to the right. Flipping `currIdx` avoids copying arrays, and `int64` prevents precision loss beyond `2^53`. Cost is `O(rowCount * colCount * 2^colCount)`.

Closed-form order advancement: computes `(h(K), v(K))` across all eigenvalue regimes without catastrophic cancellation.

```nim
proc evalOrderFraction(
  stayHoriz: float64,
  horizToVert: float64,
  vertToHoriz: float64,
  stayVert: float64,
  orderCount: int
): tuple[horizFrac: float64, vertFrac: float64] =
  if orderCount == 0:
    return (0.0, 1.0)
  if orderCount == 1:
    return (horizToVert, stayVert)
  let sumFlip = horizToVert + vertToHoriz
  let sumStay = stayHoriz + stayVert
  if sumFlip == 0.0:
    return (0.0, 1.0)
  if sumStay == 0.0:
    if (orderCount and 1) == 0:
      return (0.0, 1.0)
    return (1.0, 0.0)
  if sumFlip <= 0.5:
    let exponentVal = float64(orderCount) * cLog1p(-sumFlip)
    let eigenPower = cExp(exponentVal)
    let oneMinusPower = -cExpm1(exponentVal)
    let horizFrac = horizToVert * (oneMinusPower / sumFlip)
    return (horizFrac, horizFrac + eigenPower)
  if sumStay <= 0.5:
    let evenOrder = orderCount - (orderCount and 1)
    var horizFrac = 0.0
    var vertFrac = 1.0
    if evenOrder > 0:
      let exponentVal = float64(evenOrder) * cLog1p(-sumStay)
      let absPower = cExp(exponentVal)
      let oneMinusPower = -cExpm1(exponentVal)
      horizFrac = horizToVert * (oneMinusPower / sumFlip)
      vertFrac = horizFrac + absPower
    if (orderCount and 1) != 0:
      let nextHoriz = stayHoriz * horizFrac + horizToVert * vertFrac
      let nextVert = vertToHoriz * horizFrac + stayVert * vertFrac
      horizFrac = nextHoriz
      vertFrac = nextVert
    return (horizFrac, vertFrac)
  let eigenVal = stayVert - horizToVert
  let eigenPower = if orderCount >= 64: 0.0 else: cPow(eigenVal, float64(orderCount))
  let horizFrac = horizToVert * (1.0 - eigenPower) / sumFlip
  let vertFrac = (horizToVert + vertToHoriz * eigenPower) / sumFlip
  return (horizFrac, vertFrac)
```

Every branch avoids `log1p(-1)` and avoids subtracting two nearly equal numbers. Cost is `O(1)` per case.

Main driver and block-buffered output: builds `baseGrid`, `vertGrid`, and `horizTransGrid`, solves all three boards when `orderCount > 0`, and flushes output in `256 KiB` blocks.

```nim
    let baseDominoCount = int64(freeCount shr 1)
    let pairDominoCount = int64(freeCount)
    let baseRes = solveBoard(baseGrid, boardSize, boardSize)
    let baseTotal = baseRes.waysCount * baseDominoCount
    let baseVertProb = float64(baseRes.verticalSum) / float64(baseTotal)
    let baseHorizProb = float64(baseTotal - baseRes.verticalSum) / float64(baseTotal)
    var answer = baseVertProb
    if orderCount > 0:
      let vertRes = solveBoard(vertGrid, boardSize * 2, boardSize)
      let horizTransRes = solveBoard(horizTransGrid, boardSize * 2, boardSize)
      let vertTotal = vertRes.waysCount * pairDominoCount
      let horizTotal = horizTransRes.waysCount * pairDominoCount
      let stayHoriz = float64(horizTransRes.verticalSum) / float64(horizTotal)
      let horizToVert = float64(horizTotal - horizTransRes.verticalSum) / float64(horizTotal)
      let vertToHoriz = float64(vertTotal - vertRes.verticalSum) / float64(vertTotal)
      let stayVert = float64(vertRes.verticalSum) / float64(vertTotal)
      let orderFrac = evalOrderFraction(stayHoriz, horizToVert, vertToHoriz, stayVert, orderCount)
      answer = baseHorizProb * orderFrac.horizFrac + baseVertProb * orderFrac.vertFrac
    appendFormattedFive(outputBuffer, answer)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Transposing `H` into `horizTransGrid` keeps the bitmask width at `N <= 8` instead of `2N <= 16`. That cuts the DP table by a factor of `256`.

## Complexity

The table summarizes time and space per phase for `T` cases of board size `N` and order `K`.

| Phase | Time | Space |
| --- | --- | --- |
| Input read and scan | `O(T * N^2)` | `O(inputBytes)` |
| Base board `B` DP | `O(T * N^2 * 2^N)` | `O(2^N)` |
| Stacked boards `V` and `HT` DP | `O(T * N^2 * 2^N)` | `O(2^N)` |
| Order `K` evaluation | `O(T)` | `O(1)` |
| Buffered output | `O(T)` | `O(1)` |
| **Total** | **`O(T * N^2 * 2^N)`** | **`O(inputBytes + 2^N)`** |

At the worst bound (`T = 200`, `N = 8`), all three DP passes perform about `16.4 million` state updates inside tiny `L1`-resident arrays. A naive approach that keeps `2N` bits in the mask for `H` takes `O(T * N^2 * 2^(2N))`, which is `256` times more work, and expanding fractal levels directly grows exponentially in `K`.
