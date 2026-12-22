# IE4 — Endless Knight (SPOJ)

https://www.spoj.com/problems/IE4/

## Problem

A knight starts at `(1, 1)` on an `H` by `W` board and jumps toward `(H, W)`. Each jump moves either two rows down and one column right, or one row down and two columns right. Count the paths that avoid `R` blocked squares (rocks), modulo the prime `10007`.

Input starts with the test case count `N`. Each case gives `H`, `W`, and `R`, followed by `R` lines with rock coordinates `r` and `c`. Squares `(1, 1)` and `(H, W)` never hold rocks, and rock positions are distinct.

Output one line per case in the form `Case #X: ans`. Here `X` is the 1-based case number and `ans` is the path count modulo `10007`.

The table below lists the statement bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Cases `N` | `1 <= N <= 100` |
| Board `H`, `W` | `1 <= H, W <= 10^8` |
| Rocks `R` | `0 <= R <= 10` |
| Rock coordinates | `1 <= r <= H`, `1 <= c <= W` |
| Modulus | `10007` (prime) |
| Time limit | `1.107 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every rock lies inside the board, while `H` and `W` reach `10^8`.

Sample input:

```text
5
1 1 0
4 4 1
2 1
3 3 0
7 10 2
1 2
7 1
4 4 1
3 2
```

Sample output:

```text
Case #1: 1
Case #2: 2
Case #3: 0
Case #4: 5
Case #5: 1
```

## Idea

Think of a road trip where you count every route, then subtract routes that hit a closed tollbooth first. Every valid jump adds `3` to `row + col`, so two equations give the exact move counts between any two squares. Lucas's theorem computes each binomial count modulo `10007` in two table lookups, and iterative dynamic programming over the sorted rocks removes invalid paths once per first rock hit.

A naive grid sweep visits `H * W` squares, which takes `10^16` steps. Tracking only the `R <= 10` rocks handles a `10^8` by `10^8` board in under a hundred transitions per case.

## Why It Works

1. Every step adds either `(+2, +1)` or `(+1, +2)`. If a path from `(r1, c1)` to `(r2, c2)` uses `a` moves of `(+2, +1)` and `b` moves of `(+1, +2)`, then `2a + b = dr` and `a + 2b = dc` where `dr = r2 - r1` and `dc = c2 - c1`.
2. Adding the two equations gives `3(a + b) = dr + dc`. A path exists only when `dr >= 0`, `dc >= 0`, `dr + dc` is divisible by `3`, and both `a` and `b` are nonnegative.
3. When both counts are valid, any ordering of the `a` and `b` moves forms a unique path. The unblocked count is `C(a + b, a) mod 10007`.
4. Because `10007` is prime, Lucas's theorem decomposes `C(total, choose) mod 10007` into the product of `C(total_i, choose_i) mod 10007` over base-`10007` digits. Since `a + b <= 66666666 < 10007^2`, the loop runs at most two iterations.
5. Every knight move strictly increases both row and column. Sorting the rocks by `(row, col)` guarantees a valid topological order.
6. Define `waysToPoint[k]` as the number of rock-free paths from `(1, 1)` to point `k`. Starting from all unblocked paths and subtracting `waysToPoint[j] * countPaths(j, k)` for every earlier rock `j` removes each invalid path exactly once, at the first rock it touches.
7. Never discard a rock only because `countPaths(1, 1, r, c) mod 10007` equals `0`. A reachable rock with a multiple of `10007` paths from `(1, 1)` still receives a nonzero `waysToPoint` value after earlier rocks subtract from it.

The table below lists each formula used by the solution.

| Quantity | Formula |
| :--- | :--- |
| Row and column delta | `dr = r2 - r1`, `dc = c2 - c1` |
| Total moves | `totalSteps = (dr + dc) / 3` |
| Move `(+2, +1)` count | `downTwoCount = dr - totalSteps` |
| Move `(+1, +2)` count | `rightTwoCount = dc - totalSteps` |
| Unblocked paths | `C(totalSteps, downTwoCount) mod 10007` |
| Rock-free paths to `k` | `(countPaths(start, k) - sum_{j<k} dp[j] * countPaths(j, k)) mod 10007` |

These six lines turn every coordinate pair into a constant-time arithmetic query.

Worked example on a `7 x 7` board with rocks at `(3, 2)` and `(4, 4)`:

| Step | Transition | `dr, dc` | `totalSteps, a` | Value |
| :--- | :--- | :--- | :--- | :--- |
| Base | `(1, 1) -> (3, 2)` | `2, 1` | `1, 1` | `C(1, 1) = 1` |
| Base | `(1, 1) -> (4, 4)` | `3, 3` | `2, 1` | `C(2, 1) = 2` |
| Subtract | `(3, 2) -> (4, 4)` | `1, 2` | `1, 0` | `dp[4,4] = 2 - 1 * 1 = 1` |
| Base | `(1, 1) -> (7, 7)` | `6, 6` | `4, 2` | `C(4, 2) = 6` |
| Subtract | `(3, 2) -> (7, 7)` | `4, 5` | `3, 1` | `6 - 1 * 3 = 3` |
| Subtract | `(4, 4) -> (7, 7)` | `3, 3` | `2, 1` | `3 - 1 * 2 = 1` |

The final count is `1` because subtracting at each rock removes every blocked route exactly once.

Guard note: subtraction uses `if ways < 0: ways += modPrime` because Nim's `mod` keeps a negative sign. Products never exceed `10006 * 10006 = 100120036`, so 32-bit and 64-bit integers both hold them safely.

## Code

Input and output setup reads stdin once and buffers all formatted lines.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true
```

