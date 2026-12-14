# ADAPLANT - Ada and Plants (SPOJ)

<https://www.spoj.com/problems/ADAPLANT/>

## Problem

For each test case with N plant heights and a gap K, find the largest height difference between two plants that have at most K plants between them, i.e. `|i-j| <= K+1`.

| item | bound |
|---|---|
| cases T | sum of N over all cases <= 3*10^6 |
| N | 2 <= N <= 10^5 |
| K | 0 <= K <= 10^5 |
| heights | 0 <= h_i <= 10^9 |
| source limit | 50000 bytes |

Sample:

```
3
5 0
1 2 3 5 6
4 6
1 10 2 9
10 1
1 7 8 9 19 11 21 8 11 0
```

Output:

```
2
9
13
```

## Idea

A sliding window of `K+2` consecutive plants contains exactly the pairs with at most K plants between them. The answer is the largest `max - min` over all such windows. Two monotonic deques hold the window maximum and minimum: one keeps values decreasing, the other keeps values increasing, and both drop entries that fall out of the window.

## Why It Works

1. Any pair at distance `d <= K+1` lies inside the window of `K+2` indices ending at the later index, so `max - min` of that window is at least the pair difference.
2. Conversely, the max and min of a window are themselves at distance at most `K+1`, so every window value is achieved by a legal pair.
3. Hence the maximum over windows equals the maximum over legal pairs.
4. A monotonic deque keeps its front as the window maximum (or minimum) after the pop-back step removes every dominated value, and the pop-front step removes exactly the expired indices.
5. Each index enters and leaves each deque once, so the whole scan is linear.

| term | meaning |
|---|---|
| `span` | `K+1`, the largest legal index distance |
| `high` | deque of `(height, index)` with decreasing heights |
| `low` | deque of `(height, index)` with increasing heights |

## Code

```cpp
      while (!high.empty() && high.back().first <= height) high.pop_back();
      high.push_back({height, index});
```

```cpp
      while (high.front().second < index - span) high.pop_front();
      while (low.front().second < index - span) low.pop_front();
      int difference = high.front().first - low.front().first;
      if (difference > best) best = difference;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the total number of plants |
| space | O(N) for the two deques |
