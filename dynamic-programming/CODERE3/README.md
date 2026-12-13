# CODERE3 - Bitonic Subsequence (SPOJ)

<https://www.spoj.com/problems/CODERE3/>

## Problem

T test cases, each with N buildings of heights A1..AN in a line. Print the maximum length of a subsequence of buildings that is strictly increasing in height and then strictly decreasing.

| symbol | bound |
|---|---|
| T | up to 100 |
| N | up to 1000 |
| Ai | 1 to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
10
1 3 5 6 4 8 4 3 2 1
6
8 6 3 4 2 1
```

Output:

```
9
5
```

## Idea

For every position compute `rising[index]`, the longest strictly increasing subsequence ending there from the left, and `falling[index]`, the longest strictly decreasing subsequence starting there from the right (the increasing DP on the reversed array). A bitonic subsequence peaks at exactly one index, so the answer is the best of `rising[index] + falling[index] - 1`.

## Why It Works

1. Every bitonic subsequence has a peak: its last increasing element and first decreasing element.
2. Its increasing part is a strictly increasing subsequence ending at the peak, so it is at most `rising[peak]`.
3. Its decreasing part is a strictly decreasing subsequence starting at the peak, so it is at most `falling[peak]`.
4. Both longest parts can be combined at the same peak, and they share it, hence the `- 1`.
5. Taking the maximum over all peaks covers a purely increasing sequence (peak at the end) and a purely decreasing one (peak at the start).

| term | meaning |
|---|---|
| `rising[index]` | longest strictly increasing subsequence ending at index |
| `falling[index]` | longest strictly decreasing subsequence starting at index |

## Code

Forward pass over every earlier element:

```cpp
    for (int index = 0; index < count; index++) {
      rising[index] = 1;
      for (int earlier = 0; earlier < index; earlier++) {
        if (heights[earlier] < heights[index]) {
          rising[index] = std::max(rising[index], rising[earlier] + 1);
        }
      }
    }
```

Backward pass for the decreasing side:

```cpp
    for (int index = count - 1; index >= 0; index--) {
      falling[index] = 1;
      for (int later = count - 1; later > index; later--) {
        if (heights[later] < heights[index]) {
          falling[index] = std::max(falling[index], falling[later] + 1);
        }
      }
    }
```

Combine both at each peak:

```cpp
    int best = 0;
    for (int index = 0; index < count; index++) {
      best = std::max(best, rising[index] + falling[index] - 1);
    }
```

## Complexity

| measure | value |
|---|---|
| time per test case | O(N^2) |
| time overall | O(T N^2) |
| space | O(N) |
