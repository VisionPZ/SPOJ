# CORRAL — Covering the Corral (SPOJ)

https://www.spoj.com/problems/CORRAL/

## Problem

A circular corral has circumference `C`, and you receive `M` arc-shaped covers defined by starting position `xi` and length `li`.
Find the smallest number of covers whose union wraps around the entire circumference.

Line 1 of the input holds two integers, `C` and `M`.
Each of the next `M` lines holds two integers, `xi` and `li`.
Output prints one integer: the minimum number of covers required to surround the corral.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Circumference `C` | `1 <= C <= 1000000000` |
| Covers `M` | `1 <= M <= 100000` |
| Start position `xi` | `0 <= xi < C` |
| Cover length `li` | `1 <= li <= C` |
| Time limit | `1 s` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

The statement guarantees that at least one valid subset surrounds the entire corral.

Sample input:

```text
5 3
0 1
1 2
3 3
```

Sample output:

```text
2
```

## Idea

Cut the circular corral open and lay two laps end to end so every wrap-around cover becomes a straight interval.
Remove intervals contained inside another, and link each remaining interval to the farthest one it touches.

Walk the reversed link tree depth-first, and binary search the active ancestor path for the first wrap past `C`.
A two-pointer sweep builds the links in `O(M)` time after sorting, and every kept node takes `O(log M)` time to score.

A naive approach tries every cover as a starting point and scans all covers at each step, which reaches `O(M^3)` time in the worst case.
Sorting once and searching the ancestor tree keeps the total work near linear even at `M = 100000`.

## Why It Works

1. Any cover with `lengthVal >= circumference` wraps around the full corral by itself, so the answer is `1`.
2. Packing `(startPos, endPos)` into one 64-bit key sorts starts ascending and breaks ties by ends descending.
3. Walking the sorted list and keeping only strictly larger ends drops every interval contained inside an earlier interval.
4. Shifted copies cover wrap-around paths; skipping `wrappedEnd <= maxOrigEnd` drops copies dominated by the last original interval.
5. Because both starts and ends strictly increase, the farthest-reaching interval touching `idx` is the largest index `reachPos` with `segStart[reachPos] <= segEnd[idx]`.
6. A monotonic two-pointer sweep computes `nextIdx[idx]` for all intervals in one pass.
7. Because `nextIdx[idx] > idx` whenever a link exists, reversing every link forms a forest of trees rooted at intervals with `nextIdx[rootIdx] == noNode`.
8. Along any root-to-node path, `segStart` decreases and `segEnd` increases, so the deepest ancestor with `pathEnd[midIdx] >= childStart + circumference` finishes shortest.
9. As the iterative depth-first search descends from parent to child, the target end decreases, so the ancestor lower bound `loBound` never moves backward.
10. Stopping as soon as an ancestor reaches `childStart + circumference` guarantees no original cover appears twice in the same chain.

This table maps each key variable and expression to its role.

| Term | Formula | Role |
| :--- | :--- | :--- |
| `packedKeys[idx]` | `(startPos shl 32) or (endMask - endPos)` | Single-key sort by start ascending, end descending |
| `wrappedEnd` | `origEnd[idx] + circumference` | End coordinate of a second-lap copy |
| `nextIdx[idx]` | largest `reachPos` with `segStart[reachPos] <= segEnd[idx]` | Greedy next step from interval `idx` |
| `targetEnd` | `childStart + circumference` | Required end coordinate to wrap one full lap |
| `neededCount` | `newTop - leftIdx + 1` | Number of intervals from `childIdx` to ancestor `leftIdx` |

All coordinates use `int64`, because `startPos + circumference + lengthVal` can reach `3 * 10^9` and overflow signed 32-bit storage.

Worked example for the sample `C = 5`, `M = 3`, with covers `(0, 1)`, `(1, 2)`, `(3, 3)`:

- Original intervals sorted with no dominated entries are `[0, 1)`, `[1, 3)`, and `[3, 6)`, so `maxOrigEnd = 6`.
- Shifted copies are `[5, 6)` (skipped because `6 <= 6`), `[6, 8)` (kept), and `[8, 11)` (kept).
- Kept list `segStart`/`segEnd` is `[0, 1)`, `[1, 3)`, `[3, 6)`, `[6, 8)`, `[8, 11)`.
- Two-pointer links give `nextIdx = [1, 2, 3, 4, -1]`.
- From root index `4` (`[8, 11)`), the path descends to `3` (`[6, 8)`), `2` (`[3, 6)`), `1` (`[1, 3)`), and `0` (`[0, 1)`).
- At index `2` (`childStart = 3`, `targetEnd = 8`), ancestor `3` (`[6, 8)`) qualifies, giving `neededCount = 2`.
- At index `1` (`childStart = 1`, `targetEnd = 6`), ancestor `2` (`[3, 6)`) qualifies, giving `neededCount = 2`.
- At index `0` (`childStart = 0`, `targetEnd = 5`), ancestor `2` (`[3, 6)`) qualifies, giving `neededCount = 3`.
- The smallest count across all starts is `2`.

