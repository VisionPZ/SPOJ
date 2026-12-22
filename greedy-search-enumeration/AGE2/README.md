# AGE2 — Age of Empires (SPOJ)

https://www.spoj.com/problems/AGE2/

## Problem

You start with `initialWorkers` villagers and zero food, wood, stone, and gold, and you must reach target amounts of all four resources as fast as possible. Each villager spends each full second gathering one chosen resource, or you may spend `trainCost` food to train one extra villager at a single Town Center over `trainTime` seconds.

Input repeats until EOF, with three lines per test case:

- Line 1: `A1 B1 C1 D1`, the food, wood, stone, and gold one villager gathers per second.
- Line 2: `A2 B2 C2 D2`, the required ending amounts of food, wood, stone, and gold.
- Line 3: `N X T`, the starting villagers, food cost per new villager, and training duration.

Output prints `Case k: ans` on its own line for each 1-indexed test case `k`, giving the minimum whole seconds required.

The table below lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| `A1, B1, C1, D1` | `1` to `10^18` |
| `A2, B2, C2, D2` | `0` to `10^18` |
| `N, X, T` | `1` to `10^5` |
| Time limit | `4 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample below matches the statement verbatim.

```text
Input:
1 1 1 1
1 1 1 1
4 1 1
1 1 1 1
2 2 2 2
1 1 1
1 1 1 1
10 10 10 10
1 1 25

Output:
Case 1: 1
Case 2: 5
Case 3: 34
```

## Idea

Think of paying for new villagers like buying extra hands on an assembly line: buy each hand as early as you can afford it, and save all non-food work for the end. Once you fix how many villagers `k` to train, every villager-second counts the same, so the earliest legal training schedule maximizes total work by any deadline.

The algorithm runs in two phases: first it simulates the food-limited startups until the Town Center stays busy forever, then it binary searches the convex formula for the optimal extra count `m`. Naive simulation ticks through every second up to `10^12`, while this solver jumps straight to each training start and solves the saturated tail in `O(log M)` steps.

## Why It Works

Four facts make the two-phase reduction exact:

1. **Food comes first.** Wood, stone, and gold never help train villagers. Placing all required food villager-seconds before non-food villager-seconds preserves the total count and maximizes food available at every second.
2. **Earliest training dominates.** Moving any training start earlier lets that villager finish earlier. It raises total villager-seconds at every later deadline without reducing early food availability.
3. **Permanent saturation.** Once `workingCount * trainTime * foodRate >= trainCost`, every `trainTime`-second cycle earns at least `trainCost` food. From that moment on, the Town Center starts a new villager every `trainTime` seconds without pausing.
4. **Closed-form saturated tail.** After saturation at `baseReadyTime`, extra villager `r` finishes at `baseReadyTime + r * trainTime`. The total finish-time sum grows quadratically in `extraCount`, making the continuous completion time unimodal so binary search finds its exact minimum.

The table below defines each term in the completion-time formula for `k` trained villagers.

| Term | Meaning |
| :--- | :--- |
| `otherSeconds` | `ceil(B2 / B1) + ceil(C2 / C1) + ceil(D2 / D1)` non-food villager-seconds |
| `foodSeconds(k)` | `ceil((A2 + k * X) / A1)` food villager-seconds including training costs |
| `finishTimeSum` | Sum of `t_j + T` for every trained villager `j` from `1` to `k` |
| `totalWorkers` | `N + k` villagers working once all trainings finish |
| `ans(k)` | `ceil((finishTimeSum + otherSeconds + foodSeconds(k)) / totalWorkers)` |

If `ans(k) <= t_k + T`, villager `k` finishes no earlier than the deadline and contributes zero work. Dropping villager `k` removes a positive food cost and gives a result at least as good.

The script-computed table below traces the second sample (`A1=B1=C1=D1=1`, `A2=B2=C2=D2=2`, `N=1`, `X=1`, `T=1`, `otherSeconds=6`).

| `k` | `finishTimeSum` | `foodSeconds` | Numerator | `totalWorkers` | `ans(k)` |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 2 | 8 | 1 | 8 |
| 1 | 2 | 3 | 11 | 2 | 6 |
| 2 | 5 | 4 | 15 | 3 | 5 |
| 3 | 9 | 5 | 20 | 4 | 5 |
| 4 | 14 | 6 | 26 | 5 | 6 |

Training `2` villagers drops the finish time from `8` seconds down to `5`, then extra villagers raise it again.

**Exact integer guards.** Rates and goals reach `10^18`, so `float64` loses precision on ceilings and cancellations. A compact `WideUint` 128-bit pair handles products and exact ceiling division without overflow.

The flow below outlines the per-case control path.

```mermaid
flowchart LR
  Read["Read 11 integers"] --> Base["Compute k=0 bound"]
  Base --> Phase1["Simulate food-limited starts"]
  Phase1 --> Sat{"Saturated?"}
  Sat -- "No" --> Out["Emit bestAnswer"]
  Sat -- "Yes" --> BSearch["Binary search convex tail"]
  BSearch --> Window["Check radius 32 around center"]
  Window --> Out
