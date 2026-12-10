# BRCKGAME — A Game of Toy Bricks (SPOJ)

<https://www.spoj.com/problems/BRCKGAME/>

## Problem

N cuboids are numbered 1 to N with given side lengths. Choose some of them and split them into M nonempty piles so that every id in pile K is greater than every id in pile K+1. Each pile becomes a tower whose cuboids only touch face to face, the upper face of the lower cuboid covers the lower face of the upper one, and ids increase from bottom to top. A cuboid may be oriented freely, so any side can be the height. Maximize the total height of all towers.

Input is t cases, each N M followed by N triples. Output the maximum sum per case.

| item | bound |
|---|---|
| cuboids N | up to 100 |
| piles M | 1 to N |
| side length | up to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
4 2
10 5 5
8 7 7
2 2 2
6 6 6
```

Output:

```
24
```

## Idea

Two nested dynamic programs.

First, for every id range `[start, end]`, compute the tallest legal tower: `topHeight[i][o]` is the best height of a tower whose top cuboid is i in orientation o, built from ids in the range. It extends the best lower top whose base covers o's base.

Second, split the ids into M consecutive ranges: `best[p][end]` is the best total with p piles whose highest id is end, extending with one more tower over `[split+1, end]`.

The id-order rules make piles consecutive ranges: if every id of one pile is greater than every id of the next, sorting all used ids groups each pile into its own segment.

## Why It Works

1. Any face can be the base, so a cuboid contributes one of three heights and the base is the other two sides, sorted long and short.
2. A lower base covers an upper base exactly when both sorted sides are at least as large.
3. `topHeight` is the weighted longest stackable subsequence ending at each cuboid, so it is the tallest tower over the range.
4. Every selection of cuboids split into piles corresponds to a partition of the sorted used ids into M consecutive segments, and any segment can skip cuboids.
5. The outer DP considers every split point, so it finds the best total.
6. Each pile must be nonempty, which the range `[split+1, end]` guarantees.

| term | meaning |
|---|---|
| `height[i][o]` | height of cuboid i in orientation o |
| `baseLong`, `baseShort` | sorted base sides of that orientation |
| `topHeight[i][o]` | tallest tower ending with i on top in o |
| `tower[start][end]` | tallest single tower from ids in the range |
| `best[p][end]` | best total for p piles ending at id end |

## Code

**Tallest tower per range.** Every orientation extends the best covered top below it.

```cpp
    for (int start = 1; start <= cuboidCount; start++) {
      for (int index = start; index <= cuboidCount; index++) {
        for (int orientation = 0; orientation < 3; orientation++) {
          int below = 0;
          for (int earlier = start; earlier < index; earlier++) {
            for (int other = 0; other < 3; other++) {
              if (topHeight[earlier][other] > below &&
                  baseLong[earlier][other] >= baseLong[index][orientation] &&
                  baseShort[earlier][other] >= baseShort[index][orientation]) {
                below = topHeight[earlier][other];
              }
            }
          }
          topHeight[index][orientation] = height[index][orientation] + below;
        }
      }
      int running = negative;
      for (int end = start; end <= cuboidCount; end++) {
        for (int orientation = 0; orientation < 3; orientation++) {
          running = std::max(running, topHeight[end][orientation]);
        }
        tower[start][end] = running;
      }
    }
```

**Splitting into piles.** Each step appends one tower range to a shorter assignment.

```cpp
    for (int index = 0; index <= cuboidCount; index++) best[0][index] = 0;
    for (int piles = 1; piles <= pileCount; piles++) {
      for (int index = 0; index <= cuboidCount; index++) best[piles][index] = negative;
      for (int end = piles; end <= cuboidCount; end++) {
        for (int split = piles - 1; split < end; split++) {
          if (best[piles - 1][split] == negative) continue;
          best[piles][end] = std::max(best[piles][end],
                                      best[piles - 1][split] + tower[split + 1][end]);
        }
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| tower ranges | O(N^3) with a 3 by 3 orientation factor | O(N) |
| pile split | O(M N^2) | O(M N) |

| measure | Big O |
|---|---|
| time | O(N^3 + M N^2) per case |
| space | O(N^2 + M N) |

With N at most 100 both phases are a few million integer operations per case.
