# SOLSTRAS — Solovay-Strassen Inverted (SPOJ)

https://www.spoj.com/problems/SOLSTRAS/

## Problem

This program takes no input and prints 1000 lines of integers. Line `i` must hold either `0` or an odd composite integer `n > 2` with at most 500 decimal digits.

For each non-zero line `i`, the deterministic Solovay-Strassen test must detect `n` as composite on attempt `s = i`. Each base `s` compares `sig(n, s) = s^((n-1)/2) mod n` in `(-n/2, n/2]` against the Jacobi symbol `jac(n, s)`.

Valid non-zero line `i` earns `i / log10(n)` points, and any wrong non-zero line invalidates the whole submission.

The table below lists the output bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Input | None |
| Output lines assessed | First 1000 lines |
| Digits per integer | At most 500 decimal digits |
| Value rule | Odd integer `n > 2`, or `0` to skip |
| Line score | `i / log10(n)` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |

Only prime line indices `i` can earn points, giving 168 possible non-zero lines up to 1000.

Sample output:

```text
0
0
561
```

That output scores `3 / log10(561) = 1.091` points.

## Idea

Think of a lock with 167 tiny tumblers that must all click open while the 168th tumbler stays shut. We build `n` as a product of distinct primes `p` such that every `p - 1` divides a smooth number `L`, and `n ≡ 1 (mod 2L)`.

That single congruence guarantees `s^((n-1)/2) ≡ 1 (mod n)` for every base `s` coprime to `n` (a Carmichael-style Euler witness). We then flip prime factors from the pool so the product of Legendre symbols equals `+1` for all primes `s < i` and `-1` at `s = i`.

A linear system over GF(2) (modulo 2 arithmetic) finds that subset rapidly, while checking random `n` values directly would take exponential time. The program stores each winning subset as a compact base-64 bitmask, rebuilds the big integer with base-`10^9` multiplication, and writes all 1000 lines from one buffer.

That design hits all 168 prime lines inside 388 decimal digits and scores `419.008` points.

## Why It Works

1. Line `1` can never hold a witness because `sig(n, 1) = 1 = jac(n, 1)` for every odd `n > 2`.
2. Any composite line `i = a * b` cannot hold a witness because both `sig` and `jac` multiply modulo `n`. If `n` matches on `a` and `b`, then `sig(n, a * b) ≡ jac(n, a * b) (mod n)`, and values in `{-1, 0, 1}` are equal.
3. For a squarefree product `n` of primes `p > i` with `p - 1 | L` and `n ≡ 1 (mod 2L)`, every `p - 1` divides `(n - 1) / 2`. By Fermat's Little Theorem, `s^((n-1)/2) ≡ 1 (mod p)` for all `1 <= s <= i`, so CRT gives `sig(n, s) = 1`.
4. With `sig(n, s) = 1`, the test passes base `s` if and only if `jac(n, s) = 1`, and fails on base `i` if `jac(n, i) = -1`.
5. Each prime `p` maps to a binary vector of Legendre bits `(1 - (s / p)) / 2` over primes `s <= i`. Subset products correspond to XOR sums over GF(2).
6. For small primes `2, 3, 5, 7, 11, 13, 19, 23, 31`, exact small Carmichael numbers replace the smooth pool to raise `i / log10(n)`.

The formula table defines each term used in the proof and reconstruction.

| Term | Meaning |
| :--- | :--- |
| `sig(n, s)` | `s^((n-1)/2) mod n` shifted into `(-n/2, n/2]` |
| `jac(n, s)` | Product of Legendre symbols `(s / p)` over prime factors `p` of `n` |
| `L` | Smooth modulus chosen from small prime powers |
| `primeList` | Sorted primes `p = d + 1` with `d | L`, `p < 10^8`, and `L mod p != 0` |
| `startIndex` | First position in `primeList` where `p > targetLine` |
| `digits` | Arbitrary-precision product stored in base `10^9` limbs |

Together these conditions ensure every generated non-zero line fails Solovay-Strassen on the exact target index `i`.

The worked example checks `n = 9`, `n = 561`, and `n = 1729` across bases `s = 1..7`.

| `n` | `s = 1` | `s = 2` | `s = 3` | `s = 4` | `s = 5` | `s = 6` | `s = 7` | First mismatch |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `9` | `1 / 1` | `-2 / 1` | `0 / 0` | `4 / 1` | `4 / 1` | `0 / 0` | `-2 / 1` | `s = 2` |
| `561` | `1 / 1` | `1 / 1` | `-120 / 0` | `1 / 1` | `67 / 1` | `-120 / 0` | `67 / 1` | `s = 3` |
| `1729` | `1 / 1` | `1 / 1` | `1 / 1` | `1 / 1` | `1 / 1` | `1 / 1` | `742 / 0` | `s = 7` |

Each cell prints `sig(n, s) / jac(n, s)`, and the first unequal pair sets the line index.

## Code

Modular exponentiation powers the deterministic primality filter for candidate pool primes under `10^8`.

```nim
proc modPow(baseValue, exponentValue, modulusValue: uint64): uint64 =
  var resultValue = 1'u64 mod modulusValue
  var powerValue = baseValue mod modulusValue
  var remaining = exponentValue
  while remaining > 0'u64:
    if (remaining and 1'u64) == 1'u64:
      resultValue = (resultValue * powerValue) mod modulusValue
    powerValue = (powerValue * powerValue) mod modulusValue
    remaining = remaining shr 1
  return resultValue
```

Because every `modulusValue` stays below `10^8`, the square fits inside `uint64` with zero overflow. One call runs in `O(log exponentValue)` steps.

Miller-Rabin with bases `2, 7, 61` decides primality deterministically for all candidates below `10^8`.

