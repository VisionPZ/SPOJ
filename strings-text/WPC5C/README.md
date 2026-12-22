# WPC5C — Sword Game (SPOJ)

https://www.spoj.com/problems/WPC5C/

## Problem

Given a lowercase string `S` of length `n`, pick each substring length `l` from `1` to `n` and find the earliest 0-based start index `ind(l)` whose length-`l` substring is lexicographically smallest. Compute the sum of `|ind(l1) - ind(l2)|` over all `n^2` ordered pairs `(l1, l2)`.

Input contains `n` on the first line and the string `S` on the second line. Output a single integer equal to `n^2 * Strength(S)`.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| String length `n` | `1 <= n <= 100,000` |
| Alphabet of `S` | lowercase `'a'` to `'z'` |
| Maximum answer | under `5 * 10^14` (15 digits) |
| Time limit | `8 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The largest answer exceeds signed 32-bit math but fits inside a signed 64-bit integer.

Sample input:

```text
2
ab
```

Sample output:

```text
0
```

## Idea

Scanning every substring for every length wastes work because adjacent lengths share the same sorted order, like rereading a phone book from page one for every prefix length. Sort all suffixes of `S` once with a suffix array (a list of start indices ordered by their suffix), then sweep length `l` downward from `n` to `1`. A disjoint set union (DSU) merges neighboring suffixes whose shared prefix reaches `l` and tracks the smallest start index in each tied group.

Sorting the suffixes takes `O(n log n)` time, building longest common prefixes (LCP) and merging groups take `O(n)` and `O(n alpha(n))` time, and counting start indices turns the final pair sum into one `O(n)` pass. A direct check compares `O(n^2)` substrings of length up to `n`, which needs `O(n^3)` time and fails for `n = 100,000`.

## Why It Works

1. For length `l`, valid start indices are `0` through `n - l`.
2. Let `bestRank` be the smallest suffix-array position among valid starts `0 .. n - l`.
3. No valid start outside `bestRank`'s tied group can beat `S[SA[bestRank] .. SA[bestRank] + l - 1]`, or its full suffix would rank before `bestRank`.
4. Any suffix sharing a prefix of length at least `l` with `SA[bestRank]` forms a contiguous block in the suffix array where every adjacent `lcp` is at least `l`.
5. Every suffix in that block has length at least `l`, so its start index is automatically valid.
6. Sweeping `l` from `n` down to `1` only lowers the `lcp` threshold and only expands the valid start set, so DSU components only grow and `bestRank` only decreases.
7. Because all values of `ind(l)` lie in `0 .. n - 1`, counting occurrences in `freqByStart` lets one forward sweep compute `sum |ind(l1) - ind(l2)|` without sorting.

This table defines each term in the reduction and final sum.

| Term | Meaning |
| --- | --- |
| `suffixArr[k]` | Start index of the `k`-th smallest suffix |
| `rankArr[p]` | Position of suffix starting at `p` in `suffixArr` |
| `lcpArr[k]` | Shared prefix length of `suffixArr[k]` and `suffixArr[k + 1]` |
| `bestRank` | Minimum `rankArr[p]` for `0 <= p <= n - l` |
| `dsuMinStart[root]` | Smallest start index inside a DSU component |
| `freqByStart[p]` | Count of lengths `l` that select start index `p` |
| `halfTotal` | Sum of `ind(l1) - ind(l2)` over pairs with `ind(l2) < ind(l1)` |

Doubling `halfTotal` accounts for both ordered pairs `(l1, l2)` and `(l2, l1)`.

Worked trace for `S = "ayax"` (`n = 4`):

```text
Suffixes: 0:"ayax", 1:"yax", 2:"ax", 3:"x"
suffixArr = [2, 0, 3, 1] -> ["ax", "ayax", "x", "yax"]
rankArr   = [1, 3, 0, 2]
lcpArr    = [1, 0, 0]

l = 4: merge lcp >= 4 (none),  bestRank = rankArr[0] = 1, comp {1} -> ind(4) = 0
l = 3: merge lcp >= 3 (none),  bestRank = min(1, 3) = 1,  comp {1} -> ind(3) = 0
l = 2: merge lcp >= 2 (none),  bestRank = min(1, 0) = 0,  comp {0} -> ind(2) = 2
l = 1: merge lcp >= 1 (0, 1),  bestRank = min(0, 2) = 0,  comp {0, 1} -> ind(1) = min(2, 0) = 0

freqByStart = [3, 0, 1, 0]
p = 0: seenCount = 0 -> 3, seenSum = 0 -> 0, halfTotal = 0
p = 2: halfTotal += 1 * (2 * 3 - 0) = 6
answer = 2 * 6 = 12
```

At `l = 1`, `bestRank` stays `0`, yet merging positions `0` and `1` pulls `ind(1)` back from index `2` to index `0`.

## Code

Compiler pragmas and fixed global arrays drop runtime checks and keep all working memory static.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  maxLength = 100000
  alphabetSize = 26
  firstLetterCode = 97
  firstDigitCode = 48
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32
```

Sizing every array to `maxLength + 2` leaves room for sentinel positions with zero heap allocation.

The input scanner reads stdin in 256 KiB chunks and skips whitespace, carriage returns, and blank lines.

```nim
proc readWord(length: int) =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return
    if ch > ' ':
      break
  var written = 0
  while written < length:
    swordChars[written] = ch
    inc written
    if written >= length:
      break
    if not nextByte(ch):
      break
    while ch <= ' ':
      if not nextByte(ch):
        return
```

