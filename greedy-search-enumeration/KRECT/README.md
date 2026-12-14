# KRECT - K-rectangle (SPOJ)

<https://www.spoj.com/problems/KRECT/>

## Problem

Given an M×N board of letters ('A'..'Z'), count the axis-parallel rectangles that contain exactly K different letters.

| item | bound |
|---|---|
| M, N | 1 to 100 |
| K | 1 to 26 |
| letters | 'A' to 'Z' |

Sample:

```
4 3 3
CED
CEB
CBC
DDA
```

Output:

```
12
```

## Idea

Fix the top and bottom rows of a rectangle. For every column, build a 26-bit mask of the letters that appear in that column between the two rows. A rectangle spanning columns `[left, right]` then contains exactly the letters in the OR of those column masks, so its number of distinct letters is the popcount of that OR.

Counting subarrays whose OR has exactly K bits is done as `atMost(K) - atMost(K-1)`. For a fixed limit, `atMost` is a two-pointer scan: extend `right`, then move `left` while the window OR has more than `limit` bits, adding `right - left + 1` windows.

## Why It Works

1. Every rectangle is uniquely identified by its row pair and its column interval, so summing over all row pairs and all column intervals counts each rectangle once.
2. The mask of a column holds exactly the letters inside that column between the chosen rows, and the OR over a column interval holds exactly the letters inside the rectangle.
3. The popcount of that OR is the number of different letters, so it equals K exactly for K-rectangles.
4. For a fixed `right`, the distinct count of `[left, right]` never increases as `left` moves right, so the two-pointer window finds the smallest valid `left` and counts all windows with at most `limit` letters.
5. Subtracting the count for `K-1` leaves precisely the windows with K letters.

| term | meaning |
|---|---|
| `mask[c]` | letters in column c between the current rows |
| `distinct` | popcount of the window OR |
| `total` | number of windows with at most `limit` letters |

## Code

```cpp
  for (int top = 0; top < rows; top++) {
    int mask[100] = {0};
    for (int bottom = top; bottom < rows; bottom++) {
      for (int c = 0; c < cols; c++) mask[c] |= 1 << cell[bottom][c];
      answer += countAtMost(mask, cols, k) - countAtMost(mask, cols, k - 1);
    }
  }
```

```cpp
    while (distinct > limit) {
      int remove = mask[left];
      while (remove) {
        int bit = remove & -remove;
        int index = __builtin_ctz(static_cast<unsigned>(bit));
        counts[index]--;
        if (counts[index] == 0) distinct--;
        remove ^= bit;
      }
      left++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one row pair | O(N · 26) | O(N + 26) |
| all row pairs | O(M² · N · 26) | O(M · N) |

| measure | Big O |
|---|---|
| time | O(M² · N · 26) |
| space | O(M · N) |
