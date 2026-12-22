# ZTC — Zombie's Treasure Chest (SPOJ)

Problem URL: https://www.spoj.com/problems/ZTC/

## Problem

You pack a chest of fixed capacity with two kinds of gems, emeralds and sapphires, in unlimited supply.
Find the maximum total value you can fit inside the chest.

Each test case gives five positive integers: capacity `N`, emerald size `S1`, emerald value `V1`, sapphire size `S2`, and sapphire value `V2`.
Print one line per case in the format `Case #k: answer`, where `k` starts at `1`.

The table below lists the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 200` |
| Input values `N, S1, V1, S2, V2` | Positive 32-bit signed integers (`<= 2^31 - 1`) |
| Maximum possible answer | `(2^31 - 1)^2 = 4,611,686,014,132,420,609` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50,000 B` |

The sample input and output below show two test cases.

```text
2
100 1 1 2 2
100 34 34 5 3
```

```text
Case #1: 100
Case #2: 86
```

## Idea

Trading equal-size bundles cuts the search space to at most `sqrt(N)` candidates.
Think of exchanging two stacks of coins that weigh the same: you always keep the richer stack.

If one gem gives equal or better value per unit size, an optimal chest never holds a full bundle of the weaker gem.
At the same time, the number of copies of either gem cannot exceed `floor(N / size)`.
The program chooses whichever limit is smallest, then steps through those counts without division inside the loop.

Each step costs constant time using integer addition and subtraction.
A naive dynamic-programming table needs `O(N)` time and memory, which overflows both limits when `N` reaches `2^31 - 1`.

In short, pick the tightest valid count cap and scan it with division-free updates.

## Why It Works

The reduction relies on three exact integer facts.

1. Let `g = gcd(S1, S2)`, `s1 = S1 / g`, and `s2 = S2 / g`.
   Then `s2` emeralds and `s1` sapphires share the exact same total size `lcm(S1, S2)`.
2. Compare value per unit size with cross-multiplication (`V1 * S2` vs `V2 * S1`) instead of floating-point division.
   If `V1 * S2 >= V2 * S1`, replacing `s1` sapphires with `s2` emeralds keeps size unchanged and never lowers value.
   Thus an optimal solution needs at most `s1 - 1` sapphires.
3. For any fixed count of the stepped gem, filling the remaining capacity with the other gem maximizes total value.

The formula table summarizes the variables used inside `solveCase` and `evaluateBest`.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| `commonDiv` | `gcd(S1, S2)` | Greatest common divisor of both gem sizes |
| `reducedEmeraldSize` | `S1 / commonDiv` | Sapphires needed to match one emerald bundle |
| `reducedSapphireSize` | `S2 / commonDiv` | Emeralds needed to match one sapphire bundle |
| `emeraldCross` | `V1 * S2` | Exact numerator for emerald value density |
| `sapphireCross` | `V2 * S1` | Exact numerator for sapphire value density |
| `quotientStep` | `floor(stepSize / fillSize)` | Whole fill gems lost per extra stepped gem |
| `remStep` | `stepSize mod fillSize` | Leftover capacity drop per extra stepped gem |
| `totalStepValue` | `stepValue - quotientStep * fillValue` | Base value change before any borrow |

Every product and total fits inside signed 64-bit integers (`int64`).
The largest possible value is `(2^31 - 1)^2`, which sits well below `2^63 - 1`.
Even before a single borrow correction, `currentValue` exceeds the true value by at most `fillValue`, so it never overflows.

Here is a worked example on sample case 2 (`N = 100`, `S1 = 34`, `V1 = 34`, `S2 = 5`, `V2 = 3`).
First, `commonDiv = gcd(34, 5) = 1`, `emeraldCross = 170`, and `sapphireCross = 102`.

Since `170 >= 102`, the sapphire cap is `min(floor(100 / 5), 34 - 1) = 20`.
The emerald cap is `floor(100 / 34) = 2`.

The program picks the smaller cap (`2`), sets `quotientStep = 6`, `remStep = 4`, and `totalStepValue = 34 - 6 * 3 = 16`.

| Emeralds taken | `fillRem` after step | Borrow? | Sapphires left | Total value |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `0` | No | `20` | `60` |
| `1` | `-4` -> `1` | Yes | `13` | `73` |
| `2` | `-3` -> `2` | Yes | `6` | `86` |

The largest total value across all three valid counts is `86`.

## Code

The program starts with compiler flags that drop bounds checks and enable C optimization.
It defines block output flushing and the ASCII zero offset as named constants.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
```

`nextInt64` scans the next unsigned decimal integer directly from the input buffer without allocating strings.
It skips blank lines, spaces, tabs, and carriage returns.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

`computeGcd` runs the iterative Euclidean loop to find the greatest common divisor of both gem sizes.
It takes `O(log(min(S1, S2)))` steps and uses no recursion.

```nim
proc computeGcd(firstVal, secondVal: int64): int64 =
  var leftVal = firstVal
  var rightVal = secondVal
  while rightVal != 0:
    let remainder = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remainder
  result = leftVal
