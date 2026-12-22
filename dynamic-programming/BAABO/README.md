# BAABO — The Bovine Accordion and Banjo Orchestra (SPOJ)

https://www.spoj.com/problems/BAABO/

## Problem

You get two lists of `N` non-negative talent scores, one for accordionists (`A`) and one for banjoists (`B`). Pick non-crossing pairs `(i, j)` with strictly increasing indices to maximize revenue minus soda penalties.

Each chosen pair `(i, j)` earns `A[i] * B[j]`. Each maximal consecutive block of skipped musicians on one instrument pays the square of its sum of talents.

- Input line 1 holds one integer `N`.
- Lines `2` to `N + 1` hold `A[1]` to `A[N]`.
- Lines `N + 2` to `2 * N + 1` hold `B[1]` to `B[N]`.
- Output one line containing the maximum net profit.

The table below lists the statement bounds and judge limits.

| Parameter | Value |
| :--- | :--- |
| Cow count `N` | `3 <= N <= 1000` |
| Talent values `A[i], B[j]` | `0 <= A[i], B[j] <= 1000` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The final net profit is always non-negative because pairing every `(i, i)` leaves zero skipped musicians.

Sample input:

```text
3
1
1
5
5
1
1
```

Sample output:

```text
17
```

## Idea

Think of choosing the next pair as picking the highest roof line over a moving point on the ground. Splitting the squared gap penalty turns every previous pair into a straight line whose slope grows monotonically.

We compute dynamic programming (DP) values `dp[i][j]` with two nested convex hull tricks (CHT, an upper-envelope deque of lines). Each state takes amortized constant time instead of scanning all earlier pairs.

Checking every earlier pair `(p, q)` directly takes `O(N^4)` time, which is far too slow for `N = 1000`. The line hulls collapse both inner scans to `O(1)` amortized work per cell.

## Why It Works

1. Let `PA[i]` and `PB[j]` be prefix sums of `A` and `B`, with `PA[0] = PB[0] = 0`.
2. Pairing at least one pair beats pairing none because splitting a sum reduces the sum of squares.
3. Let `dp[i][j]` be the best net profit over prefixes `1..i` and `1..j` ending with pair `(i, j)`.
4. Expanding the gap penalty yields `-(PA[i-1]^2) + (2 * PA[p]) * PA[i-1] + (dp[p][q] - PA[p]^2)`.
5. Slopes `2 * PA[p]` and queries `PA[i-1]` are both non-decreasing because every talent is non-negative.
6. One hull per column `q` computes `rowBest[i][q]` across all `p < i` as rows advance.
7. A fresh row hull merges `rowBest[i][q] - PB[q]^2` across all `q < j` as columns advance.
8. Parallel slopes (`A[i] = 0` or `B[j] = 0`) keep only the higher intercept to maintain strict slope order.
9. Exact floor division compares line intersections without risking 64-bit multiplication overflow or rounding errors.

The table below maps each algebraic term to its role in the algorithm.

| Term | Meaning |
| :--- | :--- |
| `PA[i]`, `PB[j]` | Prefix sums of talents up to index `i` and `j` |
| `dp[i][j]` | Best net profit ending with paired musicians `(i, j)` |
| `2 * PA[p]` | Non-decreasing slope stored in column hull `p -> col` |
| `dp[p][q] - PA[p]^2` | Intercept stored in column hull `q` |
| `2 * PB[q]` | Non-decreasing slope stored in the current row hull |
| `rowBest - PB[q]^2` | Intercept stored in the current row hull |
| `remAccordionSq + remBanjo^2` | Trailing soda penalty after the final pair `(i, j)` |

Every hull query drops strictly beaten front lines and never revisits them.

For the sample `A=[1,1,5]` and `B=[5,1,1]`, prefix sums are `PA=[0,1,2,7]` and `PB=[0,5,6,7]`. The table below shows every state computed for this input.

| Pair `(i, j)` | `A[i]`, `B[j]` | `dp[i][j]` | Tail penalty | Net total |
| :--- | :--- | ---: | ---: | ---: |
| `(1, 1)` | `1, 5` | `5` | `36 + 4` | `-35` |
| `(1, 2)` | `1, 1` | `-24` | `36 + 1` | `-61` |
| `(1, 3)` | `1, 1` | `-35` | `36 + 0` | `-71` |
| `(2, 1)` | `1, 5` | `4` | `25 + 4` | `-25` |
| `(2, 2)` | `1, 1` | `6` | `25 + 1` | `-20` |
| `(2, 3)` | `1, 1` | `5` | `25 + 0` | `-20` |
| `(3, 1)` | `5, 5` | `21` | `0 + 4` | `17` |
| `(3, 2)` | `5, 1` | `9` | `0 + 1` | `8` |
| `(3, 3)` | `5, 1` | `11` | `0 + 0` | `11` |

The maximum net total is `17`, achieved by the single pair `(3, 1)`.

## Code

Fast integer scanner reading non-negative tokens from the single input buffer.

```nim
proc nextInt(buffer: string, scanPos: var int): int =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

The scanner skips blank lines, spaces, tabs, and carriage returns in one linear pass. It reads only `'0'` to `'9'` because all inputs are non-negative.

Exact intersection comparison using floor division to prevent 64-bit overflow.

```nim
proc floorDiv(numerator, denominator: int64): int64 =
  var quotient = numerator div denominator
  if (numerator mod denominator) < 0'i64:
    dec quotient
  result = quotient

