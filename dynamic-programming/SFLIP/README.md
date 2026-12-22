# SFLIP — Segment Flip (SPOJ)

Problem URL: https://www.spoj.com/problems/SFLIP/

## Problem

You receive an array of `N` integers. You may pick up to `K` non-overlapping contiguous segments and negate every number in each chosen segment.

Your goal is to make the final sum of the whole array as large as possible.

### Input

- Line 1 holds two integers `N` and `K`.
- Line 2 holds `N` integers `a_1, a_2, ..., a_N`.

### Output

Print one integer: the largest possible sum after at most `K` segment flips, followed by a newline.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Array length `N` | `1 <= N <= 100000` |
| Flip limit `K` | `0 <= K <= N` |
| Element value `a_i` | `-10000 <= a_i <= 10000` |
| Time limit | `100 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

Adjacent segments are allowed because `j < k` holds when `k = j + 1`.

### Sample

Input:

```text
3 1
-5 2 -3
```

Output:

```text
6
```

## Idea

Imagine a row of beads grouped into alternating good runs and bad runs. Flipping a segment turns a bad negative run into a gain, so negating every number makes positive runs desirable.

The program drops zeros, merges same-sign neighbors into alternating blocks, and trims outer negative blocks. If at most `K` positive blocks exist, it flips all of them.

Otherwise, it puts every block's magnitude into a min-heap (a tree that always pops the smallest value) linked as a doubly-linked list. Each pop removes one positive block at the smallest possible loss, either by dropping an outer positive block or by merging a middle triple.

A naive dynamic program tracks every position and flip count in `O(N * K)` time, which fails for `N = 100000`. One linear compression pass and at most `N / 2` heap steps solve the problem in milliseconds.

## Why It Works

1. Flipping segment `[l, r]` changes the total sum by `-2 * sum(a[l..r])`.
2. Setting `flippedValue = -a_i` turns the task into picking at most `K` disjoint subarrays with the largest total sum.
3. Zero values never change any sum, so ignoring zeros preserves every optimal choice and lets neighboring same-sign values merge.
4. Outer negative blocks never help a flip, so trimming them leaves an odd-length list that starts and ends with positive blocks.
5. Starting from all `positiveCount` positive blocks, reducing the count by one requires either dropping a positive block or merging two positive blocks across one negative block.
6. The greedy minimum-cost pop works because the optimum sum is concave in `K` (each extra allowed flip yields a non-increasing gain).
7. When an interior node `nodeIdx` pops with cost `entryCost`, its neighbors both have cost at least `entryCost`.
8. The replacement cost `blockCost[leftIdx] + blockCost[rightIdx] - entryCost` stays positive and represents the exact cost to undo that choice later.
9. Dropping an outer positive block also removes its adjacent negative block, so alive nodes always stay strictly alternating with positive endpoints.
10. Every alive node sits in the heap at most once, so skipping dead nodes (`not isAlive[nodeIdx]`) removes all stale entries safely.
11. Packing `(cost shl 18) or nodeIdx` fits inside `int64` because `cost <= 10^9` and `nodeIdx < 100000 < 2^18`.

This table defines each term used in the reduction and heap loop.

| Term | Meaning |
| --- | --- |
| `totalSum` | Sum of the original array `a_1 .. a_N` |
| `blockCost` | Absolute sums of alternating non-zero runs of `-a_i` |
| `positiveCount` | Number of positive blocks, `(blockCount + 1) div 2` |
| `totalPositive` | Sum of all positive blocks before any reduction |
| `totalLoss` | Sum of costs paid to drop from `positiveCount` to `flipLimit` |
| `idBits` | Bit shift `18` separating cost from node index in one `int64` |

Every answer equals `totalSum + 2 * (totalPositive - totalLoss)` with zero floating-point math.

### Worked Example

Consider `N = 7`, `K = 2`, and `a = [-6, 4, -6, 1, -6, 4, -6]`. Negating gives `flipped = [6, -4, 6, -1, 6, -4, 6]`, with `totalSum = -15`, `positiveCount = 4`, and `totalPositive = 24`.

This table traces the `positiveCount - K = 2` greedy steps on `blockCost = [6, 4, 6, 1, 6, 4, 6]`.

| Step | Popped node | Action | `totalLoss` | Alive list (`idx:cost`) |
| --- | --- | --- | --- | --- |
| `0` | none | initial list | `0` | `0:6, 1:4, 2:6, 3:1, 4:6, 5:4, 6:6` |
| `1` | `3` (cost `1`) | merge `(2, 3, 4)` to `6 + 6 - 1 = 11` | `1` | `0:6, 1:4, 3:11, 5:4, 6:6` |
| `2` | `1` (cost `4`) | merge `(0, 1, 3)` to `6 + 11 - 4 = 13` | `5` | `1:13, 5:4, 6:6` |

The final sum is `-15 + 2 * (24 - 5) = 23`, matching flipping `[-6, 4, -6, 1, -6]` and `[-6]`.

## Code

Compiler pragmas and constants disable runtime checks, enable `-O3`, and define buffer and bit-packing limits.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  idBits = 18
  idMask = (1'i64 shl idBits) - 1'i64
```

`idMask` extracts the `18`-bit node index while `shr idBits` extracts the packed cost in `O(1)`.

Bulk input reads stdin once into one string with fixed `64 KiB` chunks.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData
```

Chunked `readBuffer` avoids per-line syscall overhead and handles blank lines or missing trailing newlines.

The integer scanner skips whitespace, reads optional `-` or `+` signs, and converts digits with `int(ch) - firstDigitValue`.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let inputLen = inputData.len
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      break
    inc scanPos
  var isNegative = false
  if scanPos < inputLen:
    if inputData[scanPos] == '-':
      isNegative = true
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var value = 0'i64
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10'i64 + int64(int(ch) - firstDigitValue)
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value
```

