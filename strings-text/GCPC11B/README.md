# GCPC11B — Genetic Fraud (SPOJ)

Problem statement: https://www.spoj.com/problems/GCPC11B/

## Problem

Given two lowercase strings of length `N`, check whether they share two equal-length substrings of length at least `N / 2`.
Every paired letter in those substrings must differ by at most `1`.
Print `POSITIVE` when such a pair exists, and `NEGATIVE` otherwise.

The first line holds the test case count `C`.
Each test case gives an integer `N`, followed by two strings of `N` lowercase letters from `'a'` to `'z'`.
Output one line per case containing `POSITIVE` or `NEGATIVE`.

This table lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `C` | `1 <= C <= 1000` |
| String length `N` | `1 <= N <= 1000` |
| Alphabet | lowercase `'a'` to `'z'` |
| Required region length `T` | `ceil(N / 2) = (N + 1) div 2` |
| Time limit | 2,989 ms |
| Memory limit | 1,536 MB |
| Source size cap | 50,000 bytes |

Because `N` can be odd, a region of length `L` satisfies `L >= N / 2` exactly when `2 * L >= N`.

Sample input:

```text
3
4
aaaa
bbcc
8
iacdefgh
abeaaaaa
8
iacdefgh
abeafaaa
```

Sample output:

```text
POSITIVE
NEGATIVE
NEGATIVE
```

## Idea

Think of checking 64 shifted copies of the second string at once like sliding a 64-window card across a ledger.
A precomputed bit mask (`nearMask`) marks every position in the second string within distance `1` of each letter.
We split each 64-shift block at `T` and pair suffix ANDs with prefix ANDs in `O(N)` word steps.

A naive check costs `O(N^3)` per case.
A single-diagonal scan still performs up to `7.5 * 10^8` character checks across `1000` max cases.
Packing 64 diagonals per `uint64` shrinks worst-case work to `16 * 1000` word steps per case.

## Why It Works

1. Two regions `a[s..s+T-1]` and `b[t..t+T-1]` share a fixed diagonal shift `d = t - s`.
2. Valid starts satisfy `0 <= s, t <= N - T`, so `d` stays inside `[-(N - T), +(N - T)]`.
3. Padding `nearMask` with `padBits = 1024` zero bits on both ends forces out-of-range reads `i + d` to return `0`.
4. Setting bit `j + padBits` for `b[j]` and its neighbors captures `|a[i] - b[j]| <= 1` without `'a'`-to-`'z'` wraparound.
5. Shifting `nearMask[a[i]]` right by `i + shiftStart + padBits` packs 64 diagonal match bits into one `uint64` mask `M[i]`.
6. Because `T = (N + 1) div 2`, we have `N - T <= T`. Every window `[s, s + T - 1]` crosses `T`, except `s = 0` and even-`N` `s = T`.
7. Therefore `suffixArr[s] and prefixMask` equals the exact bitwise AND across `M[s..s+T-1]` for every overlap start `1 <= s <= min(T - 1, N - T)`.

This table summarizes each term used by the algorithm.

| Term | Meaning |
| :--- | :--- |
| `requiredLength` | Minimum similar substring length `(N + 1) shr 1` |
| `maxShift` | Maximum diagonal offset `N - requiredLength` |
| `padBits` | Zero padding of `1024` bits before index `0` in `nearMask` |
| `nearMask[letter]` | Bitset of positions in the second string within distance `1` of `letter` |
| `suffixArr[pos]` | Bitwise AND of match masks from `pos` through `requiredLength - 1` |
| `prefixMask` | Running bitwise AND of match masks from `requiredLength` through `rightPos` |
| `deadLimit` | Highest index where `suffixMask` hits `0`, skipping all smaller starts |

Tracking `prevLastWord` lets each case clear only the words written by previous cases.

Here is the script-generated match pattern for the first sample case `a = "aaaa"`, `b = "bbcc"` (`N = 4`, `T = 2`).

| Shift `d = t - s` | Match bits for `i = 0..3` | Longest run of `1`s | Meets `T = 2` |
| :--- | :--- | :--- | :--- |
| `-2` | `0011` | `2` | yes |
| `-1` | `0110` | `2` | yes |
| `0` | `1100` | `2` | yes |
| `+1` | `1000` | `1` | no |
| `+2` | `0000` | `0` | no |

Shifts `-2`, `-1`, and `0` each hold two consecutive `1` bits, so the verdict is `POSITIVE`.

## Code

The entire program lives in one Nim source file with bulk input, flat arrays, and block-buffered output.

**Constants and reusable buffers** define the padded bitsets and the `256 KiB` output block.

```nim
const
  alphabetSize = 26
  maxWordCount = 48
  padBits = 1024
  padWords = 16
  maxStringLength = 1005
  maxHalfLength = 512
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  firstLetterValue = 97
```