```

## Code

Wide arithmetic helpers keep every product and ceiling division exact across 128 bits.

```nim
proc multiplyUint64(leftVal, rightVal: uint64): WideUint =
  let leftLow = leftVal and maskLow32
  let leftHigh = leftVal shr 32
  let rightLow = rightVal and maskLow32
  let rightHigh = rightVal shr 32
  let partLow = leftLow * rightLow
  let partMidOne = leftHigh * rightLow
  let partMidTwo = leftLow * rightHigh
  let partHigh = leftHigh * rightHigh
  let midSum = (partLow shr 32) + (partMidOne and maskLow32) + (partMidTwo and maskLow32)
  let lowPart = (partLow and maskLow32) or (midSum shl 32)
  let highPart = partHigh + (partMidOne shr 32) + (partMidTwo shr 32) + (midSum shr 32)
  WideUint(high: highPart, low: lowPart)

proc ceilDivUint64(numerator, denominator: uint64): uint64 =
  if numerator == 0'u64:
    return 0'u64
  result = (numerator - 1'u64) div denominator + 1'u64
```

Splitting operands into 32-bit halves avoids C compiler extensions and overflows. Using `(numerator - 1) div denominator + 1` avoids overflow when `numerator` sits near `2^64`. Each call runs in `O(1)` time.

The saturated evaluator computes the exact deadline for `extraCount` villagers trained after saturation.

```nim
proc evaluateSaturated(
    extraCount, baseTrained, initialWorkers, baseReadyTime, baseFinishSum: uint64,
    foodRate, foodGoal, otherSeconds, trainCost, trainTime: uint64): uint64 =
  let totalTrained = baseTrained + extraCount
  let totalWorkers = initialWorkers + totalTrained
  let foodNeeded = addScalar(multiplyUint64(totalTrained, trainCost), foodGoal)
  let foodSeconds = ceilDivWide(foodNeeded, foodRate)
  let halfPairs = if (extraCount and 1'u64) == 0'u64:
      (extraCount shr 1) * (extraCount + 1'u64)
    else:
      extraCount * ((extraCount + 1'u64) shr 1)
  let seriesSum = multiplyUint64(halfPairs, trainTime)
  let baseSum = multiplyUint64(extraCount, baseReadyTime)
  var totalSeconds = addScalar(addWide(baseSum, seriesSum), baseFinishSum)
  totalSeconds = addScalar(totalSeconds, otherSeconds)
  totalSeconds = addScalar(totalSeconds, foodSeconds)
  result = ceilDivWide(totalSeconds, totalWorkers)
```

Dividing the even factor of `extraCount * (extraCount + 1)` by `2` first keeps `halfPairs` inside `uint64`. Multiplying by `trainTime` inside `WideUint` prevents overflow on `10^18`-scale sums.

Phase 1 steps through every food-limited training start until saturation or early exit.

```nim
  let costPerTrainStep = ceilDivUint64(trainCost, trainTime)
  let satWorkers = ceilDivUint64(costPerTrainStep, foodRate)
  var trainedCount: uint64 = 0'u64
  var workingCount = initialWorkers
  var currentTime: uint64 = 0'u64
  var gatheredSeconds: uint64 = 0'u64
  var finishTimeSum: uint64 = 0'u64
  var spentFood: uint64 = 0'u64
  var reachedSaturation = false
  while true:
    let nextSpentFood = spentFood + trainCost
    let requiredSeconds = ceilDivUint64(nextSpentFood, foodRate)
    if gatheredSeconds < requiredSeconds:
      let waitSeconds = ceilDivUint64(requiredSeconds - gatheredSeconds, workingCount)
      currentTime += waitSeconds
      gatheredSeconds += waitSeconds * workingCount
    let readyTime = currentTime + trainTime
    if readyTime >= bestAnswer:
      break
    spentFood = nextSpentFood
    trainedCount += 1'u64
    finishTimeSum += readyTime
    let foodSeconds = ceilDivUint64(foodGoal + spentFood, foodRate)
    let totalWorkers = initialWorkers + trainedCount
    let candidate = ceilDivUint64(finishTimeSum + otherSeconds + foodSeconds, totalWorkers)
    if candidate < bestAnswer:
      bestAnswer = candidate
    let workersBeforeFinish = workingCount
    currentTime = readyTime
    gatheredSeconds += workersBeforeFinish * trainTime
    workingCount += 1'u64
    if workersBeforeFinish >= satWorkers:
      reachedSaturation = true
      break
```

Computing `satWorkers` with two nested ceiling divisions avoids multiplying `trainTime * foodRate` directly. The loop runs at most `satWorkers` iterations, bounded by `trainCost <= 10^5`.

Phase 2 locates the integer minimum of the continuous saturated objective using an exact sign test.

```nim
  var centerExtra: uint64 = 0'u64
  if compareWide(positiveSide, negativeSide) < 0:
    let gap = subWide(negativeSide, positiveSide)
    let scaledGap = ceilDivWide(gap, trainTime)
    var lowBound: uint64 = 0'u64
    var highBound: uint64 = maxExtraVillagers
    let linearTerm = 2'u64 * baseWorkers + 1'u64
    while lowBound < highBound:
      let midBound = lowBound + ((highBound - lowBound) shr 1)
      let requiredLeft = ceilDivUint64(scaledGap, midBound + linearTerm)
      if midBound >= requiredLeft:
        highBound = midBound
      else:
        lowBound = midBound + 1'u64
    centerExtra = lowBound
  let startExtra = if centerExtra > searchRadius: centerExtra - searchRadius else: 0'u64
  let endExtra = centerExtra + searchRadius
  var extraIndex = startExtra
  while extraIndex <= endExtra:
    let candidate = evaluateSaturated(
      extraIndex, trainedCount, initialWorkers, baseReadyTime, finishTimeSum,
      foodRate, foodGoal, otherSeconds, trainCost, trainTime)
    if candidate < bestAnswer:
      bestAnswer = candidate
    extraIndex += 1'u64
```

Comparing `midBound >= ceilDivUint64(scaledGap, midBound + linearTerm)` eliminates squaring overflow. Checking `searchRadius = 32` neighbors covers small bumps caused by the inner ceiling rounding of food cost.

The I/O driver reads all stdin in chunks, scans unsigned integers by index, and flushes output in 256 KiB blocks.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(chunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = inputData.len
    inputData.setLen(previousLength + bytesRead)
    copyMem(addr(inputData[previousLength]), addr(chunk[0]), bytesRead)
  result = inputData
```

Scanning directly from `inputData` avoids allocating one string per number and handles blank lines, tabs, and CRLF.

## Complexity

Let `S = ceil(X / (T * A1))` be the saturation worker count and `M = 3 * 10^9` be the upper bound on extra villagers.

The table below breaks down time and space costs per test case and for I/O.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Phase 1 (food-limited loop) | `O(S)` (`<= 10^5`) | `O(1)` |
| Phase 2 (binary search + window) | `O(log M + 65)` | `O(1)` |
| Output buffering | `O(output bytes)` | `O(256 KiB)` |
| Total per test case | `O(X / (T * A1) + log M)` | `O(1)` |

In contrast, ticking through every second takes `O(ans)` time, which reaches `10^12` iterations and times out immediately.
