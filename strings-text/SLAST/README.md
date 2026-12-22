# SLAST — Slasticar (SPOJ)

Problem URL: https://www.spoj.com/problems/SLAST/

## Problem

You get one long digit string and a list of shorter digit patterns.
For each pattern, count the digit comparisons made when scanning left to right, padding past the end with `#`, until the first match or the end of the text.

Input gives `N` (`1 <= N <= 100 000`), a string of `N` digits (`0`–`9`), `M` (`1 <= M <= 50 000`), and `M` pattern strings.
Each pattern contains digits `0`–`9` with length at most `100 000`.
Output `M` lines, each holding the comparison count for one pattern.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Text length `N` | `1 <= N <= 100 000` |
| Pattern count `M` | `1 <= M <= 50 000` |
| Single pattern length | `<= 100 000` |
| Total pattern length | `<= 3 000 000` |
| Time limit | `3 s` |
| Memory limit | `1536 MB` |
| Source limit | `50 000 B` |

Every number is exact and fits inside a signed 64-bit integer.

Sample input:

```text
7
1090901
4
87650
0901
109
090
```

Sample output:

```text
7
10
3
4
```

## Idea

Group all suffixes of the text into one shared branching index, like dictionary tabs for digit endings.
Walk each pattern once down that index to find its earliest match and its deepest shared edge.
Then sweep starting positions from `0` to `N - 1` and answer each pattern's overlap sum with heavy-light decomposition (splitting a tree into long chains) and two Fenwick trees (prefix-sum arrays).

Naive scanning repeats the same comparisons for every pattern and every start position.
Each pattern takes `O(L)` time to locate and `O(log^2 N)` time to query.
Sharing the suffix index turns a quadratic scan into a fast linear-plus-log pass.

## Why It Works

1. At any start position `i`, comparing a pattern `P` of length `L` stops at the first mismatch or after `L` matches.
2. Since `#` never equals any digit, a non-matching start `i` costs `lcp(S[i..], P) + 1`, where `lcp` is the longest common prefix length.
3. Let `limit` be the first occurrence of `P` in `S`, or `N` if `P` never appears.
4. Adding the `1` per failed start plus `L` for a found match splits the answer into a base term and a sum of `lcp` values over `i < limit`.
5. Reversing `S` and building its suffix automaton produces the exact compressed suffix tree of `S` through its suffix-link tree.
6. Each edge `(parent, node)` stores its length `stLen[node] - stLen[parent]` and the earliest start `minStart[node]` inside `node`'s subtree.
7. Adding `1` to every edge on the path from root to `leafOf[i]` lets any query node sum `edgeLength * hitCount` along its root path to get the total `lcp`.
8. If a pattern ends inside an edge `(curNode, partialNode)` after `partialLen` digits, those extra digits match only the positions that passed through `partialNode`.

This table maps each formula term to its exact meaning.

| Term | Meaning |
| :--- | :--- |
| `limit` | Earliest match index `firstOcc`, or `textLen` when absent |
| `baseCost` | `firstOcc + patLen` when matched, or `textLen` when absent |
| `extraCost` | Sum of `lcp(S[i..], P)` for all `0 <= i < limit` |
| `edgeWeight` | `stLen[nodeIdx] - stLen[parentIdx]` for each compressed edge |
| `answer` | `baseCost + extraCost`, stored as signed 64-bit integer |

Because `partialNode` represents a whole unbranched segment, every position passing it shares all `partialLen` digits.

Worked example for `S = 1090901` (`N = 7`):

| Pattern | `pos` | `limit` | `base` | Checked starts `(i, segment, lcp, cost)` | `extra` | Total |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `87650` | `-1` | `7` | `7` | `(0,10909,0,1) (1,09090,0,1) (2,90901,0,1) (3,0901#,0,1) (4,901##,0,1) (5,01###,0,1) (6,1####,0,1)` | `0` | `7` |
| `0901` | `3` | `3` | `7` | `(0,1090,0,1) (1,0909,3,4) (2,9090,0,1)` | `3` | `10` |
| `109` | `0` | `0` | `3` | none | `0` | `3` |
| `090` | `1` | `1` | `4` | `(0,109,0,1)` | `0` | `4` |

