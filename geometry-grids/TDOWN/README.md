# TDOWN — Tied Down (SPOJ)

https://www.spoj.com/problems/TDOWN/

## Problem

A vertical fence has `N` posts sharing one `x` coordinate. A closed rope loop starts and ends at a cow located to the right of the fence. Find the smallest number of posts to remove so the rope pulls free to the right without catching.

Input starts with four integers `N`, `M`, `bx`, and `by`. The next `N` lines give post coordinates `(x, y)` on one vertical line with `x < bx`. The final `M + 1` lines trace the rope vertices in order, starting and ending at `(bx, by)`. No post lies on any rope segment.

Output a single integer: the minimum number of fence posts to remove.

The table lists the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| Fence posts `N` | `1 <= N <= 10` |
| Rope segments `M` | `3 <= M <= 10000` |
| Coordinates `x, y` | `0 <= x, y <= 10000` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Every input stays non-negative and fits in 32-bit integers.

Sample input:

```text
2 10 6 1
2 3
2 1
6 1
2 4
1 1
2 0
3 1
1 3
5 4
3 0
0 1
3 2
6 1
```

Sample output:

```text
1
```

## Idea

Think of pulling a loop of string back through open doorways in a wall. Each time the rope crosses the fence line, it passes through one vertical gap between two sorted posts. Removing a post merges its two neighboring gaps, and two back-to-back crossings through the same gap cancel out like a slack fold.

For each subset of kept posts, remap every crossing to its merged gap and reduce the sequence with a stack. Test subsets from largest to smallest so the first empty stack gives the exact minimum removed count.

Checking subsets directly with raw segments wastes work on geometry for every mask. Precomputing the gap IDs once reduces each subset test to a flat byte scan at `O(1)` per crossing.

## Why It Works

1. The vertical line `x = fenceX` splits the plane into two open half-planes. Each kept subset `keepMask` partitions that line into `|keepMask| + 1` vertical gaps.
2. Any walk starting and ending on the right side pulls free without catching if and only if its sequence of gap crossings reduces to empty by canceling equal neighbors.
3. Shifting the cut line infinitesimally left classifies points cleanly: `x < fenceX` lies on the left, and `x >= fenceX` lies on the right.
4. No post lies on any segment, so every crossing height `y*` differs strictly from every post height `postY[gapIndex]`.
5. Comparing `deltaY * offsetX > (postY[gapIndex] - leftY) * deltaX` orders `y*` against each post using exact 64-bit integer arithmetic.
6. Pre-reducing adjacent equal gaps while reading keeps all valid cancellations, because removing posts only merges gaps further.
7. A stack of remaining height `stackLen` shrinks by at most `1` per remaining element, so `stackLen > crossLen - 1 - crossIndex` aborts impossible masks early.

The table maps each formula term to its role.

| Term | Meaning |
| --- | --- |
| `crossScaled = deltaY * offsetX` | Scaled vertical rise of the crossing segment from `leftX` to `fenceX` |
| `gapIndex` | Count of sorted fence posts strictly below the crossing height `y*` |
| `gapMap[gapIndex]` | Merged gap ID equal to the count of kept posts below `gapIndex` |
| `crossLen` | Length of the crossing list after pre-reduction with all posts kept |
| `minRemoved` | Smallest `postCount - targetKeep` whose reduced stack ends empty |

All coordinates stay in `0..10000`, so each 64-bit product stays inside `[-10^8, 10^8]` with zero rounding error.

Worked example on the sample (`fenceX = 2`, sorted `postY = [1, 3]`):

| Segment | Direction | Height `y*` | Gap ID |
| --- | --- | --- | --- |
| `(2, 4) -> (1, 1)` | `R->L` | `4.00` | `2` |
| `(1, 1) -> (2, 0)` | `L->R` | `0.00` | `0` |
| `(3, 1) -> (1, 3)` | `R->L` | `2.00` | `1` |
| `(1, 3) -> (5, 4)` | `L->R` | `3.25` | `2` |
| `(3, 0) -> (0, 1)` | `R->L` | `0.33` | `0` |
| `(0, 1) -> (3, 2)` | `L->R` | `1.67` | `1` |

