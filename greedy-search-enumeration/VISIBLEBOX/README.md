# VISIBLEBOX - Visible Box (SPOJ)

<https://www.spoj.com/problems/VISIBLEBOX/>

## Problem

Shadowman hides boxes inside other boxes. A box can be hidden inside another box only when the container is empty and is at least twice as large. Given N box sizes, print the minimum number of boxes that remain visible, prefixed with the case number.

| item | bound |
|---|---|
| cases T | up to 50 |
| N | up to 100000 |
| sizes Ai | 1 to 100000 |

Sample:

```
2
4
1 2 4 8
4
1 3 4 5
```

Output:

```
Case 1: 1
Case 2: 3
```

## Idea

A box holds at most one box, so hidden boxes form chains `a1 < a2 < ... < ak` with `a(i+1) >= 2*a(i)`. The answer is N minus the maximum number of edges in such chains, which is a maximum matching between boxes used as containers and boxes used as contained items. After sorting, scan containers from smallest to largest and match each one with the smallest still unmatched inner box that fits; counting sort builds the sorted order in linear time because sizes are at most 100000.

## Why It Works

1. A container must be empty, so it holds at most one box; every box has at most one container and at most one content, so the hidden boxes form disjoint chains.
2. Each chain of k boxes hides k-1 boxes, so minimizing visible boxes is exactly maximizing the number of matched container/content pairs.
3. For one container, all inner boxes up to `size/2` are interchangeable; matching the smallest available one leaves larger inners for larger containers.
4. Exchange argument: if an optimal matching pairs the current container with a larger inner, then the smaller inner is either unmatched (swap it in) or matched to a later container, which is at least as large, so both pairs can be swapped.
5. `2*inner <= outer` implies `inner < outer`, so no box is ever paired with itself.

| term | meaning |
|---|---|
| `inner` | smallest unmatched box available as content |
| `hidden` | number of matched pairs |

## Code

```cpp
    for (int outer = 0; outer < boxCount; outer++) {
      if (inner < outer && 2LL * sizes[inner] <= sizes[outer]) {
        inner++;
        hidden++;
      }
    }
```

```cpp
    for (int value = 1; value <= kMaxSize; value++) {
      for (int copy = 0; copy < counts[value]; copy++) sizes.push_back(value);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N + 100000) | O(N + 100000) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(N) |
