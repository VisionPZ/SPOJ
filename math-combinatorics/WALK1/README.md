# WALK1 — Štef and Barica (SPOJ)

https://www.spoj.com/problems/WALK1/

## Problem

You start at `(0, 0)` on an infinite integer grid and take exactly `N` unit steps.
Each step moves north, south, east, or west by one unit.
Count how many distinct routes end at `(X, Y)` after `N` steps, modulo `500000003`.

The first input line holds an integer `N`.
The second input line holds two space-separated integers `X` and `Y`.
Print one integer: the route count modulo `500000003`, or `0` if `(X, Y)` is unreachable.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Steps `N` | `1` to `1000000` |
| Coordinates `X`, `Y` | `-N` to `N` |
| Modulus | `500000003` (prime) |
| Time limit | `1000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Sample inputs and outputs follow verbatim from the statement.

Sample input 1:

```
3
2 1
```

Sample output 1:

```
3
```

Sample input 2:

```
2
0 0
```

Sample output 2:

```
4
```

The second sample returns `4` because each step can go north, south, east, or west, and return immediately.

## Idea

Turning the grid 45 degrees is like watching one diagonal walk as two separate coin-flip walks.
Define `u = x + y` and `v = x - y`.
Every single grid step changes both `u` and `v` by `+1` or `-1` independently.

The total route count is the product of two binomial coefficients (ways to choose `+1` steps out of `N`).
One loop up to `N` collects the needed factorials modulo `500000003` in constant space.
A naive 2D grid table visits `O(N^2)` cells and exceeds both time and memory limits for `N = 1000000`.

This rotated view turns a 2D walk count into one linear pass over factorials.

## Why It Works

1. The four unit moves map to all four sign pairs `(du, dv)`.
   East gives `(+1, +1)`, west `(-1, -1)`, north `(+1, -1)`, and south `(-1, +1)`.
2. Because all four sign pairs occur once each, the `u`-sequence and `v`-sequence choose signs independently across all `N` steps.
3. Let `p` be the `+1` count in a 1D walk of `N` steps ending at `d`.
   Then `N - p` steps move by `-1`, giving `p - (N - p) = d` and `p = (N + d) / 2`.
4. A route exists only when `|u| <= N`, `|v| <= N`, and `N + |u|` is even.
   Because `u - v = 2Y` is even, `N + u` and `N + v` share the same parity.
5. The count of routes is `C(N, plusSteps) * C(N, minusSteps) mod 500000003`.
   Here `plusSteps = (N + u) / 2` and `minusSteps = (N + v) / 2`.
6. Since `N <= 1000000 < 500000003` and `500000003` is prime, every factorial up to `N!` is nonzero modulo `500000003`.
   Fermat's little theorem computes the modular inverse of the denominator product using binary exponentiation.
7. The maximum intermediate product is `500000002 * 500000002`, which is about `2.5 * 10^17` and fits inside signed 64-bit integers.

This table defines every term in the route formula.

| Term | Meaning |
| --- | --- |
| `stepCount` | Total number of moves `N` |
| `diagSum` | Rotated coordinate `u = targetX + targetY` |
| `diagDiff` | Rotated coordinate `v = targetX - targetY` |
| `plusSteps` | Count of `+1` moves along `u`, equal to `(N + u) / 2` |
| `minusSteps` | Count of `+1` moves along `v`, equal to `(N + v) / 2` |
| `plusRest` | Count of `-1` moves along `u`, equal to `N - plusSteps` |
| `minusRest` | Count of `-1` moves along `v`, equal to `N - minusSteps` |
| `routeModulus` | Prime modulus `500000003` |

Every valid route pairs one valid `u`-sign sequence with one valid `v`-sign sequence.

This table traces the two samples and one extra example.

| Input `(N, X, Y)` | `(u, v)` | `plusSteps` (`plusRest`) | `minusSteps` (`minusRest`) | `C(N, plusSteps)` | `C(N, minusSteps)` | Answer |
| --- | --- | --- | --- | --- | --- | --- |
| `(3, 2, 1)` | `(3, 1)` | `3` (`0`) | `2` (`1`) | `1` | `3` | `3` |
| `(2, 0, 0)` | `(0, 0)` | `1` (`1`) | `1` (`1`) | `2` | `2` | `4` |
| `(4, 2, 0)` | `(2, 2)` | `3` (`1`) | `3` (`1`) | `4` | `4` | `16` |

Each row multiplies the two binomial counts to match the total lattice walks.

## Code

Bulk-buffered integer reader supporting signs, tabs, blank lines, and missing final newlines:

```nim
proc readNextInt(inputBuffer: string; scanPos: var int): int64 =
  let bufferLength = inputBuffer.len
  while scanPos < bufferLength and ord(inputBuffer[scanPos]) <= 32:
    inc scanPos
  var isNegative = false
  if scanPos < bufferLength and inputBuffer[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif scanPos < bufferLength and inputBuffer[scanPos] == '+':
    inc scanPos
  var parsedValue = 0'i64
  while scanPos < bufferLength:
    let digitCode = int(inputBuffer[scanPos]) - firstDigitValue
    if digitCode < 0 or digitCode > 9:
      break
    parsedValue = parsedValue * 10'i64 + int64(digitCode)
    inc scanPos
  if isNegative:
    return -parsedValue
  parsedValue
```

It skips ASCII control characters and spaces, reads an optional sign, and stops at the first non-digit.
The pass costs time linear in the input length.

Binary exponentiation computing modular inverses modulo `500000003`:

```nim
proc modPow(baseValue, exponentValue: int64): int64 =
  var
    acc = 1'i64
    factor = baseValue mod routeModulus
    remExp = exponentValue
  while remExp > 0'i64:
    if (remExp and 1'i64) != 0'i64:
      acc = (acc * factor) mod routeModulus
    factor = (factor * factor) mod routeModulus
    remExp = remExp shr 1
  acc
```

The loop runs `log2(routeModulus)` iterations, taking at most 29 steps.
Every multiplication stays below `routeModulus^2`, avoiding 64-bit overflow.

Single-pass factorial computation of the rotated binomial product:

```nim
proc countWalks(stepCount, targetX, targetY: int64): int64 =
  let
    diagSum = targetX + targetY
    diagDiff = targetX - targetY
    absDiagSum = if diagSum < 0'i64: -diagSum else: diagSum
    absDiagDiff = if diagDiff < 0'i64: -diagDiff else: diagDiff
  if absDiagSum > stepCount or absDiagDiff > stepCount:
    return 0'i64
  if ((stepCount + absDiagSum) and 1'i64) != 0'i64:
    return 0'i64
  let
    plusSteps = (stepCount + diagSum) div 2'i64
    plusRest = stepCount - plusSteps
    minusSteps = (stepCount + diagDiff) div 2'i64
    minusRest = stepCount - minusSteps
  var
    factorialAcc = 1'i64
    factPlus = 1'i64
    factPlusRest = 1'i64
    factMinus = 1'i64
    factMinusRest = 1'i64
  for stepIndex in 1'i64 .. stepCount:
    factorialAcc = (factorialAcc * stepIndex) mod routeModulus
    if stepIndex == plusSteps:
      factPlus = factorialAcc
    if stepIndex == plusRest:
      factPlusRest = factorialAcc
    if stepIndex == minusSteps:
      factMinus = factorialAcc
    if stepIndex == minusRest:
      factMinusRest = factorialAcc
  let numerator = (factorialAcc * factorialAcc) mod routeModulus
  var denominator = (factPlus * factPlusRest) mod routeModulus
  denominator = (denominator * factMinus) mod routeModulus
  denominator = (denominator * factMinusRest) mod routeModulus
  (numerator * modPow(denominator, routeModulus - 2'i64)) mod routeModulus
```

Using separate `if` checks captures matching indices correctly when `plusSteps` equals `minusSteps` or `plusRest`.
Initializing the four saved values to `1'i64` handles `0!` without special cases.
The loop runs `stepCount` times in constant memory.

## Complexity

This table summarizes time and space cost for each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input and parse three integers | `O(1)` | `O(1)` |
| Check reachability and parity | `O(1)` | `O(1)` |
| Single factorial pass from `1` to `N` | `O(N)` | `O(1)` |
| Modular inverse via binary exponentiation | `O(log M)` | `O(1)` |
| Buffered output write | `O(1)` | `O(1)` |
| Total | `O(N + log M)` | `O(1)` |

Here `M = 500000003`.
The naive 2D dynamic programming method needs `O(N^3)` total transitions across an `O(N^2)` state space.
Rotating the axes cuts the solution to one linear loop and a handful of integer variables.
