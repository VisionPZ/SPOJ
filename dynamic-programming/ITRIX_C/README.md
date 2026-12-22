# ITRIX_C — Maximum - Profit -- Version II (SPOJ)

https://www.spoj.com/problems/ITRIX_C/

## Problem

You have `M` restaurants and `M` time slots in one day. Each restaurant opens in exactly one time slot, and each time slot hosts exactly one restaurant. Restaurant `i` in slot `j` has `A[i][j]` waiters, `B[i][j]` customers, and price `C[i][j]` per served customer; find the largest total profit.

Each waiter serves at most one customer during a slot. So pairing restaurant `i` with slot `j` earns `min(A[i][j], B[i][j]) * C[i][j]`.

Input starts with `t`, the number of test cases. Each case gives `M`, then three `M × M` matrices: waiters `A`, customers `B`, and prices `C`. Output prints one integer per case: the maximum total profit.

The table below summarizes the statement bounds and judge limits.

| Parameter | Constraint or limit |
| --- | --- |
| Test cases `t` | `t ≤ 50` |
| Grid size `M` | `1 ≤ M ≤ 15` |
| Waiters and customers `A[i][j], B[i][j]` | `1 ≤ A[i][j], B[i][j] ≤ 5000` |
| Price per customer `C[i][j]` | `0 ≤ C[i][j] ≤ 10^9` |
| Time limit | `1 s` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

The largest single pairing earns `5000 × 10^9 = 5 × 10^12`, and `15` pairings fit inside signed 64-bit integers.

Sample input:

```text
2
2
1 2
3 2
3 2
1 2
4 5
3 1
3
1 1 1
1 1 1
1 1 1
1 1 1
1 1 1
1 1 1
1000 33 10
75 1000 1000
100 50 39
```

Sample output:

```text
13
2050
```

## Idea

Think of assigning one restaurant to each time slot like filling a shift roster where every pair carries a fixed payout. Build the `M × M` profit table first, then run the Hungarian algorithm (a shortest-augmenting-path solver for one-to-one assignment) on flipped costs. The solver runs in `O(M^3)` time per test case, whereas trying all `M!` assignments grows to over a trillion choices at `M = 15`.

Flipping each cell profit `W[i][j]` into a non-negative cost `maxCellProfit - W[i][j]` converts maximum profit into minimum cost. Because `M` is at most `15`, every array sits on the stack as a fixed `16`-slot array. That keeps per-case work tiny and avoids heap allocations.

## Why It Works

1. Waiters serve at most one customer each, so the served count at `(i, j)` is `min(A[i][j], B[i][j])`.
2. Multiplying `served` by `C[i][j]` fixes the profit `W[i][j]` of pairing restaurant `i` with slot `j` independently of all other choices.
3. Subtracting every profit from `maxCellProfit` produces costs `cost[i][j] = maxCellProfit - W[i][j] ≥ 0`.
4. Every valid assignment picks exactly `M` cells, so minimizing the cost sum equals maximizing the profit sum.
5. Row potentials (`rowPotential`) and column potentials (`colPotential`) keep every reduced cost non-negative during each augmenting path search.
6. When all `M` rows match distinct columns, summing `profitMatrix[colMatch[col]][col]` yields the global maximum profit.

The table below maps each term to its role.

| Term | Formula or range | Role |
| --- | --- | --- |
| `served` | `min(A[i][j], B[i][j])` | Customers served if restaurant `i` takes slot `j` |
| `profitMatrix[i][j]` | `served * C[i][j]` | Exact profit for pairing `(i, j)` |
| `cellCost` | `maxCellProfit - profitMatrix[i][j]` | Non-negative cost for minimization |
| `reducedCost` | `cellCost - rowPotential[i] - colPotential[j]` | Slack remaining before an edge becomes tight |
| `infinityCost` | `10^18` | Sentinel larger than `M × 5 × 10^12 = 7.5 × 10^13` |

Because `maxCellProfit ≤ 5 × 10^12`, every potential update and final profit sum stays far below the signed 64-bit limit (`9.22 × 10^18`).

The worked example below traces the second sample case (`M = 3`, all `served = 1`).

| Restaurant order `(slot 1, slot 2, slot 3)` | Cell profits | Total profit |
| --- | --- | --- |
| `(1, 2, 3)` | `1000 + 1000 + 39` | `2039` |
| `(1, 3, 2)` | `1000 + 1000 + 50` | `2050` |
| `(2, 1, 3)` | `33 + 75 + 39` | `147` |
| `(2, 3, 1)` | `33 + 1000 + 100` | `1133` |
| `(3, 1, 2)` | `10 + 75 + 50` | `135` |
| `(3, 2, 1)` | `10 + 1000 + 100` | `1110` |

Picking `(1, 3, 2)` earns `2050`, beating the greedy diagonal `(1, 2, 3)` by `11`.

## Code

