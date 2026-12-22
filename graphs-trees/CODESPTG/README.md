# CODESPTG — Cliques (SPOJ)

https://www.spoj.com/problems/CODESPTG/

## Problem

You are given a node count `N` and an edge count `M` for a simple graph (no self-loops, no duplicate edges). Find the minimum size of the largest clique in any valid graph with `N` nodes and `M` edges. A clique links every pair of its nodes.

Input begins with `T`, the number of test cases. Each of the next `T` lines holds two integers `N` and `M`. Print `T` lines, one integer answer per test case.

The table below lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases (`T`) | `1 <= T <= 100000` |
| Nodes (`N`) | `2 <= N <= 10000` |
| Edges (`M`) | `1 <= M <= N * (N - 1) / 2` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Each query stays small enough for exact 64-bit integer math.

Sample input and output appear verbatim below.

```text
Input:
3
3 2
4 6
5 7

Output:
2
4
3
```

## Idea

Split nodes into equal color groups like sorting cards into balanced piles, because edges only connect cards in different piles. A graph with `k` balanced groups has no clique of size `k + 1` and holds the maximum possible edges (a Turan graph).

Count the missing edges instead of the present edges. From the missing edge count, one integer division selects the exact group size `groupSize`, and one ceiling division returns `k` in constant time per query.

A naive search tests every `k` from `2` to `N` per query and wastes up to `10000` steps per case. This closed-form formula answers every query in `O(1)` time.

## Why It Works

Numbered facts prove the closed-form rule.

1. By Turan's theorem, a graph with clique size at most `k` maximizes edges when `N` nodes split evenly into `k` groups.
2. Each group has size `q` or `q + 1`, where `q = floor(N / k)`.
3. Missing edges lie inside the same group. Adding both group sizes gives `2 * E_miss = q * (2 * N - k * (q + 1))`.
4. For fixed `q` with `N/(q+1) < k <= N/q`, doubled missing edges fall linearly from `q*N` to `(q-1)*N`.
5. Let `doubleMissing = N * (N - 1) - 2 * M`. Setting `groupSize = floor(doubleMissing / N) + 1` locates that exact band.
6. Rearranging `groupSize * (2 * N - k * (groupSize + 1)) <= doubleMissing` gives `k >= ceil(numerator / denominator)`.
7. Because `doubleMissing >= (groupSize - 1) * N`, this ceiling never exceeds `ceil(N / groupSize)`.
8. It either lands inside the band with quotient `groupSize`, or hits `floor(N / groupSize) + 1` with fewer missing edges.

The table below maps each variable in the formula to its meaning.

| Symbol | Formula | Role |
| :--- | :--- | :--- |
| `doubleMissing` | `N * (N - 1) - 2 * M` | Twice the number of absent edges |
| `groupSize` | `doubleMissing div N + 1` | Floor quotient `floor(N / k)` of the target band |
| `denominator` | `groupSize * (groupSize + 1)` | Linear slope of doubled missing edges per part |
| `numerator` | `2 * groupSize * N - doubleMissing` | Scaled gap above the band lower edge |
| Answer `k` | `ceil(numerator / denominator)` | Minimum possible largest clique size |

Every term stays exact as an integer, so floating-point rounding never enters the calculation.

The worked example below traces the sample inputs and one classic trap case.

| `N` | `M` | `doubleMissing` | `groupSize` | `numerator` | `denominator` | Answer `k` | Turan parts | Max edges for `k` |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: |
| 3 | 2 | 2 | 1 | 4 | 2 | 2 | `[2, 1]` | 2 |
| 4 | 6 | 0 | 1 | 8 | 2 | 4 | `[1, 1, 1, 1]` | 6 |
| 5 | 7 | 6 | 2 | 14 | 6 | 3 | `[2, 2, 1]` | 8 |
| 100 | 4925 | 50 | 1 | 150 | 2 | 75 | 50 pairs, 25 singles | 4925 |

