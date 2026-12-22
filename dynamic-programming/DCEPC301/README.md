# DCEPC301 — Foodie Golu (SPOJ)

https://www.spoj.com/problems/DCEPC301/

## Problem

You have `n` stalls in a line, each with a positive value. Each step picks index `m div 2` or `m div 2 + 1` (zero-based) among the `m` remaining stalls.

You discard that stall plus all stalls on one side. Cooking speed starts at `1` and doubles each step, and you maximize total food modulo `10^9 + 7`.

Input starts with `T`, the number of test cases. Each case gives `n`, followed by `n` space-separated integers representing stall values. Output `T` lines, one integer per test case modulo `10^9 + 7`.

The table summarizes the statement bounds and judge limits.

| Parameter | Limit |
| --- | --- |
| Test cases `T` | `1 <= T <= 5` |
| Stall count `n` | `1 <= n <= 3000` |
| Stall value | `1 <= value <= 3000` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Every input stays within 75 KB, and every test case outputs one integer.

Sample input:

```text
1
5
2 4 1 3 5
```

Sample output:

```text
21
```

## Idea

Think of tearing a paper strip near the middle over and over: only a few strip lengths can ever appear. We run bottom-up dynamic programming (solving smaller pieces first and reusing stored answers) over only the reachable subarray lengths. Each table cell computes the best answer for one subarray in constant time from at most four smaller cells.

Naive recursion explores overlapping decision branches and repeats the same subarrays exponentially many times. Filling only reachable lengths solves the worst `n = 3000` case in about 141,000 cell updates.

## Why It Works

1. Speed doubles every step, so picking a stall now and continuing on a remaining subarray yields `value + 2 * best(subarray)` at unit starting speed.
2. Because `2` factors out of every remaining step, the best value of any subarray does not depend on how many steps led to it.
3. For `m >= 3`, picking offset `m div 2` or `m div 2 + 1` yields child lengths inside `[floor(m/2) - 1, floor(m/2) + 1]`.
4. By induction, at most five distinct lengths appear at each depth, giving at most `53` reachable lengths for any `n <= 3000`.
5. The longest move chain for `n = 3000` eats `13` stalls, so the maximum possible total is `3000 * (2^13 - 1) = 24,573,000`.
6. That bound sits far below `10^9 + 7`, so taking the modulus at the end matches reducing speeds at every step.

The table maps each recurrence term to its role.

| Term | Meaning |
| --- | --- |
| `firstOffset = currentLength shr 1` | Zero-based index `m div 2` inside the current window |
| `secondOffset = firstOffset + 1` | Zero-based index `m div 2 + 1` inside the current window |
| `firstBest` | Larger score between the left and right windows around `firstOffset` |
| `secondBest` | Larger score between the left and right windows around `secondOffset` |
| `moduloValue` | Output modulus `1000000007` applied once to the root answer |

The table traces every reachable length row on the sample input `[2, 4, 1, 3, 5]`.

| Length | Reachable row values (by starting index) |
| --- | --- |
| `1` | `[2, 4, 1, 3, 5]` |
| `2` | `[4, 4, 3, 5]` |
| `3` | `[9, 11, 13]` |
| `5` | `[21]` |

Length `5` at index `0` picks offset `3` (value `3`) and keeps the left window (score `9`). Total food equals `3 + 2 * 9 = 21`.

## Code

Bulk input reads stdin into one string buffer and parses integers by index without splitting tokens.

```nim
proc readAllInput(): string =
  var line = ""
  var buffer = ""
  while readLine(stdin, line):
    buffer.add(line)
    buffer.add(' ')
  buffer

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    inc(scanPos)
  var value = 0
  while scanPos < dataLength:
    let code = int(inputData[scanPos])
    if code < firstDigitValue or code > lastDigitValue:
      break
    value = value * 10 + (code - firstDigitValue)
    inc(scanPos)
  value
```

Appending a space after every line keeps adjacent tokens separate across blank lines, tabs, and CRLF endings. The scanner stops cleanly at EOF even without a trailing newline.

Breadth-first discovery collects every subarray length reachable from `stallCount`, then sorts those lengths in ascending order.

```nim
  queueLengths.setLen(0)
  sortedLengths.setLen(0)
  queueLengths.add(stallCount)
  lengthSlot[stallCount] = 0
  var headIndex = 0
  while headIndex < queueLengths.len:
    let currentLength = queueLengths[headIndex]
    inc(headIndex)
    sortedLengths.add(currentLength)
    if currentLength > 2:
      let firstOffset = currentLength shr 1
      let secondOffset = firstOffset + 1
      let childLengths = [
        firstOffset,
        currentLength - 1 - firstOffset,
        secondOffset,
        currentLength - 1 - secondOffset
      ]
      for childIndex in 0 .. 3:
        let childLength = childLengths[childIndex]
        if childLength > 0 and lengthSlot[childLength] == -1:
          lengthSlot[childLength] = 0
          queueLengths.add(childLength)

  for outerIndex in 1 ..< sortedLengths.len:
    let keyLength = sortedLengths[outerIndex]
    var innerIndex = outerIndex - 1
    while innerIndex >= 0 and sortedLengths[innerIndex] > keyLength:
      sortedLengths[innerIndex + 1] = sortedLengths[innerIndex]
      dec(innerIndex)
    sortedLengths[innerIndex + 1] = keyLength
```

