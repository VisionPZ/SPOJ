# NPC2014F — Field (SPOJ)

<https://www.spoj.com/problems/NPC2014F/>

## Problem

Given a string of N lowercase letters and K demands, each demand being a count Xi of a letter Yi, find the length of the shortest contiguous block that contains at least Xi copies of Yi for every demand. Output "Andy rapopo" when no block satisfies all demands.

| item | bound |
|---|---|
| N | 1 to 100000 |
| K | 1 to 26 |
| Xi | 1 to 100000 |
| Yi | 'a' to 'z', each letter at most once |
| judge limit | 0.1 s, 1536 MB, 50000 B source |

Sample:

```
5
aabac
3
1 a
1 b
1 c
```

Output:

```
3
```

Second sample with the same field and demands `1 a`, `1 b`, `2 c` prints `Andy rapopo`, since the field holds a single `c`.

## Idea

Keep a window `[left, right]` and the per-letter counts inside it. `need[26]` stores the demanded amount per letter and `unsatisfied` counts how many demanded letters are still short. Extend `right` by one letter; when a letter reaches its demand, `unsatisfied` drops. While `unsatisfied` is zero the window is valid, so record its length and move `left` forward, re-raising `unsatisfied` when a letter falls below its demand.

## Why It Works

1. For a fixed `left`, extending `right` only adds letters, so satisfaction is monotone: once all demands hold, every longer window also holds.
2. Therefore the shortest valid window ending at `right` is the one reached by shrinking `left` as far as possible while still valid, and the loop examines exactly that window.
3. `left` and `right` each move forward at most N times, so all candidate windows are covered once.
4. A demand larger than the total count of its letter is never reached, `unsatisfied` never returns to zero, and `best` stays `n + 1`, which prints "Andy rapopo".

| term | meaning |
|---|---|
| `need[slot]` | demanded amount for a letter |
| `count[slot]` | amount of that letter inside the window |
| `unsatisfied` | demanded letters still below their amount |
| `best` | shortest valid block so far, `n + 1` if none |

## Code

```cpp
    int slot = field[right] - 'a';
    count[slot]++;
    if (need[slot] > 0 && count[slot] == need[slot]) unsatisfied--;
```

```cpp
    while (unsatisfied == 0) {
      int length = right - left + 1;
      if (length < best) best = length;
      int out = field[left] - 'a';
      count[out]--;
      if (need[out] > 0 && count[out] == need[out] - 1) unsatisfied++;
      left++;
    }
```

```cpp
  if (best > n) {
    std::printf("Andy rapopo\n");
  } else {
    std::printf("%d\n", best);
  }
```

## Complexity

| measure | Big O |
|---|---|
| time | O(N + K) |
| space | O(N) for the string, O(1) for 26 counters |