Parsing directly into `int64` handles leading zeros, tabs, CRLF, and sums up to `10^9` without token allocation.

Two iterative heap helpers maintain the flat `int64` min-heap without recursion.

```nim
proc siftDown(costHeap: var seq[int64], startIdx: int, heapSize: int) =
  var parentIdx = startIdx
  let movingEntry = costHeap[parentIdx]
  while true:
    var childIdx = (parentIdx shl 1) + 1
    if childIdx >= heapSize:
      break
    let rightChildIdx = childIdx + 1
    if rightChildIdx < heapSize and costHeap[rightChildIdx] < costHeap[childIdx]:
      childIdx = rightChildIdx
    if costHeap[childIdx] >= movingEntry:
      break
    costHeap[parentIdx] = costHeap[childIdx]
    parentIdx = childIdx
  costHeap[parentIdx] = movingEntry

proc siftUp(costHeap: var seq[int64], startIdx: int) =
  var childIdx = startIdx
  let movingEntry = costHeap[childIdx]
  while childIdx > 0:
    let parentIdx = (childIdx - 1) shr 1
    if costHeap[parentIdx] <= movingEntry:
      break
    costHeap[childIdx] = costHeap[parentIdx]
    childIdx = parentIdx
  costHeap[childIdx] = movingEntry
```

Each call runs in `O(log blockCount)` time and writes directly into one contiguous array.

Buffered output flushes once when the buffer reaches `flushBlockBytes` or when `forceFlush` is true.

```nim
proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len >= flushBlockBytes or (forceFlush and outputBuffer.len > 0):
    stdout.write outputBuffer
    outputBuffer.setLen(0)
```

Clearing with `setLen(0)` reuses the buffer without allocating a new string.

The first loop in `solve` reads all `itemCount` numbers, accumulates `totalSum`, skips zeros, and builds alternating positive-cost blocks.

```nim
  for i in 0 ..< itemCount:
    let flippedValue = -nextInt64(inputData, scanPos)
    totalSum -= flippedValue
    if flippedValue == 0'i64:
      continue
    let currentSign = if flippedValue > 0'i64: 1 else: -1
    if lastSign == 0:
      if currentSign < 0:
        continue
      lastSign = 1
      currentSum = flippedValue
    elif currentSign == lastSign:
      currentSum += flippedValue
    else:
      if lastSign > 0:
        totalPositive += currentSum
        blockCost.add(currentSum)
      else:
        blockCost.add(-currentSum)
      lastSign = currentSign
      currentSum = flippedValue

  if lastSign > 0:
    totalPositive += currentSum
    blockCost.add(currentSum)
```

Skipping leading negative values and only pushing a trailing positive run guarantees an odd-length list starting and ending with positive blocks.

When `flipLimit` is strictly between `0` and `positiveCount`, `solve` builds the doubly-linked list, heapifies in `O(blockCount)`, and runs `positiveCount - flipLimit` reductions.

```nim
      var remainingMerges = positiveCount - flipLimit
      var totalLoss = 0'i64
      while remainingMerges > 0:
        let topEntry = costHeap[0]
        dec heapSize
        if heapSize > 0:
          costHeap[0] = costHeap[heapSize]
          siftDown(costHeap, 0, heapSize)
        let nodeIdx = int(topEntry and idMask)
        if not isAlive[nodeIdx]:
          continue
        let entryCost = topEntry shr idBits
        totalLoss += entryCost
        dec remainingMerges
        let leftIdx = prevNode[nodeIdx]
        let rightIdx = nextNode[nodeIdx]
        if leftIdx == -1:
          isAlive[nodeIdx] = false
          if rightIdx != -1:
            isAlive[rightIdx] = false
            let afterRight = nextNode[rightIdx]
            if afterRight != -1:
              prevNode[afterRight] = -1
        elif rightIdx == -1:
          isAlive[nodeIdx] = false
          isAlive[leftIdx] = false
          let beforeLeft = prevNode[leftIdx]
          if beforeLeft != -1:
            nextNode[beforeLeft] = -1
        else:
          isAlive[leftIdx] = false
          isAlive[rightIdx] = false
          let beforeLeft = prevNode[leftIdx]
          let afterRight = nextNode[rightIdx]
          prevNode[nodeIdx] = beforeLeft
          nextNode[nodeIdx] = afterRight
          if beforeLeft != -1:
            nextNode[beforeLeft] = nodeIdx
          if afterRight != -1:
            prevNode[afterRight] = nodeIdx
          let mergedCost = blockCost[leftIdx] + blockCost[rightIdx] - entryCost
          blockCost[nodeIdx] = mergedCost
          costHeap[heapSize] = (mergedCost shl idBits) or int64(nodeIdx)
          siftUp(costHeap, heapSize)
          inc heapSize
      answer = totalSum + 2'i64 * (totalPositive - totalLoss)
```

Because each pop shrinks `heapSize` before any push, `costHeap` never reallocates inside the loop.

## Complexity

Total runtime is `O(N + M log M)` where `M <= N` is the number of alternating non-zero blocks, using `O(N)` space.

This table breaks down time and space per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and scan | `O(N)` | `O(input bytes)` |
| Block compression | `O(N)` | `O(M)` |
| Bottom-up heapify | `O(M)` | `O(M)` |
| Greedy reductions | `O((P - K) log M)` | `O(M)` |
| Output write | `O(1)` | `O(1)` |
| Total | `O(N + M log M)` | `O(input bytes + M)` |

A naive `O(N * K)` dynamic program takes up to `5 * 10^9` transitions when `N = 100000` and `K = 50000`. Compressing runs and merging via a packed min-heap finishes well inside the `100 ms` limit.