Guard notes:

- `prefixWeight` and `bitConst` use 64-bit integers because total edge weight across a `100 000`-digit string can reach about `5 * 10^9` and prefix sums times counts can exceed 32-bit range.
- Tree traversal uses an explicit stack (`dfsStack`) so a `100 000`-deep chain of equal digits never overflows the call stack.
- Zero-padding beyond the text end matches no digit `'0'`–`'9'`, so suffix-tree edges never need `#` stored.

## Code

Bulk input reads stdin once into a flat string in `64 KiB` chunks.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

The loop runs until EOF and avoids per-line syscalls on `50 000` patterns.
Total cost is linear in the input byte count.

The suffix automaton processes `textDigits` in reverse order to form the suffix-link tree of `S`.

```nim
proc buildSuffixAutomaton(textDigits: seq[uint8], textLen: int) =
  let maxStates = 2 * textLen + 2
  samTrans = newSeq[int32](maxStates * alphabetSize)
  stLen = newSeq[int32](maxStates)
  stLink = newSeq[int32](maxStates)
  leafOf = newSeq[int32](textLen)
  stateCount = 1
  var lastState = 0
  stLen[0] = 0
  stLink[0] = -1
  for stepIdx in 0 ..< textLen:
    let textPos = textLen - 1 - stepIdx
    let digitVal = int(textDigits[textPos])
    let curState = stateCount
    inc stateCount
    stLen[curState] = stLen[lastState] + 1
    var walkState = lastState
    while walkState != -1 and samTrans[walkState * alphabetSize + digitVal] == 0:
      samTrans[walkState * alphabetSize + digitVal] = int32(curState)
      walkState = int(stLink[walkState])
    if walkState == -1:
      stLink[curState] = 0
    else:
      let targetState = int(samTrans[walkState * alphabetSize + digitVal])
      if stLen[walkState] + 1 == stLen[targetState]:
        stLink[curState] = int32(targetState)
      else:
        let cloneState = stateCount
        inc stateCount
        stLen[cloneState] = stLen[walkState] + 1
        stLink[cloneState] = stLink[targetState]
        let cloneBase = cloneState * alphabetSize
        let targetBase = targetState * alphabetSize
        for d in 0 ..< alphabetSize:
          samTrans[cloneBase + d] = samTrans[targetBase + d]
        while walkState != -1 and samTrans[walkState * alphabetSize + digitVal] == int32(targetState):
          samTrans[walkState * alphabetSize + digitVal] = int32(cloneState)
          walkState = int(stLink[walkState])
        stLink[targetState] = int32(cloneState)
        stLink[curState] = int32(cloneState)
    leafOf[textPos] = int32(curState)
    lastState = curState
  samTrans.setLen(0)
```

Using `0` as the missing-edge sentinel keeps allocation zero-initialized with no fill loop.
Clearing `samTrans` frees the transition table before building the suffix tree.
This phase creates at most `2 * N` states in `O(N * 10)` time.

Two Fenwick trees maintain range-add `+1` and range-weighted-sum using static `prefixWeight` values.

```nim
proc rangeAddOne(leftIdx, rightIdx: int) {.inline.} =
  bitAdd(bitSlope, leftIdx, 1'i64, stateCount)
  bitAdd(bitConst, leftIdx, -prefixWeight[leftIdx - 1], stateCount)
  if rightIdx < stateCount:
    bitAdd(bitSlope, rightIdx + 1, -1'i64, stateCount)
    bitAdd(bitConst, rightIdx + 1, prefixWeight[rightIdx], stateCount)

proc rangeWeightedSum(leftIdx, rightIdx: int): int64 {.inline.} =
  let sumRight = prefixWeight[rightIdx] * bitSum(bitSlope, rightIdx) + bitSum(bitConst, rightIdx)
  let sumLeft = prefixWeight[leftIdx - 1] * bitSum(bitSlope, leftIdx - 1) + bitSum(bitConst, leftIdx - 1)
  result = sumRight - sumLeft
```

The slope-and-constant pair avoids lazy segment-tree overhead and stays inside flat `int64` arrays.
The guard on `rightIdx < stateCount` keeps updates inside bounds.
Each call takes `O(log N)` time.