proc isRedundant(firstLine, secondLine, thirdLine: HullLine): bool =
  let leftNum = firstLine.intercept - secondLine.intercept
  let leftDen = secondLine.slope - firstLine.slope
  let rightNum = secondLine.intercept - thirdLine.intercept
  let rightDen = thirdLine.slope - secondLine.slope
  let leftQuot = floorDiv(leftNum, leftDen)
  let rightQuot = floorDiv(rightNum, rightDen)
  if leftQuot != rightQuot:
    return leftQuot > rightQuot
  let leftRem = leftNum - leftQuot * leftDen
  let rightRem = rightNum - rightQuot * rightDen
  result = leftRem * rightDen >= rightRem * leftDen
```

Intercept differences can reach `4e12` and slope differences reach `2e6`. Direct cross-multiplication can overflow signed 64-bit integers, whereas quotient-remainder stays well below `4e12`.

Monotone upper-hull insertion handling equal slopes and dominated middle lines.

```nim
proc appendLine(
  lines: var seq[HullLine],
  baseOffset: int,
  headPos: int,
  tailPos: var int,
  newSlope: int64,
  newIntercept: int64
) =
  let candidate = HullLine(slope: newSlope, intercept: newIntercept)
  if tailPos > headPos and lines[baseOffset + tailPos - 1].slope == newSlope:
    if newIntercept <= lines[baseOffset + tailPos - 1].intercept:
      return
    dec tailPos
  while tailPos - headPos >= 2:
    let prevFirst = lines[baseOffset + tailPos - 2]
    let prevSecond = lines[baseOffset + tailPos - 1]
    if isRedundant(prevFirst, prevSecond, candidate):
      dec tailPos
    else:
      break
  lines[baseOffset + tailPos] = candidate
  inc tailPos
```

Zero talents produce duplicate slopes, so equal-slope merging keeps denominators strictly positive. Each line enters and leaves its hull at most once, costing amortized `O(1)`.

Monotone query advancing `headPos` across overtaken front lines.

```nim
proc queryHull(
  lines: seq[HullLine],
  baseOffset: int,
  headPos: var int,
  tailPos: int,
  queryPoint: int64
): int64 =
  while headPos + 1 < tailPos:
    let currLine = lines[baseOffset + headPos]
    let nextLine = lines[baseOffset + headPos + 1]
    let currVal = currLine.slope * queryPoint + currLine.intercept
    let nextVal = nextLine.slope * queryPoint + nextLine.intercept
    if nextVal >= currVal:
      inc headPos
    else:
      break
  let bestLine = lines[baseOffset + headPos]
  result = bestLine.slope * queryPoint + bestLine.intercept
```

Because `queryPoint` never decreases, any overtaken front line never becomes optimal again. Total front advances across the entire run are bounded by the number of pushed lines.

Nested DP loop combining the fresh row hull with the persistent column hulls.

```nim
  for rowIdx in 1 .. cowCount:
    let prevAccordion = accordionPrefix[rowIdx - 1]
    let prevAccordionSq = prevAccordion * prevAccordion
    let remAccordion = totalAccordion - accordionPrefix[rowIdx]
    let remAccordionSq = remAccordion * remAccordion
    let currAccordion = accordionTalent[rowIdx]

    var rowHead = 0
    var rowTail = 0
    appendLine(rowLines, 0, rowHead, rowTail, 0'i64, -prevAccordionSq)

    for colIdx in 1 .. cowCount:
      let prevBanjo = banjoPrefix[colIdx - 1]
      let prevBanjoSq = prevBanjo * prevBanjo
      let bestPrev = queryHull(rowLines, 0, rowHead, rowTail, prevBanjo)
      let pairProfit = currAccordion * banjoTalent[colIdx] - prevBanjoSq + bestPrev
      rowValues[colIdx] = pairProfit

      let remBanjo = totalBanjo - banjoPrefix[colIdx]
      let totalProfit = pairProfit - remAccordionSq - remBanjo * remBanjo
      if totalProfit > bestProfit:
        bestProfit = totalProfit

      if rowIdx > 1:
        let colBase = colIdx * hullStride
        let colBest = queryHull(colLines, colBase, colHead[colIdx], colTail[colIdx], prevAccordion) - prevAccordionSq
        let currBanjoSum = banjoPrefix[colIdx]
        appendLine(rowLines, 0, rowHead, rowTail, 2'i64 * currBanjoSum, colBest - currBanjoSum * currBanjoSum)

    let currAccordionSum = accordionPrefix[rowIdx]
    let currAccordionSlope = 2'i64 * currAccordionSum
    let currAccordionSq = currAccordionSum * currAccordionSum
    for colIdx in 1 .. cowCount:
      let colBase = colIdx * hullStride
      appendLine(colLines, colBase, colHead[colIdx], colTail[colIdx], currAccordionSlope, rowValues[colIdx] - currAccordionSq)
```

Row results enter `colLines` only after the row loop ends, ensuring `p < rowIdx` holds strictly. Seeding `rowLines` with `(0, -prevAccordionSq)` represents choosing `(rowIdx, colIdx)` as the first pair.

## Complexity

The table below breaks down time and space cost by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and prefix sums | `O(N)` | `O(N)` |
| Hull allocations | `O(N^2)` | `O(N^2)` |
| Nested CHT DP loop | `O(N^2)` | `O(N)` working row |
| Output formatting | `O(1)` | `O(1)` |
| Total | `O(N^2)` | `O(N^2)` |

For `N = 1000`, the program executes roughly `10^6` amortized constant-time hull steps and uses about `16 MB` for flat hull storage.

The naive recurrence checks all `(p, q)` pairs per `(i, j)` cell and takes `O(N^4)` time, roughly `10^12` steps at `N = 1000`.
