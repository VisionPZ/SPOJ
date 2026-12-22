# LCPC12G — Johnny Studies Genetics (SPOJ)

https://www.spoj.com/problems/LCPC12G/

## Problem

Given a chromosome of `N` integer genes and a rule list telling which previous genes sum into each new gene, compute all gene values after `G` generations modulo `1000000007`.

Input starts with `T`, the number of test cases. Each test case begins with `G` and `N`, followed by `N` initial gene values `n[0]..n[N-1]`. Then `N` lines follow, where line `i` holds a count `M[i]` and `M[i]` indices `x[j]` in `[0, N - 1]` to add into the next value of gene `i`. Output one line per test case in the form `k. n[0] n[1] ... n[N-1]`, where `k` starts at `1`.

This table lists the stated constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | Unbounded in statement |
| Generations `G` | `0 <= G < 10^18` |
| Genes `N` | `1 <= N <= 100` |
| Gene value `n[i]` | `0 <= n[i] < 1000000007` |
| Source index `x[j]` | `0 <= x[j] < N` |
| Modulus | `1000000007` |
| Time limit | `50 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Because `G` reaches `10^18`, simulating one generation at a time cannot finish within the time limit.

Sample input:

```text
1
2 3
4 7 12
2 0 1
2 1 2
2 2 0
```

Sample output:

```text
1. 30 35 27
```

## Idea

Advancing genes works like folding a long road map in half over and over until you cover the whole distance in a few creases. Each generation applies the same linear matrix `A` to the gene vector `v`, so `G` generations produce `A^G * v mod 1000000007`.

Binary exponentiation reads the bits of `G` from low to high, squaring `powerMat` at each step and multiplying it into `stateVec` only when the current bit is `1`. Each bit costs at most `O(N^3)` work for squaring and `O(N^2)` work for applying the matrix to the vector. A direct generation-by-generation simulation costs `O(G * N^2)` per test case and stalls long before `G = 10^18`.

Squaring the transition matrix turns up to `10^18` generations into at most 60 matrix steps.

## Why It Works

1. Build an `N x N` matrix `A` where entry `A[row][col]` counts how many times gene `col` appears on rule line `row`, modulo `1000000007`. Counting instead of assigning `1` handles repeated indices on the same line accurately.
2. One generation computes `next[row] = sum(A[row][col] * current[col]) mod 1000000007`, which is matrix-vector multiplication `A * current`.
3. Matrix multiplication is associative, so `G` repeated steps equal `(A^G) * v` regardless of how powers are grouped.
4. Write `G` in binary as a sum of powers of two `2^b`. Then `A^G * v` applies each `A^(2^b)` to the current vector `stateVec` whenever bit `b` of `G` is `1`.
5. Each multiplication keeps `powerMat` and `stateVec` strictly below `1000000007`. Reducing a running `uint64` sum every `16` nonzero terms guarantees the accumulator stays below `10^9 + 16 * 10^18 < 1.61 * 10^19 < 2^64 - 1`, preventing overflow.
6. When `G = 0`, the loop performs zero iterations and prints the initial gene values unchanged.

This table defines the terms used in the transition recurrence.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| `A[i][j]` | count of `j` in line `i` mod `1000000007` | Contribution weight of gene `j` to gene `i` |
| `v_0` | `[n[0], ..., n[N-1]]` | Initial chromosome vector |
| `v_G` | `A^G * v_0 mod 1000000007` | Chromosome after `G` generations |
| `reduceBatchCount` | `16` | Safe batch size before a `uint64` modulo |

These four definitions reduce any generation count under `10^18` to exact integer matrix algebra.

For the sample rules `A = [[1,1,0],[0,1,1],[1,0,1]]` and `v_0 = [4, 7, 12]`, this table lists direct simulation through generation `5`.

| Generation `g` | `gene[0]` | `gene[1]` | `gene[2]` |
| :--- | :--- | :--- | :--- |
| 0 | 4 | 7 | 12 |
| 1 | 11 | 19 | 16 |
| 2 | 30 | 35 | 27 |
| 3 | 65 | 62 | 57 |
| 4 | 127 | 119 | 122 |
| 5 | 246 | 241 | 249 |

Row `2` reproduces the sample output `1. 30 35 27`.

Tracing `G = 5` (`101` in binary) shows how binary exponentiation jumps directly to row `5` in three steps.

| Step | Remaining `G` | Low bit | `stateVec` before | `stateVec` after | `powerMat` row `0` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 5 | 1 | `[4, 7, 12]` | `[11, 19, 16]` | `[1, 1, 0]` |
| 2 | 2 | 0 | `[11, 19, 16]` | `[11, 19, 16]` | `[1, 2, 1]` |
| 3 | 1 | 1 | `[11, 19, 16]` | `[246, 241, 249]` | `[5, 5, 6]` |

The final `stateVec = [246, 241, 249]` matches generation `5` from the simulation table.

## Code

Header pragmas and named constants configure optimization, fixed limits, and the overflow-safe batch size.

```nim
{.push checks: off.}
{.passC: "-O3".}

