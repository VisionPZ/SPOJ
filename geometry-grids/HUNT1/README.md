# HUNT1 — Dwarven Sniper's Hunting (SPOJ)

<https://www.spoj.com/problems/HUNT1/>

## Problem

A target starts at `(X1, Y1)` and moves at constant velocity `(Lx, Ly)`. A shooter starts at `(X2, Y2)`, moves freely at speed up to `vD`, and fires one bullet of speed `vB` and maximum range `L`. Find the longest possible bullet flight distance `S` and, under that distance, the shortest total time `T` from start until the hit.

Each input line holds nine real numbers: `X1`, `Y1`, `X2`, `Y2`, `Lx`, `Ly`, `vD`, `vB`, and `L`. A line of nine zeros ends the input. Print `S` and `T` on one line, separated by one space, each rounded to three decimal places.

The bounds from the statement:

| Item | Bound |
|---|---|
| Coordinates and velocity | `-10000 <= X1, Y1, X2, Y2, Lx, Ly <= 10000` |
| Speeds and range | `0 <= vD, vB, L <= 100000` |
| Speed ordering | `Lx^2 + Ly^2 < vD^2 < vB^2` |
| Starting positions | `(X1, Y1) != (X2, Y2)` |
| Total hunting time | `T <= 1e9` seconds |
| Judge limit | `0.100 s`, `1536 MB`, `50000 B` source |

The strict speed ordering guarantees the shooter can always reach maximum bullet range `L`.

The sample input:

```
-1 0 0 10 1 0 2 10 10
0 0 0 5 0 1 2 6 6
0 0 0 0 0 0 0 0 0
```

The sample output:

```
10.000 1.000
6.000 3.000
```

## Idea

Think of a runner trying to touch a moving hula hoop of fixed radius `L` around the target. Because the shooter outruns the target, the maximum bullet distance `S` is always the full range `L`.

The bullet flies for fixed time `L / vB`. Minimizing total time `T` finds the earliest wait `t` placing the shooter within `vD * t` of the hit-point circle.

We solve that boundary directly as one closed-form quadratic equation in `O(1)` time per case. A naive search tries many candidate distances `S` and simulates steps over time, which wastes work and loses precision near `T = 1e9`. Direct geometry solves every case in constant time with a single square root.

## Why It Works

Four geometric facts reduce the whole problem to one scalar equation.

1. At wait time `t`, the bullet flies for `flightTime = L / vB`, so the hit occurs at `H(t) = (X1, Y1) + (Lx, Ly) * (t + flightTime)`.
2. The shooter can stand anywhere inside the disk of radius `vD * t` around `(X2, Y2)` when firing. That disk meets the circle of radius `L` around `H(t)` if and only if `| |H(t) - (X2, Y2)| - L | <= vD * t`.
3. Target speed is strictly below `vD`. By the triangle inequality, both `|H(t) - (X2, Y2)| - L - vD * t` and `L - |H(t) - (X2, Y2)| - vD * t` strictly decrease with `t`. Thus `S = L` is always reachable at a unique root.
4. Let `rel = (X1 - X2, Y1 - Y2) + (Lx, Ly) * flightTime` and `distToHit = |rel|`. Only one inequality can fail at `t = 0`. Solve `|rel + V*t| = L + vD*t` when `distToHit > L`, `|rel + V*t| = L - vD*t` when `distToHit < L`, or wait `0`.

The main terms used by the solver:

| Term | Meaning |
|---|---|
| `flightTime` | fixed bullet flight time `maxRange / bulletSpeed` |
| `relX`, `relY` | vector from shooter start to hit point when `waitTime = 0` |
| `distToHit` | Euclidean length of `(relX, relY)` |
| `speedGapSq` | `(sniperSpeed - lycanSpeed) * (sniperSpeed + lycanSpeed)` |
| `halfLinear` | halved linear coefficient of the quadratic equation |
| `distGapSq` | factored gap `(distToHit - maxRange) * (distToHit + maxRange)` |
| `maxWait` | upper bound `maxRange / sniperSpeed` for the inside-circle branch |

Factored differences and rationalized roots stop floating-point cancellation when `sniperSpeed` approaches `lycanSpeed` or when `distToHit` approaches `maxRange`.

When `distToHit < maxRange`, the direct quadratic loses precision if the target sits near `rel + V * maxWait = 0`. Switching to backward time `backTime = maxWait - waitTime` keeps the discriminant a sum of two non-negative squares. The code also uses 80-bit `long double` (`Real`) for extra mantissa digits near `T = 1e9`.

A script-traced worked example for both samples and exact tangency:

