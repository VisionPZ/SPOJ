# FRSKT — Fibonacci recursive sequences (medium) (SPOJ)

https://www.spoj.com/problems/FRSKT/

## Problem

Apply the Fibonacci function to a starting integer `K` times, then take the result modulo `M`.
Repeat this for `T` independent queries.

The input starts with `T` on the first line.
Each of the next `T` lines holds three integers `K`, `N`, and `M`.
The output prints `F(K, N) mod M` on its own line for each query.

The table below lists every input bound and judge limit.

| Item | Limit |
| --- | --- |
| Test cases `T` | `1 <= T <= 10^3` |
| Recursion depth `K` | `0 <= K <= 10^2` |
| Starting value `N` | `0 <= N <= 10^9` |
| Modulus `M` | `2 <= M <= 10^9` |
| Time limit | `0.5 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample tests three small values of `K` with `M = 1000`.

Input:
```text
3
4 5 1000
3 4 1000
2 6 1000
```

Output:
```text
5
1
21
```

## Idea

Think of a clock with a changing dial size: each Fibonacci step wraps the index around the repeat length of the next clock.
That repeat length is the Pisano period `pi(m)` (the shortest positive cycle of Fibonacci numbers modulo `m`).

Build a chain of `K` moduli starting at `M`, where each next modulus is the Pisano period of the previous one.
Keep every modulus in prime-factorized form so you compute `pi(m)` by taking the least common multiple over prime powers.
Then walk the chain backward with fast doubling (a logarithmic-step Fibonacci recurrence) to get `F(K, N) mod M`.

Each query takes `O(K log M)` multiplications once its small prime factors are known.
Computing the nested Fibonacci values directly fails because even `F(3, 6)` is `10946` and `F(100, 10^9)` has far more digits than any computer can hold.

Takeaway: replacing giant indices with a short chain of Pisano periods turns an astronomical tower into at most `K` small matrix steps.

## Why It Works

1. Fibonacci numbers modulo any `m >= 1` are purely periodic with period `pi(m)`.
   So `FIB(x) mod m = FIB(x mod pi(m)) mod m` holds for every non-negative integer `x` with no pre-period offset.
2. Applying this rule `K` times yields the chain `m_0 = M`, `m_i = pi(m_{i-1})` for `1 <= i <= K`.
   Starting with `cur = N mod m_K` and repeatedly setting `cur = FIB(cur) mod m_i` from `i = K - 1` down to `0` produces `F(K, N) mod M`.
3. For coprime factors, `pi(a * b) = lcm(pi(a), pi(b))`.
   For a prime power `p^e` with `p <= 10^9`, `pi(p^e) = p^{e-1} * pi(p)`.
   Every prime `p >= 7` satisfies `pi(p) | (p - 1)` when `p mod 5` is `1` or `4`, and `pi(p) | 2(p + 1)` when `p mod 5` is `2` or `3`.
4. Odd primes `p >= 3` always have an even `pi(p)`, and primes `p >= 7` with `p mod 5` in `{2, 3}` always have `4 | pi(p)`.
   So every step replaces each prime `p >= 7` with strictly smaller factors, which proves `pi^(i)(M) <= lcm(24, M) <= 24 * M` for all `i >= 0`.
5. For `M <= 10^9`, every intermediate modulus stays at most `2.4 * 10^10` (and hits `5859375000 = 24 * 5^12` for `M = 5^12`).
   That value fits in 35 bits, so a 64-bit unsigned integer holds it easily, but squaring it overflows 64 bits.
   `mulMod` uses plain hardware multiply below `2^32` and a floating-point quotient correction above `2^32`, which is exact below `2^51`.
6. When `K = 0`, the answer is `N mod M`.
   When `K >= 1` and `N <= 1`, `FIB(N) = N`, so every step leaves `N` unchanged.
   When `K >= 1` and `N = 5`, `FIB(5) = 5`, so the answer is `5 mod M`.
   When `m_i = m_{i-1}`, the period chain has reached a fixed point, so the rest of `modChain` fills with `m_i`.

The table below lists each symbol used in the proof and code.

| Term | Meaning |
| --- | --- |
| `F(K, N)` | `FIB` applied `K` times to `N` |
| `pi(m)` | Pisano period of Fibonacci numbers modulo `m` |
| `modChain[i]` | `i`-th Pisano modulus, with `modChain[0] = M` |
| `fastMulLimit` | `2^32 - 1`, where direct `uint64` squaring never overflows |
| `pisanoCache` | Hash table caching the prime factorization of `pi(p)` |

The trace below walks through `K = 3`, `N = 10`, and `M = 1000`.

```text
modChain[0] = 1000 = 2^3 * 5^3
modChain[1] = pi(1000) = lcm(pi(8), pi(125)) = lcm(12, 500) = 1500
modChain[2] = pi(1500) = lcm(pi(4), pi(3), pi(125)) = lcm(6, 8, 500) = 3000
modChain[3] = pi(3000) = lcm(pi(8), pi(3), pi(125)) = lcm(12, 8, 500) = 3000

