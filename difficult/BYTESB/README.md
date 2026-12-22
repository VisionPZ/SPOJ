# BYTESB — DRIVE (SPOJ)

<https://www.spoj.com/problems/BYTESB/>

## Problem

A car crosses a chain of straight road segments with a fixed fuel budget and a speed cap. On each segment, fuel per kilometer grows linearly with speed and shifts with slope. Find the minimum total travel time in hours, or print `IMPOSSIBLE`.

Input starts with the test case count. Each case gives flat-road fuel rate `a`, slope factor `b`, speed limit `vmax`, fuel `f`, and segment count `r`. Next follow `r` pairs `(xi, yi)` giving horizontal run and height change in meters.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | `<= 100` |
| Flat rate `a`, slope factor `b` | `0.1 <= a, b <= 100` |
| Speed limit `vmax` | `10 <= vmax <= 200` km/h |
| Fuel `f` | `0 <= f <= 50` liters |
| Segments `r` | `1 <= r <= 10000` |
| Horizontal run `xi`, rise `yi` | `1 <= xi <= 1000`, `-1000 <= yi <= 1000` m |
| Output error | `<= 1e-6` relative or absolute |
| Judge limit | 100 ms, 50000 B source, 1536 MB |

Up to one million road segments can arrive in a single run under a 100 ms limit.

The sample case:

```
2
1.0 100.0 200.0 10
2
1000 0
1000 -1000
10.0 1.0 150 0.0
1
100.0 -100.0
```

```
0.1141421356
1.414213562
```

## Idea

Every fuel-burning segment shares the same best speed.

Think of pouring fuel into segments like raising water across connected buckets of different floor heights. A downhill segment gives free speed `freeSpeed = -b * slope / a` before burning any fuel. Raising speed on any fueled segment saves the exact same time per liter when all fueled segments match the same speed `optSpeed`.

Each segment therefore runs at `min(vmax, max(optSpeed, freeSpeed))`. Total fuel rises smoothly as a piecewise-linear curve (flat segments stitched at each `freeSpeed` corner).

Sorting all `freeSpeed` values or running 60 binary-search passes costs too much time under 100 ms. Randomized prune-and-search (picking a pivot speed and discarding half the segments each step) finds `optSpeed` in expected linear time.

With one pass of partitioning per narrowing step, the whole solver averages roughly two scans over the active segments.

## Why It Works

Four facts make this single target speed exact.

1. **Marginal time per liter.** On a fueled segment of length `d` and speed `v`, time changes by `-d / v^2` and fuel changes by `d * a`. Their ratio is `-1 / (a * v^2)`, so length and slope both cancel out.
2. **Free downhill speed.** Driving slower than `min(vmax, freeSpeed)` uses zero fuel while wasting time. Every downhill segment starts at `freeSpeed` and burns fuel only if `optSpeed > freeSpeed`.
3. **Feasibility check.** Flat and uphill segments always burn fuel at any positive speed. Using Kahan summation (error-compensated addition) for the minimum uphill fuel `minFuelLiters` catches impossible cases even across 10,000 segments.
4. **Exact linear end.** Scaling distances to meters delays dividing by `1000.0` until the end. Once zero active breakpoints remain inside `(lowSpeed, highSpeed)`, fuel is linear and solves directly in one division.

The core variables in the solver:

| Term | Meaning |
|---|---|
| `ratioSlopeToFlat` | `b / a`, converts slope directly to free speed |
| `targetFuelMeters` | `f * 1000 / a`, fuel budget scaled to meter-km/h units |
| `slopeAtZero` | total length in meters of flat and uphill segments |
| `fuelAtZeroMeters` | Kahan-summed minimum fuel needed for uphill segments |
| `fixedTimeMeters` | time contribution from segments capped above `optSpeed` |
| `timeDistMeters` | total length in meters of segments running at `optSpeed` |

Every discarded segment immediately adds its final time term to `fixedTimeMeters` or `timeDistMeters`.

A traced example from the sample input:

```
Sample #1 (a=1, b=100, vmax=200, f=10):
  seg 1: d=1.000000 km, s=0.00, freeSpeed=0.00 km/h
  seg 2: d=1.414214 km, s=-1.00, freeSpeed=100.00 km/h
  optSpeed=10.00 km/h => time = 1.0/10 + 1.414214/100 = 0.1141421356
Sample #2 (a=10, b=1, vmax=150, f=0):
  seg 1: d=0.141421 km, s=-1.00, freeSpeed=0.10 km/h
  optSpeed=0.10 km/h => time = 0.141421/0.1 = 1.4142135624
```

Both answers match the statement within `4e-10`.

## Code

**Streaming input and classification.** A 256 KB buffer feeds a decimal float scanner that skips leading zeros. It calls `strtod` only for exponents or long tokens. While reading, non-positive `freeSpeed` segments fold into `slopeAtZero` and `fuelAtZeroMeters`, while `freeSpeed >= maxSpeed` segments fold into `fixedTimeMeters`.

