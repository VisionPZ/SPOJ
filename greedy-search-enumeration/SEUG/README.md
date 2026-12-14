# SEUG - Seetha's water box (SPOJ)

<https://www.spoj.com/problems/SEUG/>

## Problem

A glass box of base a × b and height h holds water up to level w. Stone i raises the water level by wi units. Taking stones one after another, the water spills once the level exceeds h; print the minimum number of stones needed.

| item | bound |
|---|---|
| cases T | up to 10 |
| a, b, h | 1 to 1000 |
| water level w | 1 to 1000 |
| stones N | 2 to 1000 |
| stone weight wi | 1 to 100 |

Sample:

```
2
5 3 10 2
6
5 8 1 4 3 2
12 6 22 8
9
2 5 4 2 3 1 2 3 1
```

Output:

```
2
4
```

## Idea

Every stone adds its whole weight to the water level, so to spill with as few stones as possible always take the heaviest remaining stone. Sort the weights in decreasing order, add them one by one and stop as soon as the level exceeds h; the number added is the answer.

## Why It Works

1. The level starts at w and rises by wi for each stone, so after k stones it is `w + sum of the k chosen weights`.
2. For a fixed count k, the k heaviest stones give the largest possible level; any other choice of k stones is no higher.
3. Hence if the k heaviest stones do not spill, no set of k stones does, and the first k that spills is the minimum.
4. Sorting once per case makes this greedy scan immediate.

| term | meaning |
|---|---|
| `level` | current water level |
| `used` | stones dropped so far |

## Code

```cpp
    std::sort(stones, stones + stoneCount, std::greater<int>());
    int level = water;
    int used = 0;
    while (used < stoneCount && level <= height) {
      level += stones[used];
      used++;
    }
    std::printf("%d\n", used);
```

```cpp
    for (int index = 0; index < stoneCount; index++) {
      if (std::scanf("%d", &stones[index]) != 1) return 0;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log N) | O(N) |
| all cases | O(T · N log N) | O(N) |

| measure | Big O |
|---|---|
| time | N log N per case |
| space | O(N) |
