# AMR10H — Shopping Rush (SPOJ)

https://www.spoj.com/problems/AMR10H/

## Problem

Each shopper independently picks two gifts, with gift `i` chosen at integer percentage probability `Pi`.
Place one gift per floor to minimize the expected travel time `A * |x - y|^2 + B * |x - y| + C` between the two chosen floors.

Input starts with `T`, the number of test cases.
Each test case gives `N A B C` on one line, then `N` positive integers `Pi` summing to `100` on the next line.
Output `T` lines, each showing the minimum expected travel time as a reduced fraction `num/den` with `den >= 1`.

The table below lists the input bounds and judge limits.

| Parameter | Bound or Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 100` |
| Gifts and floors `N` | `1 <= N <= 20` |
| Travel coefficients `A, B, C` | `0 <= A, B, C <= 10` |
| Gift probabilities `Pi` | `1 <= Pi <= 100`, sum equals `100` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every test case has at most `20` gifts and integer probabilities summing to `100`.

Sample input:

```text
4
3 0 1 0
60 10 30
1 1 1 0
100
1 1 1 3
100
4 3 7 2
25 25 25 25
```

Sample output:

```text
3/5
0/1
3/1
73/4
```

## Idea

Sort the probabilities and pack the largest ones in the center like spectators filling the best seats from the middle outward.
This alternating placement takes `O(N^2)` work per test case, matching one sort plus one pass over floor pairs.
Trying all `N!` floor permutations is far slower because `20!` exceeds `2.4 * 10^18`.

## Why It Works

Let `d(t) = A * t^2 + B * |t|` and choose `M = d(N)`.
Define the similarity kernel `K(t) = M - d(t)` for `|t| < N` and `K(t) = 0` otherwise.

1. The expected numerator equals `(C + M) * S^2 - sum_{x,y} q(x) * q(y) * K(|x - y|)`, where `S = sum Pi = 100`.
2. Minimizing expected time matches maximizing `sum_{x,y} q(x) * q(y) * K(|x - y|)` over all permutations `q`.
3. Because `A >= 0` and `B >= 0`, `K(t)` is even, nonnegative, and non-increasing in `|t|`.
4. Embed `q` on the integers by assigning `0` outside the `N` floors.
5. For any reflection `R` across `0` or `0.5`, two points on the same side stay closer to each other than across `R`.
6. Putting `max(q(x), q(R(x)))` on the favored side never decreases the `K` sum by the two-element rearrangement inequality.
7. Repeating reflections across `0` (favoring `+k` over `-k`) and `0.5` (favoring `1 - k` over `+k`) strictly lowers a nonnegative rank sum.
8. When reflections stop changing `q`, values descend in the order `0, +1, -1, +2, -2, ...` across `N` adjacent floors.
9. Reversing that order preserves all distances, so sorting ascending and filling outer slots inward produces the same optimal cost.

The table below defines each term used in the numerator calculation.

| Term | Meaning |
| :--- | :--- |
| `totalProb` | Sum of all gift probabilities (`100` under the statement bounds) |
| `denominatorRaw` | `totalProb * totalProb`, scaling percentage pairs to exact fractions |
| `floorGap` | Distance `j - i` between two distinct floors `i < j` |
| `stepCost` | Distance penalty `quadCoeff * floorGap^2 + linearCoeff * floorGap` |
| `weightedDistanceSum` | Sum of `arranged[i] * arranged[j] * stepCost` over `i < j` |
| `numeratorRaw` | `constCoeff * denominatorRaw + 2 * weightedDistanceSum` |
| `commonFactor` | `greatestCommonDivisor(numeratorRaw, denominatorRaw)` |

Every distance pair `(i, j)` with `i != j` enters twice, so doubling the upper-triangle sum stays exact.

Consider `N = 5`, `A = 1`, `B = 2`, `C = 1`, and probabilities `[40, 10, 30, 5, 15]`.
Sorting ascending gives `[5, 10, 15, 30, 40]`, and alternating outer placement gives `[5, 15, 40, 30, 10]`.
The table below lists all ten unordered floor pairs and their doubled contributions.

| Pair `(i, j)` | Weights `(q_i, q_j)` | Gap `j - i` | `stepCost` | `2 * q_i * q_j * stepCost` |
| :--- | :--- | :--- | :--- | :--- |
| `(0, 1)` | `(5, 15)` | `1` | `3` | `450` |
| `(0, 2)` | `(5, 40)` | `2` | `8` | `3200` |
| `(0, 3)` | `(5, 30)` | `3` | `15` | `4500` |
| `(0, 4)` | `(5, 10)` | `4` | `24` | `2400` |
| `(1, 2)` | `(15, 40)` | `1` | `3` | `3600` |
| `(1, 3)` | `(15, 30)` | `2` | `8` | `7200` |
| `(1, 4)` | `(15, 10)` | `3` | `15` | `4500` |
| `(2, 3)` | `(40, 30)` | `1` | `3` | `7200` |
| `(2, 4)` | `(40, 10)` | `2` | `8` | `6400` |
| `(3, 4)` | `(30, 10)` | `1` | `3` | `1800` |

Summing gives `2 * weightedDistanceSum = 41250`, adding `C * 10000` yields `51250 / 10000`, and dividing by `gcd = 1250` produces `41/8`.

All inputs are nonnegative integers, so the scanner needs no minus-sign branch.
With `N <= 20`, `A, B, C <= 10`, and `totalProb = 100`, `numeratorRaw` stays below `4 * 10^7` and fits in `int64`.
When `numeratorRaw` is `0`, `gcd(0, 10000)` returns `10000`, so the output prints `0/1`.

## Code

Input helper reads stdin into one flat string and parses nonnegative integers by byte index.

```nim
const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxGifts = 20

