# MIFF — Matrix inverse (SPOJ)

https://www.spoj.com/problems/MIFF/

## Problem

Each input block gives a prime modulus `p` and an `n` by `n` square matrix of integers in `{0, 1, ..., p - 1}`.
Find the matrix inverse modulo `p` so that multiplying the input matrix by the output matrix yields the identity matrix modulo `p`.
If no inverse exists, print `singular`.

Input consists of zero or more blocks followed by `0 0`.
Each block starts with `n p`, followed by `n` rows of `n` integers.
Output prints each inverse matrix (one space after each entry, one newline per row) or `singular`, with a blank line between blocks.

This table lists the stated problem format and judge limits.

| Item | Value |
| --- | --- |
| Modulus `p` | Prime number (`p >= 2`) |
| Matrix size `n` | Square `n` by `n` grid |
| Entries | Elements of finite field `{0, ..., p - 1}` |
| Time limit | 1116 ms |
| Source limit | 22222 bytes |
| Memory limit | 1536 MB |

The statement leaves upper bounds for `n` and `p` open, so the program sizes arrays dynamically and handles primes up to `int64.high`.

Sample input:

```
4 2
1 1 1 1 
1 1 0 1 
0 0 0 1 
0 1 0 1 

3 7
3 5 0 
0 5 1 
6 6 6 

2 2
1 1 
1 0 

3 5
4 0 0 
2 4 1 
0 2 3 

3 7
0 1 4 
6 1 2 
2 1 1 

0 0
```

Sample output:

```
0 1 0 1 
0 0 1 1 
1 1 0 0 
0 0 1 0 

6 3 3 
5 1 1 
3 3 2 

0 1 
1 1 

singular

singular
```

## Idea

In-place Gauss-Jordan elimination (clearing every entry in a pivot column except the pivot) balances rows like equations on paper.
Each step swaps a nonzero entry onto the diagonal and scales that row by its modular inverse.
Clearing the column turns it into a unit vector, so we overwrite it with the new inverse column.

Odd primes take `O(n^3)` operations per matrix.
Binary matrices (`p = 2`) pack 64 bits per word and run in `O(n^3 / 64)` XOR steps.
A naive cofactor expansion checks `n!` permutations and fails past tiny sizes.

## Why It Works

1. In `[A | I]`, clearing column `pivotIdx` to a unit vector leaves one untouched right column active.
   Setting `matrix[pivotIdx, pivotIdx]` to `1` before scaling row `pivotIdx` writes the new inverse column in place.
2. Swapping row `pivotIdx` with row `foundRow` permutes the untouched right columns as well as the left columns.
   Recording `swapRow[pivotIdx] = foundRow` and swapping those two columns back in reverse order at the end restores the true inverse.
3. For prime `p`, every nonzero pivot has a unique multiplicative inverse found by the extended Euclidean algorithm (`modInverse`).
   If every entry at or below `pivotIdx` in column `pivotIdx` is zero, the matrix has zero determinant and is `singular`.
4. For `p <= 3000000000`, `(p - 1) + (p - 1)^2 < p^2 < 2^63`.
   The update `matrix[rowBase + colIdx] + negFactor * matrix[pivotBase + colIdx]` fits in signed `int64` with one `mod`.
   For larger primes, `mulModSafe` uses Russian-peasant doubling with subtraction checks to avoid overflow up to `int64.high`.
5. When `p = 2`, addition and subtraction are both bitwise XOR, and the only nonzero element is `1`, whose inverse is `1`.
   Packing rows into `uint64` words in `leftBits` and `rightBits` eliminates 64 columns per CPU instruction.

This table defines every term used in the elimination steps.

| Term | Meaning |
| --- | --- |
| `dim` | Matrix side length `n` |
| `primeMod` | Prime modulus `p` |
| `pivotIdx` | Active diagonal index from `0` to `dim - 1` |
| `foundRow` | First row at or below `pivotIdx` with a nonzero entry in column `pivotIdx` |
| `invPivot` | Modular inverse of the pivot element modulo `primeMod` |
| `swapRow` | Recorded row swaps undone as column swaps in reverse order |
| `wordsPerRow` | Number of 64-bit words needed to store one row when `primeMod = 2` |

Each pivot step preserves the exact linear relation between the active matrix and the identity.

For the second sample block (`dim = 3`, `primeMod = 7`), the input matrix is `[[3, 5, 0], [0, 5, 1], [6, 6, 6]]`.
This table shows the matrix after each pivot step.

| Step | Pivot row | `invPivot` | Matrix state |
| --- | --- | --- | --- |
| Start | - | - | `[[3, 5, 0], [0, 5, 1], [6, 6, 6]]` |
| Step 0 | 0 | 5 | `[[5, 4, 0], [0, 5, 1], [5, 3, 6]]` |
| Step 1 | 1 | 3 | `[[5, 2, 2], [0, 3, 3], [5, 5, 4]]` |
| Step 2 | 2 | 2 | `[[6, 3, 3], [5, 1, 1], [3, 3, 2]]` |

All recorded swaps equal `[0, 1, 2]`, so no column swap is needed.
Multiplying the input by `[[6, 3, 3], [5, 1, 1], [3, 3, 2]]` modulo 7 gives the 3-by-3 identity matrix.

## Code

Overflow-safe modular multiplication for primes larger than `3000000000`:

