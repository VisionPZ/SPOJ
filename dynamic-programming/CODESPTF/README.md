# CODESPTF — Palindromes (SPOJ)

<https://www.spoj.com/problems/CODESPTF/>

## Problem

Given a string, you repeatedly pick two distinct positions uniformly at random and swap their characters until the string reads the same forward and backward.
Compute the expected number of swaps required for each string.

The first line holds `T`, the number of test cases.
Each of the next `T` lines holds one lowercase string of length 1 to 8 that can be rearranged into a palindrome.
Print one expected value per line, rounded to 4 decimal places.

The table lists the bounds from the statement.

| Item | Bound |
|---|---|
| Test cases `T` | At most 10000 |
| String length `n` | At most 8 |
| Alphabet | Lowercase `'a'` through `'z'` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

The short string length lets us collapse all equivalent arrangements into a tiny state graph.

Sample input:

```
4
b
bb
abb
cbaabbb
```

Sample output:

```
0.0000
0.0000
3.0000
59.3380
```

## Idea

Think of a string as folded in half so each character sits across from its mirror partner, like socks paired in a drawer.
Swapping positions inside one mirror pair changes nothing, and reordering the pairs changes nothing.
We collapse each string into a canonical multiset of unordered mirror pairs (plus the center character for odd length).

Each letter-count pattern has at most 7 reduced states, so we solve a tiny linear system per pattern and cache every state.
A naive Markov chain over all string permutations creates up to 2520 equations instead of at most 6.
Collapsing mirror symmetry turns a large sparse system into tiny dense matrices solved on demand.

## Why It Works

Five structural facts justify the state reduction and solver.

1. A string of length `n <= 8` that can form a palindrome has at most one letter with odd frequency.
   This caps distinct letters at 4 (`1+2+2+2=7` and `2+2+2+2=8`).
2. Reordering the mirror pairs `(s[i], s[n - 1 - i])` leaves the distribution of random swaps unchanged.
   Every cross-pair swap replaces two unordered pairs with the same two swapped pairs regardless of index.
3. Relabeling the distinct letters in any permutation leaves the palindrome condition and swap probabilities unchanged.
   Minimizing the packed tuple over all at most `4! = 24` permutations gives a unique canonical key.
4. Let `M = n*(n-1)/2` be the total swap count.
   Each non-palindrome state `u` satisfies `M*E[u] = M + sum(E[v])` over all single swaps to state `v`.
   Every palindrome state has `E[p] = 0`, leaving a strictly diagonally dominant system of size at most `6x6`.
5. Across all 25 valid letter-count partitions for `n <= 8`, only 71 canonical states exist.
   The closest exact answer to any `.xxxx5` rounding boundary is `17.694444...`, so IEEE-754 `float64` rounds every case accurately.

The table defines the key terms used in the solver.

| Term | Meaning |
|---|---|
| `distinctCount` | Number of unique characters in the string (at most 4) |
| `leftChars`, `rightChars` | Characters sitting on opposite sides of each mirror pair |
| `midChar` | Center character label for odd length, or `-1` for even length |
| `canonicalStateKey` | Minimum packed 23-bit integer across all letter permutations |
| `unknownCount` | Number of non-palindrome states in the current partition (at most 6) |
| `totalSwaps` | Total unordered position pairs `n * (n - 1) / 2` |

Each term maps directly to one small fixed-size array with zero heap allocation inside the solver.

For the sample string `cbaabbb` (partition `4, 2, 1`, `M = 21` swaps), the reduced Markov graph contains 7 states.

| Representative | Canonical pair key `(mid+1, pairs)` | Exact `E` | Rounded |
|---|---|---|---|
| `abacaba` | `(0, ((1, 1), (1, 1), (2, 2)))` | `0` | `0.0000` |
| `aaacbba` | `(0, ((1, 1), (1, 2), (1, 2)))` | `1274/27` | `47.1852` |
| `abaaabc` | `(0, ((0, 0), (0, 1), (2, 2)))` | `6041/108` | `55.9352` |
| `acababa` | `(0, ((0, 1), (2, 2), (2, 2)))` | `1015/18` | `56.3889` |
| `baaaabc` | `(0, ((0, 0), (0, 1), (1, 2)))` | `12817/216` | `59.3380` |
| `aaababc` | `(0, ((0, 1), (1, 1), (1, 2)))` | `12817/216` | `59.3380` |
| `aaaabbc` | `(0, ((0, 1), (0, 1), (0, 2)))` | `6433/108` | `59.5648` |

The sample `cbaabbb` normalizes to `(0, ((0,1), (1,1), (1,2)))`, yielding `12817/216`, which prints as `59.3380`.

## Code

**Canonical pair packing.** This function relabels mirror pairs with one permutation, sorts them, and packs the state into a `uint32`.

