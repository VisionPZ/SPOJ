# CODFURY - Megatron and his rage (SPOJ)

<https://www.spoj.com/problems/CODFURY/>

## Problem

Megatron marches along P planets in fixed order, from any planet, never skipping one. He can fight at most M Autobots in total. Destroy as many planets as possible; among all ways with that many planets, fight the fewest Autobots. Print the Autobots fought and the planets destroyed.

| item | bound |
|---|---|
| cases T | up to 20 |
| planets P | up to 50000 |
| Autobots per planet | 0 to 1000 |
| budget M | up to 1000000 |

Sample:

```
1
4 50
20 5 23 45
```

Output:

```
48 3
```

## Idea

A destruction run is a contiguous window. With non-negative Autobot counts the window sum only grows when the right end moves and only shrinks when the left end moves, so two pointers sweep every maximal window in linear time. Prefix sums give each window sum in O(1). Track the longest window and, on a length tie, the smaller sum.

## Why It Works

1. All counts are non-negative, so for a fixed left end the window sum is non-decreasing in the right end: the largest valid right end is found by one monotone pointer.
2. As the left end advances that right end never moves back, so the sweep is O(P).
3. Every window of the maximum length is maximal on both ends, hence it is visited when its left end is processed, and the minimum-sum tie-break sees it.
4. A planet over budget alone yields an empty window, and the answer stays `0 0`.

| term | meaning |
|---|---|
| `prefix[i]` | Autobots on planets before i |
| `limit` | M, the total Autobots Megatron can fight |
| `bestLength` | maximum planets destroyed |
| `bestSum` | fewest Autobots for that planet count |

## Code

```cpp
long long caseCount;
if (!readInteger(caseCount)) return 0;
while (caseCount-- > 0) {
  long long planetCount;
  long long limit;
  if (!readInteger(planetCount) || !readInteger(limit)) return 0;
```

```cpp
  for (int left = 0; left < planetCount; left++) {
    if (right < left) right = left;
    while (right < planetCount && prefix[right + 1] - prefix[left] <= limit) right++;
    int length = right - left;
    long long sum = prefix[right] - prefix[left];
    if (length > bestLength || (length == bestLength && length > 0 && sum < bestSum)) {
      bestLength = length;
      bestSum = sum;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(P) | O(P) |

| measure | Big O |
|---|---|
| time | linear in the planets |
| space | one prefix array |
