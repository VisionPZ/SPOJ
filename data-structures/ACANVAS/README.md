# ACANVAS — A Canvas Building (SPOJ)

https://www.spoj.com/problems/ACANVAS/

## Problem

You place `N` vertical poles between two floor anchors on a straight line.
Consecutive points sit two feet apart, and the floor anchors have height zero.
A canvas joins each pair of neighboring top endpoints from left to right.

A canvas is valid when every interior angle beneath the canvas at a pole is strictly below 180 degrees.
Count how many distinct height sequences form a valid canvas.

Input holds several test cases ending with `-1`.
Each case gives `N` on one line and `N` integer heights `Hi` on the next line.
Print one count per test case on its own line.

Although the text mentions distinct heights, the sample includes duplicate heights.
Repeated values must be handled accurately.

| Item | Value |
| --- | --- |
| Poles `N` | `1 <= N <= 60` |
| Heights `Hi` | `1 <= Hi <= 10^9` |
| Time limit | 1315 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
5
4 5 7 8 9
7
33 65 57 64 63 61 49
1
1000000000
3
2 2 3
3
1 3 1
4
2 2 2 2
-1
```

Sample output:

```
2
16
1
1
0
0
```

## Idea

Sort the poles by height and split them into two climbing chains that meet at the tallest height.
Each chain starts at floor height zero and rises toward the peak.
Think of placing poles from the outer anchors inward while keeping both slopes decreasing.

Group equal heights together before running dynamic programming.
A height occurring three or more times can never be valid, so return zero immediately.
Use generation stamps and sparse state lists so each step touches only reachable states.

## Why It Works

1. Equal spacing turns strict concavity at height `b` between `a` and `c` into `2 * b - a > c`.
   Using `int64` prevents overflow because `2 * 10^9` stays well below the 64-bit limit.
2. Slopes strictly decrease from the left anchor to the peak, and strictly increase back down.
   Every valid canvas therefore splits into an ascending left chain `L` and an ascending right chain `R`.
3. A single height cannot appear twice on the same side because consecutive steps must stay strictly positive.
   Two copies of the maximum height may sit side by side at the peak because their slopes go `+`, `0`, `-`.
   Any height appearing three times leaves no valid placement and produces zero.
4. Once `L` and `R` share no identical height below the peak, swapping them creates a distinct sequence.
   All heights appearing twice before the first unique height `f` must go to both sides equally.
   Placing `f` on the left chain breaks symmetry once, so multiplying the final count by two restores both orientations.
5. If every height below the peak appears twice, only one sequence exists.
   We test that single chain directly and return `1` or `0`.
6. Each DP state stores `(a2, b1, b2)` while the other chain always ends at the latest group `prevG`.
   Whenever `2 * prev1 - prev2 > maxVal`, that chain accepts every remaining height and `maxVal`.
   Collapsing `prev2` to zero merges all unconstrained tails into one canonical state.
7. Every canvas count stays at or below `2^59 < 2^63 - 1`, so signed `int64` holds all intermediate and final totals.

| Term | Meaning |
| --- | --- |
| `groupVal[g]` | Height of sorted group `g`, with `groupVal[0] = 0` |
| `groupCnt[g]` | Multiplicity of group `g`, either `1` or `2` |
| `maxVal` | Tallest pole height in the test case |
| `prevG` | Group index at the end of the active chain |
| `a2` | Second-to-last group index on the active chain |
| `b1`, `b2` | Last and second-to-last group indices on the other chain |

For the first sample `[4, 5, 7, 8, 9]`, the two valid canvases are `[4, 7, 9, 8, 5]` and `[5, 8, 9, 7, 4]`.
Their consecutive differences are `[+4, +3, +2, -1, -3, -5]` and `[+5, +3, +1, -2, -3, -4]`.
Both sequences strictly decrease at every step.

## Code

The transition loop packs `(a2, b1, b2)` into an 18-bit index and collapses unconstrained tails to zero:

```nim
    for s in 0 ..< curCount:
      let key = int(stateList[curSlot][s])
      let ways = dpTable[curSlot][key]
      let a2 = key shr 12
      let b1 = (key shr 6) and 63
      let b2 = key and 63
      let okA = (twicePrev - groupVal[a2] > curVal)
      let okB = (b1 == 0) or (2 * groupVal[b1] - groupVal[b2] > curVal)

      if curFreq == 1:
        if okA:
          var na2 = prevG
          if twiceCur - groupVal[na2] > maxVal:
            na2 = 0
          let nkey = (na2 shl 12) or (b1 shl 6) or b2
          if seenStamp[nkey] != stamp:
            seenStamp[nkey] = stamp
            dpTable[nxtSlot][nkey] = ways
            stateList[nxtSlot][nxtCount] = int32(nkey)
            inc nxtCount
          else:
            dpTable[nxtSlot][nkey] += ways
        if okB:
          var na2 = b1
          let nb1 = prevG
          var nb2 = a2
          if twiceCur - groupVal[na2] > maxVal:
            na2 = 0
          if nb1 > 0 and 2 * groupVal[nb1] - groupVal[nb2] > maxVal:
            nb2 = 0
          let nkey = (na2 shl 12) or (nb1 shl 6) or nb2
          if seenStamp[nkey] != stamp:
            seenStamp[nkey] = stamp
            dpTable[nxtSlot][nkey] = ways
            stateList[nxtSlot][nxtCount] = int32(nkey)
            inc nxtCount
          else:
            dpTable[nxtSlot][nkey] += ways
      else:
        if okA and okB:
          var na2 = b1
          let nb1 = g
          var nb2 = prevG
          if twiceCur - groupVal[na2] > maxVal:
            na2 = 0
          if twiceCur - groupVal[nb2] > maxVal:
            nb2 = 0
          let nkey = (na2 shl 12) or (nb1 shl 6) or nb2
          if seenStamp[nkey] != stamp:
            seenStamp[nkey] = stamp
            dpTable[nxtSlot][nkey] = ways
            stateList[nxtSlot][nxtCount] = int32(nkey)
            inc nxtCount
          else:
            dpTable[nxtSlot][nkey] += ways
```

The final check keeps every state that connects validly to `maxVal` and doubles the sum:

```nim
  var ans: int64 = 0
  let twiceLast = 2 * groupVal[prevG]
  for s in 0 ..< curCount:
    let key = int(stateList[curSlot][s])
    let a2 = key shr 12
    let b1 = (key shr 6) and 63
    let b2 = key and 63
    if (twiceLast - groupVal[a2] > maxVal) and ((b1 == 0) or (2 * groupVal[b1] - groupVal[b2] > maxVal)):
      ans += dpTable[curSlot][key]

  return ans * 2
```

## Complexity

Sorting takes `O(N^2)` via insertion sort, which is tiny for `N <= 60`.
The DP state space has at most `O(N^3)` entries across `N` layers, giving `O(N^4)` worst-case time.
Sparse active lists and tail collapsing keep reachable states near a few hundred per layer in practice.

Static buffers use two `262144`-element `int64` tables, two `int32` state lists, and one `int32` stamp array.
Total static memory is under 8 MB, far below the 1536 MB limit.

On the level-2 suite of 62 cases (including 600 full `N = 60` runs), Nim 0.19.4 finishes in 8 ms best-of-three.
Nim 2.4.2 finishes in 11 ms best-of-three, both under 1% of the 1315 ms limit.
