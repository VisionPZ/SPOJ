# LANDFILL — Landfill (SPOJ)

https://www.spoj.com/problems/LANDFILL/

## Problem

You have `N` land plots in a row, each starting at height `H[i]`, plus a fixed window width `K` and a rupee budget. Operation `i` costs `C[i]` rupees and raises plots `i` to `min(N, i+K-1)` by `E[i]`, at most once. Pick a subset of operations within the budget that makes the lowest final plot height `V` as large as possible.

Input holds three integers `N`, `Budget`, and `K` on the first line. Each of the next `N` lines holds three integers `H[i]`, `E[i]`, and `C[i]`. Output a single integer `V` followed by a newline.

This table lists the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| `N` | `1 <= N <= 100` |
| `K` | `1 <= K <= 11` |
| `Budget`, `H[i]`, `E[i]`, `C[i]` | `0 <= value <= 1000000` |
| Time limit | `1000 ms` |
| Source limit | `50000 bytes` |

The limits keep every height sum and cost sum inside 64-bit signed integers.

Sample input:

```text
4 20 1
1 3 5
1 7 3
4 6 9
3 5 13
```

Sample output:

```text
3
```

Buying operations 1, 2, and 3 costs 17 rupees and yields heights 4, 8, 10, and 3, so the minimum height is 3.

## Idea

Binary search finds the highest achievable target `V`, while a sliding-window bitmask dynamic program (DP) checks whether budget covers `V`. Picture a shutter of width `K - 1` sliding from left to right across the row of plots. At plot `i`, only the previous `K - 1` operations still touch plot `i`, so one integer bitmask summarizes every active choice.

This runs in `O(log(maxV) * N * 2^(K-1))` time with `O(N * 2^(K-1))` space. Testing all subsets takes `2^N` steps, which overflows time when `N = 100`. The sliding shutter shrinks the exponent from `N` down to `K - 1 <= 10`.

## Why It Works

1. Feasibility is monotone: if a budget reaches height `V`, the same subset also reaches every height below `V`.
2. Plot `1` receives elevation only from operation `1`, so the answer never exceeds `H[0] + E[0] <= 2000000`.
3. Operations with `C[i] > Budget` can never run, so they can be excluded from the upper bound and transitions.
4. Clamping `effectiveSpan = min(K, N)` handles `K > N` without wasting mask bits.
5. Plot `i` receives elevation only from operations `i - effectiveSpan + 1` through `i`, because later operations start after plot `i`.
6. Once the sweep decides operation `i` and enforces plot `i >= V`, operation `i - effectiveSpan + 1` leaves the shutter forever.
7. Shifting `mask` left by one bit and keeping the lowest `effectiveSpan - 1` bits maps every state directly to the next plot.

This table defines each term in the DP transition at plot `i`.

| Term | Meaning |
| --- | --- |
| `mask` | Bit `b` equals `1` when operation `i - 1 - b` was bought |
| `prevGainTable[i * maskCount + mask]` | Total elevation on plot `i` from active earlier operations |
| `requiredGain` | `targetHeight - heights[i]`, the minimum extra height plot `i` needs |
| `currentCost[mask]` | Lowest cost to satisfy plots `0 .. i - 1` ending in `mask` |
| `skipMask` | `(mask shl 1) and keepMask` when skipping operation `i` |
| `buyMask` | `((mask shl 1) or 1) and keepMask` when buying operation `i` |

Every transition keeps `currentCost[mask] <= budgetLimit` and returns `false` early if no state survives step `i`.

Consider `N=4`, `Budget=10`, `K=2`, and `(H, E, C) = [(1,3,4), (0,5,6), (2,4,4), (1,2,5)]`. The DP traces `targetHeight = 3` (feasible) and `targetHeight = 4` (infeasible) below.

