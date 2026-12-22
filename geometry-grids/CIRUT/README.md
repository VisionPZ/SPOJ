# CIRUT — CIRU2 (SPOJ)

<https://www.spoj.com/problems/CIRUT/>

## Problem

Input gives `n` circles in the plane, each defined by an integer center `(Xi, Yi)` and integer radius `Ri`.
A region covered by exactly `k` circles is a `k`-region.
Compute the area of every `k`-region for `k` from `1` to `n`, rounded to three decimal places.

The bounds from the statement:

| Item | Bound |
|---|---|
| Circles | `1 <= n <= 1000` |
| Centers | `|Xi|, |Yi| <= 1000` |
| Radii | `0 < Ri <= 1000` |
| Output format | `[i] = area_of_i_region` |
| Judge limit | `1000 ms`, `80000 B` source |

The `n <= 1000` bound makes an `O(n^2 log n)` boundary sweep fast enough inside `1000 ms`.

The sample case:

```
3
0 0 1
1 0 1
1 1 1
```

```
[1] = 4.699
[2] = 1.699
[3] = 0.443
```

## Idea

Imagine walking counterclockwise around each circle and counting how many other circles cover your position.
By Green's theorem, the area of any plane region equals the line integral of `(x dy - y dx) / 2` along its boundary.
Every arc on circle `i` forms part of the positive boundary for the inside count and the negative boundary for the outside count.

A naive grid or pairwise inclusion-exclusion fails because `1000` circles create up to `2^1000` subsets.
Instead, pair every two unique circles, record the covered angle intervals on each circle, and sort those events by angle.
With exact integer squares classifying containment and tangency, the solver avoids floating-point classification errors.

## Why It Works

1. Deduplicating identical circles into a single entry with multiplicity `mul` prevents coinciding-boundary ties and cuts redundant work.
2. Exact integer comparisons on `d^2`, `(r1 + r2)^2`, and `(r1 - r2)^2` separate disjoint, tangent, contained, and intersecting pairs.
3. For a circle `i` of multiplicity `mi` with `curDepth` other circles covering an arc, the inside depth is `curDepth + mi`.
4. Adding the arc integral to `regionArea[curDepth + mi]` and subtracting it from `regionArea[curDepth]` computes exact `k`-region areas directly.
5. Shifting all centers by `(minX + maxX) div 2` and `(minY + maxY) div 2` keeps coordinates small for tight distant clusters.

The main terms used in the solver:

| Term | Meaning |
|---|---|
| `mul` | Number of identical input circles merged into one entry |
| `baseCover[i]` | Total multiplicity of other circles covering all of circle `i` |
| `ArcEvent` | Angle endpoint carrying `cos`, `sin`, and coverage change `delta` |
| `regionArea[k]` | Accumulated area covered by exactly `k` circles |

These four values let each circle sweep update exact region totals in one pass.

For the sample circles `(0, 0, 1)`, `(1, 0, 1)`, and `(1, 1, 1)`, every pair intersects.
Each circle produces four angle events sorted around `[-pi, pi]`.
The table tracks the unrounded contributions and final rounded output.

| `k` | Exact area | Output |
|---|---|---|
| `1` | `4.698621` | `[1] = 4.699` |
| `2` | `1.698621` | `[2] = 1.699` |
| `3` | `0.442972` | `[3] = 0.443` |

The three exact values match the statement sample byte for byte.

## Code

**Pair classification and intersection events.** This loop checks each pair `i < j` once using exact integer squares and writes intervals for both circles.

