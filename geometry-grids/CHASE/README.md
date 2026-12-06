# CHASE — A Chase In WonderLand (SPOJ)

<https://www.spoj.com/problems/CHASE/>

## Problem

A set of safe spots is given as integer coordinates. Alice steps onto any safe spot from solid ground, then jumps from spot to spot. Every jump must continue in a straight line, and she may not turn back, so all visited spots lie on one ray. The first step does not count as a jump. The task is to find the largest possible number of jumps.

Input: the number of cases, then for each case the number of spots `k` followed by `k` coordinate pairs.

Output: one integer per case.

| Quantity | Bound |
|---|---|
| Spots per case | `0 < k <= 2200` |
| Coordinates | integers |
| Time limit | 3000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
2
5
0 0
1 1
2 2
4 8
2 75
3
0 0
1 2
3 4
```

Sample output:

```text
2
1
```

## Idea

The best path starts at one end of the longest line of safe spots and visits every spot on that line. The answer is therefore one less than the maximum number of collinear spots.

For each spot, treat it as the anchor and compute the direction to every other spot as a reduced pair `(dx / g, dy / g)`. Spots on the same line through the anchor share the direction after the sign is normalized. A hash table counts how many spots share each direction; the largest count plus the anchor is the longest line.

The naive way tests every pair of spots and then every third spot, which is `O(k^3)`. The hash counts all directions for one anchor in `O(k)`.

## Why It Works

1. A straight-line path without turning back lies on one ray from its first spot.
2. If a line contains `c` safe spots, starting at one end and jumping through the others gives `c - 1` jumps.
3. No path can exceed `c - 1` jumps on that line, and no line has more than the maximum collinear count.
4. Reducing `(dx, dy)` by their greatest common divisor gives the same key for every spot on the same direction.
5. Normalizing the sign merges the two opposite rays through the anchor, so the count includes the whole line.
6. Taking the best anchor gives the global maximum.

| Symbol | Meaning |
|---|---|
| `spots` | sorted unique coordinates |
| `deltaX`, `deltaY` | reduced direction from the anchor |
| `slopeCount` | number of spots with this direction |
| `largestLine` | maximum number of collinear spots |

For the first sample, the spots `(0,0)`, `(1,1)`, and `(2,2)` are collinear. The longest line has `3` spots, so the answer is `3 - 1 = 2`. The second sample has no three collinear spots, so any two spots give one jump.

## Code

The anchor loop reduces each direction, normalizes its sign, and counts it in a hash table.

```cpp
    for (int other = 0; other < spotCount; ++other) {
      if (other == anchor) {
        continue;
      }
      long long deltaX = spots[other].x - spots[anchor].x;
      long long deltaY = spots[other].y - spots[anchor].y;
      long long divisor =
          greatestCommonDivisor(absoluteValue(deltaX), absoluteValue(deltaY));
      deltaX /= divisor;
      deltaY /= divisor;
      if (deltaX < 0 || (deltaX == 0 && deltaY < 0)) {
        deltaX = -deltaX;
        deltaY = -deltaY;
      }
      int slot =
          static_cast<int>(mixDirection(deltaX, deltaY) & slopeTableMask);
      while (slopeStamp[slot] == activeStamp &&
             (slopeKeyX[slot] != deltaX || slopeKeyY[slot] != deltaY)) {
        slot = (slot + 1) & slopeTableMask;
      }
      if (slopeStamp[slot] != activeStamp) {
        slopeStamp[slot] = activeStamp;
        slopeKeyX[slot] = deltaX;
        slopeKeyY[slot] = deltaY;
        slopeCount[slot] = 1;
      } else {
        ++slopeCount[slot];
      }
      if (slopeCount[slot] > largestDirection) {
        largestDirection = slopeCount[slot];
      }
    }
```

Duplicate coordinates are removed before counting.

```cpp
    std::sort(spots, spots + givenCount, compareSpots);
    int uniqueCount = 0;
    for (int i = 0; i < givenCount; ++i) {
      if (i == 0 || spots[i].x != spots[i - 1].x ||
          spots[i].y != spots[i - 1].y) {
        spots[uniqueCount++] = spots[i];
      }
    }
```

The answer is the largest line size minus the first spot.

```cpp
    int largestLine = countLargestLine(uniqueCount);
    output.putInteger(largestLine >= 1 ? largestLine - 1 : 0);
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Sort and deduplicate | `O(k log k)` | `O(k)` |
| One anchor | `O(k)` expected | `O(k)` |
| All anchors | `O(k^2)` expected | `O(k)` |

Total time is `O(k^2)` expected and total space is `O(k)`. The triple loop over anchor, pair, and third spot costs `O(k^3)`.
