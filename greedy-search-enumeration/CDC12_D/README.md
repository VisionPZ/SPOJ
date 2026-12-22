# CDC12_D — Drastic Race (SPOJ)

https://www.spoj.com/problems/CDC12_D/

## Problem

Ronny must cover `M` meters before the fastest rival finishes at time `P`, so he wins only if his integer finish time `R` is strictly less than `P`. Each second, he can walk for `V` meters, spend one unit of compound to move `V + S` meters, or stay still to restore `D` compound units (capped at the starting reserve `K`).

Each test starts with integer `T`, followed by `T` lines containing six integers `P M V S K D`. For each case `i` starting at `1`, print `Scenario #i: Ronny wins in time R` when a winning time exists, or `Scenario #i: Ronny will be annihilated` otherwise.

This table lists the input bounds and judge limits for CDC12_D.

| Item | Limit |
| --- | --- |
| Test cases `T` | `1 <= T <= 20` |
| Rival time `P` | `1 <= P <= 10,000` |
| Finish distance `M` | `1 <= M <= 10,000` |
| Normal speed `V` | `1 <= V <= M` |
| Boost gain `S` | `1 <= S <= M` |
| Starting compound `K` | `1 <= K <= 100` |
| Restore rate `D` | `1 <= D <= K` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Every parameter is a positive integer, so the maximum distance over `P - 1` seconds fits easily in 64-bit arithmetic.

Sample input:

```
2
10 500 40 40 5 1
7 1000 40 40 5 1
```

Sample output:

```
Scenario #1: Ronny wins in time 8
Scenario #2: Ronny will be annihilated
```

## Idea

Only the total count of rest seconds matters for a fixed race duration `totalTime`, not when Ronny takes them. Think of compound like a battery you spend first and recharge at zero so no charge overflows the cap.

Using binary search over `totalTime` in `1 .. P - 1` and evaluating a concave piecewise-linear formula in `O(1)` time per check solves each case in `O(log P)`. A naive time-by-compound dynamic program spends `O(P * K)` steps per case instead of roughly 14 formula checks.

Sorting actions by role eliminates state tracking and turns the race into a three-point maximum check.

## Why It Works

1. Any valid schedule of `totalTime` seconds with `restCount` rests leaves `moveTime = totalTime - restCount` moving seconds.
2. Each rest adds at most `D` compound units, so total boost seconds obey `boostCount <= K + restCount * D`.
3. Because `D <= K`, resting only when compound hits `0` never overflows `K` and always achieves `boostCount = min(moveTime, K + restCount * D)`.
4. Distance is `moveTime * V + boostCount * S`, which is concave in `restCount` with one corner at `x* = (totalTime - K) / (D + 1)`.
5. For `restCount <= x*`, the slope is `D * S - V`; for `restCount >= x*`, the slope is `-(V + S) < 0`.
6. The integer maximum lies at `0` when `D * S <= V`, or among `{0, floor(x*), floor(x*) + 1}` when `D * S > V`.
7. Distance never decreases as `totalTime` grows, so binary search finds the smallest `totalTime <= P - 1` reaching `M`.

This table defines every term in the distance formula for a fixed `totalTime`.

| Term | Meaning |
| --- | --- |
| `moveTime` | `totalTime - restCount`, seconds spent moving |
| `compoundBoosts` | `K + restCount * D`, total boosts funded by compound |
| `boostCount` | `min(moveTime, compoundBoosts)`, boosts used |
| `restFloor` | `(totalTime - K) div (D + 1)`, integer left of the corner |
| `restCeil` | `restFloor + 1`, integer right of the corner |
| `distance` | `moveTime * V + boostCount * S`, meters covered |

Testing both integers around the corner prevents missing the true peak when `restCeil` unlocks an extra boost.

Consider the worked example `P = 10, M = 505, V = 1, S = 100, K = 2, D = 2` where `D * S = 200 > V = 1`.

| `totalTime` | `restFloor` | `rest = 0` | `rest = 1` | `rest = 2` | Best distance |
| --- | --- | --- | --- | --- | --- |
| `1` | `0` | `101` | `0` | — | `101` |
| `2` | `0` | `202` | `101` | `0` | `202` |
| `3` | `0` | `203` | `202` | `101` | `203` |
| `4` | `0` | `204` | `303` | `202` | `303` |
| `5` | `1` | `205` | `404` | `303` | `404` |
| `6` | `1` | `206` | `405` | `404` | `405` |
| `7` | `1` | `207` | `406` | `505` | `505` |
| `8` | `2` | `208` | `407` | `606` | `606` |

At `totalTime = 7`, `restCeil = 2` yields `505` and beats `restFloor = 1` (`406`), so Ronny wins in time `7`.

## Code

Distance for a fixed rest count computes `moveTime`, caps `boostCount`, and returns total meters in `O(1)`.

