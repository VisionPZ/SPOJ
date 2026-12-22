# GLASS2 — The Glazier 2 (SPOJ)

https://www.spoj.com/problems/GLASS2/

## Problem

Given an integer `N`, you hold `N` square glass pieces with side lengths `1` through `N` and areas `1²` through `N²`. Split every square among four customers so each customer receives the exact same total area.

Read one integer `N` with `10 ≤ N ≤ 60`. Print four piece counts on the first line, then print the side lengths assigned to each customer on the next four lines. Every square from `1` to `N` must appear once, and any valid partition is accepted.

The table lists the judge limits for this problem.

| Item | Value |
| --- | --- |
| Input constraint | `10 ≤ N ≤ 60`, solution guaranteed to exist |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

A total area splits into four equal shares only when `N mod 8` is `0` or `7`.

Sample input:

```
15
```

Sample output:

```
4 4 4 3
3 6 11 12
4 5 10 13
1 7 8 14
2 9 15
```

## Idea

Think of peeling thick outer rings off a deck of cards before sorting the small remainder by hand. Each top block of 32 consecutive squares divides evenly among all four customers with a fixed cyclic shift of paired edges. Once at most 40 squares remain, a balanced depth-first search assigns them from largest to smallest while skipping dead-end remainders.

Peeling runs in constant work per square, and the reduced search visits at most 1,215 states. A naive search over all `4^N` assignments grows exponentially and misses the time limit immediately.

Reduce the problem with exact block pairing first, then search only the bounded remainder.

## Why It Works

1. The sum of squares from `1` to `N` equals `N(N+1)(2N+1) / 6`, which is divisible by `4` when `N mod 8` is `0` or `7`.
2. Split any block of `8` consecutive squares `{base .. base+7}` into four mirror pairs `(base+p, base+7-p)` for `p = 0, 1, 2, 3`.
3. Each pair's area equals `2·base² + 14·base + p² + (7-p)²`, so the area gap between pairs depends only on `p`.
4. Across four consecutive blocks of `8` squares (32 squares total), rotating `p = (customer + block) mod 4` gives every customer one pair of each type.
5. Repeating that peel while `remainingCount >= 47` or `remainingCount == 32` leaves a valid base size in `{0, 15, 16, 23, 24, 31, 39, 40}`.
6. On that base size, placing squares from largest to smallest lets `remainingArea` shrink rapidly and detects impossible leftovers immediately.
7. Two customers with equal `remainingArea` are interchangeable, so trying only the first of them eliminates duplicate branches.
8. For `nextSide ≤ 5`, the maximum possible sum of unused squares is `55`, so one 64-bit bitmask (`smallReach`) encodes every reachable sum exactly.
9. For larger `nextSide`, any leftover in `0..128` flagged in `impossibleArea` cannot be formed as a sum of distinct positive squares and prunes immediately.

The table maps each named term to its role and formula.

| Term | Role | Formula or range |
| --- | --- | --- |
| `totalArea` | Sum of areas `1..remainingCount` | `remainingCount · (remainingCount+1) · (2·remainingCount+1) / 6` |
| `targetArea` | Equal share per customer | `totalArea / 4` |
| `pairOffset` | Cyclic pair choice in one 8-square sub-block | `(customerIndex + blockIndex) mod 4` |
| `smallReach[k]` | Bitmask of sums reachable from `1..k` | Exact for `0 ≤ k ≤ 5`, max bit `55` |
| `impossibleArea[a]` | Unreachable distinct-square sums | Exact for `0 ≤ a ≤ 128` (`31` impossible values) |
| `prefixArea[k]` | Maximum area left in `1..k` | `∑_{i=1..k} i²` |

Every formula runs with exact integer arithmetic, so no rounding or overflow occurs for `N ≤ 60`.

For `N = 15`, `totalArea = 1240` and `targetArea = 310`. The solver finds these four groups:

```
3 4 4 4
2 9 15
1 7 8 14
4 5 10 13
3 6 11 12
```

Each customer's areas sum to `310`: `4+81+225`, `1+49+64+196`, `16+25+100+169`, and `9+36+121+144`.

For `N = 47`, `peelFullBlock` splits `{16..47}` into four 8-square sets of equal area `8620`, then attaches them to the `N = 15` solution (`310`):

```
11 12 12 12
2 9 15 16 23 25 30 34 37 43 44
1 7 8 14 17 22 26 29 35 36 40 47
4 5 10 13 18 21 27 28 32 39 41 46
3 6 11 12 19 20 24 31 33 38 42 45
```

Every customer receives exact total area `310 + 8620 = 8930`.

## Code

Input helper reads stdin into one string and parses the integer without allocating token arrays.

```nim
proc readAllInput(): string =
  var line = ""
  result = ""
  while readLine(stdin, line):
    result.add line
    result.add '\n'

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digitCode = int(inputData[scanPos]) - firstDigitValue
    if digitCode < 0 or digitCode > 9:
      break
    value = value * 10 + digitCode
    inc scanPos
  return value
```

Leading whitespace, tabs, blank lines, and leading zeros are skipped in one linear pass over `inputData`.

Table builder precomputes exact reachability bitmasks for `1..5`, impossible sums up to `128`, and prefix sums up to `40`.