## Code

Sort all original covers with one packed 64-bit key and return `1` early if any cover spans the whole corral.

```nim
  for idx in 0..<coverCount:
    let startPos = nextInt64(inputData, scanPos)
    let lengthVal = nextInt64(inputData, scanPos)
    if lengthVal >= circumference:
      outputBuffer.add("1\n")
      stdout.write(outputBuffer)
      return
    let endPos = startPos + lengthVal
    packedKeys[idx] = (startPos shl 32) or (endMask - endPos)

  packedKeys.sort(system.cmp[int64])
```

`startPos` stays under `2 * 10^9`, so `startPos shl 32` stays non-negative inside signed `int64`.
`endMask - endPos` reverses end order inside the lower 32 bits so ties keep the longest cover first.

Prune dominated intervals and append only non-dominated second-lap copies.

```nim
  for idx in 0..<coverCount:
    let packed = packedKeys[idx]
    let startPos = packed shr 32
    let endPos = endMask - (packed and endMask)
    if endPos > maxOrigEnd:
      origStart.add(startPos)
      origEnd.add(endPos)
      maxOrigEnd = endPos

  let origCount = origStart.len
  var segStart = newSeqOfCap[int64](origCount * 2)
  var segEnd = newSeqOfCap[int64](origCount * 2)
  for idx in 0..<origCount:
    segStart.add(origStart[idx])
    segEnd.add(origEnd[idx])
  for idx in 0..<origCount:
    let wrappedEnd = origEnd[idx] + circumference
    if wrappedEnd > maxOrigEnd:
      segStart.add(origStart[idx] + circumference)
      segEnd.add(wrappedEnd)
```

Keeping only intervals with `endPos > maxOrigEnd` removes duplicates and nested intervals in `O(M)` time.
Checking `wrappedEnd > maxOrigEnd` keeps the final array strictly increasing in both start and end coordinates.

Link each interval to the farthest-reaching interval it touches using one monotonic sweep.

```nim
  var reachPos = 0
  for idx in 0..<segCount:
    if reachPos < idx:
      reachPos = idx
    let curEnd = segEnd[idx]
    while reachPos + 1 < segCount and segStart[reachPos + 1] <= curEnd:
      inc reachPos
    if reachPos > idx:
      nextIdx[idx] = int32(reachPos)
```

`reachPos` never moves backward across the loop, so the sweep runs in `O(segCount)` time.
The `reachPos < idx` guard handles gaps after the covered range without stalling the pointer.

Walk the reversed link forest iteratively and binary search the active ancestor path for each original start.

```nim
          if childStart < circumference:
            let targetEnd = childStart + circumference
            if pathEnd[0] >= targetEnd:
              var leftIdx = loBound
              var rightIdx = top
              while leftIdx < rightIdx:
                let midIdx = (leftIdx + rightIdx + 1) shr 1
                if pathEnd[midIdx] >= targetEnd:
                  leftIdx = midIdx
                else:
                  rightIdx = midIdx - 1
              let neededCount = newTop - leftIdx + 1
              if neededCount < bestCount:
                bestCount = neededCount
              loBound = leftIdx
```

The iterative stack prevents call-stack overflow on a chain of length `100000`.
Updating `loBound = leftIdx` preserves the invariant because every descendant has a strictly smaller `targetEnd`.

## Complexity

This table summarizes time and space cost for each phase and the complete program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read and parsing | `O(M log C)` | `O(M log C)` |
| Sorting original covers | `O(M log M)` | `O(M)` |
| Pruning, wrapping, and two-pointer sweep | `O(M)` | `O(M)` |
| Iterative DFS with ancestor binary search | `O(M log M)` | `O(M)` |
| Total (`M <= 100000`, `C <= 10^9`) | `O(M log M)` | `O(M)` |

Memory grows linearly with `M` instead of allocating a `2D` binary-lifting table, and total runtime stays fast under tight limits.
A naive scan over all covers from every starting point takes `O(M^3)` time in the worst case and fails at `M = 100000`.
