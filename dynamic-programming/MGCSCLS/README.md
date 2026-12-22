# MGCSCLS — Bob and magical scale (SPOJ)

https://www.spoj.com/problems/MGCSCLS/

## Problem

Bob has a balance scale holding `L` left towers and `P` right towers of `N` bricks each.
Brick weights can be negative, zero, or positive.
Removing top bricks costs one move each, and the goal is the fewest moves that balance both arms.

Input starts with three integers `N`, `L`, and `P` on one line.
The next `L` lines list the left towers from bottom to top.
The last `P` lines list the right towers from bottom to top.

Output prints one integer: the minimum number of removed bricks needed to balance the scale.

These bounds and judge limits define the problem envelope.

| Item | Limit |
| :--- | :--- |
| Bricks per tower `N` | `0 <= N <= 50` |
| Towers per arm `L`, `P` | `0 <= L, P <= 25` |
| Brick weight | `-50 <= weight <= 50` |
| Time limit | `1000 ms` |
| Source cap | `50000 B` |
| Memory limit | `1536 MB` |

Every valid instance has a solution because removing all bricks leaves both arms at weight `0`.

```text
Input:
2 2 2
4 3
-1 2
7 3
1 -2

Output:
2
```

## Idea

Think of two shopping baskets where each tower offers a few prefix totals with removal costs.
We build one minimum-moves table for the left arm and one for the right arm.
Each arm uses dynamic programming (reusing smaller table entries) over shifted non-negative sums.

We divide all weights by their greatest common divisor (GCD) to shrink the table range.
Then we sort towers by ascending span so early passes stay narrow.
A naive search checks `(N + 1)^(L + P)` combinations and blows past the time limit.

Two compact arm tables turn an exponential search into linear sweeps over flat arrays.

## Why It Works

1. The last integer on each line is the tower top. Dropping `r` top bricks leaves `k = N - r` bricks at cost `N - k`.
2. Dividing weights by `weightGcd` preserves equality. Two sums match before scaling if and only if they match after scaling by `g > 0`.
3. Shifting tower `t` by `minPrefix` keeps every option weight non-negative while recording the total offset in `totalShift`.
4. Scanning `keptCount` downward visits costs in ascending order. The first `seenStamp` hit on a weight keeps the smallest cost.
5. Sorting towers by ascending `towerSpans` keeps `currentSpan` small during early steps and cuts repeated inner-loop work without changing the reachable sums.
6. The final answer checks every actual sum `actualSum` shared by both arms and picks the minimum of `leftMinMoves[actualSum - leftShift] + rightMinMoves[actualSum - rightShift]`.

Each term in the recurrence plays one clear role.

| Term | Meaning |
| :--- | :--- |
| `prefixWeights[k]` | Sum of the bottom `k` scaled bricks in one tower |
| `shiftedWeight` | `prefixWeights[k] - minPrefix`, always non-negative |
| `moveCost` | `brickCount - k`, the moves paid to keep `k` bricks |
| `totalShift` | Sum of `minPrefix` across all towers on one arm |
| `actualSum` | Unshifted scaled weight matched between left and right arms |

A zero-overlap or all-zero case returns `0` immediately when `weightGcd` equals `0`.
All costs stay below `infinityMoves = 10000`, so adding two entries stays inside signed 16-bit integers without overflow.

This table traces the sample left towers `[4, 3]`, `[-1, 2]` and right towers `[7, 3]`, `[1, -2]`.

| Arm | Tower | Prefix Sums | `minPrefix` | Shifted Options `(weight, cost)` |
| :--- | :--- | :--- | :--- | :--- |
| Left | `[4, 3]` | `[0, 4, 7]` | `0` | `(0, 2), (4, 1), (7, 0)` |
| Left | `[-1, 2]` | `[0, -1, 1]` | `-1` | `(0, 1), (1, 2), (2, 0)` |
| Right | `[7, 3]` | `[0, 7, 10]` | `0` | `(0, 2), (7, 1), (10, 0)` |
| Right | `[1, -2]` | `[0, 1, -1]` | `-1` | `(0, 0), (1, 2), (2, 1)` |

Both arms have `totalShift = -1` and overlap across sums `-1` through `8`.
The minimum total moves is `2`, reached at sum `6` (`1 + 1`) and at sum `8` (`0 + 2`).

## Code

Fast input buffering and signed integer scanning avoid per-token heap allocations.

```nim
proc readAllInput(): string =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and inputData[scanPos] <= ' ':
    scanPos += 1
  var sign = 1
  if scanPos < inputLength and inputData[scanPos] == '-':
    sign = -1
    scanPos += 1
  elif scanPos < inputLength and inputData[scanPos] == '+':
    scanPos += 1
  var value = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  result = sign * value
```

The loops walk `inputData` once from `0` to `inputData.len`.
Handling both `'-'` and `'+'` prevents silent sign loss on negative brick weights and leading-plus input.
Total reading and scanning cost is linear in the input byte count.

Euclidean GCD shrinks all brick weights before building any table.

```nim
proc computeGcd(firstValue: int, secondValue: int): int =
  var leftValue = abs(firstValue)
  var rightValue = abs(secondValue)
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  result = leftValue
```

Taking `abs` keeps the GCD non-negative for negative brick weights.
When all bricks are `0`, `weightGcd` stays `0` and `main` skips both DP passes.
Each GCD call finishes in logarithmic steps over the brick weight bound.

Tower preparation shifts prefix sums to start at zero and deduplicates weights with a rolling stamp.

