# GETFAST — Getting There Fast (SPOJ)

https://www.spoj.com/problems/GETFAST/

## Problem

A bus starts from rest at position `0` and must reach position `L`. Acceleration at every instant must stay between `-D` and `A`, and each checkpoint `X` requires speed inside `[V, W]`. Find the minimum travel time to `L`, or print `*` if no valid speed profile exists.

Each test case starts with four integers `N`, `L`, `A`, and `D`. The next `N` lines give `X`, `V`, and `W` in strictly increasing order of `X`. Input ends with four `-1` values on one line.

Print one line per test case. Output `*` for impossible routes, or the minimum time rounded to two decimal places with ties rounded up.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Checkpoints `N` | `1 <= N <= 10^5` |
| Route length `L` | `2 <= L <= 10^7` |
| Acceleration `A`, deceleration `D` | `1 <= A, D <= 100` |
| Checkpoint distance `X` | `1 <= X <= L - 1` |
| Checkpoint speed bounds `V`, `W` | `1 <= V, W <= 100` |
| Time limit | `1000 ms` |
| Source limit | `50000 B` |

All squared speeds stay well inside 64-bit integers.

```text
Input:
1 40 10 1
20 21 21
1 40 10 5
20 20 20
1 20 10 50
10 14 15
5 1000 2 5
400 30 80
600 35 50
700 10 30
900 30 40
950 10 30
-1 -1 -1 -1

Output:
*
2.83
2.00
35.96
```

## Idea

Think of two safety fences meeting over each checkpoint, one sloping upward with `+2A` and one sloping downward with `-2D`. The highest legal speed at every checkpoint sits at the intersection of those fences.

Working with squared speed `v^2` turns the physics into integer linear bounds. A forward sweep enforces the acceleration limit, and a backward sweep enforces the deceleration limit. Each segment then runs full throttle up to a peak speed and full brake down to the next checkpoint.

This algorithm takes `O(1)` work per checkpoint. Trying candidate speeds per checkpoint or rebuilding a graph between queries would waste time on redundant transitions.

Every speed reaches its highest legal ceiling at once, so no valid path moves faster anywhere.

## Why It Works

1. Over distance `d` at constant acceleration `a`, squared speed changes linearly: `v_end^2 = v_start^2 + 2ad`.
2. Any legal profile obeys `v_i^2 <= W_i^2`, `v_i^2 <= v_{i-1}^2 + 2A d_{i-1}`, and `v_i^2 <= v_{i+1}^2 + 2D d_i`.
3. The forward sweep sets `upperSpeedSq[i] = min(W_i^2, upperSpeedSq[i-1] + 2A d_{i-1})`. The backward sweep sets `upperSpeedSq[i] = min(upperSpeedSq[i], upperSpeedSq[i+1] + 2D d_i)`.
4. If any `upperSpeedSq[i]` falls below `V_i^2` (including when `V_i > W_i`), no legal profile exists.
5. Otherwise `upperSpeedSq` is valid because lowering a value by `U_{i+1} + 2D d_i` keeps `U_{i+1} <= U_i + 2A d_i`.
6. Between checkpoints `i-1` and `i`, accelerating at `+A` then braking at `-D` forms the highest legal speed curve.
7. Maximizing speed pointwise minimizes the travel-time integral `integral (1 / v(x)) dx`.
8. Rationalizing `(peakSpeed - startSpeed)` removes cancellation when `d` is small and speed is high.
9. Converting each segment directly to centiseconds makes fractions like `1/20` and `1/16` exact in binary floating point.
10. Neumaier compensated summation (`addCompensated`) limits rounding drift across `10^5` segments, and `roundTieBias = 1e-10` rounds exact `.xx5` ties upward.

This table summarizes the formulas used on each segment.

| Term | Formula |
| :--- | :--- |
| Peak squared speed | `(2 * A * D * d + D * u^2 + A * w^2) / (A + D)` |
| Accel numerator | `2 * D * d + w^2 - u^2` |
| Decel numerator | `2 * A * d + u^2 - w^2` |
| Accel time (centiseconds) | `100 * accelNumerator / ((A + D) * (peakSpeed + curSpeed))` |
| Decel time (centiseconds) | `100 * decelNumerator / ((A + D) * (peakSpeed + nextSpeed))` |
| Final segment time (centiseconds) | `200 * lastDist / (finalSpeed + curSpeed)` |

