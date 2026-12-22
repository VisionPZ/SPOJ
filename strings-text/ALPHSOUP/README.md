# ALPHSOUP — Alphabet Soup (SPOJ)

https://www.spoj.com/problems/ALPHSOUP/

## Problem

A circle holds `P` distinct pasta positions given by angles in millidegrees from `0` to `359999`. Each position gets one of `S` symbol shapes, and two plates count as equal when one rotation matches both positions and symbols.

Output the number of distinct plates modulo `100000007` (a prime) for each test case. Blank lines separate cases, and a line with `-1 -1` ends the input.

The table below lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| Symbol shapes `S` | `2 <= S <= 1000` |
| Piece count `P` | `1 <= P <= 360000` (all angles distinct) |
| Angle `A` | `0 <= A < 360000` millidegrees |
| Modulus `M` | `100000007` (prime) |
| Time limit | `1.710 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every angle fits in `[0, 359999]`, so `P` never exceeds `360000`.

Sample input:

```text
2 4
0
90000
180000
270000

100 5
0
45000
90000
180000
270000

-1 -1
```

Sample output:

```text
6
99999307
```

## Idea

Sort the angles into clockwise gaps, find the shortest repeating gap pattern, and count colorings by rotational symmetry like turning a beaded necklace. A linear prefix scan finds the symmetry order `K` in `O(P)` time. Burnside's lemma (averaging colorings fixed by each valid rotation) then sums over divisors of `K`. A naive search enumerates all `S^P` plates, which explodes past `1000^5` even on small inputs.

This turns an exponential coloring problem into a fast pass over gaps and at most a few dozen divisor terms.

## Why It Works

1. A rotation matches the occupied angles if and only if it shifts the cyclic list of gaps `gapValues` onto itself.
2. The KMP prefix table `prefixLen` computes `candidatePeriod = P - prefixLen[P - 1]`. By the periodicity lemma, `gapValues` repeats a shorter block only when `P mod candidatePeriod == 0`.
3. When `periodLen` divides `P`, the symmetry group has order `symmetryCount = P div periodLen` and shifts indices by multiples of `periodLen`.
4. Shifting by `step * periodLen` splits the `P` pieces into `periodLen * gcd(symmetryCount, step)` independent cycles that must each share one symbol.
5. Grouping steps by `divValue = symmetryCount / gcd(symmetryCount, step)` counts how many steps share each cycle count using Euler's totient `phi(divValue)`.
6. Because `symmetryCount <= 360000 < 100000007`, the modular inverse of `symmetryCount` always exists via `symmetryCount^(M - 2) mod M`.
7. Reflections do not count because only rotations around the center preserve clockwise order.

Each term in the counting formula plays a distinct role.

| Term | Meaning |
| --- | --- |
| `gapValues[i]` | Clockwise distance to the next piece, wrapping around `360000` |
| `periodLen` | Shortest block length that repeats around the full gap list |
| `symmetryCount` | Number of valid rotations, equal to `P div periodLen` |
| `cycleBase` | Symbol choices for one full block, `S^periodLen mod M` |
| `divTotients[divIdx]` | Number of rotations with step divisor `divValues[divIdx]` |
| `cycleCount` | Independent block cycles, `symmetryCount div divValues[divIdx]` |
| `inverseSym` | Modular inverse of `symmetryCount` modulo `100000007` |

All intermediate products stay below `M^2 < 1.1e16`, so 64-bit integers never overflow.

Consider the first sample with `S = 2` and angles `[0, 90000, 180000, 270000]`. The gaps are `[90000, 90000, 90000, 90000]`, giving `periodLen = 1`, `symmetryCount = 4`, and `cycleBase = 2^1 = 2`.

| `divValues` | `phi` | `cycleCount` | `cycleBase^cycleCount` | Contribution |
| --- | --- | --- | --- | --- |
| `1` | `1` | `4` | `16` | `16` |
| `2` | `1` | `2` | `4` | `4` |
| `4` | `2` | `1` | `2` | `4` |

Summing gives `24`, and multiplying by `4^(-1) mod 100000007 = 25000002` yields `6`.

Consider the second sample with `S = 100` and angles `[0, 45000, 90000, 180000, 270000]`. The gaps are `[45000, 45000, 90000, 90000, 90000]`, so `prefixLen` ends at `0` and `symmetryCount = 1`. The result is `100^5 mod 100000007 = 99999307`.

Consider a multi-piece motif with `S = 3` and angles `[0, 10000, 180000, 190000]`. The gaps `[10000, 170000, 10000, 170000]` give `periodLen = 2`, `symmetryCount = 2`, and `cycleBase = 3^2 = 9`. Summing `1 * 9^2 + 1 * 9^1 = 90` and dividing by `2` yields `45`.

## Code

Bulk input loader reads stdin into one growing string buffer in 256 KiB chunks.

```nim
proc loadInput(inputData: var string) =
  inputData = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let gotBytes = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if gotBytes <= 0:
      break
    totalBytes = totalBytes + gotBytes
  inputData.setLen(totalBytes)
