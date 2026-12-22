# PONY9 — Help Rarity Collect Crystals (SPOJ)

https://www.spoj.com/problems/PONY9/

## Problem

You have crystals grouped by color, and each crystal has a reactivity level and a fashion value. You can pack crystals into two regular bags and one special bag to maximize the total fashion value.

Each regular bag holds any number of crystals whose total reactivity is at most $R$, and it holds at most $L$ crystals of each color. The special bag holds at most one crystal of any color and any reactivity, even when $L = 0$ or $r > R$.

The input starts with the test case count $T$. Each test case begins with $R$ and $C$, followed by $C$ lines of the form $L\ N\ r_1\ v_1\ \dots\ r_N\ v_N$.

For each test case, print the maximum total fashion value on its own line.

This table lists the input bounds and judge limits.

| Item | Limit |
| --- | --- |
| Reactivity limit $R$ | $1 \le R \le 100$ |
| Colors $C$ | $1 \le C \le 10$ |
| Per-color bag limit $L$ | $0 \le L \le 3$ |
| Crystals per color $N$ | $1 \le N \le 10$ |
| Reactivity $r$ and value $v$ | $1 \le r, v \le 1000$ |
| Time limit | 5 s - 36 s |
| Memory limit | 1536 MB |
| Source limit | 20000 B |

The largest possible answer uses $2L = 6$ crystals per color plus one special crystal, giving $61 \times 1000 = 61{,}000$.

Sample input:

```text
2
10 2
1 2 5 1 5 1
2 2 6 1 6 1
5 3
3 3 1 1 1 1 1 1
3 3 1 1 1 1 1 1
3 3 1 1 1 1 1 1
```

Sample output:

```text
3
9
```

## Idea

Think of packing two identical suitcases plus one small insulated box that ignores every rule. You process one color at a time so each suitcase tracks only its current reactivity total.

Dynamic programming (DP, storing the best answer for each subproblem) keeps the maximum value for every reactivity pair $(r_1, r_2)$ and a flag for the special box. Inside one color, it also tracks how many crystals $(c_1, c_2)$ of that color entered each suitcase, then folds those counts away before the next color starts.

A naive search tries three choices per crystal, which grows as $3^{CN}$ and explodes for 100 crystals. Folding each color's counts reduces the work to a small table indexed by $(r_1, r_2)$.

## Why It Works

1. Any crystal with $L = 0$ or $r > R$ cannot enter a regular bag, so it only competes for the single best ineligible value `alwaysSpecial`.
2. Inside one color, sorting crystals by ascending reactivity and descending value lets dominance pruning keep at most $2L + 1$ copies when `v > alwaysSpecial`, or $2L$ otherwise.
3. Dividing every remaining reactivity and $R$ by their greatest common divisor (GCD) shrinks the grid without changing which packings fit.
4. Because the two regular bags are identical, storing only slots with $c_1 \le c_2$ cuts the count table from $16$ grids to $10$ grids (`slotTable`).
5. Sorting crystals by ascending reactivity lets `minSumAt` and `maxReactAt` bound the active rectangle for every layer as gems are added.
6. Updating the special-used grid before the special-unused grid prevents one crystal from entering both a regular bag and the special bag.
7. A fast single-bag DP computes `upperBound = 2 * oneBagBound + maxEligibleFashion`. When it fits inside a biased 16-bit signed integer, the DP runs on `int16` grids instead of `int32` grids.

This table defines every term in the biased 16-bit encoding.

| Term | Formula | Role |
| --- | --- | --- |
| `emptyVal` | `-32768` | Marks unreachable reactivity pairs |
| `maxColorAdd` | $\max_c \sum \text{top } \min(2L_c + 1, n_c) \text{ values}$ | Largest gain one color can add to any cell |
| `baseVal` | `-32768 + maxColorAdd + 1` | Stored representation of value `0` |
| `maxSafe` | `32767 - baseVal` | Largest actual value that cannot overflow `int16` |
| Actual value | `int32(stored) - int32(baseVal)` | Recovers the true sum in 32-bit math |

At the end of every color, cells below `baseVal` reset to `emptyVal`, so unreachable states never drift upward across colors.

Take the first sample case with $R = 10$ and $C = 2$. Color 0 has $L = 1$ with gems $(5, 1)$ and $(5, 1)$; color 1 has $L = 2$ with gems $(6, 1)$ and $(6, 1)$.

This table traces the best reachable states after each color.

| Stage | Bag 1 | Bag 2 | Special | Total Value |
| --- | --- | --- | --- | --- |
| Start | $r_1 = 0$ | $r_2 = 0$ | unused | $0$ |
| After color 0 (both gems in bags) | $r_1 = 5$ | $r_2 = 5$ | unused | $2$ |
| After color 1 (one gem in special) | $r_1 = 5$ | $r_2 = 5$ | used | $3$ |

Color 1 gems have reactivity $6$, so neither fits into the remaining capacity $5$ of either bag, leaving the special bag to score the final crystal for total `3`.

## Code

Input and output use a fixed bulk buffer, a hand digit scanner, and a buffered block writer flushed at the end.

```nim
proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextInputByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextInputByte(ch):
      break
  parsed = acc
  return true
```