const modValue: uint64 = 1000000007'u64
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const maxGenes = 100
const maxCells = maxGenes * maxGenes
const reduceBatchCount = 16
```

`maxCells` allocates flat matrix buffers of `10000` entries once outside the test loop. `reduceBatchCount = 16` prevents `uint64` wraparound during deferred modulo accumulation. This section costs `O(1)`.

`readAllInput` loads standard input in 64 KiB chunks into one contiguous string.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(chunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(chunk[0]), bytesRead)
  result = inputData
```

Chunked raw reads handle CRLF line endings, blank lines, and missing trailing newlines without syscall-per-line overhead. Cost is `O(B)` for `B` input bytes.

`readNextInt64` scans the next unsigned integer directly from `inputData` by advancing `scanPos`.

```nim
proc readNextInt64(inputData: string, scanPos: var int): int64 =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  var parsedValue: int64 = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i64 + int64(byteValue - firstDigitValue)
    inc scanPos
  result = parsedValue
```

This loop allocates no token strings and skips arbitrary whitespace, tabs, and leading zeros. Total scan cost across the entire file is `O(B)`.

`multiplySquare` multiplies two flat `geneCount x geneCount` matrices in `row-mid-col` order with batched modulo reduction.

```nim
proc multiplySquare(
  leftMat: seq[uint64],
  rightMat: seq[uint64],
  destMat: var seq[uint64],
  geneCount: int
) =
  let cellCount = geneCount * geneCount
  for cellIdx in 0 ..< cellCount:
    destMat[cellIdx] = 0'u64
  for rowIdx in 0 ..< geneCount:
    let rowBase = rowIdx * geneCount
    var addedCount = 0
    for midIdx in 0 ..< geneCount:
      let factor = leftMat[rowBase + midIdx]
      if factor == 0'u64:
        continue
      let midBase = midIdx * geneCount
      for colIdx in 0 ..< geneCount:
        destMat[rowBase + colIdx] += factor * rightMat[midBase + colIdx]
      inc addedCount
      if addedCount == reduceBatchCount:
        for colIdx in 0 ..< geneCount:
          destMat[rowBase + colIdx] = destMat[rowBase + colIdx] mod modValue
        addedCount = 0
    if addedCount > 0:
      for colIdx in 0 ..< geneCount:
        destMat[rowBase + colIdx] = destMat[rowBase + colIdx] mod modValue
```

Skipping zero `factor` entries speeds up sparse matrices, while contiguous `colIdx` sweeps keep cache access linear. The modulo fires once per `16` nonzero terms, avoiding per-multiply division and overflow. Cost is `O(N^3)`.

`multiplyMatrixVector` applies `matrixData` to `vectorData` using the same 16-term modulo batching.

```nim
proc multiplyMatrixVector(
  matrixData: seq[uint64],
  vectorData: seq[uint64],
  destVector: var seq[uint64],
  geneCount: int
) =
  for rowIdx in 0 ..< geneCount:
    let rowBase = rowIdx * geneCount
    var sumValue: uint64 = 0'u64
    var addedCount = 0
    for colIdx in 0 ..< geneCount:
      let factor = matrixData[rowBase + colIdx]
      if factor == 0'u64:
        continue
      sumValue += factor * vectorData[colIdx]
      inc addedCount
      if addedCount == reduceBatchCount:
        sumValue = sumValue mod modValue
        addedCount = 0
    if addedCount > 0:
      sumValue = sumValue mod modValue
    destVector[rowIdx] = sumValue
```