```nim
proc packWithPerm(
  leftChars: array[4, int8];
  rightChars: array[4, int8];
  halfLen: int;
  midChar: int8;
  length: int;
  perm: array[4, int8]
): uint32 {.inline.} =
  var encodedPairs: array[4, uint8]
  for idx in 0 ..< halfLen:
    var first = int(perm[int(leftChars[idx])])
    var second = int(perm[int(rightChars[idx])])
    if first > second:
      let temp = first
      first = second
      second = temp
    encodedPairs[idx] = uint8((first shl 2) or second)
  for idx in 1 ..< halfLen:
    let keyVal = encodedPairs[idx]
    var shiftIdx = idx - 1
    while shiftIdx >= 0 and encodedPairs[shiftIdx] > keyVal:
      encodedPairs[shiftIdx + 1] = encodedPairs[shiftIdx]
      dec shiftIdx
    encodedPairs[shiftIdx + 1] = keyVal
  let midCode = if midChar >= 0'i8: uint32(perm[int(midChar)]) + 1'u32 else: 0'u32
  result = (uint32(length) shl 19) or
    (midCode shl 16) or
    (uint32(encodedPairs[0]) shl 12) or
    (uint32(encodedPairs[1]) shl 8) or
    (uint32(encodedPairs[2]) shl 4) or
    uint32(encodedPairs[3])
```

The loop runs at most 4 times, so insertion sort takes only a few integer compares.
Encoding each unordered pair in 4 bits prevents collisions between distinct multisets.
Including `length` in the top bits ensures states of different lengths never collide in the cache.

**Linear system solve.** This loop builds the augmented matrix for one partition and runs Gauss-Jordan elimination with partial pivoting.

```nim
  for pivotCol in 0 ..< unknownCount:
    var bestRow = pivotCol
    var bestAbs = abs(matrix[pivotCol][pivotCol])
    for candRow in pivotCol + 1 ..< unknownCount:
      let candAbs = abs(matrix[candRow][pivotCol])
      if candAbs > bestAbs:
        bestAbs = candAbs
        bestRow = candRow
    if bestRow != pivotCol:
      for col in pivotCol .. unknownCount:
        let tempVal = matrix[pivotCol][col]
        matrix[pivotCol][col] = matrix[bestRow][col]
        matrix[bestRow][col] = tempVal
    let pivotVal = matrix[pivotCol][pivotCol]
    for col in pivotCol .. unknownCount:
      matrix[pivotCol][col] /= pivotVal
    for elimRow in 0 ..< unknownCount:
      if elimRow == pivotCol:
        continue
      let factor = matrix[elimRow][pivotCol]
      if factor != 0.0:
        for col in pivotCol .. unknownCount:
          matrix[elimRow][col] -= factor * matrix[pivotCol][col]
```

Because `unknownCount <= 6`, elimination executes at most a few hundred floating-point operations per partition.
Partial pivoting preserves numerical stability even though the Markov matrix is already diagonally dominant.
Every state discovered during BFS is cached together, so each partition is solved at most once.

**Fixed-point decimal output.** This helper rounds a non-negative `float64` to 4 decimal places and writes digits into the output buffer.

```nim
proc appendFixed4(expectedValue: float64) =
  if outputLen + 16 > OutputBufferCap:
    flushOutput()
  let scaled = int64(expectedValue * 10000.0 + 0.5)
  var wholePart = scaled div 10000
  let fracPart = scaled mod 10000
  var digitBuf: array[12, char]
  var digitCount = 0
  if wholePart == 0:
    digitBuf[0] = '0'
    digitCount = 1
  else:
    while wholePart > 0:
      digitBuf[digitCount] = chr(ord('0') + int(wholePart mod 10))
      wholePart = wholePart div 10
      inc digitCount
  for idx in countdown(digitCount - 1, 0):
    outputBuffer[outputLen] = digitBuf[idx]
    inc outputLen
  outputBuffer[outputLen] = '.'
  inc outputLen
  outputBuffer[outputLen] = chr(ord('0') + int(fracPart div 1000))
  outputBuffer[outputLen + 1] = chr(ord('0') + int((fracPart div 100) mod 10))
  outputBuffer[outputLen + 2] = chr(ord('0') + int((fracPart div 10) mod 10))
  outputBuffer[outputLen + 3] = chr(ord('0') + int(fracPart mod 10))
  outputBuffer[outputLen + 4] = '\n'
  outputLen += 5
```

Adding `0.5` before integer truncation avoids locale-dependent formatting calls and library overhead.
All valid answers stay at least `5.5e-6` away from every `.xxxx5` midpoint, preventing rounding mismatches.
Writing directly into the 256 KB buffer flushes all `T` answers in a single write call.

## Complexity

The phase table breaks down time and space across input reading, solving, caching, and output.

| Phase | Time | Space |
|---|---|---|
| Input read | One pass over input bytes | Input byte buffer |
| Partition solves (at most 25) | Small fixed constant per partition | Fixed `16 x 17` matrix and 256-slot cache |
| Per query lookup | At most 24 permutations of 4 pairs | Stack arrays only |
| Output | One buffered write per 256 KB block | 256 KB output buffer |

Total solve work across all partitions is independent of `T`.

The table summarizes the overall asymptotic bounds.

| Measure | Big O |
|---|---|
| Time | `O(T + P * S^3)` with `P <= 25`, `S <= 6` |
| Space | `O(input bytes + output buffer)` |

A direct solver over all distinct string permutations handles up to `2520^3` elimination operations for length 8.
Mirror-pair symmetry keeps both runtime and memory tiny across all 10000 queries.
