# MATRMUL — Matrix Multiplication 4K (SPOJ)

https://www.spoj.com/problems/MATRMUL/

## Problem

Nine unsigned integers generate two square matrices of size `n` using linear congruential generators (simple multiply-add sequences modulo 2^32). The program computes the exact matrix product `C = A * B` and outputs the bitwise XOR (exclusive OR) of each row of `C`.

Input contains one line with `n p1 d1 r1 m1 p2 d2 r2 m2` separated by spaces. Output contains `n` unsigned 64-bit integers `V[0] ... V[n-1]` separated by spaces and ended with a newline.

This table lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| Matrix size `n` | `1 <= n <= 4096` |
| Bit shifts `m1, m2` | `1 <= m1, m2 <= 26` |
| Generator terms `p, d, r` | `0 <= p, d, r < 2^32` |
| Time limit | 28 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Every product entry stays strictly below 2^64, so 64-bit unsigned integers hold `C` without overflow.

Sample input:

```text
4 1664525 0 1013904223 26 1664525 1 1013904223 26
```

Sample output:

```text
3929555766216722 770418013451752 7738542081270672 4286515685761206
```

## Idea

The program splits each large square matrix into four quarters like folding a grid in half, computing seven sub-products instead of eight. That algorithm is Strassen multiplication (a divide-and-conquer matrix product), and it runs down to blocks of size 128 or 64. Inside each leaf block, a bias shift turns signed 32-bit values into unsigned 32-bit values for fast paired 64-bit multiplication.

Each leaf performs `(2/8)` times fewer lane issues than scalar 64-bit multiplication and shrinks the top-level work by `(7/8)^5`. A direct triple loop multiplies every row-column pair and performs `n^3` scalar steps across 4096 rows.

Combining Strassen recursion with biased unsigned leaf tiles keeps the whole computation exact modulo 2^64 and fast inside memory limits.

## Why It Works

1. Every input cell lies in `[0, 2^26 - 1]`. Each entry of `C` is at most `4096 * (2^26 - 1)^2 < 2^64`, so exact arithmetic modulo 2^64 returns the true matrix product.
2. Each level of standard Strassen replaces one matrix with sums or differences of two sub-blocks. That doubles the maximum absolute value of entries per level.
3. After 5 levels from `4096` down to `128`, every value satisfies `|x| <= 32 * (2^26 - 1) = 2^31 - 32 < 2^31`. Every leaf entry fits strictly inside signed 32-bit integers (`int32`).
4. When `max(m1, m2) <= 25`, 6 levels from `4096` down to `64` satisfy `|x| <= 64 * (2^25 - 1) < 2^31`. Those inputs split one level deeper to blocks of size 64.
5. Padding `n > 128` to a multiple of `32` (`maxBits == 26`) or `64` (`maxBits <= 25`) keeps every split even. Padded rows hold zero.
6. Flipping bit 31 (`x xor 0x80000000`) adds `H = 2^31` modulo `2^32`, mapping signed 32-bit entries into unsigned 32-bit values `u = x + H`.
7. Expanding `(u - H)(v - H)` removes the bias in `O(dim^2)` work per leaf after the `O(dim^3)` unsigned multiply loop finishes.

This table names each algebraic term in the bias removal identity.

| Term | Role |
| --- | --- |
| `H = 2^31` | Unsigned offset added via `xor 0x80000000` |
| `rowSums[row]` | Sum of biased entries along one row of `A` |
| `colSums[col]` | Sum of biased entries down one column of `B` |
| `constTerm = dim * 2^62` | Exact constant sum `dim * H^2` modulo `2^64` |
| `acc - ((rowSum + colSum) shl 31) + constTerm` | Exact signed dot product modulo `2^64` |

Shifting the leaf values once avoids signed correction inside the inner multiply loop.

For the sample input (`n = 4`, `m1 = m2 = 26`), the generator builds these two matrices:

```text
A:
  [15842253, 18694308, 54997979, 44819788]
  [25774996, 41728794, 23067056, 42952062]
  [34076411, 39043772, 53467342, 49497189]
  [41193364, 59399131, 452933, 34544337]

B:
  [15868261, 24781335, 33839109, 47303915]
  [3391925, 24797956, 51993462, 37325183]
  [1106842, 42899075, 16807491, 28345292]
  [39640548, 56165667, 15775677, 65823458]
```

Multiplying `A` and `B` produces `C`:

```text
C:
  [2152353726731075, 5732868519770224, 3139510054444038, 5956296263630631]
  [2278720165197534, 5075514184673278, 4107124556975862, 6257888779299390]
  [2694442526205907, 6886406846037430, 4862639797507338, 7842887147072767]
  [2225002223081441, 4453439725451930, 5034886164966450, 6452357057634815]
```

XORing each row of `C` gives `V = [3929555766216722, 770418013451752, 7738542081270672, 4286515685761206]`.

Notice two edge guards in the program. Odd sizes `dim <= 128` go straight to the leaf kernel so a split never drops a row or column. Unsigned parsing reads values up to `2^32 - 1` into `uint64` before casting to `uint32`.

## Code

Role: Parse unsigned integers from the full input buffer without splitting tokens.

