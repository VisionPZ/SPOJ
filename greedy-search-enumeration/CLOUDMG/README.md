# CLOUDMG — Cloud Computing (SPOJ)

https://www.spoj.com/problems/CLOUDMG/

## Problem

You need to buy `K` servers, one for each client demand `D` with its smallest matching server price `P`. You can use at most `L` distinct server types, and a server meeting demand `c` also serves any smaller demand at the same price `P`. Find the lowest total cost to serve all `K` clients.

Each input file holds multiple test cases. Each case starts with `K` and `L`, followed by `K` lines containing `D` and `P`. Input ends with `0 0`, which produces no output.

Equal demands always share the same price. Higher demands never cost less than lower demands. For each case, print one integer `T`, the minimum total cost.

The table lists the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| Servers per case (`K`) | `1 <= L <= K <= 2000` |
| Client demand (`D`) | `1 <= D <= 2000` |
| Server price (`P`) | `1 <= P <= 100000` |
| Price order | `Di < Dj` implies `Pi <= Pj` |
| Time limit | `1 s` |
| Source limit | `50000 B` |

The maximum single-case cost is `2000 * 100000 = 200000000`, which fits in a 64-bit integer.

Sample input:

```text
10 3
1 1
2 4
3 5
4 7
5 8
6 12
7 13
8 18
9 19
10 21
0 0
```

Sample output:

```text
129
```

## Idea

Imagine putting a fixed ticket fee on each new server type instead of counting types directly. Raising the fee makes the cheapest plan pick fewer server types, and lowering the fee lets it pick more.

We merge clients with equal prices into sorted groups with counts and prefix sums. Then we binary search the per-type fee (Aliens trick, also called Lagrangian relaxation) and solve each penalized round with a monotonic lower hull (convex hull trick). Each round visits every group once in constant amortized time.

A naive dynamic program tries every split point across all `L` layers and takes `O(L * n^2)` steps, which wastes work on repeated splits. Merging equal prices and pairing the penalty search with the lower hull drops each case to `O(n log(K * P))` time.

## Why It Works

1. Sorting clients by demand and merging equal prices preserves every optimal cost. A server of equal price and higher capacity serves every earlier demand at zero extra cost.
2. Each chosen server type covers a contiguous range `(j, i]` of groups. Every client in that range pays `groupPrices[i]`, so the range cost is `(groupPrefix[i] - groupPrefix[j]) * groupPrices[i]`.
3. This range cost obeys the quadrangle inequality: for `a <= b <= c <= d`, `cost(a, c) + cost(b, d) - cost(a, d) - cost(b, c) = -(groupPrefix[b - 1] - groupPrefix[a - 1]) * (groupPrices[d] - groupPrices[c]) <= 0`.
4. By the quadrangle inequality, the best cost `f(t)` for `t` server types is convex and non-increasing. Its marginal savings `f(t - 1) - f(t)` shrink as `t` grows.
5. For any integer penalty `penaltyValue`, minimizing `f(t) + penaltyValue * t` selects the smallest `t` on the supporting line of slope `-penaltyValue`. When `penaltyValue` is the smallest integer giving `usedTypes <= maxTypes`, `f(maxTypes)` equals `totalWithPenalty - penaltyValue * maxTypes`, even on flat collinear ties.
6. In each round, `hullIntercept[j] - groupPrefix[j] * queryPoint` defines lines with strictly decreasing slopes `-groupPrefix[j]`. Query points `groupPrices[i] shl segShift` never decrease, so a two-ended queue keeps the lower hull in linear time.
7. Packing `cost` and `usedTypes` into `(cost shl 11) + usedTypes` breaks exact cost ties toward fewer server types inside the same linear comparison. Because `groupCount <= 2000 < 2048` and `hullIntercept[j] <= 4.1e8 * 2048`, every hull cross-product stays below `1.7e15`, well inside signed 64-bit integers.

The table names each term in the penalized recurrence and hull test.

| Term | Formula | Role |
| --- | --- | --- |
| Group prefix | `groupPrefix[i]` | Total clients in groups `1..i` |
| Range cost | `(groupPrefix[i] - groupPrefix[j]) * groupPrices[i]` | Cost of one server type covering groups `j+1..i` |
| Packed state | `(cost shl 11) + usedTypes` | Orders by cost first and fewer types on ties |
| Line value | `hullIntercept[j] - groupPrefix[j] * queryPoint` | Value of transition `j` at `queryPoint = price shl 11` |
| Hull removal | `deltaMidLeft * slopeNewMid >= deltaNewMid * slopeMidLeft` | Drops a middle line that never beats its neighbors |
| Recovery | `bestTotal - bestPenalty * targetTypes` | Removes the penalty term to recover `f(maxTypes)` |

Cross-multiplying with strictly positive slope gaps avoids division and floating-point rounding.

The table traces the sample (`K = 10`, `L = 3`) across server-type counts.

| Types `t` | Best cost `f(t)` | Marginal gain `f(t-1) - f(t)` |
| --- | --- | --- |
| `1` | `210` | `-` |
| `2` | `145` | `65` |
| `3` | `129` | `16` |
| `4` | `120` | `9` |
| `5` | `116` | `4` |
| `6` | `112` | `4` |

The gains `65, 16, 9, 4, 4` never increase, which shows convexity on the sample.

The table shows the penalized solver on the sample for key penalties.

| Penalty | Penalized total `g` | Fewest types | `g - 3 * penalty` |
| --- | --- | --- | --- |
| `8` | `152` | `4` | `128` |
| `9` | `156` | `3` | `129` |
| `10` | `159` | `3` | `129` |
| `16` | `177` | `2` | `129` |

