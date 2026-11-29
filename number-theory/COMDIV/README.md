# COMDIV — Number of Common Divisors (SPOJ)

<https://www.spoj.com/problems/COMDIV/>

## Problem

Given `T` pairs of positive integers `(A, B)`, count how many positive integers divide both `A` and `B`.

Input starts with `T`, followed by `T` lines each containing `A` and `B`. Output prints one integer divisor count per pair.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| test cases `T` | `<= 1 000 000` |
| pair values `A`, `B` | `1 <= A, B <= 1 000 000` |
| judge limits | 0.6 s, 1536 MB |

One compact divisor-count table, binary `gcd`, and chunked byte buffers clear one million pairs comfortably under 600 ms.

Sample in, sample out:

```
3
100000 100000
12 24
747794 238336
```

```
36
6
2
```

## Idea

Shrink each pair to its greatest common divisor and read its divisor count from a pre-stamped byte table, like checking one shared ticket index instead of factoring two numbers every time.

The algorithm combines symmetric divisor-pair stamping up to `1000`, division-free binary `gcd`, and fixed-array byte IO. Every pair costs a few bit shifts and one byte lookup without heap allocations.

Counting divisors by trial division up to the square root per pair performs up to `1000` divisions on each of `1 000 000` pairs.

Takeaway: precompute every divisor count once in a 1 MB byte table and answer each pair with shifts and direct buffer writes.

## Why It Works

Three facts carry the solution.

1. An integer divides both `A` and `B` if and only if it divides `gcd(A, B)`.
2. Every divisor below the square root pairs with a distinct partner above it, while an exact square `smallDiv * smallDiv` contributes one divisor.
3. No integer up to `1 000 000` has more than `240` divisors (`720 720` has `240`), so every count fits in a single `uint8` byte and at most three decimal digits.

This table lists the components of the pipeline.

| step | role |
|---|---|
| `buildDivisorCounts` | stamps `+1` on squares and `+2` on asymmetric multiples for `smallDiv` in `1 .. 1000` |
| `gcd` | computes the greatest common divisor using trailing-zero shifts and subtraction |
| `appendCount` | formats the `1 .. 240` count straight into `outputChunk` without string allocation |

Trace the second sample pair `(12, 24)`:

```
gcd(12, 24) = 12
divisor pairs of 12: (1, 12), (2, 6), (3, 4) -> 2 + 2 + 2 = 6
divisorCounts[12] = 6
```

Sweeping `smallDiv` only up to `rootLimit = 1000` halves the sieve writes and keeps the `1 MB` table inside CPU cache.

## Code

**Symmetric divisor table.** One pass over `1 .. 1000` records squares once and asymmetric factor pairs twice.

```nim
proc buildDivisorCounts() =
  for smallDiv in 1 .. rootLimit:
    let squareVal = smallDiv * smallDiv
    divisorCounts[squareVal] += 1'u8
    var multiple = squareVal + smallDiv
    while multiple <= maxLimit:
      divisorCounts[multiple] += 2'u8
      multiple += smallDiv
```

Because `smallDiv = 1` visits `1` as a square and every `multiple >= 2` as a pair `(1, multiple)`, no separate initialization pass is needed.

**Binary greatest common divisor.** Trailing-zero shifts replace slow division instructions across one million queries.

```nim
proc gcd(firstVal, secondVal: uint32): uint32 {.inline.} =
  var left = firstVal
  var right = secondVal
  if left == 0'u32:
    return right
  if right == 0'u32:
    return left
  let shift = countTrailingZeros(left or right)
  left = left shr countTrailingZeros(left)
  while true:
    right = right shr countTrailingZeros(right)
    if left > right:
      let temp = left
      left = right
      right = temp
    right = right - left
    if right == 0'u32:
      return left shl shift
```

Every iteration strips at least one factor of two from the difference of two odd values, finishing in a handful of register steps.

**Direct digit formatter and streaming reader.** Fixed byte arrays read 1 MiB blocks and format `1 .. 3` digit counts directly into `outputChunk`.

```nim
proc appendCount(countVal: int) {.inline.} =
  if countVal >= 100:
    let rem = countVal - (countVal div 100) * 100
    outputChunk[outPos] = char(firstDigitValue + countVal div 100)
    outputChunk[outPos + 1] = char(firstDigitValue + rem div 10)
    outputChunk[outPos + 2] = char(firstDigitValue + rem mod 10)
    outputChunk[outPos + 3] = '\n'
    outPos += 4
  elif countVal >= 10:
    outputChunk[outPos] = char(firstDigitValue + countVal div 10)
    outputChunk[outPos + 1] = char(firstDigitValue + countVal mod 10)
    outputChunk[outPos + 2] = '\n'
    outPos += 3
  else:
    outputChunk[outPos] = char(firstDigitValue + countVal)
    outputChunk[outPos + 1] = '\n'
    outPos += 2
  if outPos >= flushBlockBytes:
    flushOutput()
```

Writing raw characters into `outputChunk` avoids one million temporary string allocations.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| table sieve | `O(M log M)` for `M = 1 000 000` | `1 000 001` bytes |
| chunked read | one `readBuffer` per 1 MiB | `1 MiB` buffer |
| `T` pairs | `O(T log M)` bit shifts | constant |
| output write | one `writeBuffer` per 128 KiB block | `128 KiB` buffer |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(M log M + T log M)` |
| space | `O(M)` |

Factoring `gcd(A, B)` by trial division per pair costs `O(T * sqrt(M))` divisions and misses the 600 ms judge limit at `T = 1 000 000`.