```nim
  for towerIndex in 0..<towerCount:
    prefixWeights[0] = 0
    var minPrefix = 0
    var maxPrefix = 0
    for brickIndex in 0..<brickCount:
      let scaledWeight = bricks[towerIndex][brickIndex] div weightGcd
      let runningSum = prefixWeights[brickIndex] + scaledWeight
      prefixWeights[brickIndex + 1] = runningSum
      if runningSum < minPrefix:
        minPrefix = runningSum
      if runningSum > maxPrefix:
        maxPrefix = runningSum
    totalShift += minPrefix
    towerSpans[towerIndex] = maxPrefix - minPrefix
    stampCounter += 1
    var optionCount = 0
    for keptCount in countdown(brickCount, 0):
      let shiftedWeight = prefixWeights[keptCount] - minPrefix
      if seenStamp[shiftedWeight] != stampCounter:
        seenStamp[shiftedWeight] = stampCounter
        towerOptionWeights[towerIndex][optionCount] = shiftedWeight
        towerOptionCosts[towerIndex][optionCount] = int16(brickCount - keptCount)
        optionCount += 1
    towerOptionCounts[towerIndex] = optionCount
    towerOrder[towerIndex] = towerIndex
```

The inner loops run `brickCount` times forward and `brickCount + 1` times backward per tower.
Counting downward from `brickCount` keeps the smallest `moveCost` on duplicate sums without clearing `seenStamp`.
Preparation takes `O(towerCount * brickCount)` time per arm.

Insertion sort orders towers by ascending span before the DP sweep.

```nim
  for orderPos in 1..<towerCount:
    let chosenTower = towerOrder[orderPos]
    let chosenSpan = towerSpans[chosenTower]
    var insertPos = orderPos - 1
    while insertPos >= 0 and towerSpans[towerOrder[insertPos]] > chosenSpan:
      towerOrder[insertPos + 1] = towerOrder[insertPos]
      insertPos -= 1
    towerOrder[insertPos + 1] = chosenTower
```

The loop sorts at most `25` tower indices in place.
Placing narrow towers first keeps `currentSpan` smaller across early DP transitions.
Sorting takes at most `300` comparisons per arm.

Each DP transition keeps the option loop outside the sum loop so memory reads stay sequential.

```nim
  var currentSpan = 0
  currentMinMoves[0] = 0
  for orderPos in 0..<towerCount:
    let towerIndex = towerOrder[orderPos]
    let spanDelta = towerSpans[towerIndex]
    if spanDelta == 0:
      continue
    let nextSpan = currentSpan + spanDelta
    for sumIndex in 0..nextSpan:
      nextMinMoves[sumIndex] = infinityMoves
    let optionCount = towerOptionCounts[towerIndex]
    for optionIndex in 0..<optionCount:
      let shiftedWeight = towerOptionWeights[towerIndex][optionIndex]
      let moveCost = towerOptionCosts[towerIndex][optionIndex]
      for sumIndex in 0..currentSpan:
        let candidateMoves = currentMinMoves[sumIndex] + moveCost
        let targetIndex = sumIndex + shiftedWeight
        if candidateMoves < nextMinMoves[targetIndex]:
          nextMinMoves[targetIndex] = candidateMoves
    for sumIndex in 0..nextSpan:
      currentMinMoves[sumIndex] = nextMinMoves[sumIndex]
    currentSpan = nextSpan
```

`sumIndex` scans `0..currentSpan` for each distinct tower option, skipping towers with `spanDelta == 0`.
Separating `currentMinMoves` and `nextMinMoves` avoids reusing the same tower twice in one transition.
Each arm performs `O(towerCount * optionCount * maxSpan)` simple integer operations.

The driver runs both arms, scans their overlap for the cheapest balance, and flushes the output buffer.

```nim
    solveArm(leftBricks, leftTowerCount, brickCount, weightGcd, leftMinMoves, leftShift, leftSpan)
    solveArm(rightBricks, rightTowerCount, brickCount, weightGcd, rightMinMoves, rightShift, rightSpan)
    let overlapLow = max(leftShift, rightShift)
    let overlapHigh = min(leftShift + leftSpan, rightShift + rightSpan)
    bestMoves = infinityMoves
    for actualSum in overlapLow..overlapHigh:
      let combinedMoves = leftMinMoves[actualSum - leftShift] + rightMinMoves[actualSum - rightShift]
      if combinedMoves < bestMoves:
        bestMoves = combinedMoves

  var outputBuffer = ""
  outputBuffer.add $bestMoves
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The overlap loop checks only scaled sums reachable on both arms.
Using `flushBlockBytes = 1 shl 18` plus a final flush keeps output buffered in one path.
Joining the two tables costs `O(min(leftSpan, rightSpan))` time.

## Complexity

Let `M = max(L, P)`, `W = max |weight|`, and `S = M * N * W` be the maximum weight span of one arm.

This table breaks down time and space across each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O((L + P) * N)` | `O(input bytes)` |
| Tower preparation and sort | `O(M * N + M^2)` | `O(M * N + N * W)` |
| Two-arm DP transitions | `O(M^2 * N^2 * W)` | `O(S)` |
| Overlap scan and output | `O(S)` | `O(S)` |
| Total | `O(M^2 * N^2 * W)` | `O(S)` |

At max bounds (`L = P = 25`, `N = 50`, `W = 50`), each arm spans at most `62500` slots.
Static arrays use under `1 MB` of memory total.

The naive brute force checks `O((N + 1)^(L + P))` removal tuples, which is `51^50` in the worst case.
Splitting the arms with shifted flat `int16` tables keeps both time and memory tiny across all valid inputs.
