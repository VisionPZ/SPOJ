# CMPANS — Comparing Answers (SPOJ)

https://www.spoj.com/problems/CMPANS/

## Problem

Each test case gives an `n` by `n` matrix `A` of directed road counts between `n` cities. It also gives a proposed `n` by `n` matrix `B` of length-2 path counts.

Your program outputs `YES` when `A * A` equals `B`, and `NO` otherwise.

Test cases are separated by blank lines and end with a single `0`. Each output line holds `YES` or `NO` for one case.

The table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Cities `n` | `1 <= n <= 700` |
| Road count `A[i][j]` | `0 <= A[i][j] <= 10` |
| Proposed count `B[i][j]` | `0 <= B[i][j] <= 100000` |
| Terminator | `0` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

A single `n = 700` case contains nearly one million integers, so fast buffered input is essential.

Sample input:

```text
3
2 0 1
1 0 3
1 1 0
5 1 2
5 3 1
3 0 4

3
2 0 1
1 0 3
1 1 0
5 1 2
5 3 2
3 0 4

0
```

Sample output:

```text
YES
NO
```

## Idea

Check both matrices against the same secret fingerprint vector (a list of random weights) instead of multiplying the full grids. That uses Freivalds' algorithm (randomized matrix-product verification) with two independent vectors in exact 64-bit integer arithmetic.

Each matrix-vector product takes `O(n^2)` work, so checking `A * (A * v) == B * v` takes `O(n^2)` per case. Multiplying `A * A` directly takes `O(n^3)` work, which is hundreds of times slower at `n = 700`.

Two random weight vectors drop the chance of accepting a wrong matrix below `2^-60` while keeping the work linear in input size.

## Why It Works

1. Length-2 paths from city `i` to city `j` equal `(A * A)[i][j]`, the dot product of row `i` and column `j`.
2. If `A * A` equals `B`, then `A * (A * v)` equals `B * v` for every column vector `v`.
3. Suppose `D = A * A - B` has `D[i][k] != 0`. Fix every entry of `v` except `v[k]`. At most one choice of `v[k]` makes `(D * v)[i] = 0`.
4. Each entry of `v` is uniform in `1 .. 2^30`, so one check misses a wrong matrix with probability at most `2^-30`. Two independent checks cut that probability below `2^-60`.
5. Exact 64-bit integers never overflow here. Each entry of `A * A` is at most `70000`, so `B * v` stays below `7.52 * 10^16`. That is far under `9.22 * 10^18`.
6. Streaming `B` row by row computes `B * v` during parsing, so the program never stores `B` in memory. After a row mismatch, the scanner skips the remaining entries of `B` without multiplying them.
7. Seeding the generator with a hash of `A` and the case index gives every case fresh weight vectors.

The table maps each quantity in the reduction to its bound.

| Term | Meaning | Upper Bound |
| --- | --- | --- |
| `v` | Random weight vector | `2^30` per entry |
| `A * v` | First matrix-vector product | `7.52 * 10^12` |
| `A * (A * v)` | Second matrix-vector product | `5.26 * 10^16` |
| `B * v` | Friend answer weighted sum | `7.52 * 10^16` |
| Signed 64-bit max | Storage limit | `9.22 * 10^18` |

Every intermediate value fits inside signed 64-bit integers with more than two orders of magnitude to spare.

Worked example on the sample matrix `A = [[2, 0, 1], [1, 0, 3], [1, 1, 0]]` with weight vector `v = [2, 3, 5]`:

- `A * v = [9, 17, 5]`
- `A * (A * v) = [23, 24, 26]`
- Case 1: `B = [[5, 1, 2], [5, 3, 1], [3, 0, 4]]`. Product `B * v = [23, 24, 26]`. Output is `YES`.
- Case 2: `B = [[5, 1, 2], [5, 3, 2], [3, 0, 4]]`. Product `B * v = [23, 29, 26]`. Row 1 differs (`29 != 24`), so output is `NO`.

## Code

Bulk input reads stdin once into one growable string without line-by-line overhead.