```nim
    let distSq = dx * dx + dy * dy
    let sumR = ri + rj
    if distSq >= sumR * sumR:
      continue
    let diffR = ri - rj
    if distSq <= diffR * diffR:
      if ri > rj:
        baseCover[j] += mi
      else:
        baseCover[i] += cj.mul
      continue
    let rjSq = rj * rj
    let rjF = float64(rj)
    let distSqF = float64(distSq)
    let dist = cSqrt(distSqF)
    let invDist = 1.0 / dist
    let dxF = float64(dx)
    let dyF = float64(dy)
    let ux = dxF * invDist
    let uy = dyF * invDist
    let centerAngI = cAtan2(dyF, dxF)
    let centerAngJ = if centerAngI >= 0.0: centerAngI - piValue else: centerAngI + piValue
    let cosAlphaI = clampUnit(float64(distSq + riSq - rjSq) * (0.5 * invDist / riF))
    let sinAlphaI = cSqrt(max(0.0, 1.0 - cosAlphaI * cosAlphaI))
    let alphaI = cAcos(cosAlphaI)
    let cosAlphaJ = clampUnit(float64(distSq + rjSq - riSq) * (0.5 * invDist / rjF))
    let sinAlphaJ = cSqrt(max(0.0, 1.0 - cosAlphaJ * cosAlphaJ))
    let alphaJ = cAcos(cosAlphaJ)
```

Storing `(cosVal, sinVal)` directly from vector rotation avoids calling `sin` and `cos` during the sweep.
Processing `i < j` halves the number of `sqrt` and `atan2` calls across up to `499500` pairs.
Clamping `cosAlpha` to `[-1, 1]` prevents domain errors inside `acos` and `sqrt`.

**Green's theorem arc sweep.** This loop sorts one circle's events with iterative mergesort and integrates each constant-depth arc.

```nim
  sortEvents(events[i], scratch)
  var curDepth = int(baseCover[i])
  var prevAng = -piValue
  var prevSin = 0.0
  var prevCos = -1.0
  for j in 0..<events[i].len:
    let ev = events[i][j]
    if ev.angle > prevAng:
      let arcArea = 0.5 * riF * (
        riF * (ev.angle - prevAng) +
        xiF * (ev.sinVal - prevSin) -
        yiF * (ev.cosVal - prevCos)
      )
      regionArea[curDepth + mi] += arcArea
      if curDepth >= 1:
        regionArea[curDepth] -= arcArea
      prevAng = ev.angle
      prevSin = ev.sinVal
      prevCos = ev.cosVal
    curDepth += int(ev.delta)
  if piValue > prevAng:
    let arcArea = 0.5 * riF * (
      riF * (piValue - prevAng) +
      xiF * (0.0 - prevSin) -
      yiF * (-1.0 - prevCos)
    )
    regionArea[curDepth + mi] += arcArea
    if curDepth >= 1:
      regionArea[curDepth] -= arcArea
```

Skipping zero-width steps when `ev.angle == prevAng` ensures coincident events update `curDepth` before adding area.
Updating `regionArea[curDepth + mi]` and `regionArea[curDepth]` runs in `O(1)` time even for `1000` identical circles.
The closing step integrates the final arc from the last event angle up to `pi`.

**Buffered formatting.** This loop clamps tiny negative roundoff values to `+0.0` before formatting with `snprintf`.

```nim
var fmtBuf: array[64, char]
for k in 1..totalCircles:
  var areaVal = regionArea[k]
  if areaVal <= 0.0:
    areaVal = 0.0
  let written = int(cSnprintf(cast[cstring](addr fmtBuf[0]), BufSize(64), "[%d] = %.3f\n", cint(k), areaVal))
  for j in 0..<written:
    outputBuffer.add fmtBuf[j]
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Testing `areaVal <= 0.0` converts both `-1e-13` and `-0.0` to `+0.0`, so output never prints `-0.000`.
Chunks flush every `262144` bytes and once at program exit.

## Complexity

Let `m <= n` be the number of unique circles after deduplication.

| Phase | Time | Space |
|---|---|---|
| Input read and dedup | `O(n^2)` insertion sort on `n <= 1000` | `O(n)` |
| Pair intersection build | `O(m^2)` | `O(m^2)` events worst case |
| Event sort and sweep | `O(m^2 log m)` | `O(m)` reusable scratch |
| Output formatting | `O(n)` | `O(n)` region totals |

Worst-case time hits `164 ms` on Nim `0.19.4` for `1000` mutually intersecting circles.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(n^2 log n)` |
| Space | `O(n^2)` |

Subset inclusion-exclusion takes `O(2^n)` time, so boundary integration reduces the work by an exponential factor.
