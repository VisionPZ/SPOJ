# BTCODE_F — Life Game (SPOJ)

https://www.spoj.com/problems/BTCODE_F/

## Problem

You start with health `0` on a rectangular grid of signed integer potions. You choose any cell on the top row, walk downward one row at a time, and step left, straight, or right on each move. Return the smallest and largest final health inside `[A, B]`, or `NO NO` if no path hits that window.

The input starts with an integer `t` counting test cases. Each case gives grid size `M` and `N`, target bounds `A` and `B`, and `M` rows of `N` integers `Vij`. Each cell forces you to add `Vij` to your current health, which can drop below zero at any step.

Print one line per test case with two space-separated integers `Hmin Hmax` inside `[A, B]`. If no path finishes inside `[A, B]`, print `NO NO`.

This table lists the statement bounds and judge limits.

| Parameter | Constraint or limit |
| :--- | :--- |
| Test cases `t` | `t <= 10` |
| Grid dimensions `M, N` | `1 <= M, N <= 25` |
| Target interval `[A, B]` | `-1000 <= A <= B < 1000` |
| Potion value `Vij` | `-25 <= Vij <= 25` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

Every valid path finishes with a health between `-625` and `625`.

Sample input:

```
2
3 3
5 10
2 5 10
-1 -10 3
-3 6 -2
2 3
8 11
2 5 10
-1 -10 2
```

Sample output:

```
6 10
NO NO
```

## Idea

Track every reachable health sum at each cell like sliding checkmarks along a ruler of integers. A single row-by-row dynamic programming (DP) pass merges the neighbor checkmarks and shifts them by the current potion value.

Each cell holds a fixed `1251`-bit set inside `20` unsigned `64`-bit integers (`BitSet`). Shifting and combining `20` words takes constant time, so each cell costs `O(W)` work where `W = 20`. Exploring all paths directly explores up to `N * 3^(M - 1)` routes, which explodes past `10^12` steps at `M = N = 25`.

Because every possible health lies in `[-625, 625]`, bitsets answer both `Hmin` and `Hmax` in one tiny scan.

## Why It Works

1. Any path visits one cell per row, so its sum stays inside `[-25 * M, 25 * M]`, which fits inside `[-625, 625]`.
2. Shifting health `h` by `HealthOffset = 625` maps every legal sum to bit index `0..1250` inside `20` `uint64` words.
3. All paths reaching `(r, c)` arrive from `(r - 1, c - 1)`, `(r - 1, c)`, or `(r - 1, c + 1)`. The bitwise OR of those three sets gives every sum entering `(r, c)`.
4. Adding potion value `V` shifts every bit in the merged set left by `V` when `V > 0`, or right by `-V` when `V < 0`. Since `|V| <= 25 < 64`, bits cross at most one word boundary.
5. Storing full reachable sets avoids the trap of keeping only minimum and maximum health per cell, which misses valid interior sums and parity gaps.
6. After the last row, scanning bits inside `[max(A, -625), min(B, 625)]` from left to right finds `Hmin`, and from right to left finds `Hmax`.

This table summarizes the state formulas used on each row.

| Step | Formula |
| :--- | :--- |
| Bit index | `shifted = health + HealthOffset` |
| Word and bit | `wordIdx = shifted shr 6`, `bitIdx = shifted and 63` |
| Enter cell `(r, c)` | `merged = prev[c - 1] \| prev[c] \| prev[c + 1]` |
| Apply potion `V` | `curr[c] = shift(merged, V)` |
| Scan window | `[max(A, -625), min(B, 625)]` |

Each formula handles positive and negative sums with zero branching per sum value.

Worked example on sample case 1 (`M = 3`, `N = 3`, `[A, B] = [5, 10]`):

- Row 0 sets one bit per starting cell: `[[2], [5], [10]]`.
- Row 1 merges neighbors and adds `[-1, -10, 3]`: `[[1, 4], [-8, -5, 0], [8, 13]]`.
- Row 2 merges neighbors and adds `[-3, 6, -2]`: `[[-11, -8, -3, -2, 1], [-2, 1, 6, 7, 10, 14, 19], [-10, -7, -2, 6, 11]]`.
- Union across row 2 gives `[-11, -10, -8, -7, -3, -2, 1, 6, 7, 10, 11, 14, 19]`.
- Intersecting with `[5, 10]` yields `[6, 7, 10]`, so `Hmin = 6` and `Hmax = 10`.

## Code

Fixed bounds and bitset layout size all arrays once outside the test loop.