Applying the matrix directly to the vector avoids multiplying a full identity matrix accumulator on every set bit. Cost is `O(N^2)`.

`advanceGenes` executes binary exponentiation on `remainingGenerations`, skipping the final unused matrix square.

```nim
proc advanceGenes(
  generationsInit: int64,
  geneCount: int,
  powerMat: var seq[uint64],
  scratchMat: var seq[uint64],
  stateVec: var seq[uint64],
  nextVec: var seq[uint64]
) =
  var remainingGenerations = generationsInit
  while remainingGenerations > 0'i64:
    if (remainingGenerations and 1'i64) == 1'i64:
      multiplyMatrixVector(powerMat, stateVec, nextVec, geneCount)
      swap(stateVec, nextVec)
    remainingGenerations = remainingGenerations shr 1
    if remainingGenerations > 0'i64:
      multiplySquare(powerMat, powerMat, scratchMat, geneCount)
      swap(powerMat, scratchMat)
```

Checking `remainingGenerations > 0` before squaring saves one full `O(N^3)` multiply on the highest set bit. Swapping flat sequences avoids copying arrays. Cost is `O(N^3 log G)`.

`main` allocates buffers once, parses each case, increments transition counts, runs `advanceGenes`, and writes 256 KiB output blocks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = int(readNextInt64(inputData, scanPos))
  var powerMat = newSeq[uint64](maxCells)
  var scratchMat = newSeq[uint64](maxCells)
  var stateVec = newSeq[uint64](maxGenes)
  var nextVec = newSeq[uint64](maxGenes)
  var outputBuffer = newStringOfCap(flushBlockBytes + 2048)

  for caseIdx in 1 .. testCount:
    let generations = readNextInt64(inputData, scanPos)
    let geneCount = int(readNextInt64(inputData, scanPos))
    for geneIdx in 0 ..< geneCount:
      stateVec[geneIdx] = uint64(readNextInt64(inputData, scanPos)) mod modValue
    let cellCount = geneCount * geneCount
    for cellIdx in 0 ..< cellCount:
      powerMat[cellIdx] = 0'u64
    for rowIdx in 0 ..< geneCount:
      let rowBase = rowIdx * geneCount
      let depCount = int(readNextInt64(inputData, scanPos))
      for depIdx in 0 ..< depCount:
        let sourceGene = int(readNextInt64(inputData, scanPos))
        let cellPos = rowBase + sourceGene
        var updated = powerMat[cellPos] + 1'u64
        if updated >= modValue:
          updated -= modValue
        powerMat[cellPos] = updated

    advanceGenes(generations, geneCount, powerMat, scratchMat, stateVec, nextVec)

    outputBuffer.add $caseIdx
    outputBuffer.add ". "
    for geneIdx in 0 ..< geneCount:
      if geneIdx > 0:
        outputBuffer.add ' '
      outputBuffer.add $stateVec[geneIdx]
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

Zeroing `powerMat[0 ..< cellCount]` before each case prevents leaked values when `geneCount` changes across cases. Incrementing `powerMat[cellPos]` counts duplicate source indices cleanly.

## Complexity

Let `B` be the total input byte count, `T` the number of test cases, `N` the largest gene count, and `G` the largest generation count.

This table breaks down the time and space cost by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read and scan | `O(B)` | `O(B)` |
| Matrix buffers | `O(T * N^2)` | `O(N^2)` |
| Matrix squaring (`<= 60` per case) | `O(T * N^3 log G)` | `O(N^2)` |
| Matrix-vector products | `O(T * N^2 log G)` | `O(N)` |
| Buffered output | `O(T * N)` | `O(flushBlockBytes)` |
| **Total** | **`O(B + T * N^3 log G)`** | **`O(B + N^2 + flushBlockBytes)`** |

Memory stays bounded by the input buffer, two `100 x 100` matrices, and one 256 KiB output buffer.

Naive step-by-step simulation takes `O(T * G * N^2)` time, which exceeds any practical limit when `G` reaches `10^18`. Binary matrix exponentiation with matrix-vector updates reduces the `G` factor from `10^18` to at most `60` squarings per case.
