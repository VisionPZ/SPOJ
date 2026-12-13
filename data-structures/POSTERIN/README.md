# POSTERIN - Posters (SPOJ)

<https://www.spoj.com/problems/POSTERIN/>

## Problem

N buildings stand side by side, each with width D and height W. Cover the whole north face (a histogram) with axis-aligned rectangular posters that may touch but never overlap and never stick out. Minimize the number of posters.

| item | bound |
|---|---|
| N | 1 to 250000 |
| D, W | 1 to 10^9 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
5
1 2
1 3
2 2
2 5
1 4
```

Output:

```
4
```

## Idea

Only heights matter: a poster is a horizontal span at one height, so widths never change the count. Keep a stack of the heights of posters that are still open, strictly increasing. For each building height H:

1. pop every open poster taller than H, it cannot continue;
2. if the top is lower than H, the bottom cell of this building at height H is uncovered, so open a new poster and count it.

The answer is the number of posters opened.

## Why It Works

1. In any tiling, the cells at one height form horizontal runs; a single poster can cover exactly one run, and merging adjacent equal-height runs never hurts.
2. The stack holds the heights of the open posters at the current column, strictly increasing from bottom to top; an open poster of height h covers all cells up to h in that column.
3. A building of height H taller than every remaining open poster needs a new poster at height H, because no open poster reaches its top cell; this push is unavoidable.
4. A building of height H at most equal to some open poster is covered by it after the taller posters are popped, so no push is needed and none is possible.
5. Each pop only closes posters that cannot extend past this column, so the greedy sequence is exactly the set of poster starts of a valid tiling, and every start was forced: the count is both achievable and a lower bound.

## Code

```cpp
  static int heightStack[250002];
  int top = 0;
  heightStack[0] = 0;
```

```cpp
    while (top > 0 && heightStack[top] > height) top--;
    if (heightStack[top] < height) {
      heightStack[++top] = height;
      posterCount++;
    }
```

Every `scanf` return value is checked, and the width is consumed but unused.

## Complexity

| phase | time | space |
|---|---|---|
| one building | amortized O(1) | O(1) |
| whole input | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in N |
| space | O(N) for the stack |
