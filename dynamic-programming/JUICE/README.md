# JUICE — Juice Extractor (SPOJ)

https://www.spoj.com/problems/JUICE/

## Problem

Given `N` fruit intervals `[Xi, Yi]`, pick any set of slice times. A slice cuts every remaining fruit present at that time, inclusive, and scores the cut count when that count is at least three. Compute the maximum total bonus score.

### Input

The first line holds `T`, the number of test cases (`T <= 200`). Each test case starts with `N`, the number of fruits (`1 <= N <= 1000`). The next `N` lines each hold two integers `Xi` and `Yi` (`0 <= Xi <= Yi <= 1000000000`), the appear and disappear times.

### Output

For each test case, print one line in the format `Case #k: ans`, where `k` starts at `1`.

### Limits

This table lists the input bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases (`T`) | `1 <= T <= 200` |
| Fruits per case (`N`) | `1 <= N <= 1000` |
| Interval endpoints (`Xi, Yi`) | `0 <= Xi <= Yi <= 10^9` |
| Time limit | `1000 ms` |
| Source limit | `50000 B` |

All values fit in signed 32-bit integers, and the answer never exceeds `N`.

### Sample Input

```text
1
10
1 10
2 11
3 12
4 13
13 14
14 15
13 19
20 22
21 23
22 24
```

### Sample Output

```text
Case #1: 10
```

## Idea

Think of a timeline sweep like sliding a ruler across stacked cards along their left edges. We sort the appear times `Xi` and run dynamic programming (DP, saving the best score per time) using a Fenwick tree and segment tree. Each fruit enters and expires once, so every update costs `O(log N)`.

A naive DP checks every prior slice time `i < j`, taking `O(N^2)` per test case. Splitting the prior slice times by the three-fruit threshold lets a single range-maximum query replace the inner scan. The sweep computes the exact optimal score in `O(N log N)` time per test case.

## Why It Works

1. Any useful slice time can move left to the largest appear time `Xi <= t`. Moving left keeps every fruit already cut, never splits an earlier slice's boundary, and only adds expired fruits that no other slice could reach.
2. If slices sit at sorted times `s[1] < s[2] < ... < s[M]` (with `s[0] = -1`), a fruit is cut at `s[j]` if and only if `s[j-1] < Xi <= s[j] <= Yi`. A slice removes all fruits on screen, so every earlier fruit with `Xi <= s[j-1]` was already cut or expired.
3. Let `dp[j]` be the maximum score using slice times in `{s[1]..s[j]}` with a slice at `s[j]`. Because adding a zero-score slice at `s[j]` preserves the previous score, `dp[0] <= dp[1] <= ... <= dp[M]` holds, and the answer is `dp[M]`.
4. Let `totalActive` count fruits active at `s[j]`, and let `prefixActive(i)` count active fruits with `Xi <= s[i]`. Then the slice count from `s[i]` to `s[j]` is `totalActive - prefixActive(i)`.
5. Because `prefixActive(i)` never decreases with `i`, the valid previous indices split at one cutoff `splitIdx`. Indices `i <= splitIdx` cut at least three fruits, scoring `dp[i] - prefixActive(i) + totalActive`. Indices `i > splitIdx` cut fewer than three fruits, scoring at most `dp[j - 1]`.
6. When a fruit with start index `startIdx` expires before `s[j]`, `prefixActive(i)` drops by one for every `i >= startIdx`. That adds `+1` to `dp[i] - prefixActive(i)` on the range `[startIdx, j - 1]`.

This table defines each term used in the sweep.

| Term | Role |
| :--- | :--- |
| `s[j]` | `j`-th unique sorted appear time (`1 <= j <= M`) |
| `activeBit` | Fenwick tree storing active fruit counts by start index |
| `totalActive` | Total number of fruits covering `s[j]` |
| `splitIdx` | Largest `i < j` with `prefixActive(i) <= totalActive - 3` |
| `segMax` | Lazy segment tree storing `max(dp[i] - prefixActive(i))` |
| `dp[j]` | Best score achievable with a slice at `s[j]` |