Each query climbs heavy chains to sum full edges from the root down to `startNode`.

```nim
proc queryPath(startNode: int): int64 {.inline.} =
  var total: int64 = 0
  var curNode = startNode
  while curNode > 0:
    let headNode = int(chainHead[curNode])
    let rightIdx = int(tin[curNode])
    if headNode == 0:
      if rightIdx >= 2:
        total += rangeWeightedSum(2, rightIdx)
    else:
      total += rangeWeightedSum(int(tin[headNode]), rightIdx)
    curNode = int(stLink[headNode])
  result = total
```

Skipping node `0` when `headNode == 0` avoids its zero-weight root slot.
The chain climb terminates because `stLink[0]` is `-1`.
Each query climbs at most `O(log N)` chains for `O(log^2 N)` total time.

Each pattern walks the compressed suffix tree directly over `inputData` without copying substrings.

```nim
    while matched < patLen:
      let firstDigit = int(inputData[patStart + matched]) - firstDigitValue
      let nextNode = int(stChild[curNode * alphabetSize + firstDigit])
      if nextNode == 0:
        break
      let sampleStart = int(minStart[nextNode])
      let edgeStart = int(stLen[curNode])
      let edgeEnd = int(stLen[nextNode])
      var edgePos = edgeStart
      while edgePos < edgeEnd and matched < patLen:
        if textDigits[sampleStart + edgePos] != uint8(int(inputData[patStart + matched]) - firstDigitValue):
          break
        inc edgePos
        inc matched
      if edgePos < edgeEnd:
        partialNode = nextNode
        partialLen = edgePos - edgeStart
        if matched == patLen:
          fullFound = true
          firstOcc = sampleStart
        break
      curNode = nextNode
      if matched == patLen:
        fullFound = true
        firstOcc = int(minStart[curNode])
```

Four exits cover a mismatch at a node, a mismatch mid-edge, a match mid-edge, and a match at a node.
Using `minStart[nextNode]` guarantees the earliest occurrence whenever the pattern matches mid-edge.
Across all patterns, the loop runs in `O(sum L)` time.

The offline sweep answers every query scheduled at `limitPos = pos` before inserting `leafOf[pos]`.

```nim
  for pos in 0 ..< textLen:
    var qi = int(bucketHead[pos])
    while qi != -1:
      var extraCost = queryPath(int(queryNode[qi]))
      let pNode = int(queryPartialNode[qi])
      if pNode > 0:
        extraCost += int64(queryPartialLen[qi]) * bitSum(bitSlope, int(tin[pNode]))
      answers[qi] += extraCost
      qi = int(nextQuery[qi])
    addPath(int(leafOf[pos]))
```

Answering before adding ensures `extraCost` counts only start positions strictly before `limitPos`.
When `pNode > 0`, `bitSum(bitSlope, int(tin[pNode]))` returns the exact hit count on that partial edge.
Queries with `limitPos = textLen` run once more right after the loop.

Buffered output collects lines into one string and flushes every `256 KiB`.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for queryIdx in 0 ..< queryCount:
    outputBuffer.add $answers[queryIdx]
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

Reusing `outputBuffer` with `setLen 0` avoids repeated allocations.
The final flush writes any trailing partial block.

## Complexity

This table summarizes time and space across every phase, where `S_pat` is the total length of all patterns and `A = 10` is the digit alphabet size.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input scan | `O(N + S_pat)` | `O(N + S_pat)` |
| Build suffix automaton | `O(N * A)` | `O(N * A)` |
| Suffix tree and iterative HLD | `O(N * A)` | `O(N * A)` |
| Walk all patterns | `O(S_pat)` | `O(M)` |
| Offline sweep and Fenwick queries | `O((N + M) log^2 N)` | `O(N)` |
| Buffered output | `O(M)` | `O(1)` block |
| **Total** | **`O(N * A + S_pat + (N + M) log^2 N)`** | **`O(N * A + S_pat)`** |

Naive simulation takes `O(N * S_pat)` time, which reaches `3 * 10^11` digit comparisons at maximum input.
The suffix-tree sweep keeps total work well under the `3 s` judge limit while staying compact in memory.