```nim
proc loadAllInput() =
  inputLength = 0
  while true:
    if inputLength == inputData.len:
      inputData.setLen(inputData.len shl 1)
    let readBytes = readBuffer(stdin, addr inputData[inputLength], inputData.len - inputLength)
    if readBytes <= 0:
      break
    inputLength += readBytes
  inputData.setLen(inputLength)
```

`nextInt` parses non-negative integers directly from `inputData`, skipping spaces, tabs, carriage returns, and blank lines.

```nim
proc nextInt(hasValue: var bool): int =
  while scanPos < inputLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  if scanPos >= inputLength:
    hasValue = false
    return 0
  var parsed = 0
  while scanPos < inputLength:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    parsed = parsed * 10 + digit
    inc(scanPos)
  hasValue = true
  return parsed
```

`nextRand` implements SplitMix64 (a fast 64-bit mixer) to produce two independent weight vectors per case.

```nim
proc nextRand(): uint64 =
  prngState += goldenGamma
  var mixed = prngState
  mixed = (mixed xor (mixed shr 30)) * mixPrimeOne
  mixed = (mixed xor (mixed shr 27)) * mixPrimeTwo
  result = mixed xor (mixed shr 31)
```

The reading loop stores `A` as compact bytes and mixes every entry into `matrixHash`.

```nim
    var matrixHash = uint64(cityCount) xor (uint64(caseIndex) * caseMixer)
    for row in 0 ..< cityCount:
      let rowOffset = row * cityCount
      for col in 0 ..< cityCount:
        let edgeCount = nextInt(hasValue)
        adjMatrix[rowOffset + col] = uint8(edgeCount)
        matrixHash = matrixHash * hashMultiplier + uint64(edgeCount + 1)
```

Two passes compute `firstProd = A * v` and `secondProd = A * (A * v)` for both weight vectors together.

```nim
    for row in 0 ..< cityCount:
      let rowOffset = row * cityCount
      var sumOne = 0'i64
      var sumTwo = 0'i64
      for col in 0 ..< cityCount:
        let edgeCount = int64(adjMatrix[rowOffset + col])
        sumOne += edgeCount * firstVec[col]
        sumTwo += edgeCount * secondVec[col]
      firstProdOne[row] = sumOne
      firstProdTwo[row] = sumTwo

    for row in 0 ..< cityCount:
      let rowOffset = row * cityCount
      var sumOne = 0'i64
      var sumTwo = 0'i64
      for col in 0 ..< cityCount:
        let edgeCount = int64(adjMatrix[rowOffset + col])
        sumOne += edgeCount * firstProdOne[col]
        sumTwo += edgeCount * firstProdTwo[col]
      secondProdOne[row] = sumOne
      secondProdTwo[row] = sumTwo
```

Streaming `B` checks each row dot product immediately and calls `skipInt` after any mismatch.

```nim
    var isMatch = true
    for row in 0 ..< cityCount:
      if isMatch:
        var friendSumOne = 0'i64
        var friendSumTwo = 0'i64
        for col in 0 ..< cityCount:
          let friendValue = int64(nextInt(hasValue))
          friendSumOne += friendValue * firstVec[col]
          friendSumTwo += friendValue * secondVec[col]
        if friendSumOne != secondProdOne[row] or friendSumTwo != secondProdTwo[row]:
          isMatch = false
      else:
        for col in 0 ..< cityCount:
          skipInt()
```

`writeAnswer` appends results into one buffer and flushes in 256 KiB blocks, with a final flush at EOF.

```nim
proc writeAnswer(text: string) =
  outputBuffer.add(text)
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

## Complexity

The table breaks down time and space cost for each phase of one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Read `A` and hash | `O(n^2)` | `O(n^2)` bytes (`<= 490 KB`) |
| Generate `firstVec` and `secondVec` | `O(n)` | `O(n)` (`<= 11 KB`) |
| Compute `A * v` and `A * (A * v)` | `O(n^2)` | `O(n)` (`<= 22 KB`) |
| Stream `B` and check `B * v` | `O(n^2)` | `O(1)` extra |
| Total per case | `O(n^2)` | `O(n^2)` bytes |

A naive triple-loop multiplication takes `O(n^3)` time per case, which scales by another factor of `700` at the limit. Matching input-read cost (`O(n^2)`) means the verification finishes in the same time order as reading the file.