Every quantity updates in `O(log M)` time as the sweep moves from `s[j-1]` to `s[j]`.

### Worked Example

Consider the trap case `[(1, 5), (2, 5), (3, 5), (4, 10), (5, 10), (6, 10)]`. Cutting at the peak overlap `t = 5` scores only `5`, while cutting at `t = 3` and `t = 6` scores `6`.

This trace shows the state at every unique start time `t`.

| `j` | `t` | Expired | Active | `activeByStart[1..j]` | `dp[j]` | Winning Choice |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | `1` | none | `1` | `[1]` | `0` | `dp[0] = 0` |
| `2` | `2` | none | `2` | `[1, 1]` | `0` | `dp[1] = 0` |
| `3` | `3` | none | `3` | `[1, 1, 1]` | `3` | `dp[0] + 3 = 3` |
| `4` | `4` | none | `4` | `[1, 1, 1, 1]` | `4` | `dp[0] + 4 = 4` |
| `5` | `5` | none | `5` | `[1, 1, 1, 1, 1]` | `5` | `dp[0] + 5 = 5` |
| `6` | `6` | `(1,5),(2,5),(3,5)` | `3` | `[0, 0, 0, 1, 1, 1]` | `6` | `dp[3] + 3 = 6` |

At `j = 6`, three fruits expire, leaving `totalActive = 3` and `splitIdx = 3`, so `dp[3] + 3 = 6` beats `dp[5] = 5`.

## Code

Bulk input reader and hand digit scanner read stdin once and skip all whitespace without per-token allocation.

```nim
proc readAllInput(): string =
  var buffer = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = buffer.len
    buffer.setLen(previousLen + bytesRead)
    copyMem(addr buffer[previousLen], addr chunkBuffer[0], bytesRead)
  result = buffer

proc nextInt(): int32 =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value: int32 = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + int32(ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value
```

Loop runs over bytes of `inputData` in `O(inputBytes)` total time. Skipping non-digit bytes handles blank lines, tabs, CRLF, and missing trailing newlines safely because all inputs are non-negative.

Block-buffered writer appends formatted lines to one string and flushes every `256 KiB`.

```nim
proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendCaseAnswer(caseNumber: int, answer: int32) =
  outputBuffer.add "Case #"
  outputBuffer.add $caseNumber
  outputBuffer.add ": "
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
```

Reusing `outputBuffer` with `setLen(0)` avoids reallocating memory on each flush. Each case line appends in `O(1)` amortized time.

Fenwick tree update and binary lifting find `splitIdx` in `O(log M)` without a separate binary search.

```nim
proc bitAdd(index: int, delta: int32, maxIndex: int) =
  var cursor = index
  while cursor <= maxIndex:
    activeBit[cursor] = activeBit[cursor] + delta
    cursor = cursor + (cursor and -cursor)

proc findSplitIndex(targetPrefix: int32, maxIndex: int, highestPower: int): int =
  var currentIdx = 0
  var runningSum: int32 = 0
  var step = highestPower
  while step > 0:
    let nextIdx = currentIdx + step
    if nextIdx <= maxIndex and runningSum + activeBit[nextIdx] <= targetPrefix:
      currentIdx = nextIdx
      runningSum = runningSum + activeBit[nextIdx]
    step = step shr 1
  result = currentIdx
```

Passing `sliceIdx - 1` as `maxIndex` guarantees `splitIdx` stays strictly before the current slice. Every count in `activeBit` stays non-negative because fruits only expire after entering.

Per-case sweep compresses start times, expires finished fruits, adds new fruits, and evaluates `dp[sliceIdx]`.

