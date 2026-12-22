# C2CRNI — Crni (SPOJ)

<https://www.spoj.com/problems/C2CRNI/>

## Problem

You receive an $N \times N$ grid ($2 \le N \le 1000$) of black (`C`) and white (`B`) cells.
A black rectangle contains only black cells and covers at least two cells.
Count unordered pairs of black rectangles that share no cells, modulo $10007$.

## Idea

Two axis-aligned rectangles share no cells if at least one separating line splits them.
A horizontal line splits them when one sits strictly above the other.
A vertical line splits them when one sits strictly left of the other.

Adding vertically separated pairs and horizontally separated pairs counts every diagonally separated pair twice.
Subtract both diagonal cases once to count each valid pair a single time.

The table below maps each separating case to its exact sum.

| Case | Separating condition | Sum term |
| :--- | :--- | :--- |
| Vertical | Upper bottom row strictly above lower top row | `endsBottom[row] * suffixStartsTop[row + 1]` |
| Horizontal | Left right column strictly left of right left column | `endsRight[col] * suffixStartsLeft[col + 1]` |
| Top-left to bottom-right | Upper-left bottom-right strictly above-left of lower-right top-left | `downRight[row, col] * prefixTL[row - 1, col - 1]` |
| Top-right to bottom-left | Upper-right bottom-left strictly above-right of lower-left top-right | `downLeft[row, col] * prefixTR[row - 1, col + 1]` |

Each cell corner count comes from a row-wise monotonic stack over consecutive black column heights.

A top-to-bottom pass builds `prefixTL` and `prefixTR` along with `endsBottom` and `endsRight`.
A bottom-to-top pass accumulates `startsTop`, `startsLeft`, `diagTLBR`, and `diagTRBL`.
Finally, compute `(vertPairs + horizPairs - diagTLBR - diagTRBL) mod 10007` and normalize negative remainders.

## Why It Works

For any fixed cell `(row, col)` with column height `curHeight > 0`, the monotonic stack tracks increasing heights in the same consecutive black run.
When a taller or equal column pops, the remaining top `prevCol` bounds the height of all wider rectangles ending at `(row, col)`.
Thus `endCounts[col] = endCounts[prevCol] + curHeight * (col - prevCol)` counts every all-black rectangle anchored at that corner.

When the stack empties, `lastZero` limits the width so rectangles never cross a white cell.
Subtracting `1` removes the single $1 \times 1$ cell, leaving only black rectangles with at least two cells.

Every vertically separated pair has a unique upper rectangle whose bottom row separates it from the lower rectangle.
Summing `endsBottom[splitRow]` times the suffix sum of `startsTop[splitRow + 1]` counts each vertical pair once.
The same argument counts every horizontally separated pair once along `splitCol`.

A pair counted in both sums satisfies both a row gap and a column gap.
Its two rectangles lie either top-left/bottom-right or top-right/bottom-left, and those two subcases never overlap.
Subtracting `diagTLBR` and `diagTRBL` removes each duplicate exactly once.

## Code

The top-to-bottom pass maintains `heights` going up and uses `lastZero` to keep monotonic stack runs separated by white cells.

```nim
        while stackSize > 0 and heights[stackCols[stackSize - 1]] >= curHeight:
          dec(stackSize)
        var totalRects = 0'i32
        if stackSize == 0:
          totalRects = curHeight * (col.int32 - lastZero)
        else:
          let prevCol = stackCols[stackSize - 1]
          totalRects = endCounts[prevCol] + curHeight * (col.int32 - prevCol)
        stackCols[stackSize] = col.int32
        inc(stackSize)
        endCounts[col] = totalRects
        validCount = (totalRects - 1) mod Modulus
```

The final sweep combines vertical, horizontal, and both diagonal sums modulo `10007`.

```nim
  var finalAnswer = (vertPairs + horizPairs - diagTLBR - diagTRBL) mod Modulus
  if finalAnswer < 0:
    finalAnswer += Modulus

  writeBufferedOutput($finalAnswer & "\n")
```

## Complexity

Each pass visits every cell twice across left-to-right and right-to-left monotonic stacks.
Every column enters and leaves the stack at most once per row, so time is $O(N^2)$.

The grid uses 1 byte per cell, and `prefixTL` and `prefixTR` use 2 bytes per cell modulo $10007$.
All auxiliary arrays use $O(N)$ memory, so total space is $O(N^2)$ (about 5 MB at $N = 1000$).