```nim
proc distanceForRests(totalTime, restCount, normalSpeed, boostGain, maxCompound, restoreRate: int64): int64 =
  let moveTime = totalTime - restCount
  let compoundBoosts = maxCompound + restCount * restoreRate
  let boostCount = if moveTime < compoundBoosts: moveTime else: compoundBoosts
  result = moveTime * normalSpeed + boostCount * boostGain
```

Handling `totalTime <= maxCompound` directly avoids negative division in `restFloor`, and checking both corner neighbors catches the integer peak in `O(1)`.

```nim
proc maxDistance(totalTime, normalSpeed, boostGain, maxCompound, restoreRate: int64): int64 =
  if totalTime <= 0'i64:
    return 0'i64
  if totalTime <= maxCompound:
    return totalTime * (normalSpeed + boostGain)
  var bestDistance = distanceForRests(totalTime, 0'i64, normalSpeed, boostGain, maxCompound, restoreRate)
  if restoreRate * boostGain > normalSpeed:
    let restFloor = (totalTime - maxCompound) div (restoreRate + 1'i64)
    let floorDistance = distanceForRests(totalTime, restFloor, normalSpeed, boostGain, maxCompound, restoreRate)
    if floorDistance > bestDistance:
      bestDistance = floorDistance
    let restCeil = restFloor + 1'i64
    if restCeil <= totalTime:
      let ceilDistance = distanceForRests(totalTime, restCeil, normalSpeed, boostGain, maxCompound, restoreRate)
      if ceilDistance > bestDistance:
        bestDistance = ceilDistance
  result = bestDistance
```

Using `maxAllowedTime = rivalTime - 1` enforces the strict tie-loses rule, and `lowTime + (highTime - lowTime) div 2` avoids midpoint overflow in `O(log P)`.

```nim
proc findMinWinTime(rivalTime, finishDistance, normalSpeed, boostGain, maxCompound, restoreRate: int64): int64 =
  let maxAllowedTime = rivalTime - 1'i64
  if maxAllowedTime < 1'i64:
    return -1'i64
  if maxDistance(maxAllowedTime, normalSpeed, boostGain, maxCompound, restoreRate) < finishDistance:
    return -1'i64
  var lowTime = 1'i64
  var highTime = maxAllowedTime
  while lowTime < highTime:
    let midTime = lowTime + (highTime - lowTime) div 2'i64
    if maxDistance(midTime, normalSpeed, boostGain, maxCompound, restoreRate) >= finishDistance:
      highTime = midTime
    else:
      lowTime = midTime + 1'i64
  result = lowTime
```

The input scanner reads chunks with `readBuffer` and parses signed integers by index without allocating tokens.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLength = readBuffer(stdin, addr inputBuffer[0], inputBufferSize)
  result = inputLength > 0

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLength:
      if not refillInput():
        return false
    ch = inputBuffer[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var sign = 1'i64
  if ch == '-':
    sign = -1'i64
    if inputPos >= inputLength:
      if not refillInput():
        return false
    ch = inputBuffer[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLength:
      if not refillInput():
        return false
    ch = inputBuffer[inputPos]
    inc inputPos

  var value = 0'i64
  while ch >= '0' and ch <= '9':
    value = value * 10'i64 + int64(ord(ch) - zeroDigitCode)
    if inputPos >= inputLength:
      if not refillInput():
        break
    ch = inputBuffer[inputPos]
    inc inputPos

  parsed = sign * value
  result = true
```

Each output line is appended into a 256 KiB buffer and flushed once the margin is reached and after the loop ends.

```nim
proc solveAll() =
  var caseCount = 0'i64
  if not readNextInt64(caseCount):
    return
  for caseIndex in 1'i64 .. caseCount:
    var rivalTime = 0'i64
    var finishDistance = 0'i64
    var normalSpeed = 0'i64
    var boostGain = 0'i64
    var maxCompound = 0'i64
    var restoreRate = 0'i64
    if not readNextInt64(rivalTime):
      break
    if not readNextInt64(finishDistance):
      break
    if not readNextInt64(normalSpeed):
      break
    if not readNextInt64(boostGain):
      break
    if not readNextInt64(maxCompound):
      break
    if not readNextInt64(restoreRate):
      break

    if outputPos + flushMargin >= outputBufferSize:
      flushOutput()

    let winTime = findMinWinTime(rivalTime, finishDistance, normalSpeed, boostGain, maxCompound, restoreRate)
    writeText(scenarioPrefix)
    writeUnsigned(caseIndex)
    if winTime < 0'i64:
      writeText(loseTail)
    else:
      writeText(winMiddle)
      writeUnsigned(winTime)
      outputBuffer[outputPos] = '\n'
      inc outputPos

  flushOutput()
```

## Complexity

This table summarizes time and space cost per phase and overall.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | `O(T)` | `256 KiB` buffer |
| Per test case | `O(log P)` | `O(1)` |
| Output write | `O(T)` | `256 KiB` buffer |
| Total | `O(T log P)` | `O(1)` working state |

A naive time-and-compound dynamic program takes `O(T * P * K)` time, while this closed-form binary search uses at most about 14 distance checks per case.
