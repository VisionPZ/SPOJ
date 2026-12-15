# THECODE - The Code (SPOJ)

<https://www.spoj.com/problems/THECODE/>

## Problem

Given T lists of n d-digit numbers, choose the smallest subset of each list whose digits cover all ten digits 0-9, or report -1 when the list cannot cover them.

| item | bound |
|---|---|
| cases T | up to 100 |
| numbers n | up to 1000 |
| digits d | up to 1000 |

Sample:

```
2
4 5
01234
56789
01456
13452
4 5
11234
56789
01456
13452
```

Output:

```
2
3
```

## Idea

A number matters only through the set of digits it contains, so each one becomes a 10-bit mask. For one list, the answer is the shortest path from mask 0 to mask 1023 where every step ORs one of the distinct masks; a breadth-first search over the 1024 states finds it exactly.

## Why It Works

1. Two numbers with the same digit set are interchangeable, so only distinct masks matter.
2. OR-ing a mask adds exactly the digits that number contributes, so a path of k masks is a subset of k numbers covering the union.
3. Every subset corresponds to such a path, so the shortest path length is the smallest subset size.
4. All edge weights are one, so breadth-first search reaches each mask with its minimum count; an unreached mask 1023 means -1.

| term | meaning |
|---|---|
| `mask` | bit i set when digit i appears |
| `distanceFromEmpty` | fewest numbers covering a mask |

## Code

```cpp
      int mask = nextMask(digitCount);
      if (mask < 0) return 0;
      maskPresent[mask] = true;
```

```cpp
      for (int index = 0; index < maskCount; index++) {
        int following = state | distinctMasks[index];
        if (distanceFromEmpty[following] < 0) {
          distanceFromEmpty[following] = distanceFromEmpty[state] + 1;
          queueBuffer[tail++] = following;
        }
      }
```

```cpp
    std::printf("%d\n", distanceFromEmpty[1023]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(2^10 * distinct masks) | O(2^10) |
| input scan | O(n * d) characters | O(1) |

| measure | Big O |
|---|---|
| time | O(n * d + 1024 * 1024) per case |
| space | O(1024) |