```nim
const
  MaxGridSize = 25
  MaxAbsPotion = 25
  MaxAbsHealth = MaxGridSize * MaxAbsPotion
  HealthOffset = MaxAbsHealth
  WordCount = (2 * MaxAbsHealth + 64) div 64
  InputChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  AsciiZero = 48

type
  BitSet = array[WordCount, uint64]
```

`WordCount` evaluates to `20`, giving `1280` bits for the `1251` legal sums. Static allocation avoids heap churn across cases and runs in `O(1)` time.

Word-shift propagation adds a signed potion value to every reachable sum in parallel.

```nim
proc shiftBitSet(src: BitSet; delta: int; dst: var BitSet) {.inline.} =
  if delta == 0:
    for wordIdx in 0 ..< WordCount:
      dst[wordIdx] = src[wordIdx]
  elif delta > 0:
    let invShift = 64 - delta
    dst[0] = src[0] shl delta
    for wordIdx in 1 ..< WordCount:
      dst[wordIdx] = (src[wordIdx] shl delta) or (src[wordIdx - 1] shr invShift)
  else:
    let shift = -delta
    let invShift = 64 - shift
    for wordIdx in 0 ..< WordCount - 1:
      dst[wordIdx] = (src[wordIdx] shr shift) or (src[wordIdx + 1] shl invShift)
    dst[WordCount - 1] = src[WordCount - 1] shr shift
```

Because `|delta| <= 25`, `invShift` stays between `39` and `63` and avoids undefined `64`-bit shifts. Carry bits cross only one neighbor word, and the loop costs `O(WordCount)` time.

The row transition toggles two banks so each cell updates from the prior row with zero copying.

```nim
    for rowIdx in 1 ..< rowCount:
      for colIdx in 0 ..< colCount:
        var cellValue = 0
        discard nextInt(inputData, scanPos, cellValue)
        for wordIdx in 0 ..< WordCount:
          mergedState[wordIdx] = rowStates[prevBank][colIdx][wordIdx]
        if colIdx > 0:
          orInto(mergedState, rowStates[prevBank][colIdx - 1])
        if colIdx + 1 < colCount:
          orInto(mergedState, rowStates[prevBank][colIdx + 1])
        shiftBitSet(mergedState, cellValue, rowStates[currBank][colIdx])
      let swapBank = prevBank
      prevBank = currBank
      currBank = swapBank
```

Boundary checks skip out-of-range columns `colIdx - 1` and `colIdx + 1`. Merging once before calling `shiftBitSet` cuts shifts by a factor of three. The loop runs in `O(M * N * WordCount)` time per case.

Final extraction unions the last row and scans the clamped target window from both ends.

```nim
    let scanLow = if lowBound > -MaxAbsHealth: lowBound else: -MaxAbsHealth
    let scanHigh = if highBound < MaxAbsHealth: highBound else: MaxAbsHealth
    var found = false
    var minHealth = 0
    var maxHealth = 0
    var health = scanLow
    while health <= scanHigh:
      if hasHealth(finalState, health):
        minHealth = health
        found = true
        break
      inc health
    if found:
      health = scanHigh
      while health >= minHealth:
        if hasHealth(finalState, health):
          maxHealth = health
          break
        dec health
```

Clamping `[lowBound, highBound]` to `[-625, 625]` prevents out-of-range bit lookups when `A` or `B` exceeds the legal health span. Stopping the reverse scan at `minHealth` skips impossible work. This scan costs `O(S)` where `S <= 1251`.

## Complexity

Let `t` be the test count, `M` rows, and `N` columns. Let `S = 50 * M + 1` be the sum span and `W = ceil(S / 64)` the word count (`W <= 20`).

This table breaks down time and space across each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read and scan | `O(input bytes)` | `O(input bytes)` |
| Row 0 initialization | `O(t * N * W)` | `O(N * W)` |
| Bitset DP transitions | `O(t * M * N * W)` | `O(N * W)` |
| Final union and bound scan | `O(t * (N * W + S))` | `O(W)` |
| Buffered output write | `O(t)` | `O(1)` |
| Total | `O(input bytes + t * M * N * W)` | `O(input bytes + N * W)` |

Total work is `O(t * M * N * S / 64)` time. DP state uses `O(N * S / 64)` space, or `8 KB`. By contrast, brute-force path enumeration runs in `O(t * N * 3^(M - 1))` time.

Packing reachable sums into `20` machine words turns an exponential path search into a tiny linear sweep over the grid.