Penalty `9` is the smallest integer that keeps `usedTypes <= 3`, recovering `156 - 9 * 3 = 129`.

## Code

The program reads all input into one buffer and scans unsigned integers by index.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  if pos >= data.len:
    return 0
  var parsedValue = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    parsedValue = parsedValue * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return parsedValue
```

This loop skips spaces, tabs, blank lines, and carriage returns in `O(input bytes)` time. Checking `pos >= data.len` prevents reading past the end of the buffer.

Answers collect in one buffer and flush in `256 KiB` blocks.

```nim
var outputBuffer = ""

proc appendAnswer(answerValue: int64) =
  outputBuffer.add $answerValue
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Block flushing caps memory at one block and avoids one stream write per answer. A final flush writes any leftover bytes after the loop ends.

`runPenalizedDp` evaluates one penalty value using a monotonic lower hull.

```nim
proc runPenalizedDp(penaltyValue: int64, lastCount: var int): int64 =
  var headIndex = 0
  var tailIndex = 0
  hullIntercept[0] = 0'i64
  hullQueue[tailIndex] = 0
  tailIndex += 1
  var lastCost = 0'i64
  for groupIndex in 1..groupCount:
    let priceValue = groupPrices[groupIndex]
    let queryPoint = priceValue shl segShift
    while headIndex + 1 < tailIndex:
      let firstCandidate = hullQueue[headIndex]
      let secondCandidate = hullQueue[headIndex + 1]
      let firstValue = hullIntercept[firstCandidate] - groupPrefix[firstCandidate] * queryPoint
      let secondValue = hullIntercept[secondCandidate] - groupPrefix[secondCandidate] * queryPoint
      if firstValue >= secondValue:
        headIndex += 1
      else:
        break
    let bestCandidate = hullQueue[headIndex]
    let baseCost = groupPrefix[groupIndex] * priceValue + penaltyValue
    let candidateValue = hullIntercept[bestCandidate] - groupPrefix[bestCandidate] * queryPoint
    let packedState = (baseCost shl segShift) + 1'i64 + candidateValue
    lastCost = packedState shr segShift
    lastCount = int(packedState and segMask)
    hullIntercept[groupIndex] = packedState
    while headIndex + 1 < tailIndex:
      let leftLine = hullQueue[tailIndex - 2]
      let midLine = hullQueue[tailIndex - 1]
      let deltaMidLeft = hullIntercept[midLine] - hullIntercept[leftLine]
      let deltaNewMid = packedState - hullIntercept[midLine]
      let slopeNewMid = groupPrefix[groupIndex] - groupPrefix[midLine]
      let slopeMidLeft = groupPrefix[midLine] - groupPrefix[leftLine]
      if deltaMidLeft * slopeNewMid >= deltaNewMid * slopeMidLeft:
        tailIndex -= 1
      else:
        break
    hullQueue[tailIndex] = groupIndex
    tailIndex += 1
  return lastCost
```

`groupIndex` visits every group once from `1` to `groupCount`. Each candidate enters and leaves `hullQueue` at most once, so one call takes `O(groupCount)` time.

`solveCase` aggregates demands, handles trivial bounds, and binary searches the penalty.

```nim
  if maxTypes >= groupCount:
    var exactTotal = 0'i64
    for idx in 1..groupCount:
      exactTotal += (groupPrefix[idx] - groupPrefix[idx - 1]) * groupPrices[idx]
    return exactTotal

  if maxTypes == 1:
    return groupPrefix[groupCount] * groupPrices[groupCount]

  let targetTypes = int64(maxTypes)
  var lowPenalty = 1'i64
  var highPenalty = groupPrefix[groupCount] * groupPrices[groupCount]
  var bestPenalty = highPenalty
  var bestTotal = 0'i64
  while lowPenalty <= highPenalty:
    let midPenalty = (lowPenalty + highPenalty) shr 1
    var usedTypes = 0
    let totalWithPenalty = runPenalizedDp(midPenalty, usedTypes)
    if usedTypes <= maxTypes:
      bestPenalty = midPenalty
      bestTotal = totalWithPenalty
      highPenalty = midPenalty - 1'i64
    else:
      lowPenalty = midPenalty + 1'i64
  return bestTotal - bestPenalty * targetTypes
```

Handling `maxTypes >= groupCount` and `maxTypes == 1` directly skips binary search on trivial cases. Starting `lowPenalty` at `1` is exact because strict price increases guarantee positive marginal savings.

The main loop processes cases until both values are zero.

```nim
while true:
  let serverCount = nextInt(inputData, scanPos)
  let maxTypes = nextInt(inputData, scanPos)
  if serverCount == 0 and maxTypes == 0:
    break
  appendAnswer(solveCase(serverCount, maxTypes))

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
```

Each call resets every touched `demandCount` entry to zero, so no state leaks across cases.

## Complexity

Total work per case is `O(K + n log(K * P))` time with `O(Dmax)` static memory, where `n <= min(K, Dmax)` is the number of distinct prices.

The table breaks down time and space across each phase of one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(K)` | `O(input bytes)` |
| Bucket and merge equal prices | `O(K + n)` or `O(K + n log n)` | `O(Dmax)` |
| Penalty binary search with hull | `O(n log(K * P))` | `O(n)` |
| Buffered output | `O(1)` per case | `O(256 KiB)` |
| Total per case | `O(K + n log(K * P))` | `O(Dmax + input bytes)` |

For `K = 2000` and `P = 100000`, the search takes at most `28` linear passes of up to `2000` groups.

A direct dynamic program over `L` layers and all split points takes `O(L * n^2)` time, which is thousands of times slower at the limits.