proc readAllInput(): string =
  result = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    result.add(lineBuffer)
    result.add(' ')

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    inc(scanPos)
  var parsedValue = 0
  while scanPos < dataLength:
    let digitValue = ord(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc(scanPos)
  result = parsedValue
```

`readAllInput` handles blank lines, tabs, CRLF endings, and missing trailing newlines.
`nextInt` skips ASCII whitespace and avoids per-token allocations.
Scanning visits each input byte once in `O(inputBytes)` time.

Euclidean helper and insertion sort keep the program self-contained and stack-allocated.

```nim
proc greatestCommonDivisor(firstValue: int64, secondValue: int64): int64 =
  var leftValue = firstValue
  var rightValue = secondValue
  while rightValue != 0:
    let remainderValue = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainderValue
  result = leftValue

proc sortAscending(values: var array[maxGifts, int], count: int) =
  for i in 1 ..< count:
    let currentValue = values[i]
    var insertPos = i - 1
    while insertPos >= 0 and values[insertPos] > currentValue:
      values[insertPos + 1] = values[insertPos]
      dec(insertPos)
    values[insertPos + 1] = currentValue
```

`greatestCommonDivisor` uses `int64` and returns `leftValue` when `rightValue` hits `0`, handling the `0/1` case cleanly.
`sortAscending` runs in `O(N^2)` over a fixed 20-element array without heap allocation.

Solver places the sorted probabilities from the ends inward and reduces the exact fraction.

```nim
proc solveCase(
  giftCount: int,
  quadCoeff: int64,
  linearCoeff: int64,
  constCoeff: int64,
  probs: var array[maxGifts, int],
  arranged: var array[maxGifts, int]
): tuple[numerator: int64, denominator: int64] =
  sortAscending(probs, giftCount)
  var leftSlot = 0
  var rightSlot = giftCount - 1
  for i in 0 ..< giftCount:
    if (i and 1) == 0:
      arranged[leftSlot] = probs[i]
      inc(leftSlot)
    else:
      arranged[rightSlot] = probs[i]
      dec(rightSlot)
  var totalProb: int64 = 0
  for i in 0 ..< giftCount:
    totalProb += int64(arranged[i])
  var weightedDistanceSum: int64 = 0
  for i in 0 ..< giftCount:
    let leftWeight = int64(arranged[i])
    for j in (i + 1) ..< giftCount:
      let floorGap = int64(j - i)
      let stepCost = quadCoeff * floorGap * floorGap + linearCoeff * floorGap
      weightedDistanceSum += leftWeight * int64(arranged[j]) * stepCost
  let denominatorRaw = totalProb * totalProb
  let numeratorRaw = constCoeff * denominatorRaw + 2'i64 * weightedDistanceSum
  let commonFactor = greatestCommonDivisor(numeratorRaw, denominatorRaw)
  result = (numeratorRaw div commonFactor, denominatorRaw div commonFactor)
```

`leftSlot` and `rightSlot` walk inward toward the center, leaving the largest gift in the middle.
The inner loop starts at `i + 1`, so each pair is counted once and doubled via `2'i64 * weightedDistanceSum`.
Total cost per test case is `O(N^2 + log(denominatorRaw))`.

Driver reuses fixed arrays across cases and flushes output in `256 KiB` chunks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var probs: array[maxGifts, int]
  var arranged: array[maxGifts, int]
  var outputBuffer = ""
  for _ in 0 ..< testCount:
    let giftCount = nextInt(inputData, scanPos)
    let quadCoeff = int64(nextInt(inputData, scanPos))
    let linearCoeff = int64(nextInt(inputData, scanPos))
    let constCoeff = int64(nextInt(inputData, scanPos))
    for i in 0 ..< giftCount:
      probs[i] = nextInt(inputData, scanPos)
    let reduced = solveCase(giftCount, quadCoeff, linearCoeff, constCoeff, probs, arranged)
    outputBuffer.add($reduced.numerator)
    outputBuffer.add('/')
    outputBuffer.add($reduced.denominator)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

Reusing `probs` and `arranged` avoids allocations inside the test loop.
Flushing only at `flushBlockBytes` keeps stdout calls minimal and caps buffer memory.

## Complexity

The table below lists time and space per phase for `T` test cases with `N` gifts and total probability sum `S = 100`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Read and scan input | `O(inputBytes)` | `O(inputBytes)` |
| Sort probabilities per case | `O(N^2)` | `O(1)` |
| Outer-to-inner placement per case | `O(N)` | `O(1)` |
| Pairwise cost sum per case | `O(N^2)` | `O(1)` |
| GCD fraction reduction per case | `O(log S)` | `O(1)` |
| Buffered output | `O(outputBytes)` | `O(min(outputBytes, 256 KiB))` |
| Total | `O(inputBytes + T * (N^2 + log S))` | `O(inputBytes + min(outputBytes, 256 KiB))` |

With `T <= 100` and `N <= 20`, the algorithm performs at most `19,000` pair steps across the entire input.
A brute-force search over permutations takes `O(T * N! * N^2)` time, which is infeasible at `N = 20`.