Both numerators are non-negative integers, so every added term is non-negative and cancellation-free.

This worked example traces sample case 4 (`N=5, L=1000, A=2, D=5`).

| Checkpoint | Position `X` | `V^2` | `W^2` | Forward `U` | Final `U` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 400 | 900 | 6400 | 1600 | 1600 |
| 2 | 600 | 1225 | 2500 | 2400 | 1900 |
| 3 | 700 | 100 | 900 | 900 | 900 |
| 4 | 900 | 900 | 1600 | 1600 | 1400 |
| 5 | 950 | 100 | 900 | 900 | 900 |

Every final `U` stays at or above `V^2`, so sample case 4 is feasible.

This table lists the peak speed and time for each segment of sample case 4.

| Segment | Distance `d` | `u^2` | `w^2` | `peak^2` | `peakSpeed` | Time (s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | 400 | 0 | 1600 | 1600.00 | 40.0000 | 20.0000 |
| 1 | 200 | 1600 | 1900 | 2257.14 | 47.5094 | 4.5388 |
| 2 | 100 | 1900 | 900 | 1900.00 | 43.5890 | 2.7178 |
| 3 | 200 | 900 | 1400 | 1614.29 | 40.1782 | 5.6414 |
| 4 | 50 | 1400 | 900 | 1400.00 | 37.4166 | 1.4833 |
| End | 50 | 900 | - | 1100 | 33.1662 | 1.5831 |

The segment times sum to `35.964424`, which rounds to `35.96`.

## Code

Bulk input reader: reads stdin in `256 KiB` chunks into one buffer in `O(bytes)`.

```nim
proc readAllInput(): string =
  var inputBuffer = newStringOfCap(readChunkBytes)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputBuffer.len
    inputBuffer.setLen(previousLen + bytesRead)
    copyMem(addr inputBuffer[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputBuffer
```

Using `readBuffer` avoids per-line syscall overhead and handles missing trailing newlines cleanly.

Hand integer scanner: parses signed integers from `inputData` in `O(digits)` per token.

```nim
proc readNextInt(inputData: string; scanPos: var int; value: var int64): bool =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= dataLength:
    return false
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var parsed: int64 = 0
  while scanPos < dataLength:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    parsed = parsed * 10 + int64(digit)
    inc scanPos
  if isNegative:
    value = -parsed
  else:
    value = parsed
  result = true
```

Checking `inputData[scanPos] == '-'` captures the `-1` end marker while skipping spaces, tabs, and `\r`.

Compensated sum and formatter: tracks low-order rounding bits and emits fixed two-decimal output in `O(1)`.

```nim
proc addCompensated(totalSum: var float64; totalComp: var float64; termValue: float64) {.inline.} =
  let nextSum = totalSum + termValue
  if totalSum >= termValue:
    totalComp += (totalSum - nextSum) + termValue
  else:
    totalComp += (termValue - nextSum) + totalSum
  totalSum = nextSum

proc appendCentiseconds(outputBuffer: var string; totalCents: int64) {.inline.} =
  let wholeSeconds = totalCents div 100
  let fracCents = totalCents mod 100
  outputBuffer.add($wholeSeconds)
  outputBuffer.add('.')
  if fracCents < 10:
    outputBuffer.add('0')
  outputBuffer.add($fracCents)
  outputBuffer.add('\n')
```

All added terms are non-negative, so `totalSum >= termValue` selects the larger magnitude without calling `abs`.

Forward sweep: reads all `N` checkpoints and clamps `upperSpeedSq` from the left in `O(N)`.

```nim
    for idx in 1 .. checkpointCount:
      discard readNextInt(inputData, scanPos, cpPosRaw)
      discard readNextInt(inputData, scanPos, cpMinRaw)
      discard readNextInt(inputData, scanPos, cpMaxRaw)
      positions[idx] = int32(cpPosRaw)
      let lowSq = cpMinRaw * cpMinRaw
      let highSq = cpMaxRaw * cpMaxRaw
      minSpeedSq[idx] = int32(lowSq)
      let segDist = cpPosRaw - prevPos
      let accelLimit = prevUpper + 2'i64 * maxAccel * segDist
      let clampedUpper = if highSq < accelLimit: highSq else: accelLimit
      upperSpeedSq[idx] = int32(clampedUpper)
      if clampedUpper < lowSq:
        feasible = false
      prevPos = cpPosRaw
      prevUpper = clampedUpper
```

Setting `feasible = false` without breaking finishes reading the remaining lines of the current test case.

Backward sweep: clamps `upperSpeedSq` from the right in `O(N)`.

```nim
    if feasible:
      var nextPos = int64(positions[checkpointCount])
      var nextUpper = int64(upperSpeedSq[checkpointCount])
      for idx in countdown(checkpointCount - 1, 1):
        let curPos = int64(positions[idx])
        let segDist = nextPos - curPos
        let decelLimit = nextUpper + 2'i64 * maxDecel * segDist
        var curUpper = int64(upperSpeedSq[idx])
        if decelLimit < curUpper:
          curUpper = decelLimit
          upperSpeedSq[idx] = int32(curUpper)
        if curUpper < int64(minSpeedSq[idx]):
          feasible = false
          break
        nextPos = curPos
        nextUpper = curUpper
```

The index stops at `1` because checkpoint `0` always stays fixed at speed `0`.

Time integration: sums every segment in centiseconds with cancellation-free formulas in `O(N)`.

```nim
      for idx in 1 .. checkpointCount:
        let nextPos = int64(positions[idx])
        let nextSq = int64(upperSpeedSq[idx])
        let nextSpeed = sqrtTable[int(nextSq)]
        let segDist = nextPos - curPos
        let peakNumerator = doubleAccelDecel * segDist + maxDecel * curSq + maxAccel * nextSq
        let peakSpeed = sqrt(float64(peakNumerator) / sumAccelDecelFloat)
        let accelNumerator = doubleDecel * segDist + nextSq - curSq
        let decelNumerator = doubleAccel * segDist + curSq - nextSq
        let accelCents = (centsPerSecond * float64(accelNumerator)) / (sumAccelDecelFloat * (peakSpeed + curSpeed))
        let decelCents = (centsPerSecond * float64(decelNumerator)) / (sumAccelDecelFloat * (peakSpeed + nextSpeed))
        addCompensated(totalCents, totalComp, accelCents)
        addCompensated(totalCents, totalComp, decelCents)
        curPos = nextPos
        curSq = nextSq
        curSpeed = nextSpeed

      let lastDist = routeLen - curPos
      let finalSpeedSq = curSq + doubleAccel * lastDist
      let finalSpeed = sqrt(float64(finalSpeedSq))
      let lastCents = (doubleCentsPerSecond * float64(lastDist)) / (finalSpeed + curSpeed)
      addCompensated(totalCents, totalComp, lastCents)

      let roundedCents = int64(floor(totalCents + totalComp + 0.5 + roundTieBias))
      appendCentiseconds(outputBuffer, roundedCents)
```

`peakSpeed` stays at least `1.0` on every checkpoint segment, so neither denominator hits zero.

## Complexity

Three linear passes solve each test case with reused flat arrays.

This table breaks down the time and space cost per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Precompute `sqrtTable` | `O(W_max^2)` once | `O(W_max^2)` |
| Bulk input scan | `O(input bytes)` | `O(input bytes)` |
| Forward sweep per case | `O(N)` | `O(max N)` reused |
| Backward sweep per case | `O(N)` | `O(1)` extra |
| Segment time sum per case | `O(N)` | `O(1)` extra |
| Buffered output | `O(output bytes)` | `O(flushBlockBytes)` |
| **Total** | **`O(sum N + W_max^2)`** | **`O(input bytes + max N + W_max^2)`** |

Computing the pairwise envelope directly across all checkpoint pairs would take `O(N^2)` time per case and fail on `N = 10^5`.

Two integer sweeps and one compensated floating-point pass finish each route in linear time.