This loop skips whitespace, including blank lines and tabs, and parses non-negative integers with zero allocations. Its cost is linear in the input byte count.

The inner transition shifts one rectangle of reactivity pairs and takes a branchless element-wise maximum.

```nim
proc applyShift[T](dst, src: var array[tableCells, T]; srcDelta: int; gain: T;
                   minFirst, maxFirst, minSecond, maxSecond, stride: int) {.inline.} =
  var dstRow = minFirst * stride
  var srcRow = dstRow - srcDelta
  for firstReact in minFirst .. maxFirst:
    for secondReact in minSecond .. maxSecond:
      dst[dstRow + secondReact] = max(dst[dstRow + secondReact], src[srcRow + secondReact] + gain)
    dstRow += stride
    srcRow += stride
```

The row stride handles both bag-1 shifts (`weight * stride`) and bag-2 shifts (`weight`) in one contiguous inner loop. Assigning `max(...)` directly removes branch mispredictions inside the $O(R^2)$ sweep.

Symmetric count layers ($c_1 = c_2$) update bag 1 from $(c_1 - 1, c_1)$ and mirror across the diagonal.

```nim
proc symmetrizeDiag[T](grid: var array[tableCells, T]; maxReact, stride: int) {.inline.} =
  for firstReact in 0 .. maxReact:
    let rowBase = firstReact * stride
    for secondReact in (firstReact + 1) .. maxReact:
      let mirrorPos = secondReact * stride + firstReact
      let best = max(grid[rowBase + secondReact], grid[mirrorPos])
      grid[rowBase + secondReact] = best
      grid[mirrorPos] = best
```

This avoids strided column reads inside `applyShift`, keeping the main transition cache-friendly. Its cost is $O(R^2 / 2)$ per diagonal layer.

At the end of each color, all count slots fold back into slot `0` and unreachable cells clamp to `emptyVal`.

```nim
proc mergeColorGrid[T](grid: var array[slotCount, array[tableCells, T]];
                       bagLimit, gemCount, prevCap, newCap, stride: int;
                       baseVal, emptyVal: T; maxReactAt: var BoundTable) {.inline.} =
  for firstReact in 0 .. newCap:
    let rowBase = firstReact * stride
    for secondReact in firstReact .. newCap:
      var best = if firstReact > prevCap or secondReact > prevCap: emptyVal else: grid[0][rowBase + secondReact]
      for firstCnt in 0 .. bagLimit:
        for secondCnt in firstCnt .. bagLimit:
          if firstCnt == 0 and secondCnt == 0:
            continue
          let slot = slotTable[firstCnt][secondCnt]
          let maxFirst = maxReactAt[gemCount][firstCnt]
          let maxSecond = maxReactAt[gemCount][secondCnt]
          if firstReact <= maxFirst and secondReact <= maxSecond:
            best = max(best, grid[slot][rowBase + secondReact])
          if firstCnt < secondCnt and secondReact <= maxFirst and firstReact <= maxSecond:
            best = max(best, grid[slot][secondReact * stride + firstReact])
      grid[0][rowBase + secondReact] = if best < baseVal: emptyVal else: best
  mirrorUpper(grid[0], newCap, stride)
```

Checking the transposed coordinates for $c_1 < c_2$ restores the symmetric table before the next color begins. Clamping values below `baseVal` preserves the 16-bit unreachable invariant.

Each test case selects the biased 16-bit grid whenever the exact single-bag upper bound fits inside `int16`.

```nim
  let oneBagBound = computeSingleBagBound(bagCap, activeColors)
  let upperBound = int(oneBagBound) * 2 + int(maxEligibleFashion)
  let biasInt = minInt16 + maxColorAdd + 1
  if biasInt < maxInt16 and upperBound <= maxInt16 - biasInt:
    return solveWithType(zeroGrid16, oneGrid16, bagCap, activeColors, alwaysSpecial, int16(biasInt), int16(minInt16))
  return solveWithType(zeroGrid32, oneGrid32, bagCap, activeColors, alwaysSpecial, 0'i32, negInf32)
```

Both `int16` and `int32` paths share the same generic DP routine, avoiding duplicated logic. The final answer subtracts `int32(baseVal)` in 32-bit arithmetic so sums above `32767` never wrap.

## Complexity

Let $R$ be the scaled reactivity limit after GCD division, $C$ the color count, $N$ the crystals per color, and $L \le 3$ the per-color limit.

This table breaks down the time and space cost of every phase per test case.

| Phase | Time | Space |
| --- | --- | --- |
| Read, sort, prune, and GCD scale | $O(C N^2)$ | $O(C N)$ |
| Single-bag upper bound | $O(C N L R)$ | $O(L R)$ |
| Two-bag symmetric DP | $O(C N L^2 R^2)$ | $O(L^2 R^2)$ |
| Merge and final scan | $O(C L^2 R^2)$ | $O(1)$ extra |
| Total | $O(C N L^2 R^2)$ | $O(L^2 R^2)$ |

With $C \le 10$, $N \le 10$, $L \le 3$, and $R \le 100$, the constant factor stays tiny because bag symmetry leaves $10$ slots and active bounds shrink early colors. A naive search takes $O(3^{C N})$, which is infeasible for $100$ crystals.
