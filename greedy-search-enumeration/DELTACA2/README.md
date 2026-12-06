# DELTACA2 — Delta catheti II (Hard) (SPOJ)

<https://www.spoj.com/problems/DELTACA2/>

## Problem

Find the nth right triangle whose legs differ by d, with d supplied in prime-factored form. Output the three sides modulo m.

Input starts with T. Each case uses two lines: n, d, m, then L followed by L pairs (p, e) whose product equals d. Print three reduced sides per case in the order a, b, c.

| item | bound |
|---|---|
| test count T | 1 to 9999 |
| term index n | 1 to 999999999999999999 |
| leg difference d | 1 to 99999999999999 |
| modulus m | 2 to 999999999 |
| judge limit | 10000 ms, 1536 MB |

The huge index rules out iteration, and the given factors remove trial division.

Sample input:

```
3
1 1 235813
0
3 21 1000
2 3 1 7 1
9 119 11
2 7 1 17 1
```

Sample output:

```
3 4 5
63 84 105
5 3 1
```

## Idea

Turn the leg gap into a Pell equation, like replacing a moving target with a fixed one. Put X equal to twice the small leg plus d, and Y equal to the hypotenuse. Then X squared minus twice Y squared equals minus d squared. The supplied factors of d build every solution family, and a shared recurrence plus one matrix power lands on term n.

## Why It Works

1. For a right triangle with legs a and a + d, set X = 2a + d and Y = c.
2. The Pythagorean equation becomes X squared minus two times Y squared equals minus d squared.
3. Multiplying a solution by 3 + 2 times the square root of two keeps the norm and enlarges both coordinates.
4. Inert primes and the prime two contribute only an overall integer scale S, leaving d_split as the product of split primes (p ≡ 1 or 7 mod 8).
5. Each split prime p is factored as x^2 - 2y^2 = p in O(log p) via Tonelli-Shanks and the Euclidean algorithm, and reducing every intermediate product keeps all coordinates inside signed 64-bit integers.
6. Every fundamental orbit representative lies in the disjoint fundamental interval d_split < X <= 7 d_split, and every subsequent step strictly exceeds 7 d_split while preserving order across orbits.
7. Sorting the F fundamental representatives once gives the exact order for every block of F terms, so the nth term is orbit (n - 1) mod F advanced (n - 1) div F steps by one 2x2 matrix power modulo 2m.

| term | meaning |
|---|---|
| `differenceValue` | leg gap d in the current case |
| `splitProduct` | product of split primes dividing d |
| `inertScale` | product of inert primes and powers of two modulo 2m |
| `primeRepresentation` | O(log p) solver for x^2 - 2y^2 = p |
| `advancePair` | 2x2 matrix power of [[3, 4], [2, 3]] modulo 2m |

For d equal to 119 the factors are 7 and 17, giving nine families.

```
first nine hypotenuses: 145 175 185 221 289 349 371 461 595
family count F = 9
index 9 -> quotient 0, remainder 8 -> (X, Y) = (833, 595) -> (357, 476, 595)
```

The ninth hypotenuse is 595, which gives the sample triangle 357 476 595.

## Code

**Prime splitting and 64-bit reduction.** Each split prime is represented in O(log p), and products stay reduced in signed 64-bit arithmetic.

```nim
proc primeRepresentation(p: int64): Pair64 =
  let r = sqrtTwoMod(p)
  var u0 = p
  var v0: int64 = 0
  var u1 = r
  var v1: int64 = 1
  while u1 > 0:
    let val = u1 * u1 - 2 * v1 * v1
    if val == p:
      return reducePair(Pair64(x: abs(u1), y: abs(v1)))
    if val == -p:
      let ax = abs(u1)
      let ay = abs(v1)
      return reducePair(Pair64(x: ax + 2 * ay, y: ax + ay))
    let q = u0 div u1
    let nu = u0 - q * u1
    let nv = v0 - q * v1
    u0 = u1
    v0 = v1
    u1 = nu
    v1 = nv
  return Pair64(x: 0, y: 0)

proc mulReduced(a, b: Pair64): Pair64 {.inline.} =
  return reducePair(Pair64(x: a.x * b.x + 2 * a.y * b.y, y: a.x * b.y + a.y * b.x))
```