```
Sample 1: ft=1.000 rel=(0.000, -10.000) dist=10.000 L=10.000 p=3.000 dot=0.000
  branch: dist == L -> wait=0.000 total=1.000
Sample 2: ft=1.000 rel=(0.000, -4.000) dist=4.000 L=6.000 p=3.000 dot=-4.000
  branch: dist < L (from L/vD) -> maxWait=3.000 shift=(0.000, -1.000) back=1.000 wait=2.000 total=3.000
Tangency: ft=1.000 rel=(0.000, -5.000) dist=5.000 L=10.000 p=3.000 dot=-5.000
  branch: dist < L (from L/vD) -> maxWait=5.000 shift=(0.000, 0.000) back=0.000 wait=5.000 total=6.000
```

In Sample 2, the shooter retreats for `2.000` seconds. The bullet then covers the full `6.000` meters in `1.000` second.

## Code

**Extended-precision type.** The solver maps `Real` to C `long double` for 80-bit precision on Linux x86-64.

```nim
type
  CFile {.importc: "FILE", header: "<stdio.h>".} = object
  Real {.importc: "long double", nodecl.} = object
```

Inline operator wrappers emit direct C arithmetic on `long double` without rounding through 64-bit `double`. That avoids silent ABI mismatch with `strtold`, `sqrtl`, `hypotl`, and `%.3Lf`. Every operation runs in constant time.

**Stable positive root.** This helper solves `quadCoeff * x^2 + 2 * halfLinear * x - negConst = 0` for `x >= 0`.

```nim
proc solvePositiveRoot(quadCoeff, halfLinear, negConst: Real): Real {.inline.} =
  let zeroVal = toReal(0.0)
  let rootTerm = cSqrtL(halfLinear * halfLinear + quadCoeff * negConst)
  if halfLinear <= zeroVal:
    result = (-halfLinear + rootTerm) / quadCoeff
  else:
    result = negConst / (halfLinear + rootTerm)
```

Both `quadCoeff` and `negConst` are non-negative, so the sum inside `cSqrtL` never cancels. Branching on the sign of `halfLinear` prevents subtracting nearly equal numbers. This block takes `O(1)` time.

**Closed-form wait time.** This procedure handles all three geometric cases relative to `maxRange`.

```nim
  if maxRange < distToHit:
    let halfLinear = sniperSpeed * maxRange - dotRelVel
    let distGapSq = (distToHit - maxRange) * (distToHit + maxRange)
    waitTime = solvePositiveRoot(speedGapSq, halfLinear, distGapSq)
  elif distToHit < maxRange:
    let halfLinear = sniperSpeed * maxRange + dotRelVel
    let distGapSq = (maxRange - distToHit) * (maxRange + distToHit)
    let linearSq = halfLinear * halfLinear
    let quadProduct = speedGapSq * distGapSq
    if quadProduct * twoVal <= linearSq:
      let rootTerm = cSqrtL(linearSq - quadProduct)
      waitTime = distGapSq / (halfLinear + rootTerm)
    else:
      let maxWait = maxRange / sniperSpeed
      let shiftX = relX + velX * maxWait
      let shiftY = relY + velY * maxWait
      let shiftSq = shiftX * shiftX + shiftY * shiftY
      var backTime = zeroVal
      if zeroVal < shiftSq:
        let shiftDot = shiftX * velX + shiftY * velY
        backTime = solvePositiveRoot(speedGapSq, shiftDot, shiftSq)
      waitTime = maxWait - backTime
      if waitTime < zeroVal:
        waitTime = zeroVal
  result = waitTime + flightTime
  if result < zeroVal:
    result = zeroVal
```

When `distToHit == maxRange`, `waitTime` stays zero. Inside the circle, the `quadProduct * twoVal <= linearSq` guard selects the direct formula near `t = 0` and switches to `maxWait - backTime` near tangency. The final clamp removes negative zero before formatting.

**Bulk input and buffered output.** The program reads stdin once into a null-terminated buffer and writes output in 256 KiB blocks.

```nim
proc readAllInput(): string =
  result = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if result.len - totalBytes < readChunkBytes:
      result.setLen(result.len * 2)
    let availBytes = uint(result.len - totalBytes)
    let gotBytes = int(cFread(addr result[totalBytes], 1'u, availBytes, cStdin))
    if gotBytes == 0:
      break
    totalBytes += gotBytes
  result.setLen(totalBytes + 1)
  result[totalBytes] = '\0'
```

Appending one `'\0'` lets `strtold` parse tokens directly from the buffer with zero heap allocation per number. The writer flushes whenever `writePos` reaches `flushBlockBytes` (`1 shl 18`) and once more after the loop. Each byte of input and output is visited once.

## Complexity

Let `K` be the number of test cases and `B` be the total input size in bytes.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(B)` one bulk read pass | `O(B)` buffer |
| Parsing and solving | `O(B + K)` with `O(1)` math per case | `O(1)` working state |
| Output | `O(K)` buffered block writes | `O(1)` 256 KiB buffer |

Input reading and writing dominate runtime because every case uses constant arithmetic.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(B + K)` |
| Space | `O(B)` |

A naive search over candidate flight distances and times repeats many evaluations per case, while the closed-form root solves each case once.