```

Chunked `readBuffer` avoids per-line allocation and handles blank lines or missing trailing newlines. Total cost is `O(input bytes)`.

Signed integer scanner walks `inputData` by index `scanPos` with zero allocations.

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] != '-' and
      (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  if scanPos >= dataLen:
    return false
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    scanPos = scanPos + 1
  var totalValue: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    totalValue = totalValue * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos = scanPos + 1
  if isNegative:
    parsedValue = -totalValue
  else:
    parsedValue = totalValue
  return true
```

Keeping the `'-'` branch preserves the `-1 -1` sentinel instead of skipping the minus sign. Each input byte is visited once.

Binary exponentiation computes `baseValue^exponentValue mod 100000007` in 64-bit integers.

```nim
proc modPow(baseValue, exponentValue: int64): int64 =
  var powerResult: int64 = 1
  var currentBase = baseValue mod modulus
  var remainingExp = exponentValue
  while remainingExp > 0:
    if (remainingExp and 1) != 0:
      powerResult = (powerResult * currentBase) mod modulus
    currentBase = (currentBase * currentBase) mod modulus
    remainingExp = remainingExp shr 1
  return powerResult
```

Reducing `baseValue` upfront avoids overflow even for large bases. The loop runs `O(log exponentValue)` steps.

Hybrid angle sorter matches each regime of `pieceCount`.

```nim
proc sortAngles(
  angles: var seq[int32],
  pieceCount: int,
  scratch: var seq[int32],
  angleStamp: var seq[int32],
  currentStamp: var int32,
  buckets: var array[radixBuckets, int32]
) =
  if pieceCount <= insertionThreshold:
    for rightIdx in 1 ..< pieceCount:
      let keyAngle = angles[rightIdx]
      var insertIdx = rightIdx - 1
      while insertIdx >= 0 and angles[insertIdx] > keyAngle:
        angles[insertIdx + 1] = angles[insertIdx]
        insertIdx = insertIdx - 1
      angles[insertIdx + 1] = keyAngle
    return

  if pieceCount >= stampThreshold:
    if currentStamp == high(int32):
      for i in 0 ..< fullCircleUnits:
        angleStamp[i] = 0
      currentStamp = 0
    currentStamp = currentStamp + 1
    let stampMark = currentStamp
    for i in 0 ..< pieceCount:
      angleStamp[int(angles[i])] = stampMark
    var writeIdx = 0
    for angleVal in 0 ..< fullCircleUnits:
      if angleStamp[angleVal] == stampMark:
        angles[writeIdx] = int32(angleVal)
        writeIdx = writeIdx + 1
    return

  for b in 0 ..< radixBuckets:
    buckets[b] = 0
  for i in 0 ..< pieceCount:
    let lowDigit = int(angles[i]) and radixMask
    buckets[lowDigit] = buckets[lowDigit] + 1
  var runningOffset: int32 = 0
  for b in 0 ..< radixBuckets:
    let bucketSize = buckets[b]
    buckets[b] = runningOffset
    runningOffset = runningOffset + bucketSize
  for i in 0 ..< pieceCount:
    let angleVal = angles[i]
    let lowDigit = int(angleVal) and radixMask
    scratch[int(buckets[lowDigit])] = angleVal
    buckets[lowDigit] = buckets[lowDigit] + 1

  for b in 0 ..< radixBuckets:
    buckets[b] = 0
  for i in 0 ..< pieceCount:
    let highDigit = int(scratch[i]) shr radixBits
    buckets[highDigit] = buckets[highDigit] + 1
  runningOffset = 0
  for b in 0 ..< radixBuckets:
    let bucketSize = buckets[b]
    buckets[b] = runningOffset
    runningOffset = runningOffset + bucketSize
  for i in 0 ..< pieceCount:
    let angleVal = scratch[i]
    let highDigit = int(angleVal) shr radixBits
    angles[int(buckets[highDigit])] = angleVal
    buckets[highDigit] = buckets[highDigit] + 1
```

Small cases use insertion sort (`pieceCount <= 64`), and huge cases use the reusable `angleStamp` array (`pieceCount >= 32768`) without clearing it between cases. Middle cases use two 10-bit radix passes (`1024 * 1024 > 360000`) with no recursion.

Period finder builds the cyclic gaps and runs the KMP prefix function.

