# ADSPROP — Ads Proposal (SPOJ)

Problem URL: https://www.spoj.com/problems/ADSPROP/

## Problem

Each customer owns a set of advertisements, and each advertisement has a distinct click count and a description length. For each query number `K`, sum the lengths of the top `K` most-clicked advertisements owned by every customer.

If a customer owns fewer than `K` advertisements, include all of that customer's advertisements.

Input format:

- The first line contains `T`, the number of test cases.
- Each case starts with three integers: `N` (customers), `M` (advertisements), and `Q` (queries).
- The next `M` lines each contain `U` (owner), `C` (clicks), and `L` (length).
- The next `Q` lines each contain one integer `K`.

Output format:

- For each case `i` starting at 1, print `Case #i:`.
- Print `Q` lines, one integer answer per query.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Customers `N` | `1 <= N <= 100000` |
| Advertisements `M` | `1 <= M <= 500000` |
| Queries `Q` | `1 <= Q <= 100000` |
| All input integers | Positive and `< 1000000000` |
| Click counts `C` | Distinct within a case |
| Time limit | `2000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

All sums fit in a signed 64-bit integer because `M * L < 5 * 10^14`.

Sample input:

```text
2
2 4 3
1 12 13
2 23 41
1 21 46
1 22 31
1
2
3
6 15 3
5 2677139 731358928
2 347112028 239095183
6 27407970 85994789
6 767687908 734935764
6 255454855 110193353
3 39860954 813158671
5 617524049 55413590
3 338773814 7907652
6 810348880 736644178
2 777664288 63811422
6 590330120 616490361
5 552407488 136492190
1 416295130 448298060
5 811513162 232437061
4 43273262 874901209
4
9
13
```

Sample output:

```text
Case #1:
72
118
131
Case #2:
5801137622
5887132411
5887132411
```

## Idea

Sort the advertisements like dealing cards into numbered rank piles. Every customer's best ad goes to pile 1, and the second best goes to pile 2.

The program sorts all `M` ads once by clicks using a 10-bit LSD radix sort (a non-comparison sort that processes 10 bits per pass). It then walks ads from highest clicks to lowest, assigns each ad its owner's next rank, and adds its length to `rankPrefixSum[rank]`. A single prefix sum over ranks answers every query in `O(1)` time.

The naive method rescans every customer's list per query and costs `O(M * Q)` time. Grouping by rank reduces the entire case to `O(M + Q)` work.

## Why It Works

1. Sorting all ads globally in descending click order visits every single customer's ads in descending click order.
2. The `r`-th time a customer appears during that scan corresponds to that customer's `r`-th highest-clicked ad.
3. A query for `K` selects ranks `1` through `min(K, maxRank)` from every customer that has each rank.
4. Swapping the order of summation gives `sum_{r=1..min(K, maxRank)} rankTotal[r]`, which is the prefix sum at `min(K, maxRank)`.
5. Because `C`, `U`, and `L` are all under `2^30`, three 10-bit radix passes sort any key. Packing `(U, L)` fits inside one signed 64-bit integer.
6. A case-ID stamp array (`visitedCaseId`) avoids clearing `100000` customer counters on sparse cases where `M` is small.
7. If an owner ID exceeds the stamp array size, a stable radix sort by owner groups each customer's ads while keeping click order intact.

This table defines every term used in the proof.

| Term | Meaning |
| --- | --- |
| `ownerId` | Customer owning the current advertisement |
| `clickCount` | Click count used as the primary sort key |
| `descLength` | Length added to the customer's current rank bucket |
| `rankVal` | 1-based click rank within `ownerId` |
| `maxRank` | Largest rank reached by any customer in the case |
| `rankPrefixSum[r]` | Total length of all ads with rank `1..r` after prefix summing |

Every query returns `rankPrefixSum[min(topLimit, maxRank)]` directly.

This table traces sample case 1 after sorting its four ads by clicks descending.

| Step | Ad `(owner, clicks, length)` | Assigned rank | `rankTotal[rank]` |
| --- | --- | --- | --- |
| 1 | `(2, 23, 41)` | 1 (owner 2) | `rankTotal[1] = 41` |
| 2 | `(1, 22, 31)` | 1 (owner 1) | `rankTotal[1] = 72` |
| 3 | `(1, 21, 46)` | 2 (owner 1) | `rankTotal[2] = 46` |
| 4 | `(1, 12, 13)` | 3 (owner 1) | `rankTotal[3] = 13` |

Running the prefix sum produces `prefix[1] = 72`, `prefix[2] = 118`, and `prefix[3] = 131`, matching the sample output.

## Code

Each block below matches `solution.nim` verbatim.

Constants and hoisted workspace arrays:

```nim
const
  inputChunkBytes = 1 shl 20
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  radixBits = 10
  radixSize = 1 shl radixBits
  radixMask = radixSize - 1
  maxRadixPasses = 3
  initialCustomerCap = 100005
  initialAdCap = 500005
  ownerShift = 30
  lengthMask = (1'i64 shl 30) - 1'i64
```

All arrays live outside the case loop to avoid per-case allocation. Shifting `ownerId` left by 30 bits packs both `ownerId` and `descLength` into one non-negative 64-bit integer.

Chunked input reader and integer scanner:

```nim
proc refillInput(): bool {.inline.} =
  inputLen = readBuffer(stdin, addr inputBuffer[0], inputChunkBytes)
  inputPos = 0
  result = inputLen > 0

proc nextInt(value: var int32): bool {.inline.} =
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    let ch = int(inputBuffer[inputPos])
    if ch >= firstDigitValue and ch <= firstDigitValue + 9:
      break
    inputPos += 1
  var parsed = 0'i32
  while true:
    let ch = int(inputBuffer[inputPos])
    if ch < firstDigitValue or ch > firstDigitValue + 9:
      break
    parsed = parsed * 10'i32 + int32(ch - firstDigitValue)
    inputPos += 1
    if inputPos >= inputLen:
      if not refillInput():
        break
  value = parsed
  result = true
```

`readBuffer` pulls 1 MiB at a time and keeps memory fixed. The loop handles spaces, tabs, CRLF endings, blank lines, and EOF without a trailing newline in `O(bytes)` time.

Buffered block output:

```nim
proc flushOutput() {.inline.} =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Output accumulates inside `outputBuffer` and flushes at 256 KiB blocks. Reusing the string with `setLen 0` prevents repeated heap growth.

Stable 10-bit LSD radix sort:

```nim
proc radixPass(adCount, shiftAmount: int;
               srcKeys, dstKeys: var seq[int32];
               srcPacked, dstPacked: var seq[int64]) =
  for bucketIdx in 0..<radixSize:
    bucketCounts[bucketIdx] = 0
  for itemIdx in 0..<adCount:
    let bucketIdx = int((srcKeys[itemIdx] shr shiftAmount) and radixMask)
    bucketCounts[bucketIdx] += 1
  var runningOffset = 0'i32
  for bucketIdx in 0..<radixSize:
    let bucketFreq = bucketCounts[bucketIdx]
    bucketCounts[bucketIdx] = runningOffset
    runningOffset += bucketFreq
  for itemIdx in 0..<adCount:
    let keyVal = srcKeys[itemIdx]
    let bucketIdx = int((keyVal shr shiftAmount) and radixMask)
    let targetPos = int(bucketCounts[bucketIdx])
    bucketCounts[bucketIdx] = int32(targetPos + 1)
    dstKeys[targetPos] = keyVal
    dstPacked[targetPos] = srcPacked[itemIdx]

proc sortByKeys(adCount: int; maxKey: int32; startInScratch: bool): bool =
  var inScratch = startInScratch
  for passIdx in 0..<maxRadixPasses:
    let shiftAmount = passIdx * radixBits
    if passIdx > 0 and maxKey < int32(1 shl shiftAmount):
      break
    if inScratch:
      radixPass(adCount, shiftAmount, clicksScratch, clicksPrimary, packedScratch, packedPrimary)
      inScratch = false
    else:
      radixPass(adCount, shiftAmount, clicksPrimary, clicksScratch, packedPrimary, packedScratch)
      inScratch = true
  result = inScratch
```

Each pass counts 1024 buckets in L1 cache and writes entries stably. Early stopping skips upper passes when `maxKey` fits in 10 or 20 bits. Total cost is at most `3 * adCount`.

Rank accumulation with fast stamp array and owner-sort fallback:

```nim
proc accumulateWithStamp(packedData: openArray[int64]; adCount: int; caseId: int32): int =
  var maxRank = 0
  for itemIdx in countdown(adCount - 1, 0):
    let entry = packedData[itemIdx]
    let ownerId = int(entry shr ownerShift)
    let descLength = entry and lengthMask
    var rankVal: int32
    if visitedCaseId[ownerId] != caseId:
      visitedCaseId[ownerId] = caseId
      rankVal = 1
    else:
      rankVal = customerSeen[ownerId] + 1
    customerSeen[ownerId] = rankVal
    let rankIdx = int(rankVal)
    if rankIdx > maxRank:
      maxRank = rankIdx
    rankPrefixSum[rankIdx] += descLength
  result = maxRank

proc accumulateGrouped(packedData: openArray[int64]; adCount: int): int =
  var maxRank = 0
  var prevOwner = -1'i32
  var rankVal = 0
  for itemIdx in countdown(adCount - 1, 0):
    let entry = packedData[itemIdx]
    let ownerId = int32(entry shr ownerShift)
    let descLength = entry and lengthMask
    if ownerId != prevOwner:
      prevOwner = ownerId
      rankVal = 1
    else:
      rankVal += 1
    if rankVal > maxRank:
      maxRank = rankVal
    rankPrefixSum[rankVal] += descLength
  result = maxRank
```

Walking backward from `adCount - 1` visits each customer's ads from highest clicks to lowest. The stamp array avoids touching unused customers in `O(adCount)` time. The grouped fallback handles owner IDs above `initialCustomerCap` using the same stable pass.

Per-case driver and query loop:

```nim
      for rankIdx in 1..maxRank:
        rankPrefixSum[rankIdx] += rankPrefixSum[rankIdx - 1]
    outputBuffer.add "Case #"
    outputBuffer.add $caseIndex
    outputBuffer.add ":\n"
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
    for queryIdx in 0..<int(queryCount):
      var topLimit: int32
      discard nextInt(topLimit)
      let clampedRank = if int(topLimit) > maxRank: maxRank else: int(topLimit)
      outputBuffer.add $rankPrefixSum[clampedRank]
      outputBuffer.add '\n'
      if outputBuffer.len >= flushBlockBytes:
        flushOutput()
    for rankIdx in 0..maxRank:
      rankPrefixSum[rankIdx] = 0
  flushOutput()
```

Clamping `topLimit` to `maxRank` covers queries larger than any customer's ad count. Zeroing only `0..maxRank` keeps cleanup proportional to `M` rather than `N`.

## Complexity

This table summarizes time and space cost per phase for one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Read and pack `M` ads | `O(M)` | `O(M)` |
| 10-bit LSD radix sort (at most 3 passes) | `O(M)` | `O(M)` |
| Optional owner-sort fallback | `O(M)` | `O(1)` extra |
| Rank sum and prefix sum | `O(M)` | `O(N + M)` reused |
| Answer `Q` queries and reset `0..maxRank` | `O(M + Q)` | `O(1)` extra |
| Total per case | `O(M + Q)` | `O(N + M)` |

Compared to `O(M * Q)` rescanning or `O(M log M)` comparison sorting, the program achieves linear `O(M + Q)` time with fixed reusable buffers.