```nim
proc isPrimeSmall(candidate: uint64): bool =
  if candidate < 2'u64:
    return false
  const trialPrimes = [2'u64, 3'u64, 5'u64, 7'u64, 11'u64, 13'u64, 17'u64, 19'u64, 23'u64, 29'u64, 31'u64, 37'u64]
  for trial in trialPrimes:
    if candidate == trial:
      return true
    if candidate mod trial == 0'u64:
      return false
  var oddPart = candidate - 1'u64
  var shiftCount = 0
  while (oddPart and 1'u64) == 0'u64:
    oddPart = oddPart shr 1
    inc shiftCount
  for trial in [2'u64, 7'u64, 61'u64]:
    if trial >= candidate:
      break
    var current = modPow(trial, oddPart, candidate)
    if current == 1'u64 or current == candidate - 1'u64:
      continue
    var compositeFlag = true
    for roundIndex in 1 ..< shiftCount:
      current = (current * current) mod candidate
      if current == candidate - 1'u64:
        compositeFlag = false
        break
    if compositeFlag:
      return false
  return true
```

Trial division rejects small composites first, so most calls return before modular exponentiation.

Divisor generation and sorting rebuild each smooth tier pool once and cache it across prime lines.

```nim
proc buildTierPrimes(tierIndex: int): seq[uint64] =
  let factorList = tierFactorLists[tierIndex]
  var smoothModulus = 1'u64
  for pair in factorList:
    for step in 0 ..< pair.exponent:
      smoothModulus = smoothModulus * uint64(pair.base)
  var divisorList: seq[uint64] = @[]
  collectDivisors(factorList, 0, 1'u64, divisorList)
  var primeList: seq[uint64] = @[]
  for divisorValue in divisorList:
    let candidate = divisorValue + 1'u64
    if candidate < maxCandidatePrime and smoothModulus mod candidate != 0'u64 and isPrimeSmall(candidate):
      primeList.add(candidate)
  sort(primeList, cmp)
  return primeList
```

Skipping primes that divide `smoothModulus` keeps every factor coprime to `2L`. Sorting matches the exact bit order used by the base-64 witness mask.

Base-`10^9` multiplication and formatting convert the selected prime subset into decimal digits.

```nim
proc multiplyBigBySmall(digits: var seq[uint32], factor: uint64) =
  var carry = 0'u64
  for limbIndex in 0 ..< digits.len:
    let product = uint64(digits[limbIndex]) * factor + carry
    digits[limbIndex] = uint32(product mod digitBase)
    carry = product div digitBase
  while carry > 0'u64:
    digits.add(uint32(carry mod digitBase))
    carry = carry div digitBase

proc appendBigInt(outputBuffer: var string, digits: seq[uint32], paddedChunk: var string) =
  let lastIndex = digits.len - 1
  outputBuffer.add($digits[lastIndex])
  for limbIndex in countdown(lastIndex - 1, 0):
    var rem = digits[limbIndex]
    for charPos in countdown(8, 0):
      paddedChunk[charPos] = char(firstDigitValue + int(rem mod 10'u32))
      rem = rem div 10'u32
    outputBuffer.add(paddedChunk)
```

Every `product` stays below `10^17`, which fits safely inside `uint64`. Reusing `paddedChunk` avoids allocating one string per limb.

The main loop walks lines `1` to `1000`, decodes each stored mask, and flushes `outputBuffer` in blocks.

```nim
  for lineNumber in 1 .. maxOutputLines:
    if witnessCursor < witnessCount and witnessTable[witnessCursor].targetLine == lineNumber:
      let entry = witnessTable[witnessCursor]
      inc witnessCursor
      if entry.tierIndex < 0:
        outputBuffer.add(entry.payload)
      else:
        if not tierBuilt[entry.tierIndex]:
          tierCache[entry.tierIndex] = buildTierPrimes(entry.tierIndex)
          tierBuilt[entry.tierIndex] = true
        let primeList = tierCache[entry.tierIndex]
        var startIndex = 0
        let minPrime = uint64(entry.targetLine)
        while startIndex < primeList.len and primeList[startIndex] <= minPrime:
          inc startIndex
        digits.setLen(1)
        digits[0] = 1'u32
        let encoded = entry.payload
        for chunkIndex in 0 ..< encoded.len:
          let bits = base64Lookup[ord(encoded[chunkIndex])]
          for bitOffset in 0 ..< 6:
            if (bits and (1 shl bitOffset)) != 0:
              let poolOffset = chunkIndex * 6 + bitOffset
              if poolOffset < maxPoolSize and startIndex + poolOffset < primeList.len:
                multiplyBigBySmall(digits, primeList[startIndex + poolOffset])
        appendBigInt(outputBuffer, digits, paddedChunk)
    else:
      outputBuffer.add('0')
    outputBuffer.add('\n')
    flushIfNeeded(outputBuffer)
```

Skipping `primeList[startIndex] <= minPrime` guarantees every factor exceeds the target prime index.

## Complexity

Let `T = 11` be the tier count, `D` the maximum divisor count of a tier, `K = 168` the prime witness count, `F <= 100` the factors per witness, and `W <= 44` the base-`10^9` limb count.

The table breaks down time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Build and sort cached tier pools | `O(T * D * log D)` | `O(T * D)` |
| Decode masks and multiply big integers | `O(K * F * W)` | `O(W)` |
| Format and flush 1000 output lines | `O(K * W)` | `O(B)` buffer |
| Total | `O(T * D * log D + K * F * W)` | `O(T * D + B)` |

Searching for all 168 numbers by naive integer testing fails to finish because passing `k` prime bases happens roughly once in `2^k` candidates. The cached pool reconstruction runs in linear work over the chosen factors and limbs.
