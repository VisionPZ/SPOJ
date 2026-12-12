# NFURY - Nuclear Fusion (SPOJ)

<https://www.spoj.com/problems/NFURY/>

## Problem

Buy exactly A square units of land as square pieces with integral sides, minimizing the number of pieces: the minimum count of perfect squares summing to A, answered for T test cases.

| item | bound |
|---|---|
| cases T | 10 to 100000 |
| area A | 1 to 1000 |

Sample:

```
4
1
2
3
10
```

Output:

```
1
2
3
2
```

## Idea

Precompute `pieces[a]`, the minimum number of squares summing to `a`, with a table over every area up to the largest queried value: each area tries every square `side*side` and keeps the best `pieces[a - side*side] + 1`. Answers are then one lookup per test case.

## Why It Works

1. Every purchase is a set of squares, so an optimum for `a` ends with one square `side*side` plus an optimum for `a - side*side`.
2. Trying every `side` with `side*side <= a` covers all last squares, so the recurrence cannot miss an optimum.
3. Areas are processed in increasing order, so `pieces[a - side*side]` is final before it is read.
4. `pieces[0] = 0` is the empty purchase, which anchors the recurrence.

| term | meaning |
|---|---|
| `pieces[a]` | minimum squares summing to `a` |
| `side` | side of the last square bought |

## Code

```cpp
  for (int area = 1; area <= largest; area++) {
    pieces[area] = area;
    for (int side = 1; side * side <= area; side++) {
      pieces[area] = std::min(pieces[area], pieces[area - side * side] + 1);
    }
  }
```

```cpp
  for (int area : areas) std::printf("%d\n", pieces[area]);
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(largest * sqrt(largest)) | O(largest) |
| all test cases | O(T) | O(T) |

| measure | Big O |
|---|---|
| time | O(max A * sqrt(max A) + T) |
| space | O(max A + T) |