```nim
  var endCursor = 0
  var totalActive: int32 = 0
  for sliceIdx in 1 .. uniqueCount:
    let sliceTime = uniqueTimes[sliceIdx]
    while endCursor < fruitCount:
      let expiringFruit = int(endOrder[endCursor])
      if endTimes[expiringFruit] >= sliceTime:
        break
      let startIdx = int(startIdxOfFruit[expiringFruit])
      bitAdd(startIdx, -1, uniqueCount)
      dec totalActive
      rangeAdd(1, 0, uniqueCount, startIdx, sliceIdx - 1, 1)
      inc endCursor

    let addedHere = startCount[sliceIdx]
    bitAdd(sliceIdx, addedHere, uniqueCount)
    totalActive = totalActive + addedHere

    var bestScore = dp[sliceIdx - 1]
    if totalActive >= 3:
      let splitIdx = findSplitIndex(totalActive - 3, sliceIdx - 1, highestPower)
      let candidateScore = totalActive + rangeMax(1, 0, uniqueCount, 0, splitIdx)
      if candidateScore > bestScore:
        bestScore = candidateScore

    dp[sliceIdx] = bestScore
    pointSet(1, 0, uniqueCount, sliceIdx, bestScore - totalActive)

  result = dp[uniqueCount]
```

Every expiring fruit satisfies `endTimes[expiringFruit] < sliceTime`, so its `startIdx` is at most `sliceIdx - 1`. Calling `pointSet` after evaluating `bestScore` writes `dp[sliceIdx] - totalActive` for later queries in `O(log M)` time.

Lazy segment tree supports range add, range maximum, and point overwrite over `0..uniqueCount`.

```nim
proc pushNode(nodeIndex: int) =
  let pending = segLazy[nodeIndex]
  if pending != 0:
    let leftChild = nodeIndex shl 1
    let rightChild = leftChild or 1
    segMax[leftChild] = segMax[leftChild] + pending
    segLazy[leftChild] = segLazy[leftChild] + pending
    segMax[rightChild] = segMax[rightChild] + pending
    segLazy[rightChild] = segLazy[rightChild] + pending
    segLazy[nodeIndex] = 0

proc rangeAdd(nodeIndex, leftBound, rightBound, queryLeft, queryRight: int, delta: int32) =
  if queryLeft <= leftBound and rightBound <= queryRight:
    segMax[nodeIndex] = segMax[nodeIndex] + delta
    segLazy[nodeIndex] = segLazy[nodeIndex] + delta
    return
  pushNode(nodeIndex)
  let midBound = (leftBound + rightBound) shr 1
  let leftChild = nodeIndex shl 1
  let rightChild = leftChild or 1
  if queryLeft <= midBound:
    rangeAdd(leftChild, leftBound, midBound, queryLeft, queryRight, delta)
  if queryRight > midBound:
    rangeAdd(rightChild, midBound + 1, rightBound, queryLeft, queryRight, delta)
  let leftVal = segMax[leftChild]
  let rightVal = segMax[rightChild]
  segMax[nodeIndex] = if leftVal >= rightVal: leftVal else: rightVal
```

Pushing pending values before descending keeps every ancestor and queried range exact. Each call touches at most `O(log M)` nodes, with recursion depth at most `10` for `M <= 1000`.

## Complexity

This table breaks down time and space across each phase of one test case.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read and parse | `O(inputBytes)` total | `O(inputBytes)` |
| Merge sort starts and end order | `O(N log N)` | `O(N)` |
| Coordinate compression and lookup | `O(N log N)` | `O(N)` |
| Sweep with Fenwick and segment tree | `O(N log N)` | `O(N)` |
| Total per test case | `O(N log N)` | `O(N)` |

Total runtime across all `T` cases is `O(T * N log N + inputBytes)`, and extra memory is `O(N)` reused across cases. By contrast, a direct DP checking every earlier slice time takes `O(T * N^2)`. Reusing flat arrays keeps both work and memory small at maximum bounds.