The crossing sequence is `[2, 0, 1, 2, 0, 1]`. Keeping both posts leaves the stack full, while keeping either single post merges it to `[1, 0, 1, 1, 0, 1]` or `[1, 0, 0, 1, 0, 0]`, both of which cancel to empty for answer `1`.

## Code

The crossing scanner classifies each segment endpoint against `fenceX`, computes its exact gap ID, and pre-reduces adjacent equal gaps.

```nim
for segmentIndex in 0 ..< segmentCount:
  let currX = nextInt(inputData, scanPos)
  let currY = nextInt(inputData, scanPos)
  let prevLeft = prevX < fenceX
  let currLeft = currX < fenceX
  if prevLeft != currLeft:
    var leftX = prevX
    var leftY = prevY
    var rightX = currX
    var rightY = currY
    if currLeft:
      leftX = currX
      leftY = currY
      rightX = prevX
      rightY = prevY
    let deltaX = rightX - leftX
    let deltaY = rightY - leftY
    let offsetX = fenceX - leftX
    let crossScaled = deltaY * offsetX
    var gapIndex = 0
    while gapIndex < postCount:
      if crossScaled > (postY[gapIndex] - leftY) * deltaX:
        inc gapIndex
      else:
        break
    let gapCode = uint8(gapIndex)
    if crossLen > 0 and crossings[crossLen - 1] == gapCode:
      dec crossLen
    else:
      crossings[crossLen] = gapCode
      inc crossLen
  prevX = currX
  prevY = currY
```

Swapping endpoints when `currLeft` is true guarantees `deltaX > 0`, keeping the inequality direction fixed. This pass runs once over all `segmentCount` segments in `O(M * N)` time.

The subset search groups bitmasks by size, maps each gap to its kept-post prefix sum, and tests stack cancellation from largest `targetKeep` down to `1`.

```nim
  for targetKeep in countdown(postCount - 1, 1):
    for listIndex in 0 ..< masksBySize[targetKeep].len:
      let keepMask = masksBySize[targetKeep][listIndex]
      var mappedCount = 0'u8
      gapMap[0] = 0'u8
      for postIndex in 0 ..< postCount:
        if (keepMask and (1 shl postIndex)) != 0:
          inc mappedCount
        gapMap[postIndex + 1] = mappedCount
      var stackLen = 0
      var possible = true
      for crossIndex in 0 ..< crossLen:
        let mappedGap = gapMap[int(crossings[crossIndex])]
        if stackLen > 0 and stack[stackLen - 1] == mappedGap:
          dec stackLen
        else:
          stack[stackLen] = mappedGap
          inc stackLen
          if stackLen > crossLen - 1 - crossIndex:
            possible = false
            break
      if possible and stackLen == 0:
        minRemoved = postCount - targetKeep
        found = true
        break
    if found:
      break
```

Stopping on `stackLen > crossLen - 1 - crossIndex` cuts impossible masks short without affecting correctness. If no non-empty mask cancels, `minRemoved` stays `postCount`, because removing every post always frees the rope.

The output writer buffers text in 256 KiB blocks and flushes once at exit.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

appendOutput($minRemoved)
outputBuffer.add '\n'
if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
```

Calling `setLen 0` reuses the buffer memory, and the final check ensures the answer line always writes out.

## Complexity

The table summarizes time and space costs for `N` fence posts and `M` rope segments (`crossLen <= M`).

| Phase | Time | Space |
| --- | --- | --- |
| Read input and sort `postY` | `O(M + N^2)` | `O(M + N)` |
| Extract and pre-reduce crossings | `O(M * N)` | `O(M)` |
| Subset mask check (`2^N` masks) | `O(2^N * crossLen)` | `O(2^N + crossLen)` |
| Total | `O(M * N + 2^N * crossLen)` | `O(2^N + M)` |

Because `N <= 10` and `M <= 10000`, `crossings` and `stack` hold at most 10 KB of bytes inside L1 cache.

A naive geometry check re-intersects every segment for every subset in `O(2^N * M * N)` floating-point operations. Precomputing exact integer gap IDs avoids floating error and cuts the inner loop to flat byte lookups.
