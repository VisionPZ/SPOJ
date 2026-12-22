# TPC07 — Change (SPOJ)

https://www.spoj.com/problems/TPC07/

## Problem

Given an amount `n` in cents, count the distinct ways to pay `n` using pennies (1), nickels (5), dimes (10), quarters (25), and half-dollars (50). Coin order does not matter.

Input contains one integer `n` per line until end of file. Output one integer per line: the number of ways to make `n` cents.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Amount `n` | `1 <= n <= 1,000,000,000` |
| Coin values | `1, 5, 10, 25, 50` |
| Input format | Multiple integers, terminated by EOF |
| Time limit | `2.929 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The largest answer holds 30 decimal digits, which exceeds a 64-bit integer.

Sample input:

```text
13
100000000
```

Sample output:

```text
4
66666793333412666685000001
```

## Idea

Every payment reduces to a fixed degree-4 polynomial formula, like looking up a stamp price instead of counting every single coin combination. First divide `n` by 5 to strip extra pennies that cannot form a larger coin. Split the quotient into `10 * k + r`, select the row for remainder `r`, evaluate `6 * P_r(k)` in four 9-digit base-`10^9` limbs, and divide by 6.

Each query runs in `O(1)` time with constant memory. A classic dynamic programming table needs `O(n)` work and gigabytes of memory when `n` reaches `10^9`.

## Why It Works

1. Every coin except the penny is a multiple of 5. So `n mod 5` cents must be paid in pennies, leaving `m = n div 5` groups of 5 cents paid with values `(1, 1, 2, 5, 10)`.
2. Write the count as a generating function (a power series holding counts in its coefficients). It is the coefficient of `y^m` in `1 / ((1 - y)^2 (1 - y^2) (1 - y^5) (1 - y^10))`.
3. Multiply numerator and denominator to make the denominator `(1 - y^10)^5`. The numerator has degree `9 + 9 + 8 + 5 = 31`.
4. Split the numerator by `deg mod 10` into ten polynomials `Q_r(z)` of degree at most 3, where `z = y^10`. Each `Q_r(z)` has degree under 5. Thus `P_r(k)` for `m = 10 * k + r` is a degree-4 polynomial in `k` for all `k >= 0`.
5. Scaling by 6 clears every fraction. Every coefficient in `6 * P_r(k) = c0 + c1*k + c2*k^2 + c3*k^3 + c4*k^4` is a positive integer at most 571.
6. For `n = 10^9`, `6 * P_r(k)` reaches `4 * 10^30` (102 bits). Four base-`10^9` limbs store up to `10^36 - 1`. Every intermediate `limb * k + carry` stays below `2 * 10^16`, well inside signed 64-bit math (`9.22 * 10^18`).

This table summarizes the coefficient terms for `6 * P_r(k)` across all remainders `r = m mod 10`.

| Remainder `r` | `c0` | `c1` | `c2` | `c3` | `c4` |
| --- | --- | --- | --- | --- | --- |
| `0` | `6` | `55` | `119` | `95` | `25` |
| `1` | `12` | `81` | `149` | `105` | `25` |
| `2` | `24` | `116` | `182` | `115` | `25` |
| `3` | `36` | `154` | `218` | `125` | `25` |
| `4` | `54` | `201` | `257` | `135` | `25` |
| `5` | `78` | `257` | `299` | `145` | `25` |
| `6` | `108` | `322` | `344` | `155` | `25` |
| `7` | `144` | `396` | `392` | `165` | `25` |
| `8` | `186` | `479` | `443` | `175` | `25` |
| `9` | `234` | `571` | `497` | `185` | `25` |

All rows share `c4 = 25`, and `c3` increases by 10 for each step of `r`.

Worked example for `n = 100`, `n = 123`, and `n = 100000000`:

```text
n = 100:       m = 20,       k = 2,       r = 0, coeffs = (6, 55, 119, 95, 25)
  t4 = 25
  t3 = 25 * 2 + 95  = 145
  t2 = 145 * 2 + 119 = 409
  t1 = 409 * 2 + 55  = 873
  t0 = 873 * 2 + 6   = 1752
  answer = 1752 / 6  = 292

n = 123:       m = 24,       k = 2,       r = 4, coeffs = (54, 201, 257, 135, 25)
  t4 = 25
  t3 = 25 * 2 + 135  = 185
  t2 = 185 * 2 + 257 = 627
  t1 = 627 * 2 + 201 = 1455
  t0 = 1455 * 2 + 54 = 2964
  answer = 2964 / 6  = 494

n = 100000000: m = 20000000, k = 2000000, r = 0, coeffs = (6, 55, 119, 95, 25)
  t0 = 400000760000476000110000006
  answer = t0 / 6 = 66666793333412666685000001
