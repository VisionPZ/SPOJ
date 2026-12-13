# STREET - Street (SPOJ)

<https://www.spoj.com/problems/STREET/>

## Problem

A street has n lots with height limits r[i]. Erect at most k non-overlapping apartment buildings, each covering at most t consecutive lots, so that the total usable facade is maximal. A building on lots i..j is H = min(r[i..j]) tall and contributes H × (j − i + 1).

| item | bound |
|---|---|
| n | 1 to 500 |
| k | 1 to n |
| t | 1 to n |
| r[i] | 1 to 100 |

Sample:

```
10 2 4
7
3
12
11
13
4
8
6
6
20
```

Output:

```
57
```

## Idea

Let `prev[i]` be the best facade on the first i lots using at most b−1 buildings. One more building either does not touch lot i, giving `cur[i-1]`, or ends at lot i as an interval of length `len` ≤ t, giving `prev[i-len] + min(r[i-len+1..i]) × len`. Sweeping len upward keeps the window minimum in `lowest`, so all lengths are evaluated in one pass. After k layers `prev[n]` is the answer; a layer that changes nothing leaves the rest of the layers unchanged too.

## Why It Works

1. In any solution for the first i lots, lot i is either uncovered, which is `cur[i-1]`, or covered by a last building ending exactly at i.
2. That last building occupies `[i-len+1, i]` with `1 ≤ len ≤ min(t, i)`, and the lots before it hold an optimal solution of the b−1 layer: `prev[i-len]`.
3. The running minimum over the window equals the building height H, so `prev[i-len] + lowest × len` is exactly the best facade with that last building.
4. Taking the maximum over all lengths and over leaving lot i empty covers every feasible solution, and the base row `prev = 0` is optimal with zero buildings.
5. Later layers never score below earlier ones, so once a whole layer is unchanged, no further layer can improve the answer.

| term | meaning |
|---|---|
| `prev[i]` | best facade on the first i lots with at most b−1 buildings |
| `cur[i]` | best facade on the first i lots with at most b buildings |
| `lowest` | min height of the current candidate window |

## Code

```cpp
      for (int i = 1; i <= n; i++) {
        int best = cur[i - 1];
        int lowest = 101;
        int limit = std::min(t, i);
        for (int len = 1; len <= limit; len++) {
          lowest = std::min(lowest, r[i - len]);
          int candidate = prev[i - len] + lowest * len;
          if (candidate > best) best = candidate;
        }
        cur[i] = best;
      }
```

```cpp
      bool unchanged = true;
      for (int i = 0; i <= n; i++) {
        if (cur[i] != prev[i]) unchanged = false;
        prev[i] = cur[i];
      }
      if (unchanged) break;
```

## Complexity

| phase | time | space |
|---|---|---|
| one layer | O(n × t) | O(n) |
| all k layers | O(k × n × t) | O(n) |

With n, k, t ≤ 500 the worst case is about 62.5 million inner steps, and the two rolling rows of 501 ints are the entire state.
