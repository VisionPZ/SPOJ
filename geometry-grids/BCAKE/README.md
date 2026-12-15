# BCAKE — Chocolate Cake (SPOJ)

<https://www.spoj.com/problems/BCAKE/>

## Problem

The cake is an H by W grid where `C` marks a chocochip and `.` a plain cell. Seraph only eats a rectangular piece holding exactly K chocochips, so Kasumi must find the minimum area of such a rectangle, or `-1` when none exists. The samples fix the exact-K reading: with five chips and K = 4 the answer is 6, the 2 by 3 rectangle that holds exactly four chips, not the single plain cell an at-most-K reading would allow.

Input is T cases, each a line `H W K` followed by H grid rows. Output one integer per case.

| item | bound |
|---|---|
| height H | 1 to 30 |
| width W | 1 to 30 |
| chips K | 0 to 900 |
| judge limit | 0.1 s to 1 s, 1536 MB, 50000 B source |

Sample:

```
1
5 6 4
......
.C....
..CC..
...CC.
......
```

Output:

```
6
```

## Idea

Fix the top and bottom rows of the candidate rectangle. Inside that band each column holds a known number of chips, and a rectangle spanning columns `[l, r]` contains exactly K chips when the band's column counts sum to K over `[l, r]`. So for every band a two-pointer window over the non-negative column counts finds the shortest column interval whose sum is exactly K, and the band height times that width is a candidate area. The smallest candidate over all bands is the answer.

## Why It Works

1. Every rectangle is exactly one row band plus one column interval, and every band and interval is enumerated, so no rectangle is missed.
2. Column counts are non-negative, so as `right` advances the window sum only grows and as `left` advances it only shrinks; while the sum exceeds K, dropping from the left is the only move that can restore K.
3. When the window sum equals K, any zero at its left edge can be dropped without changing the sum, so the shrunk window is the shortest one ending at `right` for that band.
4. A band of height h and width w has area h times w, and taking the minimum over all bands and windows gives the globally minimal area.
5. If no window ever reaches K, no rectangle holds exactly K chips, which is the `-1` case.

| term | meaning |
|---|---|
| `column[c]` | chips in column c between the current top and bottom rows |
| `sum` | chips in the current column window |
| `left`, `right` | window edges |
| `best` | smallest area seen so far |

## Code

**Band accumulation.** Extending the bottom row updates the column chip counts in place.

```cpp
    for (int top = 0; top < height; top++) {
      int column[30] = {0};
      for (int bottom = top; bottom < height; bottom++) {
        for (int col = 0; col < width; col++) {
          if (grid[bottom][col] == 'C') column[col]++;
        }
```

**Shortest window with exactly K chips.** The two-pointer scan keeps the sum at most K, then trims leading zeros before measuring.

```cpp
        int left = 0;
        int sum = 0;
        for (int right = 0; right < width; right++) {
          sum += column[right];
          while (sum > limit && left <= right) {
            sum -= column[left];
            left++;
          }
          if (sum == limit && left <= right) {
            int start = left;
            while (start < right && column[start] == 0) start++;
            int area = (bottom - top + 1) * (right - start + 1);
            if (area < best) best = area;
          }
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(H^2 W) | O(HW) |
| all T cases | O(T H^2 W) | O(HW) |

| measure | Big O |
|---|---|
| time | O(T H^2 W) |
| space | O(HW) |

With H and W at most 30 a case costs at most 13500 window steps, so even thousands of maximum-size cases stay far below the time limit.