```nim
proc buildTables() =
  smallReach[0] = 1'u64
  for sideLength in 1..smallTableLimit:
    let shiftBits = sideLength * sideLength
    smallReach[sideLength] = smallReach[sideLength - 1] or (smallReach[sideLength - 1] shl shiftBits)
  var reachable: array[maxImpossibleArea + 1, bool]
  reachable[0] = true
  for sideLength in 1..impossibleBuildLimit:
    let squareArea = sideLength * sideLength
    var areaValue = maxImpossibleArea
    while areaValue >= squareArea:
      if reachable[areaValue - squareArea]:
        reachable[areaValue] = true
      dec areaValue
  for areaValue in 0..maxImpossibleArea:
    impossibleArea[areaValue] = not reachable[areaValue]
  prefixArea[0] = 0
  for sideLength in 1..maxBaseCount:
    prefixArea[sideLength] = prefixArea[sideLength - 1] + sideLength * sideLength
```

Because `prefixArea[5] = 55 < 64`, every shift on `smallReach` stays inside a single 64-bit word. Computing `reachable` downward prevents reusing the same square twice.

Pruning check rejects any leftover area that exceeds remaining squares or cannot be formed by distinct squares.

```nim
proc isImpossible(areaValue: int, nextSide: int): bool =
  if areaValue > prefixArea[nextSide]:
    return true
  if nextSide <= smallTableLimit:
    return ((smallReach[nextSide] shr areaValue) and 1'u64) == 0'u64
  if areaValue <= maxImpossibleArea:
    return impossibleArea[areaValue]
  return false
```

The `prefixArea` check guards the bit shift so `areaValue` is always in `0..55` when `nextSide ≤ 5`.

Peel helper distributes one 32-square block using four rotated mirror pairs across the four customers.

```nim
proc peelFullBlock(topSide: int) =
  let startSide = topSide - (blockSize - 1)
  for blockIndex in 0..<quadCount:
    let blockBase = startSide + subBlockSize * blockIndex
    for customerIndex in 0..<customerCount:
      let pairOffset = (customerIndex + blockIndex) mod quadCount
      groups[customerIndex].add(blockBase + pairOffset)
      groups[customerIndex].add(blockBase + (subBlockSize - 1) - pairOffset)
```

Each call runs 16 fixed iterations and removes 32 squares in `O(1)` time.

Search helper assigns remaining squares from `remainingCount` down to `1` with largest-remaining-area order and symmetry pruning.

```nim
proc searchPartition(sideLength: int): bool =
  if sideLength == 0:
    return true
  let squareArea = sideLength * sideLength
  var order: array[customerCount, int] = [0, 1, 2, 3]
  for posIndex in 1..<customerCount:
    let currentCustomer = order[posIndex]
    var shiftIndex = posIndex - 1
    while shiftIndex >= 0 and remainingArea[order[shiftIndex]] < remainingArea[currentCustomer]:
      order[shiftIndex + 1] = order[shiftIndex]
      dec shiftIndex
    order[shiftIndex + 1] = currentCustomer
  var lastTriedArea = -1
  for posIndex in 0..<customerCount:
    let customerIndex = order[posIndex]
    let currentArea = remainingArea[customerIndex]
    if currentArea < squareArea or currentArea == lastTriedArea:
      continue
    let afterArea = currentArea - squareArea
    if isImpossible(afterArea, sideLength - 1):
      continue
    lastTriedArea = currentArea
    remainingArea[customerIndex] = afterArea
    groups[customerIndex].add sideLength
    if searchPartition(sideLength - 1):
      return true
    groups[customerIndex].setLen(groups[customerIndex].len - 1)
    remainingArea[customerIndex] = currentArea
  return false
```

`lastTriedArea` skips customers that have identical remaining area, cutting symmetric search trees. On all valid inputs in `10..60`, the search completes within 1,215 recursive calls.

Driver peels 32-square blocks, solves the bounded base, sorts each customer's list, and writes buffered output in one flush.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var remainingCount = nextInt(inputData, scanPos)
  if remainingCount <= 0:
    return
  buildTables()
  for customerIndex in 0..<customerCount:
    groups[customerIndex] = @[]
  while remainingCount >= peelThreshold or remainingCount == blockSize:
    peelFullBlock(remainingCount)
    remainingCount -= blockSize
  if remainingCount > 0:
    let totalArea = (remainingCount * (remainingCount + 1) * (2 * remainingCount + 1)) div 6
    let targetArea = totalArea div customerCount
    for customerIndex in 0..<customerCount:
      remainingArea[customerIndex] = targetArea
    discard searchPartition(remainingCount)
  var outputBuffer = ""
  for customerIndex in 0..<customerCount:
    if customerIndex > 0:
      outputBuffer.add ' '
    outputBuffer.add $groups[customerIndex].len
  outputBuffer.add '\n'
  flushIfNeeded(outputBuffer)
  for customerIndex in 0..<customerCount:
    sortGroup(groups[customerIndex])
    let itemCount = groups[customerIndex].len
    for itemIndex in 0..<itemCount:
      if itemIndex > 0:
        outputBuffer.add ' '
      outputBuffer.add $groups[customerIndex][itemIndex]
    outputBuffer.add '\n'
    flushIfNeeded(outputBuffer)
  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

Buffering into `outputBuffer` flushes once for small outputs and caps memory at `flushBlockBytes` (`256 KiB`) for large outputs.

## Complexity

The table summarizes time and space cost for each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(input bytes)` | `O(input bytes)` |
| Build reachability tables | `O(1)` (`11 × 128` steps) | `O(1)` |
| Peel 32-square blocks | `O(N)` | `O(N)` |
| Base search (`remainingCount ≤ 40`) | `O(1)` bounded (at most `1,215` calls) | `O(1)` |
| Sort and buffered output | `O(N²)` per list (trivial for `N ≤ 60`) | `O(N)` |
| Total | `O(N²)` (`O(N)` if sorted via counting) | `O(N)` |

A brute-force search assigns every square to one of four customers in `O(4^N)` time, while cyclic peeling bounds the search to a constant base size.

Peeling removes unbounded growth and leaves a fixed, tiny base search.
