# HAGU — Alia and Substrings (SPOJ)

Problem URL: https://www.spoj.com/problems/HAGU/

## Problem

You receive a string and a list of integer ranks. For each rank, find that distinct substring in alphabetical (lexicographical) order, and print its earliest 1-based starting position and its length, or `-1` if no such substring exists.

The first line holds the string `MSG` and the query count `M`, separated by a space. The next `M` lines each hold one integer rank `K`. Output `M` lines: either two space-separated integers (`start length`) or `-1`.

This table lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| String length `N` | `1 <= N <= 10000` |
| Query count `M` | `1 <= M <= 100000` |
| Query rank `K` | `1 <= K <= N(N + 1) / 2` |
| Output indexing | 1-based start position and length |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample below shows the exact input and output format.

Sample input:

```text
aaaaa 3
1
2
3
```

Sample output:

```text
1 1
1 2
1 3
```

## Idea

Imagine listing all suffixes of the string in alphabetical order like words in a dictionary. Every distinct substring appears as a fresh prefix of the first suffix that starts with it.

Build the suffix array (sorted starting positions of all suffixes) and the LCP array (longest common prefix between neighboring sorted suffixes). Add up the new distinct prefixes contributed by each suffix to get a cumulative table `prefixDistinct`. For each query `K`, binary search `prefixDistinct` for the owning suffix `saPos` and compute the substring length `subLen`. Then walk right in an iterative minimum segment tree over `lcpArr` to find where the shared prefix drops below `subLen`, and query a second minimum segment tree over `suffixArr` for the smallest starting position in that matching range.

A brute-force dictionary lists up to `N(N + 1) / 2` substrings (about 50 million at `N = 10000`). Sorting suffixes and answering queries with segment trees turns the work into `O(N log N + M log N)`.

## Why It Works

1. Every substring is a prefix of some suffix of `MSG`.
2. In sorted suffix order, suffix `suffixArr[saPos]` repeats its first `lcpArr[saPos]` characters from the previous suffix.
3. Its remaining prefixes, of lengths `lcpArr[saPos] + 1` through `N - suffixArr[saPos]`, are all brand new and appear in increasing alphabetical order.
4. Therefore, `prefixDistinct[saPos]` maps each rank `K` uniquely to one suffix index `saPos` and length `subLen = lcpArr[saPos] + (K - prevDistinct)`.
5. Because `subLen > lcpArr[saPos]`, no suffix before `saPos` can share `subLen` characters with `suffixArr[saPos]`.
6. Every occurrence of that substring sits in the contiguous range `[saPos, rightBound]` where all intermediate `lcpArr` values are at least `subLen`.
7. Taking the minimum of `suffixArr[saPos .. rightBound]` yields the earliest 0-based start index; adding 1 gives the 1-based answer.

This table defines each term used by the lookup.

| Term | Meaning |
| --- | --- |
| `suffixArr[pos]` | 0-based starting index of the `pos`-th sorted suffix |
| `lcpArr[pos]` | Shared prefix length between `suffixArr[pos - 1]` and `suffixArr[pos]` |
| `prefixDistinct[pos]` | Total distinct substrings introduced by suffixes `0 .. pos` |
| `subLen` | Length of the `K`-th distinct substring |
| `rightBound` | Largest suffix index whose LCP with `suffixArr[saPos]` is at least `subLen` |

Each query converts `K` directly into a suffix range and its smallest starting index.

Consider `MSG = "ababa"` (`N = 5`). Its sorted suffixes are:

| `pos` | `suffixArr[pos]` | Suffix | `lcpArr[pos]` | New prefixes | `prefixDistinct[pos]` |
| --- | --- | --- | --- | --- | --- |
| `0` | `4` | `a` | `0` | `1` (`a`) | `1` |
| `1` | `2` | `aba` | `1` | `2` (`ab`, `aba`) | `3` |
| `2` | `0` | `ababa` | `3` | `2` (`abab`, `ababa`) | `5` |
| `3` | `3` | `ba` | `0` | `2` (`b`, `ba`) | `7` |
| `4` | `1` | `baba` | `2` | `2` (`bab`, `baba`) | `9` |

There are 9 distinct substrings in total, and each row owns a disjoint rank interval.

- Query `K = 2`: `prefixDistinct[1] = 3 >= 2`, so `saPos = 1` and `subLen = 1 + (2 - 1) = 2` (`"ab"`). Since `lcpArr[2] = 3 >= 2` and `lcpArr[3] = 0 < 2`, `rightBound = 2`. The minimum of `suffixArr[1..2] = {2, 0}` is `0`, so the output is `1 2`.
- Query `K = 6`: `saPos = 3` and `subLen = 0 + (6 - 5) = 1` (`"b"`). Since `lcpArr[4] = 2 >= 1`, `rightBound = 4`. The minimum of `suffixArr[3..4] = {3, 1}` is `1`, so the output is `2 1`.
- Query `K = 10`: exceeds `prefixDistinct[4] = 9`, so the output is `-1`.

The byte-level radix sort orders characters by `ord(text[idx])` (`0 .. 255`), so uppercase letters, digits, and punctuation follow standard ASCII order. The query parser rejects negative numbers and values that overflow 64-bit signed integers, returning `-1` instead of wrapping.

## Code

Suffix array, LCP, and segment tree construction:

```nim
  var step = 1
  while step < textLen and classCount < textLen:
    var writePos = 0
    for idx in textLen - step ..< textLen:
      orderBuf[writePos] = int32(idx)
      inc writePos
    for idx in 0 ..< textLen:
      let cand = int(suffixArr[idx])
      if cand >= step:
        orderBuf[writePos] = int32(cand - step)
        inc writePos

    for bucket in 0 ..< classCount:
      counts[bucket] = 0'i32
    for idx in 0 ..< textLen:
      inc counts[rankArr[orderBuf[idx]]]
    for bucket in 1 ..< classCount:
      counts[bucket] += counts[bucket - 1]
    for idx in countdown(textLen - 1, 0):
      let cand = orderBuf[idx]
      let key = rankArr[cand]
      dec counts[key]
      suffixArr[counts[key]] = cand

    nextRank[suffixArr[0]] = 0'i32
    var nextClasses = 1
    for idx in 1 ..< textLen:
      let prevStart = int(suffixArr[idx - 1])
      let currStart = int(suffixArr[idx])
      let prevSecond = if prevStart + step < textLen: rankArr[prevStart + step] else: -1'i32
      let currSecond = if currStart + step < textLen: rankArr[currStart + step] else: -1'i32
      if rankArr[prevStart] != rankArr[currStart] or prevSecond != currSecond:
        inc nextClasses
      nextRank[currStart] = int32(nextClasses - 1)
    swap(rankArr, nextRank)
    classCount = nextClasses
    step = step shl 1
```

This loop doubles the compared prefix length up to `ceil(log2 N)` passes. Placing suffixes with no second half first avoids out-of-bounds reads, and counting sort keeps each pass at `O(N)`.

LCP array and cumulative distinct substring count:

```nim
  var invSuffix = newSeq[int32](textLen)
  for idx in 0 ..< textLen:
    invSuffix[suffixArr[idx]] = int32(idx)

  lcpArr[0] = 0'i32
  var matchLen = 0
  for startPos in 0 ..< textLen:
    let saPos = int(invSuffix[startPos])
    if saPos == 0:
      matchLen = 0
      continue
    let prevStart = int(suffixArr[saPos - 1])
    while startPos + matchLen < textLen and prevStart + matchLen < textLen and
          text[startPos + matchLen] == text[prevStart + matchLen]:
      inc matchLen
    lcpArr[saPos] = int32(matchLen)
    if matchLen > 0:
      dec matchLen

  var totalDistinct = 0'i64
  for idx in 0 ..< textLen:
    totalDistinct += int64(textLen - int(suffixArr[idx]) - int(lcpArr[idx]))
    prefixDistinct[idx] = totalDistinct
```

Walking suffixes in text order decreases `matchLen` by at most 1 per step (Kasai's algorithm). The inner `while` loop increments `matchLen` at most `2N` times total, keeping this phase at `O(N)`.

Finding the matching range boundary and earliest start index:

```nim
proc firstSmallerLcp(startPos: int, target: int32, textLen: int): int =
  if startPos >= textLen:
    return textLen
  var node = treeSize + startPos
  while true:
    if lcpMin[node] < target:
      break
    if (node and 1) == 1:
      inc node
      if (node and (node - 1)) == 0:
        return textLen
    node = node shr 1
  while node < treeSize:
    node = node shl 1
    if lcpMin[node] >= target:
      inc node
  result = node - treeSize
  if result > textLen:
    result = textLen

proc rangeMinSuffix(leftIdx: int, rightIdx: int): int =
  var leftNode = treeSize + leftIdx
  var rightNode = treeSize + rightIdx
  var best = high(int32)
  while leftNode <= rightNode:
    if (leftNode and 1) == 1:
      if saMin[leftNode] < best:
        best = saMin[leftNode]
      inc leftNode
    if (rightNode and 1) == 0:
      if saMin[rightNode] < best:
        best = saMin[rightNode]
      dec rightNode
    leftNode = leftNode shr 1
    rightNode = rightNode shr 1
  result = int(best)
```

`firstSmallerLcp` climbs out of the `startPos` leaf until it sees a node with minimum below `target`, then descends to the leftmost matching leaf. Checking `(node and (node - 1)) == 0` stops cleanly at the right edge of the tree, and both procs run in `O(log N)` time with zero recursion.

Answering each query with buffered I/O:

```nim
  for queryIdx in 0 ..< queryCount:
    var targetRank = 0'i64
    var invalidRank = false
    if not readNextInt64(targetRank, invalidRank):
      break
    if invalidRank or targetRank <= 0'i64 or targetRank > totalDistinct:
      writeNotFound()
      continue
    let saPos = findSuffixIndex(targetRank, textLen)
    let prevDistinct = if saPos > 0: prefixDistinct[saPos - 1] else: 0'i64
    let subLen = int(lcpArr[saPos]) + int(targetRank - prevDistinct)
    let rightBound = firstSmallerLcp(saPos + 1, int32(subLen), textLen) - 1
    let firstStart = rangeMinSuffix(saPos, rightBound)
    writeAnswer(firstStart + 1, subLen)
  flushOutput()
```

`readNextInt64` scans digits directly from a 256 KiB input buffer, and `writeAnswer` writes into a 256 KiB output buffer flushed in blocks. Each query performs one binary search and two iterative segment tree queries in `O(log N)` time.

## Complexity

Total time is `O(N log N + M log N)`, and total space is `O(N)` plus fixed 256 KiB I/O buffers.

This table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input read | `O(input bytes)` | `O(1)` (`256 KiB` buffer) |
| Suffix array (radix doubling) | `O(N log N)` | `O(N)` |
| LCP and `prefixDistinct` (Kasai) | `O(N)` | `O(N)` |
| Segment trees (`lcpMin`, `saMin`) | `O(N)` | `O(N)` |
| Query loop (`M` queries) | `O(M log N)` | `O(1)` (`256 KiB` output buffer) |
| **Total** | **`O(N log N + M log N)`** | **`O(N)`** |

By contrast, enumerating and sorting all distinct substrings directly takes `O(N^3 log N)` time and `O(N^3)` memory.