Each `nearMask` row holds `48` `uint64` words (`3072` bits), keeping all shifted reads inside bounds.
The whole working state stays under `15 KB` in flat static arrays.

**Loading the second string** clears previously used words and sets bits for each letter and its immediate neighbors.

```nim
proc loadSecondSeq(seqLength: int) {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  let lastWord = (seqLength - 1 + padBits) shr 6
  let clearEnd = (if lastWord > prevLastWord: lastWord else: prevLastWord)
  for letter in 0 ..< alphabetSize:
    for wordIdx in padWords .. clearEnd:
      nearMask[letter][wordIdx] = 0'u64
  prevLastWord = lastWord
  for idx in 0 ..< seqLength:
    let letter = int(inputData[scanPos + idx]) - firstLetterValue
    let bitPos = idx + padBits
    let wordIdx = bitPos shr 6
    let bitFlag = 1'u64 shl (bitPos and 63)
    nearMask[letter][wordIdx] = nearMask[letter][wordIdx] or bitFlag
    if letter > 0:
      nearMask[letter - 1][wordIdx] = nearMask[letter - 1][wordIdx] or bitFlag
    if letter < alphabetSize - 1:
      nearMask[letter + 1][wordIdx] = nearMask[letter + 1][wordIdx] or bitFlag
  scanPos += seqLength
```

Guarding `letter > 0` and `letter < alphabetSize - 1` keeps `'a'` and `'z'` separate.
Clearing only `padWords .. clearEnd` costs at most `26 * 16` word stores per case.

**Unaligned 64-bit window read** extracts 64 diagonal match bits starting at any bit position.

```nim
proc maskAt(letter: int, bitPos: int): uint64 {.inline.} =
  let wordIdx = bitPos shr 6
  let bitOffset = bitPos and 63
  if bitOffset == 0:
    nearMask[letter][wordIdx]
  else:
    (nearMask[letter][wordIdx] shr bitOffset) or
      (nearMask[letter][wordIdx + 1] shl (64 - bitOffset))
```

Branching on `bitOffset == 0` avoids an undefined shift by `64`.
Each call executes in `O(1)` time.

**64-diagonal window test** builds `suffixArr` backward from `requiredLength - 1`, then sweeps `prefixMask` forward across the right half.

```nim
proc hasSimilarHalf(seqLength: int): bool =
  let requiredLength = (seqLength + 1) shr 1
  let maxShift = seqLength - requiredLength
  var shiftStart = -maxShift
  while shiftStart <= maxShift:
    var suffixMask = maskAt(firstSeq[requiredLength - 1], requiredLength - 1 + shiftStart + padBits)
    suffixArr[requiredLength - 1] = suffixMask
    var deadLimit = -1
    var leftPos = requiredLength - 2
    while leftPos >= 0:
      suffixMask = suffixMask and maskAt(firstSeq[leftPos], leftPos + shiftStart + padBits)
      if suffixMask == 0'u64:
        deadLimit = leftPos
        break
      suffixArr[leftPos] = suffixMask
      dec leftPos
    if deadLimit < 0 and suffixArr[0] != 0'u64:
      return true
    if requiredLength < seqLength:
      var prefixMask = not 0'u64
      let lastOverlapStart = (if maxShift < requiredLength - 1: maxShift else: requiredLength - 1)
      var rightPos = requiredLength
      while rightPos < seqLength:
        prefixMask = prefixMask and maskAt(firstSeq[rightPos], rightPos + shiftStart + padBits)
        if prefixMask == 0'u64:
          break
        let startPos = rightPos - requiredLength + 1
        if startPos <= lastOverlapStart and startPos > deadLimit:
          if (suffixArr[startPos] and prefixMask) != 0'u64:
            return true
        inc rightPos
      if maxShift == requiredLength and prefixMask != 0'u64:
        return true
    shiftStart += 64
  false
```

Breaking when `suffixMask` or `prefixMask` reaches `0` stops dead diagonal blocks early.
The final `maxShift == requiredLength` check covers the start index `s = T` when `N` is even.

## Complexity

Let `w = 64` be the machine word width and `Sigma = 26` be the alphabet size.

This table breaks down time and space across each phase for one test case.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Clear and build `nearMask` | `O(Sigma * N / w + N)` | `O(Sigma * N / w)` |
| 64-diagonal suffix/prefix sweep | `O(N^2 / w)` | `O(N)` |
| Input read and output buffer | `O(N)` | `O(input + flushBlockBytes)` |
| Total per case | `O(N^2 / w)` | `O(N + Sigma * N / w)` |

Across `C` cases, total time is `O(C * N^2 / 64)`.
Working memory stays around `15 KB` plus the input buffer.
Naive substring comparison takes `O(C * N^3)`, and single-diagonal scanning takes `O(C * N^2)`.