```

`evaluateBest` scans `0..maxCount` copies of the stepped gem and tracks the fill-gem count incrementally.
Each iteration replaces one division with a subtraction and a single borrow check.
Since `maxCount <= floor(capacity / stepSize)`, one borrow is always enough to keep `fillRem` non-negative.

```nim
proc evaluateBest(
  capacity, stepSize, stepValue, fillSize, fillValue, maxCount: int64
): int64 =
  var fillCount = capacity div fillSize
  var fillRem = capacity - fillCount * fillSize
  let quotientStep = stepSize div fillSize
  let remStep = stepSize - quotientStep * fillSize
  let totalStepValue = stepValue - quotientStep * fillValue
  var currentValue = fillCount * fillValue
  var bestValue = currentValue
  var remainingSteps = maxCount
  while remainingSteps > 0:
    fillRem -= remStep
    currentValue += totalStepValue
    if fillRem < 0:
      fillRem += fillSize
      currentValue -= fillValue
    if currentValue > bestValue:
      bestValue = currentValue
    dec remainingSteps
  result = bestValue
```

`solveCase` computes both valid count caps using exact 64-bit cross-multiplication and runs `evaluateBest` on the smaller cap.
When both gems have equal value density, both exchange caps apply and the smaller one wins.

```nim
proc solveCase(
  capacity, emeraldSize, emeraldValue, sapphireSize, sapphireValue: int64
): int64 =
  let commonDiv = computeGcd(emeraldSize, sapphireSize)
  let reducedEmeraldSize = emeraldSize div commonDiv
  let reducedSapphireSize = sapphireSize div commonDiv
  let emeraldCross = emeraldValue * sapphireSize
  let sapphireCross = sapphireValue * emeraldSize

  var maxSapphireSteps = capacity div sapphireSize
  if emeraldCross >= sapphireCross and reducedEmeraldSize - 1 < maxSapphireSteps:
    maxSapphireSteps = reducedEmeraldSize - 1

  var maxEmeraldSteps = capacity div emeraldSize
  if sapphireCross >= emeraldCross and reducedSapphireSize - 1 < maxEmeraldSteps:
    maxEmeraldSteps = reducedSapphireSize - 1

  if maxSapphireSteps <= maxEmeraldSteps:
    result = evaluateBest(
      capacity, sapphireSize, sapphireValue, emeraldSize, emeraldValue, maxSapphireSteps
    )
  else:
    result = evaluateBest(
      capacity, emeraldSize, emeraldValue, sapphireSize, sapphireValue, maxEmeraldSteps
    )
```

The main loop reads all input lines into one string buffer, solves each case, and writes output in large blocks.
Block flushing keeps output overhead small and handles files without a trailing newline.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt64(inputData, scanPos)
var outputBuffer = ""
var caseIndex: int64 = 1
while caseIndex <= caseCount:
  let capacity = nextInt64(inputData, scanPos)
  let emeraldSize = nextInt64(inputData, scanPos)
  let emeraldValue = nextInt64(inputData, scanPos)
  let sapphireSize = nextInt64(inputData, scanPos)
  let sapphireValue = nextInt64(inputData, scanPos)
  let bestValue = solveCase(
    capacity, emeraldSize, emeraldValue, sapphireSize, sapphireValue
  )
  outputBuffer.add "Case #"
  outputBuffer.add $caseIndex
  outputBuffer.add ": "
  outputBuffer.add $bestValue
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  inc caseIndex

if outputBuffer.len > 0:
  stdout.write outputBuffer
```

## Complexity

Total runtime per test case is `O(sqrt(N))`, and extra working memory is `O(1)`.
Across all `T` cases, the worst case occurs when both sizes sit near `sqrt(N)` and share no common factor.

The table below lists time and space cost by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| `computeGcd` per case | `O(log(min(S1, S2)))` | `O(1)` |
| `evaluateBest` per case | `O(min(floor(N / S1), floor(N / S2), sqrt(N)))` | `O(1)` |
| Buffered output | `O(output bytes)` | `O(1)` capped at `256 KiB` |
| Total | `O(T * sqrt(N) + input + output)` | `O(input + buffer)` |

A naive unbounded knapsack DP takes `O(T * N)` time and `O(N)` space, which is roughly `46,000` times slower per case at maximum `N`.
With `N <= 2^31 - 1`, `sqrt(N)` is at most `46,340`, so `200` worst-case queries stay under ten million simple integer steps.
