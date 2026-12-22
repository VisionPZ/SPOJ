# XC — Xavier is Learning to Count (SPOJ)

https://www.spoj.com/problems/XC/

## Problem

Given distinct positive integers (cards) and a tuple size `p` from 1 to 5, count strictly increasing `p`-tuples that sum to each positive integer `n`.

Input starts with the test case count. Each case gives `m` and `p` on one line, then `m` distinct positive card values on the next line.

Output `Case #k:` for each 1-indexed case. Follow with one `n: count` line for every positive `n` with a nonzero count, in ascending order, then a blank line.

This table lists the statement bounds and judge limits.

| Item | Limit |
| --- | --- |
| Test cases | About 120 (90% have all card values at most 100) |
| Card count `m` | Distinct positive integers, so `m <= 13000` |
| Tuple size `p` | `1 <= p <= 5` |
| Card value | `1 <= x <= 13000` |
| Time limit | 7 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Every sum stays at most `64990`, and every count fits in a 64-bit integer.

Sample input:

```text
3
3 3
1 2 3
5 4
1 3 5 6 7
10 3
1 2 3 4 5 6 7 8 9 10
```

Sample output:

```text
Case #1:
6: 1

Case #2:
15: 1
16: 1
17: 1
19: 1
21: 1

Case #3:
6: 1
7: 1
8: 2
9: 3
10: 4
11: 5
12: 7
13: 8
14: 9
15: 10
16: 10
17: 10
18: 10
19: 9
20: 8
21: 7
22: 5
23: 4
24: 3
25: 2
26: 1
27: 1

```

## Idea

Think of counting triples as throwing three dice and erasing every roll that shows a duplicate face. The program turns the cards into power-sum polynomials. It combines them under a Number Theoretic Transform (NTT, exact modular convolution) and drops repeats in one inverse pass.

For `p = 1`, each card appears once with count 1. One prime handles `p = 2` and `p = 3`. Two primes handle `p = 4` and `p = 5` via the Chinese Remainder Theorem (CRT).

A direct loop over all `p`-tuples takes up to `O(m^p)` time, which fails when `m = 13000` and `p = 5`. Evaluating the exact polynomial identity in frequency space cuts every large case to `O(N log N)` where `N <= 65536`.

## Why It Works

1. Define the `k`-th power-sum polynomial `P_k(z) = sum over cards x of z^(k * x)`.
2. For distinct cards, Newton's identities express `p! * e_p(z)` as a linear combination of products of `P_1` through `P_p`, where `e_p(z)` counts strictly increasing `p`-tuples by sum.
3. Because the identity holds in `Z[z]`, it also holds modulo `z^N - 1` whenever `N` is a power of two strictly greater than `maxSum` (the sum of the `p` largest cards).
4. Wrapping each `P_k` term to index `(k * x) mod N` keeps the polynomial size bounded by `N <= 65536` even when `p * maxCard >= N`.
5. No tuple sum exceeds `N - 1`, so `e_p(z) mod (z^N - 1)` equals the exact polynomial `e_p(z)` for every sum in `[minSum, maxSum]`.
6. For `p = 2` and `p = 3`, the scaled count `p! * e_p(n)` stays below `firstPrime = 998244353` (at most `1.69e8`), so one prime gives the exact answer.
7. For `p = 4` and `p = 5`, multiplying by the modular inverse of `p!` before CRT recovers `e_p(n)` directly. The maximum count is at most `C(13000, 4) / 5 < 2.38e14`, far below `firstPrime * secondPrime > 1.00e18`.

This table lists the exact identity used for each value of `p`.

| `p` | Scaled identity | Moduli | Forward NTTs |
| --- | --- | --- | --- |
| 1 | `e_1 = P_1` | none | 0 |
| 2 | `2 * e_2 = P_1^2 - P_2` | 1 | 1 |
| 3 | `6 * e_3 = P_1^3 - 3 * P_1 * P_2 + 2 * P_3` | 1 | 2 |
| 4 | `24 * e_4 = P_1^4 - 6 * P_1^2 * P_2 + 8 * P_1 * P_3 + 3 * P_2^2 - 6 * P_4` | 2 | 3 per prime |
| 5 | `120 * e_5 = P_1^5 - 10 * P_1^3 * P_2 + 20 * P_1^2 * P_3 + 15 * P_1 * P_2^2 - 30 * P_1 * P_4 - 20 * P_2 * P_3 + 24 * P_5` | 2 | 4 per prime |

The highest power-sum term `P_p` never enters an NTT; the program adds it directly to the inverse transform output.

This worked example evaluates `6 * e_3` for cards `[1, 2, 3, 4]` and `p = 3`.