```

Every `t0` value divides evenly by 6 with zero remainder.

## Code

Compiler pragmas and constants disable runtime checks, turn on C optimization, and store the ten polynomial rows.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  baseUnit = 1_000_000_000'i64
  divisor = 6'i64
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  remainderCount = 10
  polyCoeffs: array[remainderCount, array[5, int64]] = [
    [6'i64, 55'i64, 119'i64, 95'i64, 25'i64],
    [12'i64, 81'i64, 149'i64, 105'i64, 25'i64],
    [24'i64, 116'i64, 182'i64, 115'i64, 25'i64],
    [36'i64, 154'i64, 218'i64, 125'i64, 25'i64],
    [54'i64, 201'i64, 257'i64, 135'i64, 25'i64],
    [78'i64, 257'i64, 299'i64, 145'i64, 25'i64],
    [108'i64, 322'i64, 344'i64, 155'i64, 25'i64],
    [144'i64, 396'i64, 392'i64, 165'i64, 25'i64],
    [186'i64, 479'i64, 443'i64, 175'i64, 25'i64],
    [234'i64, 571'i64, 497'i64, 185'i64, 25'i64]
  ]
```

Using `flushMargin = 64` guarantees room for the longest 31-byte output line before a buffer flush.

The input scanner reads stdin in 256 KiB chunks and parses unsigned decimal integers directly from bytes.

```nim
proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Checking `if ch > ' '` skips spaces, tabs, carriage returns, and blank lines without allocating token strings. Stopping on `not nextByte(ch)` handles EOF with no trailing newline.

The output helper formats four base-`10^9` limbs into the 256 KiB output buffer and flushes before overflow.

```nim
proc writeAnswer(limb3, limb2, limb1, limb0: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if limb3 > 0'i64:
    writePlainInt(limb3)
    writeNineDigits(limb2)
    writeNineDigits(limb1)
    writeNineDigits(limb0)
  elif limb2 > 0'i64:
    writePlainInt(limb2)
    writeNineDigits(limb1)
    writeNineDigits(limb0)
  elif limb1 > 0'i64:
    writePlainInt(limb1)
    writeNineDigits(limb0)
  else:
    writePlainInt(limb0)
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Only the highest nonzero limb omits leading zeros; every lower limb prints exactly nine digits via `writeNineDigits`.

The solver splits `cents` into `blockIdx` and `remIdx`, evaluates `6 * P_r(blockIdx)` by Horner's rule, and divides the four limbs by 6.

```nim
proc solveAndWrite(cents: int64) =
  let reduced = cents div 5'i64
  let blockIdx = reduced div 10'i64
  let remIdx = int(reduced - blockIdx * 10'i64)
  let c0 = polyCoeffs[remIdx][0]
  let c1 = polyCoeffs[remIdx][1]
  let c2 = polyCoeffs[remIdx][2]
  let c3 = polyCoeffs[remIdx][3]
  let c4 = polyCoeffs[remIdx][4]

  let topAcc = (c4 * blockIdx + c3) * blockIdx + c2
  var limb0 = topAcc mod baseUnit
  var limb1 = topAcc div baseUnit

  var prod = limb0 * blockIdx + c1
  limb0 = prod mod baseUnit
  var carry = prod div baseUnit
  prod = limb1 * blockIdx + carry
  limb1 = prod mod baseUnit
  var limb2 = prod div baseUnit

  prod = limb0 * blockIdx + c0
  limb0 = prod mod baseUnit
  carry = prod div baseUnit
  prod = limb1 * blockIdx + carry
  limb1 = prod mod baseUnit
  carry = prod div baseUnit
  prod = limb2 * blockIdx + carry
  limb2 = prod mod baseUnit
  var limb3 = prod div baseUnit

  var q3 = limb3 div divisor
  var rem = limb3 - q3 * divisor
  var combined = rem * baseUnit + limb2
  var q2 = combined div divisor
  rem = combined - q2 * divisor
  combined = rem * baseUnit + limb1
  var q1 = combined div divisor
  rem = combined - q1 * divisor
  combined = rem * baseUnit + limb0
  var q0 = combined div divisor

  writeAnswer(q3, q2, q1, q0)
```

For `blockIdx <= 20,000,000`, `topAcc` stays below `1.01 * 10^16` and every `limb * blockIdx + carry` stays below `2.0 * 10^16`, preventing 64-bit overflow.

The driver loops until EOF and flushes remaining bytes once.

```nim
proc main() =
  var cents = 0'i64
  while readNextInt64(cents):
    solveAndWrite(cents)
  flushOutput()

main()
```

Each call to `solveAndWrite` reuses no mutable state from earlier cases, so order and count never affect results.

## Complexity

Let `T` be the number of input values and `B` be total input bytes.

This table lists time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(B)` | `O(1)` (`256 KiB` buffer) |
| Polynomial evaluation and divide by 6 | `O(1)` per query | `O(1)` (4 limbs) |
| Format and flush output | `O(1)` per query (up to 31 bytes) | `O(1)` (`256 KiB` buffer) |
| Total | `O(B + T)` | `O(1)` |

A coin-change dynamic programming loop takes `O(n)` time and `O(n)` memory per maximum `n`, which fails at `n = 10^9`. This direct formula matches the input and output stream cost with fixed memory.