```nim
proc mulModSafe(leftVal, rightVal, primeMod: int64): int64 =
  var total: int64 = 0
  var addend = leftVal
  var multiplier = rightVal
  while multiplier > 0:
    if (multiplier and 1) != 0:
      let spaceLeft = primeMod - addend
      if total >= spaceLeft:
        total -= spaceLeft
      else:
        total += addend
    let doubleSpace = primeMod - addend
    if addend >= doubleSpace:
      addend -= doubleSpace
    else:
      addend += addend
    multiplier = multiplier shr 1
  result = total
```

Loop bound is at most 63 iterations for any `primeMod <= int64.high`.
Subtracting from `primeMod` avoids signed overflow during both addition and doubling.
Cost is `O(log primeMod)` per multiplication, used only when `primeMod > maxDirectPrime`.

Extended Euclidean modular inverse:

```nim
proc modInverse(value, primeMod: int64): int64 =
  var lowRem = value
  var highRem = primeMod
  var prevCoeff: int64 = 1
  var currCoeff: int64 = 0
  while lowRem > 1:
    let quotient = highRem div lowRem
    let nextRem = highRem - quotient * lowRem
    highRem = lowRem
    lowRem = nextRem
    let nextCoeff = currCoeff - quotient * prevCoeff
    currCoeff = prevCoeff
    prevCoeff = nextCoeff
  if prevCoeff < 0:
    prevCoeff += primeMod
  result = prevCoeff
```

Runs `O(log primeMod)` steps and terminates at `lowRem == 1` because `primeMod` is prime and `0 < value < primeMod`.
Adding `primeMod` when `prevCoeff < 0` keeps the return value in `[1, primeMod - 1]`.
Called only `dim` times per matrix.

Bit-packed XOR elimination for `primeMod = 2`:

```nim
    for rowIdx in 0 ..< dim:
      if rowIdx == pivotIdx:
        continue
      let rowBase = rowIdx * wordsPerRow
      if (leftBits[rowBase + pivotWord] and pivotMask) != 0'u64:
        for wordIdx in pivotWord ..< wordsPerRow:
          leftBits[rowBase + wordIdx] = leftBits[rowBase + wordIdx] xor leftBits[pivotBase + wordIdx]
        for wordIdx in 0 ..< wordsPerRow:
          rightBits[rowBase + wordIdx] = rightBits[rowBase + wordIdx] xor rightBits[pivotBase + wordIdx]
```

Clears column `pivotIdx` from all other rows in both `leftBits` and `rightBits`.
Left-side words before `pivotWord` are already zero and stay skipped.
Cost per block is `O(dim^3 / 64)`.

In-place fast-path elimination and reverse column swap for odd primes:

```nim
      for rowIdx in 0 ..< dim:
        if rowIdx == pivotIdx:
          continue
        let rowBase = rowIdx * dim
        let factor = matrix[rowBase + pivotIdx]
        if factor == 0:
          continue
        matrix[rowBase + pivotIdx] = 0
        let negFactor = primeMod - factor
        for colIdx in 0 ..< dim:
          matrix[rowBase + colIdx] = (matrix[rowBase + colIdx] + negFactor * matrix[pivotBase + colIdx]) mod primeMod
```

Setting `matrix[rowBase + pivotIdx] = 0` before the loop lets the inner loop update the new inverse column in place.
Using `negFactor = primeMod - factor` avoids negative remainders and extra branches.
Cost is `O(dim^3)` operations with one `mod` per cell.

Reverse column un-swapping restores column order after row pivots:

```nim
  for pivotIdx in countdown(dim - 1, 0):
    let targetCol = swapRow[pivotIdx]
    if targetCol != pivotIdx:
      for rowIdx in 0 ..< dim:
        let rowBase = rowIdx * dim
        swap(matrix[rowBase + pivotIdx], matrix[rowBase + targetCol])
```

Walking `pivotIdx` from `dim - 1` down to `0` reverses each recorded row permutation in exact inverse order.
Each swap costs `O(dim)`, so the total un-swap cost is at most `O(dim^2)`.

Bulk input reading and buffered output:

```nim
proc readAllStdin(): string =
  result = newString(0)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)
```

Reads all bytes in `256 KiB` chunks into one flat string so `nextInt64` scans digits without token allocations.
Output writes through `outputBuffer` and flushes in `256 KiB` blocks via `flushIfFull`.
Total I/O cost is linear in the input and output byte counts.

## Complexity

This table summarizes time and space per phase for a block of size `n` with prime `p`.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input and scan | `O(input bytes)` | `O(input bytes)` |
| Binary matrix (`p = 2`) | `O(n^3 / 64)` | `O(n^2 / 32)` |
| Odd prime (`p <= 3 * 10^9`) | `O(n^3 + n log p)` | `O(n^2)` |
| Large prime (`p > 3 * 10^9`) | `O(n^3 log p)` | `O(n^2)` |
| Reverse column un-swap | `O(n^2)` | `O(n)` |
| Buffered output | `O(output bytes)` | `256 KiB` buffer |

Per-block time is `O(n^3 / 64)` for `p = 2` and `O(n^3 + n log p)` for `p <= 3 * 10^9`.
Larger primes take `O(n^3 log p)` time per block.
Working space is `O(n^2)` reused across blocks, plus the input buffer.
A naive cofactor expansion takes `O(n! * n)` time and cannot handle even modest matrices.