| `n` | `P_1^3` | `3 * P_1 * P_2` | `2 * P_3` | `6 * e_3` | `e_3` |
| --- | --- | --- | --- | --- | --- |
| 3 | 1 | 3 | 2 | 0 | 0 |
| 4 | 3 | 3 | 0 | 0 | 0 |
| 5 | 6 | 6 | 0 | 0 | 0 |
| 6 | 10 | 6 | 2 | 6 | 1 |
| 7 | 12 | 6 | 0 | 6 | 1 |
| 8 | 12 | 6 | 0 | 6 | 1 |
| 9 | 10 | 6 | 2 | 6 | 1 |

Sums 3, 4, and 5 cancel because every ordered triple repeats a card. Sums 6 through 9 divide by 6 to count the four valid triples.

All intermediate products inside each prime stay below `1.01e18 < 2^63`, and CRT lifting satisfies `remFirst + liftFactor * firstPrime < 1.01e18 < 2^63`. The program never overflows 64-bit integers.

## Code

Input and transform buffers:

```nim
const firstPrime: uint64 = 998244353'u64
const secondPrime: uint64 = 1004535809'u64
const primitiveRoot: uint64 = 3'u64
const maxCardValue = 13000
const maxFftLen = 65536
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

type
  PolyBuf = array[maxFftLen, uint32]
  RootTable = array[maxFftLen, uint32]
```

These constants pin both NTT primes, the maximum card value, the maximum transform length `65536`, and the 256 KiB output block size. Using `uint32` arrays keeps each polynomial buffer at 256 KiB. Cost: `O(maxFftLen)` static storage.

Iterative NTT with compile-time prime modulus:

```nim
proc nttTransform[ModPrime: static[uint64]](values: var PolyBuf, roots: var RootTable,
                                            fftLen: int, invert: bool) =
  let modulus32 = (when ModPrime == firstPrime: 998244353'u32 else: 1004535809'u32)
  var idx = 0
  while idx < fftLen:
    let revIdx = int(bitRev[idx])
    if idx < revIdx:
      let savedVal = values[idx]
      values[idx] = values[revIdx]
      values[revIdx] = savedVal
    idx += 1
  var halfLen = 1
  while halfLen < fftLen:
    let blockStep = halfLen shl 1
    var blockStart = 0
    while blockStart < fftLen:
      var offset = 0
      while offset < halfLen:
        let leftPos = blockStart + offset
        let rightPos = leftPos + halfLen
        let leftVal = values[leftPos]
        let rightVal = uint32((uint64(values[rightPos]) * uint64(roots[halfLen + offset])) mod ModPrime)
        var sumVal = leftVal + rightVal
        if sumVal >= modulus32:
          sumVal -= modulus32
        values[leftPos] = sumVal
        if leftVal >= rightVal:
          values[rightPos] = leftVal - rightVal
        else:
          values[rightPos] = leftVal + modulus32 - rightVal
        offset += 1
      blockStart += blockStep
    halfLen = blockStep
  if invert:
    let invLen = modPow(uint64(fftLen), ModPrime - 2'u64, ModPrime)
    idx = 0
    while idx < fftLen:
      values[idx] = uint32((uint64(values[idx]) * invLen) mod ModPrime)
      idx += 1
```

Passing `ModPrime` as a static parameter lets the compiler replace every runtime division with a constant multiply. Precomputed `roots` avoid repeated modular exponentiation inside the butterfly loops. Cost: `O(fftLen * log fftLen)`.

Sparse power-sum packing and wrap-around:

```nim
  let wrapMask = fftLen - 1
  zeroMem(addr polyOne[0], fftLen * 4)
  if targetSize >= 3:
    zeroMem(addr polyTwo[0], fftLen * 4)
  if targetSize >= 4:
    zeroMem(addr polyThree[0], fftLen * 4)
  if targetSize >= 5:
    zeroMem(addr polyFour[0], fftLen * 4)
  var cardIdx = 0
  while cardIdx < cardCount:
    let cardVal = int(cards[cardIdx])
    polyOne[cardVal and wrapMask] += 1'u32
    if targetSize >= 3:
      polyTwo[(cardVal shl 1) and wrapMask] += 1'u32
    if targetSize >= 4:
      polyThree[(cardVal * 3) and wrapMask] += 1'u32
    if targetSize >= 5:
      polyFour[(cardVal shl 2) and wrapMask] += 1'u32
    cardIdx += 1
```

Using `and wrapMask` reduces every exponent modulo `fftLen`, and `+= 1'u32` handles multiple cards colliding after wrap-around. Only the arrays needed for the current `targetSize` are cleared and filled. Cost: `O(fftLen + cardCount)`.

Pointwise identity evaluation for `p = 5`:

```nim
    while freqIdx < fftLen:
      let freqOne = uint64(polyOne[freqIdx])
      let freqTwo = uint64(polyTwo[freqIdx])
      let freqThree = uint64(polyThree[freqIdx])
      let freqFour = uint64(polyFour[freqIdx])
      let sqOne = (freqOne * freqOne) mod ModPrime
      let cubeOne = (sqOne * freqOne) mod ModPrime
      let fifthOne = (cubeOne * sqOne) mod ModPrime
      let sqTwo = (freqTwo * freqTwo) mod ModPrime
      let termCubeTwo = ((10'u64 * cubeOne) mod ModPrime * freqTwo) mod ModPrime
      let termSqThree = ((20'u64 * sqOne) mod ModPrime * freqThree) mod ModPrime
      let termOneSqTwo = ((15'u64 * freqOne) mod ModPrime * sqTwo) mod ModPrime
      let termOneFour = ((30'u64 * freqOne) mod ModPrime * freqFour) mod ModPrime
      let termTwoThree = ((20'u64 * freqTwo) mod ModPrime * freqThree) mod ModPrime
      var accum = subMod[ModPrime](fifthOne, termCubeTwo)
      accum = addMod[ModPrime](accum, termSqThree)
      accum = addMod[ModPrime](accum, termOneSqTwo)
      accum = subMod[ModPrime](accum, termOneFour)
      accum = subMod[ModPrime](accum, termTwoThree)
      combined[freqIdx] = uint32(accum)
      freqIdx += 1
```

Each term multiplies two values below `ModPrime`, keeping products under `2^60`. Taking `mod ModPrime` at every step prevents overflow. Cost: `O(fftLen)`.

Sparse correction, division by `p!`, and CRT lifting:

```nim
  cardIdx = 0
  while cardIdx < cardCount:
    let cardVal = int(cards[cardIdx])
    let wrappedPos = (cardVal * targetSize) and wrapMask
    combined[wrappedPos] = uint32(addMod[ModPrime](uint64(combined[wrappedPos]), sparseCoeff))
    cardIdx += 1
  let invDivisor = modPow(divisor, ModPrime - 2'u64, ModPrime)
  var idx = 0
  while idx < fftLen:
    combined[idx] = uint32((uint64(combined[idx]) * invDivisor) mod ModPrime)
    idx += 1
```

Adding the sparse `P_p` term in the time domain removes one full NTT per prime. Multiplying by `invDivisor` gives exact residues of `e_p(n)` modulo each prime. Cost: `O(cardCount + fftLen)`.

```nim
          while sumValue <= maxSum:
            let remFirst = uint64(combinedFirst[sumValue])
            let remSecond = uint64(combinedSecond[sumValue])
            let diffVal = subMod[secondPrime](remSecond, remFirst mod secondPrime)
            let liftFactor = (diffVal * invFirstModSecond) mod secondPrime
            let wayCount = remFirst + liftFactor * firstPrime
            if wayCount > 0'u64:
              outputBuffer.add $sumValue
              outputBuffer.add ": "
              outputBuffer.add $wayCount
              outputBuffer.add '\n'
              flushIfFull(outputBuffer)
            sumValue += 1
```

Because `wayCount` is strictly below `firstPrime * secondPrime`, the two-prime lift produces the unique exact integer count. Scanning only `[minSum, maxSum]` skips impossible sums. Cost: `O(maxSum - minSum)`.

Fast bulk input and buffered output:

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal >= 0 and digitVal <= 9:
      break
    scanPos += 1
  var parsedVal = 0
  while scanPos < totalLen:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal < 0 or digitVal > 9:
      break
    parsedVal = parsedVal * 10 + digitVal
    scanPos += 1
  result = parsedVal
```

The scanner skips spaces, tabs, blank lines, and carriage returns without allocating per-token strings. Output appends into `outputBuffer` and flushes in 256 KiB blocks. Cost: `O(inputBytes + outputBytes)`.

## Complexity

This table gives cost by phase for `m` cards, tuple size `p`, and transform size `N <= 65536`.

| Phase | Time | Space |
| --- | --- | --- |
| Root table precomputation (once) | `O(maxFftLen)` | `O(maxFftLen)` |
| Input scan and bounds | `O(m)` | `O(m)` |
| `p = 1` presence sweep | `O(m + maxCard)` | `O(maxCard)` |
| `p = 2, 3` single-prime NTT | `O(p * N log N)` | `O(N)` |
| `p = 4, 5` two-prime NTT and CRT | `O(p * N log N)` | `O(N)` |
| Output formatting | `O(maxSum)` | `O(flushBlockBytes)` |
| Total per case | `O(m + p * N log N)` | `O(maxFftLen)` |

The largest allowed case uses `N = 65536` and `p = 5`, requiring 8 forward and 2 inverse NTTs across both primes.

Big O: `O(T * N log N)` total time for `T` cases (with `N <= 65536`) and `O(N + inputBytes)` memory.

Naive enumeration of strictly increasing `p`-tuples takes `O(m^p)` time per case. That hits about `3 * 10^18` steps when `m = 13000` and `p = 5`.