Checking `nextByte` before each store handles missing trailing newlines and words split across buffer refills.

Prefix doubling sorts all suffixes with one counting sort per doubling round.

```nim
  var step = 1
  while step < length and numClasses < length:
    var outCount = 0
    for pos in (length - step) ..< length:
      orderBuf[outCount] = int32(pos)
      inc outCount
    for idx in 0 ..< length:
      let cand = int(suffixArr[idx]) - step
      if cand >= 0:
        orderBuf[outCount] = int32(cand)
        inc outCount

    for cls in 0 ..< numClasses:
      counts[cls] = 0'i32
    for idx in 0 ..< length:
      inc counts[int(rankArr[int(orderBuf[idx])])]
    for cls in 1 ..< numClasses:
      counts[cls] += counts[cls - 1]
    for idx in countdown(length - 1, 0):
      let startPos = int(orderBuf[idx])
      let cls = int(rankArr[startPos])
      dec counts[cls]
      suffixArr[int(counts[cls])] = int32(startPos)

    var newClasses = 1
    nextRank[int(suffixArr[0])] = 0'i32
    for idx in 1 ..< length:
      let curStart = int(suffixArr[idx])
      let prevStart = int(suffixArr[idx - 1])
      let curSecond = if curStart + step < length: rankArr[curStart + step] else: -1'i32
      let prevSecond = if prevStart + step < length: rankArr[prevStart + step] else: -1'i32
      if rankArr[curStart] != rankArr[prevStart] or curSecond != prevSecond:
        inc newClasses
      nextRank[curStart] = int32(newClasses - 1)
    for pos in 0 ..< length:
      rankArr[pos] = nextRank[pos]
    numClasses = newClasses
    step = step shl 1
```

Putting suffixes past `length - step` first assigns them the smallest sentinel `-1`, and stopping once `numClasses == length` exits early when all prefixes separate. Each round takes `O(length)` time across at most `ceil(log2(length))` rounds.

Kasai's algorithm fills `lcpArr` in linear time by reusing the previous match minus one.

```nim
proc buildLcpArray(length: int) =
  var matched = 0
  for pos in 0 ..< length:
    let rankPos = int(rankArr[pos])
    if rankPos == length - 1:
      matched = 0
    else:
      let nextStart = int(suffixArr[rankPos + 1])
      while pos + matched < length and nextStart + matched < length and
            swordChars[pos + matched] == swordChars[nextStart + matched]:
        inc matched
      lcpArr[rankPos] = int32(matched)
      if matched > 0:
        dec matched
```

Because `matched` drops by at most `1` per outer iteration, the inner `while` advances at most `2 * length` times in total.

The DSU uses iterative path compression and union by size to keep minimum start indices without recursion.

```nim
proc findRoot(node: int): int =
  var root = node
  while int(dsuParent[root]) != root:
    root = int(dsuParent[root])
  var curr = node
  while int(dsuParent[curr]) != root:
    let nextNode = int(dsuParent[curr])
    dsuParent[curr] = int32(root)
    curr = nextNode
  result = root

proc unionNodes(leftNode, rightNode: int) =
  var rootA = findRoot(leftNode)
  var rootB = findRoot(rightNode)
  if rootA == rootB:
    return
  if dsuSize[rootA] < dsuSize[rootB]:
    let saved = rootA
    rootA = rootB
    rootB = saved
  dsuParent[rootB] = int32(rootA)
  dsuSize[rootA] += dsuSize[rootB]
  if dsuMinStart[rootB] < dsuMinStart[rootA]:
    dsuMinStart[rootA] = dsuMinStart[rootB]
```

Two iterative loops avoid call-stack growth even when all `100,000` positions merge into one component.

The main solver buckets LCP edges, sweeps `subLen` downward, and aggregates all ordered pair differences in 64-bit math.

```nim
  var bestRank = int(rankArr[0])
  for subLen in countdown(length, 1):
    let bucketStart = int(edgeHead[subLen])
    let bucketEnd = int(edgeHead[subLen + 1])
    for edgeIdx in bucketStart ..< bucketEnd:
      let rankPos = int(edgeOrder[edgeIdx])
      unionNodes(rankPos, rankPos + 1)
    let addedRank = int(rankArr[length - subLen])
    if addedRank < bestRank:
      bestRank = addedRank
    let chosenStart = int(dsuMinStart[findRoot(bestRank)])
    inc freqByStart[chosenStart]

  var seenCount = 0'i64
  var seenSum = 0'i64
  var halfTotal = 0'i64
  for startPos in 0 ..< length:
    let countHere = int64(freqByStart[startPos])
    if countHere > 0'i64:
      halfTotal += countHere * (int64(startPos) * seenCount - seenSum)
      seenCount += countHere
      seenSum += int64(startPos) * countHere
  result = halfTotal * 2'i64
```

Casting `countHere` and `startPos` to `int64` prevents 32-bit overflow when `halfTotal` reaches `1.67 * 10^14`.

## Complexity

Let `n` be the length of `S` and `B` be the input size in bytes.

This table lists time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(B)` | `O(n)` |
| Build suffix array | `O(n log n)` | `O(n)` |
| Build LCP array | `O(n)` | `O(n)` |
| Bucket edges and sweep DSU | `O(n alpha(n))` | `O(n)` |
| Count and sum pairs | `O(n)` | `O(n)` |
| Total | `O(B + n log n)` | `O(n)` |

Comparing substrings directly costs `O(n^3)` time, while sorting suffixes once reduces the entire computation to `O(n log n)` time and under `6 MB` of static memory.
