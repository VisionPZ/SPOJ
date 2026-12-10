# ACPC11B — Between the Mountains (SPOJ)

<https://www.spoj.com/problems/ACPC11B/>

## Problem

Two mountains each offer several platform altitudes. Pick one altitude from each mountain so that the difference is as small as possible, and print that minimum difference.

Input is T cases, each two lines `N a1 ... aN`. Output one number per case.

| item | bound |
|---|---|
| cases T | up to 100 |
| altitudes per mountain | up to 1000 |
| altitude | 1 to 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
8 1 3 5 7 9 7 3 1
8 2 4 6 8 10 8 6 2
8 2 3 5 10 9 3 2 1
7 1 2 6 12 13 3 2
```

Output:

```
1
0
```

## Idea

Sort both altitude lists and merge with two pointers, always advancing the smaller value and recording the smallest difference seen.

## Why It Works

1. In sorted order, the closest partner of a value is one of its two neighbours around its position.
2. Advancing the smaller pointer never discards a pair that could be closer than the current best.
3. Every candidate pair is examined once, so the minimum is exact.

| term | meaning |
|---|---|
| `first`, `second` | sorted altitude arrays |
| `best` | smallest difference so far |

## Code

```cpp
    while (firstPosition < static_cast<int>(first.size()) &&
           secondPosition < static_cast<int>(second.size())) {
      best = std::min(best, std::abs(first[firstPosition] - second[secondPosition]));
      if (first[firstPosition] < second[secondPosition]) {
        firstPosition++;
      } else {
        secondPosition++;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O((n + m) log(n + m)) | O(n + m) |

| measure | Big O |
|---|---|
| time | O(n log n + m log m) per case |
| space | O(n + m) |