Reducing after every multiplication keeps intermediate coordinates bounded by O(d_split), avoiding big integers and floating point.

**Matrix advance.** One 2x2 matrix power advances a fundamental pair (X_r, Y_r) by q steps modulo 2m.

```nim
proc advancePair(x0, y0, steps, modVal: uint64): tuple[x, y: uint64] {.inline.} =
  var a00 = 1'u64 mod modVal
  var a01 = 0'u64
  var a10 = 0'u64
  var a11 = 1'u64 mod modVal
  var b00 = 3'u64 mod modVal
  var b01 = 4'u64 mod modVal
  var b10 = 2'u64 mod modVal
  var b11 = 3'u64 mod modVal
  var e = steps
  while e > 0'u64:
    if (e and 1'u64) != 0'u64:
      let c00 = (a00 * b00 + a01 * b10) mod modVal
      let c01 = (a00 * b01 + a01 * b11) mod modVal
      let c10 = (a10 * b00 + a11 * b10) mod modVal
      let c11 = (a10 * b01 + a11 * b11) mod modVal
      a00 = c00
      a01 = c01
      a10 = c10
      a11 = c11
    let d00 = (b00 * b00 + b01 * b10) mod modVal
    let d01 = (b00 * b01 + b01 * b11) mod modVal
    let d10 = (b10 * b00 + b11 * b10) mod modVal
    let d11 = (b10 * b01 + b11 * b11) mod modVal
    b00 = d00
    b01 = d01
    b10 = d10
    b11 = d11
    e = e shr 1
  result.x = (a00 * x0 + a01 * y0) mod modVal
  result.y = (a10 * x0 + a11 * y0) mod modVal
```

Binary exponentiation keeps the jump logarithmic in the term index, and unsigned 64-bit arithmetic keeps every product below 8 × 10^18.

**Case driver.** Fundamental orbits are normalized into (d_split, 7 d_split], sorted once, scaled by S, and jumped to term n.

```nim
  if choices.len > 1:
    sortOrbits(choices, 0, choices.len - 1)
  var uniqueLen = 0
  for ci in 0 ..< choices.len:
    if uniqueLen == 0 or choices[ci].x != choices[uniqueLen - 1].x:
      choices[uniqueLen] = choices[ci]
      uniqueLen += 1
  let orbitCount = int64(uniqueLen)
  let zeroBased = targetIndex - 1
  let qSteps = uint64(zeroBased div orbitCount)
  let remIdx = int(zeroBased mod orbitCount)
  let basePair = choices[remIdx]
  let x0 = ((uint64(basePair.x) mod doubleModulus) * inertScale) mod doubleModulus
  let y0 = ((uint64(basePair.y) mod doubleModulus) * inertScale) mod doubleModulus
  let advanced = advancePair(x0, y0, qSteps, doubleModulus)
  let dMod2m = uint64(differenceValue) mod doubleModulus
  let diffMod2m = if advanced.x >= dMod2m: advanced.x - dMod2m else: advanced.x + doubleModulus - dMod2m
  let sideA = (diffMod2m shr 1) mod modulusValue
  let sideB = (sideA + (uint64(differenceValue) mod modulusValue)) mod modulusValue
  let sideC = advanced.y mod modulusValue
  writeTriple(sideA, sideB, sideC)
```

Working modulo 2m preserves parity for exact halving to recover side a.

## Complexity

Each case builds only the F fundamental orbit representatives, sorts them once, and jumps in logarithmic time.

| phase | time | space |
|---|---|---|
| input read | one bulk pass over stdin | one input string |
| prime splitting | O(log p) per split prime | constant |
| orbit build and sort | O(F log F) | O(F) |
| jump | one 2x2 matrix power | constant |
| output | buffered writes | block buffer |

| measure | Big O |
|---|---|
| time | O(F log F + sum log p + log n) per case |
| space | O(F) per case |

Building only the fundamental domain cuts memory from O(F^2) to O(F) and keeps every intermediate value in 64-bit integers.