`readAllInput` loads stdin in `65536`-byte chunks into one string. `readNextInt` skips whitespace, CRLF, and blank lines while parsing nonnegative integers in place.

Factorial precomputation prepares binomial lookups modulo `10007` once before any test case runs.

```nim
proc initFactorials() =
  factorialTable[0] = 1
  for stepIndex in 1 ..< modPrime:
    factorialTable[stepIndex] = (factorialTable[stepIndex - 1] * stepIndex) mod modPrime
  invFactorialTable[modPrime - 1] = powerMod(factorialTable[modPrime - 1], modPrime - 2)
  var stepIndex = modPrime - 1
  while stepIndex >= 1:
    invFactorialTable[stepIndex - 1] = (invFactorialTable[stepIndex] * stepIndex) mod modPrime
    dec stepIndex
```

The forward loop fills `0! .. 10006!`, and one Fermat power computes the top inverse. The backward loop derives all lower inverses in `O(modPrime)` time.

Lucas's theorem and the knight-move equation evaluate unblocked path counts between any two coordinates.

```nim
proc binomialMod(totalSteps, chooseSteps: int): int =
  var remTotal = totalSteps
  var remChoose = chooseSteps
  var ways = 1
  while remTotal > 0 or remChoose > 0:
    let totalDigit = remTotal mod modPrime
    let chooseDigit = remChoose mod modPrime
    if chooseDigit > totalDigit:
      return 0
    ways = (ways * binomialSmall(totalDigit, chooseDigit)) mod modPrime
    if ways == 0:
      return 0
    remTotal = remTotal div modPrime
    remChoose = remChoose div modPrime
  result = ways

proc countPaths(startRow, startCol, targetRow, targetCol: int): int =
  let rowDelta = targetRow - startRow
  let colDelta = targetCol - startCol
  if rowDelta < 0 or colDelta < 0:
    return 0
  let deltaSum = rowDelta + colDelta
  if (deltaSum mod 3) != 0:
    return 0
  let totalSteps = deltaSum div 3
  let downTwoCount = rowDelta - totalSteps
  let rightTwoCount = colDelta - totalSteps
  if downTwoCount < 0 or rightTwoCount < 0:
    return 0
  result = binomialMod(totalSteps, downTwoCount)
```

`countPaths` returns `0` whenever the delta is unreachable or not divisible by `3`. `binomialMod` runs at most two base-`10007` digits for coordinates up to `10^8`.

The rock loop sorts active rocks with insertion sort and subtracts paths by first rock hit.

```nim
    for insertIndex in 1 ..< activeCount:
      let keyRow = pointRows[insertIndex]
      let keyCol = pointCols[insertIndex]
      var shiftIndex = insertIndex - 1
      while shiftIndex >= 0 and (pointRows[shiftIndex] > keyRow or (pointRows[shiftIndex] == keyRow and pointCols[shiftIndex] > keyCol)):
        pointRows[shiftIndex + 1] = pointRows[shiftIndex]
        pointCols[shiftIndex + 1] = pointCols[shiftIndex]
        dec shiftIndex
      pointRows[shiftIndex + 1] = keyRow
      pointCols[shiftIndex + 1] = keyCol
    pointRows[activeCount] = boardHeight
    pointCols[activeCount] = boardWidth
    for targetIndex in 0 .. activeCount:
      let targetRow = pointRows[targetIndex]
      let targetCol = pointCols[targetIndex]
      var ways = countPaths(1, 1, targetRow, targetCol)
      for prevIndex in 0 ..< targetIndex:
        let prevWays = waysToPoint[prevIndex]
        if prevWays != 0:
          let bridgeWays = countPaths(pointRows[prevIndex], pointCols[prevIndex], targetRow, targetCol)
          if bridgeWays != 0:
            ways -= (prevWays * bridgeWays) mod modPrime
            if ways < 0:
              ways += modPrime
      waysToPoint[targetIndex] = ways
```

Insertion sort orders at most `10` rocks by `(row, col)` with zero heap allocation. The nested loop runs at most `55` pairs and fixes negative remainders immediately after each subtraction.

Buffered output emits each formatted line and flushes in `262144`-byte blocks.

```nim
    outputBuffer.add("Case #")
    outputBuffer.add($caseIndex)
    outputBuffer.add(": ")
    outputBuffer.add($waysToPoint[activeCount])
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

The block flush limits output memory while avoiding per-line system calls. The final check writes any trailing bytes left after the last case.

## Complexity

Let `P = 10007` be the modulus, `N` the test case count, and `R` the rock count per case. The table below breaks down time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Factorial and inverse tables | `O(P)` | `O(P)` |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Per-case rock sort | `O(R^2)` | `O(R)` |
| Per-case first-hit DP | `O(R^2 log_P(H + W))` | `O(R)` |
| Output buffer | `O(output bytes)` | `O(1)` capped block |
| Total | `O(P + N * R^2 * log_P(H + W))` | `O(P + input bytes)` |

Total work stays around `10^4` operations regardless of board size up to `10^8`. By contrast, naive board DP takes `O(H * W)` time and memory, which is infeasible for `H = W = 10^8`.