start cur = 10 mod 3000 = 10
step i=2: FIB(10) mod 3000 = 55
step i=1: FIB(55) mod 1500 = 445
step i=0: FIB(445) mod 1000 = 945
```

Every backward step matches the true recurrence `F(3, 10) mod 1000 = 945`.

## Code

Each block below is copied verbatim from `solution.nim`.

Role: Multiply two values modulo any modulus up to `2.4 * 10^10` without 64-bit overflow.

```nim
proc mulMod(firstVal, secondVal, modulus: uint64): uint64 {.inline.} =
  if modulus <= fastMulLimit:
    return (firstVal * secondVal) mod modulus
  let quotient = uint64((float64(firstVal) * float64(secondVal)) / float64(modulus))
  var diff = cast[int64](firstVal * secondVal - quotient * modulus)
  if diff < 0'i64:
    diff = diff + int64(modulus)
  elif uint64(diff) >= modulus:
    diff = diff - int64(modulus)
  uint64(diff)
```

For `modulus <= 2^32 - 1`, direct multiplication fits in `uint64`.
Above that threshold, the `float64` quotient is off by at most `1`, and the signed difference correction restores `[0, modulus)`.
Cost: `O(1)` per multiplication.

Role: Compute `(FIB(indexVal) mod modulus, FIB(indexVal + 1) mod modulus)` in logarithmic steps.

```nim
proc fibPairMod(indexVal, modulus: uint64): tuple[fibCur, fibNext: uint64] =
  if modulus == 1'u64:
    return (0'u64, 0'u64)
  if indexVal == 0'u64:
    return (0'u64, 1'u64)
  var fibA = 0'u64
  var fibB = 1'u64
  var bitPos = 63
  while bitPos >= 0 and ((indexVal shr bitPos) and 1'u64) == 0'u64:
    dec bitPos
  while bitPos >= 0:
    var twiceB = fibB + fibB
    if twiceB >= modulus:
      twiceB = twiceB - modulus
    var diff = twiceB + modulus - fibA
    if diff >= modulus:
      diff = diff - modulus
    let fib2k = mulMod(fibA, diff, modulus)
    let sqA = mulMod(fibA, fibA, modulus)
    let sqB = mulMod(fibB, fibB, modulus)
    var fib2k1 = sqA + sqB
    if fib2k1 >= modulus:
      fib2k1 = fib2k1 - modulus
    if ((indexVal shr bitPos) and 1'u64) != 0'u64:
      fibA = fib2k1
      var sumVal = fib2k + fib2k1
      if sumVal >= modulus:
        sumVal = sumVal - modulus
      fibB = sumVal
    else:
      fibA = fib2k
      fibB = fib2k1
    dec bitPos
  (fibA, fibB)
```

The loop scans bits of `indexVal` from highest to lowest using the identities `F(2k) = F(k)(2F(k+1) - F(k))` and `F(2k+1) = F(k)^2 + F(k+1)^2`.
Every addition and subtraction keeps operands inside `[0, 2 * modulus)`, avoiding unsigned underflow and overflow.
Cost: `O(log indexVal)` calls to `mulMod`.

Role: Compute and cache the prime factorization of `pi(primeVal)` for any prime `primeVal <= 10^9`.

```nim
proc getPisanoPrimeFactors(primeVal: uint64, outFactors: var seq[PrimePower]) =
  outFactors.setLen 0
  if primeVal == 2'u64:
    outFactors.add PrimePower(prime: 3'u64, exponent: 1'u32)
    return
  if primeVal == 3'u64:
    outFactors.add PrimePower(prime: 2'u64, exponent: 3'u32)
    return
  if primeVal == 5'u64:
    outFactors.add PrimePower(prime: 2'u64, exponent: 2'u32)
    outFactors.add PrimePower(prime: 5'u64, exponent: 1'u32)
    return
  let startSlot = hashPrime(primeVal)
  var emptySlot = -1
  for offset in 0 ..< hashProbeLimit:
    let slot = (startSlot + offset) and hashMask
    if pisanoCache[slot].primeKey == primeVal:
      let baseIdx = int(pisanoCache[slot].startIdx)
      let count = int(pisanoCache[slot].factorCount)
      for idx in 0 ..< count:
        outFactors.add cachedFactors[baseIdx + idx]
      return
    if pisanoCache[slot].primeKey == 0'u64:
      emptySlot = slot
      break
  let mod5 = primeVal mod 5'u64
  let boundPeriod = if mod5 == 1'u64 or mod5 == 4'u64: primeVal - 1'u64 else: (primeVal + 1'u64) shl 1
  var boundFactors: seq[PrimePower]
  factorizeValue(boundPeriod, boundFactors)
  var period = boundPeriod
  for factorIdx in 0 ..< boundFactors.len:
    let divisorPrime = boundFactors[factorIdx].prime
    while period mod divisorPrime == 0'u64:
      let reducedPeriod = period div divisorPrime
      let pair = fibPairMod(reducedPeriod, primeVal)
      if pair.fibCur == 0'u64 and pair.fibNext == 1'u64:
        period = reducedPeriod
      else:
        break
  var remaining = period
  for factorIdx in 0 ..< boundFactors.len:
    let divisorPrime = boundFactors[factorIdx].prime
    var count = 0'u32
    while remaining mod divisorPrime == 0'u64:
      remaining = remaining div divisorPrime
      inc count
    if count > 0'u32:
      outFactors.add PrimePower(prime: divisorPrime, exponent: count)
  if emptySlot >= 0 and cachedFactors.len + outFactors.len <= high(int32):
    pisanoCache[emptySlot].primeKey = primeVal
    pisanoCache[emptySlot].startIdx = int32(cachedFactors.len)
    pisanoCache[emptySlot].factorCount = int32(outFactors.len)
    for factorIdx in 0 ..< outFactors.len:
      cachedFactors.add outFactors[factorIdx]
```

Base cases handle `2`, `3`, and `5` directly; larger primes factor `p - 1` or `2(p + 1)` with Miller-Rabin and Brent Pollard Rho.
Dividing out each prime factor while `(F(t), F(t+1)) = (0, 1) mod p` returns the minimal period without scanning.
Cost: amortized `O(1)` on cache hits and sub-millisecond factorization on misses.

Role: Advance the factorized modulus by one Pisano step using prime-power lifting and LCM.

```nim
proc computeNextPisanoFactors(currentFactors: seq[PrimePower], nextFactors: var seq[PrimePower]) =
  nextFactors.setLen 0
  var primePeriodFactors: seq[PrimePower]
  for entryIdx in 0 ..< currentFactors.len:
    let basePrime = currentFactors[entryIdx].prime
    let baseExp = currentFactors[entryIdx].exponent
    getPisanoPrimeFactors(basePrime, primePeriodFactors)
    var boosted = false
    for periodIdx in 0 ..< primePeriodFactors.len:
      let factorPrime = primePeriodFactors[periodIdx].prime
      var factorExp = primePeriodFactors[periodIdx].exponent
      if factorPrime == basePrime and baseExp > 1'u32:
        factorExp = factorExp + (baseExp - 1'u32)
        boosted = true
      mergeLcm(nextFactors, factorPrime, factorExp)
    if not boosted and baseExp > 1'u32:
      mergeLcm(nextFactors, basePrime, baseExp - 1'u32)
```

For each prime power `p^e`, this merges `p^{e-1}` and `pi(p)` into `nextFactors` by keeping the maximum exponent per prime.
Keeping the number factored avoids factoring numbers larger than `2^32`.
Cost: `O(w^2)` where `w` is the number of distinct prime factors (at most `11` for `2.4 * 10^10`).

Role: Build the Pisano chain for one query and evaluate backward from `N`.

```nim
proc solveCase(stepCount, startVal, modulusVal: uint64): uint64 =
  if modulusVal == 1'u64:
    return 0'u64
  if stepCount == 0'u64:
    return startVal mod modulusVal
  if startVal <= 1'u64:
    return startVal
  if startVal == 5'u64:
    return 5'u64 mod modulusVal
  let steps = int(stepCount)
  var modChain = newSeq[uint64](steps + 1)
  modChain[0] = modulusVal
  var curFactors: seq[PrimePower]
  var nextFactors: seq[PrimePower]
  factorizeValue(modulusVal, curFactors)
  var chainIdx = 1
  while chainIdx <= steps:
    computeNextPisanoFactors(curFactors, nextFactors)
    let nextMod = evalFactorProduct(nextFactors)
    modChain[chainIdx] = nextMod
    if nextMod == modChain[chainIdx - 1]:
      inc chainIdx
      while chainIdx <= steps:
        modChain[chainIdx] = nextMod
        inc chainIdx
      break
    swap(curFactors, nextFactors)
    inc chainIdx
  var currentVal = startVal mod modChain[steps]
  var revIdx = steps - 1
  while revIdx >= 0:
    if currentVal <= 1'u64:
      return currentVal
    let pair = fibPairMod(currentVal, modChain[revIdx])
    currentVal = pair.fibCur
    dec revIdx
  currentVal
```

Short-circuits handle `K = 0`, `N <= 1`, `N = 5`, and fixed points where `pi(m) = m`.
The backward loop reduces `startVal` once by the deepest period and applies `fibPairMod` back down to `modChain[0] = M`.
Cost: `O(K log M)` for the backward walk plus chain setup.

Role: Parse unsigned integers from the bulk input buffer with no heap allocations.

```nim
proc nextUint64(inputData: string, scanPos: var int): uint64 {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    inc scanPos
  var parsed = 0'u64
  while scanPos < totalLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsed = parsed * 10'u64 + uint64(byteVal - firstDigitValue)
    inc scanPos
  parsed
```

Skipping non-digit bytes handles blank lines, tabs, spaces, and `CRLF` endings cleanly because all inputs are non-negative.
Cost: `O(1)` amortized per byte read.

Role: Read all input once, solve every query, and write answers in `256 KiB` blocks.

```nim
proc main() =
  pisanoCache.setLen hashSize
  var inputData = ""
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add ' '
  var scanPos = 0
  let testCount = nextUint64(inputData, scanPos)
  var outputBuffer = ""
  for caseIdx in 0'u64 ..< testCount:
    let stepCount = nextUint64(inputData, scanPos)
    let startVal = nextUint64(inputData, scanPos)
    let modulusVal = nextUint64(inputData, scanPos)
    let answer = solveCase(stepCount, startVal, modulusVal)
    outputBuffer.add $answer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Appending a space after each line keeps tokens separate across line breaks even when the last line lacks a newline.
Flushing only when `outputBuffer` reaches `flushBlockBytes` keeps output overhead tiny.
Cost: `O(input bytes + output bytes)`.

## Complexity

Total runtime is `O(T * (K log M + factor(M)))` and memory is `O(K + |pisanoCache|)`.

The table below splits time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Pisano chain per query | `O(K * w^2 + misses * M^(1/4) log M)` | `O(K + |pisanoCache|)` |
| Backward doubling per query | `O(K log M)` | `O(1)` |
| Buffered output | `O(output bytes)` | `O(256 KiB)` |
| Total | `O(T * K log M)` (after factorization) | `O(input bytes + |pisanoCache|)` |

Evaluating `F(K, N)` without Pisano periods grows as a power-like tower of height `K` and overflows both time and memory at `K = 3, N = 10`.
Takeaway: prime-factorized Pisano periods and safe fast doubling keep both time and memory tiny across all `10^3` queries.