| Plot | `h` | Need (`V=3`) | `mask0` (`V=3`) | `mask1` (`V=3`) | Need (`V=4`) | `mask0` (`V=4`) | `mask1` (`V=4`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 2 | INF | 4 | 3 | INF | 4 |
| 2 | 0 | 3 | 4 | 10 | 4 | INF | 10 |
| 3 | 2 | 1 | 10 | 8 | 2 | 10 | INF |
| 4 | 1 | 2 | 8 | INF | 3 | INF | INF |

Target `3` finishes with cost `8 <= 10` (buying operations 1 and 3 gives final heights `4, 3, 6, 5`). Target `4` leaves no valid state at plot 4, so the answer is `3`.

## Code

The program reads all input bytes into one buffer, scans integers by index, and writes the final answer through a flush buffer.

Constants size the output block and convert ASCII digit characters to integer values.

```nim
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
```

`nextInt` walks past whitespace and parses one non-negative integer without allocating token strings.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < dataLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return value
```

The output helpers buffer text and flush in blocks of `262144` bytes.

```nim
proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendIntLine(outputBuffer: var string, value: int) =
  outputBuffer.add $value
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)
```

`canReachHeight` runs the forward bitmask DP across all `plotCount` plots and aborts early if `bestStepCost` exceeds `budgetLimit`.

```nim
proc canReachHeight(
  targetHeight: int,
  plotCount: int,
  budgetLimit: int,
  maskCount: int,
  keepMask: int,
  heights: seq[int],
  elevations: seq[int],
  costs: seq[int],
  prevGainTable: seq[int],
  currentCost: var seq[int],
  nextCost: var seq[int]
): bool =
  let infinityCost = budgetLimit + 1
  for maskIndex in 0 ..< maskCount:
    currentCost[maskIndex] = infinityCost
  currentCost[0] = 0
  var plotIndex = 0
  while plotIndex < plotCount:
    let requiredGain = targetHeight - heights[plotIndex]
    let opCost = costs[plotIndex]
    let opGain = elevations[plotIndex]
    let tableOffset = plotIndex * maskCount
    for maskIndex in 0 ..< maskCount:
      nextCost[maskIndex] = infinityCost
    var bestStepCost = infinityCost
    let canBuyOp = opCost <= budgetLimit
    var maskIndex = 0
    while maskIndex < maskCount:
      let baseCost = currentCost[maskIndex]
      if baseCost <= budgetLimit:
        let gainWithoutOp = prevGainTable[tableOffset + maskIndex]
        if gainWithoutOp >= requiredGain:
          let skipMask = (maskIndex shl 1) and keepMask
          if baseCost < nextCost[skipMask]:
            nextCost[skipMask] = baseCost
            if baseCost < bestStepCost:
              bestStepCost = baseCost
        if canBuyOp:
          let buyCost = baseCost + opCost
          if buyCost <= budgetLimit and gainWithoutOp + opGain >= requiredGain:
            let buyMask = ((maskIndex shl 1) or 1) and keepMask
            if buyCost < nextCost[buyMask]:
              nextCost[buyMask] = buyCost
              if buyCost < bestStepCost:
                bestStepCost = buyCost
      inc maskIndex
    if bestStepCost > budgetLimit:
      return false
    swap(currentCost, nextCost)
    inc plotIndex
  return true
```

`solve` clamps `effectiveSpan`, computes tight binary search bounds, precomputes `prevGainTable`, and runs upper-mid binary search.

```nim
  let effectiveSpan = if rawSpan < plotCount: rawSpan else: plotCount
  let windowBits = effectiveSpan - 1
  let maskCount = 1 shl windowBits
  let keepMask = maskCount - 1
```

Each plot builds its `prevGainTable` row by adding one bit contribution at a time in `O(maskCount)` additions.

```nim
  var prevGainTable = newSeq[int](plotCount * maskCount)
  plotIndex = 0
  while plotIndex < plotCount:
    let tableOffset = plotIndex * maskCount
    prevGainTable[tableOffset] = 0
    var bitIndex = 0
    while bitIndex < windowBits:
      let bitValue = 1 shl bitIndex
      let prevOpIndex = plotIndex - 1 - bitIndex
      let addGain = if prevOpIndex >= 0 and costs[prevOpIndex] <= budgetLimit: elevations[prevOpIndex] else: 0
      var subMask = 0
      while subMask < bitValue:
        prevGainTable[tableOffset + subMask + bitValue] = prevGainTable[tableOffset + subMask] + addGain
        inc subMask
      inc bitIndex
    inc plotIndex
```

The binary search rounds `midHeight` upward so `lowHeight` converges to the maximum feasible height without looping forever.

```nim
  while lowHeight < highHeight:
    let midHeight = lowHeight + (highHeight - lowHeight + 1) div 2
    if canReachHeight(
      midHeight, plotCount, budgetLimit, maskCount, keepMask,
      heights, elevations, costs, prevGainTable, currentCost, nextCost
    ):
      lowHeight = midHeight
    else:
      highHeight = midHeight - 1
```

## Complexity

Let `S = min(K, N)` and `M = 2^(S - 1)` be the number of bitmask states (`M <= 1024`). This table summarizes time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Input read and scan | `O(N)` | `O(N)` |
| Bound computation | `O(N * S)` | `O(N)` |
| `prevGainTable` build | `O(N * M)` | `O(N * M)` |
| Binary search + DP | `O(log(maxV) * N * M)` | `O(M)` |
| Total | `O(log(maxV) * N * 2^(S - 1))` | `O(N * 2^(S - 1))` |

At the upper bounds (`N = 100`, `K = 11`, `maxV <= 2000000`), the search runs at most 21 iterations over `100 * 1024` states. Brute-force subset enumeration takes `O(N * 2^N)` time, which cannot finish within one second.