```nim
proc findPeriod(
  sortedAngles: seq[int32],
  pieceCount: int,
  gapValues: var seq[int32],
  prefixLen: var seq[int32]
): int =
  if pieceCount == 1:
    return 1
  if pieceCount == fullCircleUnits:
    return 1
  for i in 0 ..< pieceCount - 1:
    gapValues[i] = sortedAngles[i + 1] - sortedAngles[i]
  gapValues[pieceCount - 1] =
    sortedAngles[0] + int32(fullCircleUnits) - sortedAngles[pieceCount - 1]
  prefixLen[0] = 0
  var matchedLen = 0
  for idx in 1 ..< pieceCount:
    let currentGap = gapValues[idx]
    while matchedLen > 0 and currentGap != gapValues[matchedLen]:
      matchedLen = int(prefixLen[matchedLen - 1])
    if currentGap == gapValues[matchedLen]:
      matchedLen = matchedLen + 1
    prefixLen[idx] = int32(matchedLen)
  let candidatePeriod = pieceCount - int(prefixLen[pieceCount - 1])
  if pieceCount mod candidatePeriod == 0:
    return candidatePeriod
  return pieceCount
```

Checking `pieceCount mod candidatePeriod == 0` rejects partial borders that do not tile the whole circle. The scan runs in `O(pieceCount)` time.

Burnside counter factors `symmetryCount`, expands divisor-totient pairs without recursion, and divides modulo `100000007`.

```nim
proc countPlates(
  symbolCount: int64,
  periodLen: int,
  symmetryCount: int,
  factorPrimes: var array[maxPrimeFactors, int],
  factorExps: var array[maxPrimeFactors, int],
  divValues: var array[maxDivisorCount, int],
  divTotients: var array[maxDivisorCount, int]
): int64 =
  let cycleBase = modPow(symbolCount, int64(periodLen))
  if symmetryCount == 1:
    return cycleBase

  var remaining = symmetryCount
  var factorCount = 0
  var divisor = 2
  while divisor * divisor <= remaining:
    if remaining mod divisor == 0:
      var exponent = 0
      while remaining mod divisor == 0:
        remaining = remaining div divisor
        exponent = exponent + 1
      factorPrimes[factorCount] = divisor
      factorExps[factorCount] = exponent
      factorCount = factorCount + 1
    divisor = divisor + 1
  if remaining > 1:
    factorPrimes[factorCount] = remaining
    factorExps[factorCount] = 1
    factorCount = factorCount + 1

  var divCount = 1
  divValues[0] = 1
  divTotients[0] = 1
  for factorIdx in 0 ..< factorCount:
    let primeVal = factorPrimes[factorIdx]
    let expVal = factorExps[factorIdx]
    let prevCount = divCount
    var primePower = 1
    var phiFactor = 1
    for expStep in 1 .. expVal:
      primePower = primePower * primeVal
      if expStep == 1:
        phiFactor = primeVal - 1
      else:
        phiFactor = phiFactor * primeVal
      for prevIdx in 0 ..< prevCount:
        divValues[divCount] = divValues[prevIdx] * primePower
        divTotients[divCount] = divTotients[prevIdx] * phiFactor
        divCount = divCount + 1

  var totalSum: int64 = 0
  for divIdx in 0 ..< divCount:
    let cycleCount = symmetryCount div divValues[divIdx]
    let termVal = modPow(cycleBase, int64(cycleCount))
    totalSum = (totalSum + int64(divTotients[divIdx]) * termVal) mod modulus

  let inverseSym = modPow(int64(symmetryCount), modulus - 2)
  return (totalSum * inverseSym) mod modulus
```

Expanding from `prevCount` visits each divisor of `symmetryCount` once and multiplies `totient` by `primeVal^(expStep - 1) * (primeVal - 1)`. Because `symmetryCount` divides `360000`, `divCount` is at most `105`.

Buffered output loop appends answers into `outputBuffer` and flushes every 256 KiB.

```nim
    outputBuffer.add($plateCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Reusing `outputBuffer` with `setLen(0)` keeps memory bounded while cutting write calls. The loop also skips sorting when `pieceCount == fullCircleUnits`.

## Complexity

Let `P` be the piece count and `K` be the symmetry order (`K | 360000`). Its divisor count `d(K)` is at most `105`.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input scan | `O(input bytes)` | `O(input bytes)` |
| Sort angles | `O(P)` radix/stamp, `O(P^2)` only for `P <= 64` | `O(360000)` reused |
| Gap list and KMP | `O(P)` | `O(360000)` reused |
| Factor `K` and Burnside sum | `O(sqrt(K) + d(K) log K)` | `O(d(K))` |
| Buffered output | `O(output bytes)` | `O(256 KiB)` |
| Total per case | `O(P + sqrt(K) + d(K) log K)` | `O(360000)` fixed tables |

Enumerating every coloring directly takes `O(S^P * K)` time, while grouping by symmetry runs linearly in the input size.