The continuous bound `ceil(N^2 / (N^2 - 2 * M))` predicts `67` for `(100, 4925)`, missing the true answer `75` by `8`.

All arithmetic uses 64-bit integers (`int64`). For `N = 10000`, `2 * groupSize * N` reaches at most `199,980,000` and `denominator` reaches at most `99,990,000`, leaving wide headroom against overflow.

## Code

Input and output constants fix buffer sizes and ASCII offsets in one place.

```nim
const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  whitespaceCeiling = 32
```

- `readChunkBytes` and `flushBlockBytes` hold 256 KiB buffers to avoid per-line system calls.
- `firstDigitValue` and `whitespaceCeiling` replace magic ASCII numbers inside the scanner.
- Cost is `O(1)` at startup.

Bulk reading pulls the entire input stream into one growable string buffer.

```nim
proc readAllInput(): string =
  result = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes == result.len:
      result.setLen(result.len * 2)
    let spaceLeft = result.len - totalBytes
    let bytesRead = stdin.readBuffer(addr result[totalBytes], spaceLeft)
    if bytesRead == 0:
      break
    totalBytes += bytesRead
  result.setLen(totalBytes)
```

- Doubling `result.len` when full keeps growth amortized `O(1)` per byte.
- Checking `bytesRead == 0` handles short pipe reads and files with no trailing newline.
- Cost is `O(B)` time and `O(B)` space for `B` input bytes.

The digit scanner reads one non-negative 64-bit integer directly from the buffer index.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLength = inputData.len
  while scanPos < dataLength and int(inputData[scanPos]) <= whitespaceCeiling:
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLength:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    inc scanPos
  value
```

- `scanPos` advances through `inputData` without allocating token strings.
- Treating every byte `<= whitespaceCeiling` as whitespace skips spaces, tabs, blank lines, and carriage returns.
- Negative signs never appear in this problem, so stopping outside `0..9` terminates each token cleanly.
- Cost is `O(digits)` per integer.

The core solver computes the minimum largest clique size in constant time.

```nim
proc minCliqueSize(nodeCount, edgeCount: int64): int64 =
  let doubleMissing = nodeCount * (nodeCount - 1) - 2 * edgeCount
  let groupSize = doubleMissing div nodeCount + 1
  let denominator = groupSize * (groupSize + 1)
  let numerator = 2 * groupSize * nodeCount - doubleMissing
  (numerator + denominator - 1) div denominator
```

- `doubleMissing` avoids dividing by two before finding `groupSize`.
- Adding `denominator - 1` before `div denominator` computes the exact integer ceiling.
- Every parameter is `int64`, preventing overflow on 32-bit platforms as well.
- Cost is `O(1)` time and `O(1)` space per query.

The driver loop processes every query and flushes output in 256 KiB blocks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt64(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 1..caseCount:
    let nodeCount = nextInt64(inputData, scanPos)
    let edgeCount = nextInt64(inputData, scanPos)
    let cliqueSize = minCliqueSize(nodeCount, edgeCount)
    outputBuffer.add($cliqueSize)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

- `outputBuffer.setLen(0)` reuses one allocation across every flush block.
- The trailing check writes any final lines remaining below `flushBlockBytes`.
- Cost is `O(T)` compute plus `O(outBytes)` output formatting.

## Complexity

The table below splits time and space across each phase of the program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(B)` | `O(B)` |
| Integer parsing | `O(B)` | `O(1)` |
| Turan query solver | `O(T)` | `O(1)` |
| Buffered output write | `O(T log N)` | `O(flushBlockBytes)` |
| Total | `O(B + T log N)` | `O(B + flushBlockBytes)` |

Here `B` is the total input size in bytes, `T` is the test count, and `N` is the largest node count.

A naive linear scan over `k` takes `O(T * N)` time, up to `10^9` steps. This solution uses constant work per query, so input and output parsing dominate the entire run.