Header and constants — turn off runtime checks, speed up generated C code, and name fixed limits.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  maxMatrixSize = 16
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  infinityCost = 1_000_000_000_000_000_000'i64
```

`maxMatrixSize = 16` holds 1-based indices `0..15`. `infinityCost` exceeds any reachable cost by four orders of magnitude.

Digit scanner — read one non-negative 64-bit integer from the buffered input string.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc(scanPos)
  result = parsedValue
```

Skipping non-digit bytes handles blank lines, tabs, and CRLF endings without allocating tokens. That shortcut is safe because all input values are non-negative integers. Cost is `O(digits)`.

Assignment solver — find the maximum-weight bijection using 1-based potentials and shortest augmenting paths.

```nim
proc solveAssignment(
  size: int,
  profitMatrix: array[maxMatrixSize, array[maxMatrixSize, int64]]
): int64 =
  var maxCellProfit: int64 = 0
  for row in 1..size:
    for col in 1..size:
      if profitMatrix[row][col] > maxCellProfit:
        maxCellProfit = profitMatrix[row][col]
  var rowPotential: array[maxMatrixSize, int64]
  var colPotential: array[maxMatrixSize, int64]
  var colMatch: array[maxMatrixSize, int]
  var prevCol: array[maxMatrixSize, int]
  for startRow in 1..size:
    colMatch[0] = startRow
    var curCol = 0
    var minSlack: array[maxMatrixSize, int64]
    var colUsed: array[maxMatrixSize, bool]
    for col in 0..size:
      minSlack[col] = infinityCost
      colUsed[col] = false
    while true:
      colUsed[curCol] = true
      let curRow = colMatch[curCol]
      var bestDelta: int64 = infinityCost
      var nextCol = 0
      for col in 1..size:
        if not colUsed[col]:
          let cellCost = maxCellProfit - profitMatrix[curRow][col]
          let reducedCost = cellCost - rowPotential[curRow] - colPotential[col]
          if reducedCost < minSlack[col]:
            minSlack[col] = reducedCost
            prevCol[col] = curCol
          if minSlack[col] < bestDelta:
            bestDelta = minSlack[col]
            nextCol = col
      for col in 0..size:
        if colUsed[col]:
          rowPotential[colMatch[col]] += bestDelta
          colPotential[col] -= bestDelta
        else:
          minSlack[col] -= bestDelta
      curCol = nextCol
      if colMatch[curCol] == 0:
        break
    while true:
      let linkCol = prevCol[curCol]
      colMatch[curCol] = colMatch[linkCol]
      curCol = linkCol
      if curCol == 0:
        break
  var totalProfit: int64 = 0
  for col in 1..size:
    totalProfit += profitMatrix[colMatch[col]][col]
  result = totalProfit
```

`startRow` adds one restaurant per outer step, and `colMatch[0]` seeds the dummy root of the search tree. `bestDelta` shifts potentials by the smallest slack so at least one new edge becomes tight without creating negative reduced costs. Summing `profitMatrix[colMatch[col]][col]` recovers the exact profit in `O(M^3)` total steps.

Driver — read stdin once, build each profit table, solve, and flush output in 256 KiB blocks.

```nim
proc main() =
  var inputData = newStringOfCap(flushBlockBytes)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add(' ')
  var scanPos = 0
  let testCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var waiterMatrix: array[maxMatrixSize, array[maxMatrixSize, int64]]
  var customerMatrix: array[maxMatrixSize, array[maxMatrixSize, int64]]
  var profitMatrix: array[maxMatrixSize, array[maxMatrixSize, int64]]
  for caseIndex in 1..testCount:
    let size = int(nextInt64(inputData, scanPos))
    for row in 1..size:
      for col in 1..size:
        waiterMatrix[row][col] = nextInt64(inputData, scanPos)
    for row in 1..size:
      for col in 1..size:
        customerMatrix[row][col] = nextInt64(inputData, scanPos)
    for row in 1..size:
      for col in 1..size:
        let price = nextInt64(inputData, scanPos)
        let waiters = waiterMatrix[row][col]
        let customers = customerMatrix[row][col]
        let served = if waiters < customers: waiters else: customers
        profitMatrix[row][col] = served * price
    let answer = solveAssignment(size, profitMatrix)
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

Appending `' '` after each line prevents tokens on adjacent lines from merging when input omits trailing spaces. Output flushes once the buffer reaches `flushBlockBytes` and once more at exit.

## Complexity

The table below gives time and space per phase for a full input of `t` test cases.

| Phase | Time | Space |
| --- | --- | --- |
| Read stdin into `inputData` | `O(input bytes)` | `O(input bytes)` |
| Parse and build `profitMatrix` | `O(t × M^2)` | `O(M^2)` |
| `solveAssignment` (Hungarian) | `O(t × M^3)` | `O(M)` |
| Buffered output write | `O(t × digits)` | `O(flushBlockBytes)` |
| **Total** | **`O(input bytes + t × M^3)`** | **`O(input bytes + M^2 + flushBlockBytes)`** |

Naive permutation search takes `O(t × M!)` time (`1.3 × 10^12` steps at `M = 15`). This solver finishes in about `3375` inner steps per case.