```nim
    let rawDist = cSqrt(horizDist * horizDist + heightDiff * heightDiff)
    totalDistMeters += rawDist
    if heightDiff >= 0.0:
      hasNonPosFreeSpeed = true
      slopeAtZero += rawDist
      if heightDiff > 0.0:
        let negFreeSpeed = (ratioSlopeToFlat * heightDiff) / horizDist
        let fuelTerm = rawDist * negFreeSpeed
        let adjusted = fuelTerm - fuelAtZeroComp
        let nextSum = fuelAtZeroMeters + adjusted
        fuelAtZeroComp = (nextSum - fuelAtZeroMeters) - adjusted
        fuelAtZeroMeters = nextSum
        fuelAtMaxMeters += rawDist * (maxSpeed + negFreeSpeed)
      else:
        fuelAtMaxMeters += rawDist * maxSpeed
    else:
      let freeSpeed = (ratioSlopeToFlat * (-heightDiff)) / horizDist
      if freeSpeed <= 0.0:
        hasNonPosFreeSpeed = true
        slopeAtZero += rawDist
        fuelAtMaxMeters += rawDist * maxSpeed
      elif freeSpeed >= maxSpeed:
        fixedTimeMeters += rawDist / maxSpeed
      else:
        fuelAtMaxMeters += rawDist * (maxSpeed - freeSpeed)
        segSlopeSpeed[activeCount] = freeSpeed
        segDistMeters[activeCount] = rawDist
        inc activeCount
```

Only segments with `0 < freeSpeed < maxSpeed` enter the active arrays `segSlopeSpeed` and `segDistMeters`. Checking `freeSpeed <= 0.0` also guards against underflow on tiny negative rises.

**Three-way prune-and-search.** The loop picks a random pivot `pivotSpeed` with a fast xorshift generator and partitions the active slice `[leftBound, rightBound)` into `<`, `==`, and `>` regions.

```nim
    while scanIdx <= gtIdx:
      let curVal = segSlopeSpeed[scanIdx]
      if curVal < pivotSpeed:
        swap(segSlopeSpeed[ltIdx], segSlopeSpeed[scanIdx])
        swap(segDistMeters[ltIdx], segDistMeters[scanIdx])
        inc ltIdx
        inc scanIdx
      elif curVal > pivotSpeed:
        swap(segSlopeSpeed[scanIdx], segSlopeSpeed[gtIdx])
        swap(segDistMeters[scanIdx], segDistMeters[gtIdx])
        dec gtIdx
      else:
        inc scanIdx
    var deltaFuel = 0.0
    var leftDistSum = 0.0
    for idx in leftBound ..< ltIdx:
      let distVal = segDistMeters[idx]
      leftDistSum += distVal
      deltaFuel += distVal * (pivotSpeed - segSlopeSpeed[idx])
    let fuelAtPivot = curFuelMeters + curSlope * (pivotSpeed - lowSpeed) + deltaFuel
    if fuelAtPivot <= targetFuelMeters:
      var eqDistSum = 0.0
      for idx in ltIdx .. gtIdx:
        eqDistSum += segDistMeters[idx]
      curFuelMeters = fuelAtPivot
      curSlope += leftDistSum + eqDistSum
      timeDistMeters += leftDistSum + eqDistSum
      lowSpeed = pivotSpeed
      leftBound = gtIdx + 1
    else:
      for idx in ltIdx ..< rightBound:
        fixedTimeMeters += segDistMeters[idx] / segSlopeSpeed[idx]
      highSpeed = pivotSpeed
      rightBound = ltIdx
```

Grouping equal values into `[ltIdx, gtIdx]` guarantees the active range shrinks strictly even when all segments share one slope. When `fuelAtPivot <= targetFuelMeters`, segments at or below `pivotSpeed` commit to `timeDistMeters`. Otherwise, segments at or above `pivotSpeed` commit their fixed free-speed times to `fixedTimeMeters`.

**Final exact solve and buffered output.** Once no active breakpoints remain, `optSpeed` solves in one division and writes through a reusable 256 KB output buffer.

```nim
  var optSpeed = highSpeed
  if curSlope > 0.0:
    optSpeed = lowSpeed + (targetFuelMeters - curFuelMeters) / curSlope
    if optSpeed < lowSpeed:
      optSpeed = lowSpeed
    if optSpeed > highSpeed:
      optSpeed = highSpeed
  if optSpeed <= 0.0:
    appendImpossible()
    return
  let totalHours = (fixedTimeMeters + timeDistMeters / optSpeed) / 1000.0
  if not (totalHours <= 24.0 + 1e-6):
    appendImpossible()
    return
  appendAnswer(totalHours)
```

Checking `not (totalHours <= 24.0 + 1e-6)` also enforces the 24-hour guarantee against rounded fuel boundaries, `NaN`, and `Inf`. Every output line formats with `%.10f` via `snprintf`, matching the required accuracy by more than four orders of magnitude.

## Complexity

Each phase operates linearly in the number of segments per case.

| Phase | Time | Space |
|---|---|---|
| Input scan and classification | `O(r)` | 256 KB buffer |
| Three-way prune-and-search | `O(r)` expected | `O(r)` static arrays |
| Final solve and output | `O(1)` | 256 KB buffer |

Reusing fixed global arrays avoids heap allocation across all 100 test cases.

Overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(r)` expected |
| Space | `O(r)` |

Avoiding sorting and repeated binary-search passes keeps one million decimal segments well inside the tight 100 ms judge limit.