Because `sortedLengths` holds at most `53` lengths, insertion sort finishes in negligible time with no library import. Sorting ascending guarantees every child length is computed before its parent reads it.

The flat table assigns each reachable length a contiguous row slice so inner loops stay cache-friendly.

```nim
  let lengthCount = sortedLengths.len
  rowOffsets.setLen(lengthCount)
  var totalCells = 0
  for slotIndex in 0 ..< lengthCount:
    let currentLength = sortedLengths[slotIndex]
    lengthSlot[currentLength] = slotIndex
    rowOffsets[slotIndex] = totalCells
    totalCells = totalCells + (stallCount - currentLength + 1)

  if tableValues.len < totalCells:
    tableValues.setLen(totalCells)
```

One flat `int64` sequence replaces an `n x n` matrix and avoids reallocating between test cases. At `n = 2996`, `totalCells` peaks at `141,701` entries.

The transition loop handles base lengths `1` and `2`, then computes larger windows from up to four smaller rows.

```nim
    if currentLength == 1:
      for leftIndex in 0 .. maxLeft:
        tableValues[rowBase + leftIndex] = stallValues[leftIndex]
    elif currentLength == 2:
      for leftIndex in 0 .. maxLeft:
        let leftValue = stallValues[leftIndex]
        let rightValue = stallValues[leftIndex + 1]
        if leftValue >= rightValue:
          tableValues[rowBase + leftIndex] = leftValue
        else:
          tableValues[rowBase + leftIndex] = rightValue
    else:
      let firstOffset = currentLength shr 1
      let secondOffset = firstOffset + 1
      let firstLeftLength = firstOffset
      let firstRightLength = currentLength - 1 - firstOffset
      let secondLeftLength = secondOffset
      let secondRightLength = currentLength - 1 - secondOffset
      let firstLeftBase = rowOffsets[lengthSlot[firstLeftLength]]
      let firstRightBase = if firstRightLength > 0: rowOffsets[lengthSlot[firstRightLength]] else: -1
      let secondLeftBase = rowOffsets[lengthSlot[secondLeftLength]]
      let secondRightBase = if secondRightLength > 0: rowOffsets[lengthSlot[secondRightLength]] else: -1

      for leftIndex in 0 .. maxLeft:
        var firstBest = tableValues[firstLeftBase + leftIndex]
        if firstRightLength > 0:
          let firstRightVal = tableValues[firstRightBase + leftIndex + firstOffset + 1]
          if firstRightVal > firstBest:
            firstBest = firstRightVal
        let firstScore = stallValues[leftIndex + firstOffset] + 2'i64 * firstBest

        var secondBest = tableValues[secondLeftBase + leftIndex]
        if secondRightLength > 0:
          let secondRightVal = tableValues[secondRightBase + leftIndex + secondOffset + 1]
          if secondRightVal > secondBest:
            secondBest = secondRightVal
        let secondScore = stallValues[leftIndex + secondOffset] + 2'i64 * secondBest

        if firstScore >= secondScore:
          tableValues[rowBase + leftIndex] = firstScore
        else:
          tableValues[rowBase + leftIndex] = secondScore
```

Guarding `firstRightLength > 0` and `secondRightLength > 0` prevents invalid row lookups when picking the rightmost stall of length `3` or `4`. Every inner operation runs in `O(1)` time with integer arithmetic.

The driver reuses all buffers across cases and flushes output in `256 KiB` blocks.

```nim
  for caseIndex in 0 ..< caseCount:
    let stallCount = nextInt(inputData, scanPos)
    if stallValues.len < stallCount:
      stallValues.setLen(stallCount)
    for stallIndex in 0 ..< stallCount:
      stallValues[stallIndex] = int64(nextInt(inputData, scanPos))
    let answer = solveCase(
      stallValues,
      stallCount,
      lengthSlot,
      queueLengths,
      sortedLengths,
      rowOffsets,
      tableValues
    )
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Hoisting buffers outside the loop skips repeated heap allocations across test cases. The trailing flush writes any remaining bytes before exit.

## Complexity

Let `n` be the stall count and `L` be the number of reachable lengths (`L = O(log n)`).

The table lists the time and space cost of each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(input bytes)` | `O(input bytes)` |
| Discover and sort lengths | `O(L^2)` | `O(n)` |
| Fill reachable DP rows | `O(n * L)` | `O(n * L)` |
| Total per test case | `O(n log n)` | `O(n log n)` |

At `n <= 3000`, at most `53` lengths and `141,701` cells are needed per case, whereas a full `n x n` table fills `4,501,500` cells. Restricting the table to reachable lengths shrinks both runtime and memory by more than thirtyfold.