```nim
proc nextUint64(inputData: string, scanPos: var int): uint64 =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitCode and code <= lastDigitCode:
      break
    inc scanPos
  var value = 0'u64
  while scanPos < dataLen:
    let code = int(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * 10'u64 + uint64(code - firstDigitCode)
    inc scanPos
  result = value
```

The scanner skips spaces, tabs, blank lines, and carriage returns in one linear pass over `inputData`. It handles leading zeros and inputs with no trailing newline in `O(input bytes)` time.

Role: Bias and pack the leaf block, then run the 2-by-8 paired 32-to-64 multiply kernel.

```nim
      for k in 0 ..< dim:
        let rightEven0 = mmLoadUnaligned(addr packedRight[rightPos])
        let rightOdd0 = mmShuffleInt32(rightEven0, oddLaneShuffleMask)
        let rightEven1 = mmLoadUnaligned(addr packedRight[rightPos + 4])
        let rightOdd1 = mmShuffleInt32(rightEven1, oddLaneShuffleMask)
        let leftVec0 = mmBroadcastInt32(cast[int32](packedLeft[leftBase0 + k]))
        let leftVec1 = mmBroadcastInt32(cast[int32](packedLeft[leftBase1 + k]))
        acc00 = mmAddUint64(acc00, mmMulEvenUint32(leftVec0, rightEven0))
        acc01 = mmAddUint64(acc01, mmMulEvenUint32(leftVec0, rightOdd0))
        acc02 = mmAddUint64(acc02, mmMulEvenUint32(leftVec0, rightEven1))
        acc03 = mmAddUint64(acc03, mmMulEvenUint32(leftVec0, rightOdd1))
        acc10 = mmAddUint64(acc10, mmMulEvenUint32(leftVec1, rightEven0))
        acc11 = mmAddUint64(acc11, mmMulEvenUint32(leftVec1, rightOdd0))
        acc12 = mmAddUint64(acc12, mmMulEvenUint32(leftVec1, rightEven1))
        acc13 = mmAddUint64(acc13, mmMulEvenUint32(leftVec1, rightOdd1))
        rightPos += 8
```

Each iteration multiplies 16 unsigned pairs across 8 vector accumulators while `packedRight` streams sequentially from L1 cache. The loop executes `dim` iterations per 2-by-8 output tile, and scalar tail loops cover leftover rows and columns.

Role: Stop Strassen recursion whenever the next split would overflow `int32` or encounter an odd dimension.

```nim
  if dim <= baseMinDim or (dim and 1) != 0 or (dim <= leafMaxDim and maxAbs * 2 >= signedHalfLimit):
    multiplyLeaf(dim, matrixA, strideA, matrixB, strideB, matrixC, strideC)
    return
```

This guard keeps every intermediate entry strictly inside `[-2^31 + 1, 2^31 - 1]` and prevents dropping rows on odd sizes. It runs in `O(1)` time before every recursive split.

Role: Accumulate the seven Strassen products directly into the four quadrants of `matrixC`.

```nim
  combineInt32(half, a11, strideA, a22, strideA, scratchA, false)
  combineInt32(half, b11, strideB, b22, strideB, scratchB, false)
  strassenMultiply(half, depth + 1, nextAbs, scratchA, half, scratchB, half, scratchM, half)
  for row in 0 ..< half:
    let dstBase = row * strideC
    let srcBase = row * half
    for col in 0 ..< half:
      let val = scratchM[srcBase + col]
      c11[dstBase + col] = val
      c22[dstBase + col] = val
```

The first product initializes both `c11` and `c22` in one sweep, reusing `scratchM` across all seven products. Per-depth scratch pools eliminate repeated heap allocation during recursion.

Role: Choose padding alignment, generate matrices, compute `C`, and flush row XOR outputs in blocks.

```nim
  let shiftA = 32 - bitsA
  let shiftB = 32 - bitsB
  let maxBits = if bitsA > bitsB: bitsA else: bitsB
  let paddedSize =
    if size <= leafMaxDim:
      size
    elif maxBits <= deepBitCap:
      ((size + deepPadAlign - 1) div deepPadAlign) * deepPadAlign
    else:
      ((size + shallowPadAlign - 1) div shallowPadAlign) * shallowPadAlign
```

Padding up to 32 or 64 adds at most 63 zero rows and keeps every Strassen split exact down to the leaf size. Inputs with `size <= 128` skip padding altogether.

## Complexity

Let `n` be the matrix dimension and `L` be the recursion depth (5 for `max(m1, m2) = 26`, 6 for `max(m1, m2) <= 25`).

This table summarizes the time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input and generate `A`, `B` | `O(n^2)` | `O(n^2)` |
| Strassen additions and quadrant updates | `O(7^L * (n / 2^L)^2)` | `O(n^2)` |
| Leaf biased 2-by-8 multiplications | `O(7^L * (n / 2^L)^3)` | `O(1)` |
| Row XOR and buffered output | `O(n^2)` | `O(n)` |
| Total | `O(n^(log2 7))` | `O(n^2)` |

For `n = 4096`, the program allocates about 342 MB of flat arrays and finishes well under the 1536 MB limit. A naive cubic loop executes `n^3` scalar multiply-adds instead of `7^L * (n / 2^L)^3` paired vector multiply-adds.

With constant depth `L <= 6`, the exact Strassen plus biased leaf design cuts arithmetic work nearly in half while preserving exact 64-bit results.
