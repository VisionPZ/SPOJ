# ADARAIN - Ada and Rain (SPOJ)

<https://www.spoj.com/problems/ADARAIN/>

## Problem

Ada records N rain segments [L, R] over a furrow of W plants, then asks M point queries: how many rains fell on plant a?

| item | bound |
|---|---|
| N rains | up to 100000 |
| M queries | up to 100000 |
| W furrow length | up to 1000000 |
| L, R | 0 <= L <= R < W |
| queried plant | 0 <= a < W |

Sample:

```
6 7 10
0 9
3 5
4 6
4 8
1 8
5 5
1
5
9
4
9
6
7
```

Output:

```
2
6
1
5
1
4
3
```

## Idea

Keep one difference array over the furrow: a rain on [L, R] adds 1 at L and subtracts 1 at R+1. A single prefix sum turns the difference array into the number of rains covering every plant, and each query is one lookup.

## Why It Works

1. For a plant a, the prefix sum up to a counts the segments with L <= a minus those with R+1 <= a, which is exactly the segments with L <= a <= R.
2. Every rain touches only two cells, so all N rains cost O(N) updates.
3. The prefix sweep visits each furrow position once, and queries only read the finished array.
4. Counts are exact integers bounded by N <= 100000, so no rounding or overflow occurs.

| term | meaning |
|---|---|
| `difference` | coverage change array of size W+1 |
| `left`, `right` | segment endpoints of one rain |

## Code

```cpp
        ++difference[left];
        --difference[right + 1];
```

```cpp
    for (int index = 1; index < width; ++index) {
        difference[index] += difference[index - 1];
    }
```

```cpp
        printf("%d\n", difference[plant]);
```

## Complexity

| phase | time | space |
|---|---|---|
| rains | O(N) | O(W) |
| prefix sweep | O(W) | O(W) |
| queries | O(M) | O(1) |

| measure | Big O |
|---|---|
| time | O(N + W + M) |
| space | O(W) |
