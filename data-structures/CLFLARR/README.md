# CLFLARR - Array (SPOJ)

<https://www.spoj.com/problems/CLFLARR/>

## Problem

An array of `n` cells starts at color 0. Each of `q` queries paints the range `[l, r]` with color `c`, overriding earlier colors. Print the final color of every cell.

Input: `n q`, then `q` lines with `l r c`.

| item | bound |
|---|---|
| cells `n` | 1 to 200000 |
| queries `q` | 1 to 200000 |
| color `c` | 1 to 1000000000 |
| time limit | 2 s |
| memory limit | 1536 MB |

Sample:

```
4 3
1 3 2
2 4 6
2 3 7
```

Output:

```
2
7
7
6
```

## Idea

Read the queries first and replay them backwards. The last paint of a cell is the color it keeps, so once a cell is painted in reverse it never needs attention again. A union-find "next unpainted" pointer jumps over painted cells.

That is O((n + q) alpha(n)). Repainting forward would be O(n q) in the worst case.

## Why It Works

1. Reversed order, the first query touching a cell is the last one that painted it, so its color is final.
2. After a cell is painted in reverse, pointing it at the next cell removes it from future work.
3. Each cell is painted at most once, so the total inner work is O(n alpha(n)).
4. Cells never touched keep color 0.

| term | meaning |
|---|---|
| `nextUnpainted[i]` | smallest unpainted cell at or after `i` |
| `find(i)` | root of that pointer chain |
| `finalColor[i]` | answer for cell `i` |

Example: reverse `[2,3,7]` paints cells 2 and 3 with 7; then `[2,4,6]` paints only 4 with 6; then `[1,3,2]` paints only 1 with 2.

## Code

The reverse paint with skipping:

```cpp
    int position = find(queryLeft[index]);
    while (position <= queryRight[index]) {
      finalColor[position] = queryColor[index];
      nextUnpainted[position] = find(position + 1);
      position = find(position);
    }
```

Path compression in `find`:

```cpp
int find(int node) {
  int root = node;
  while (nextUnpainted[root] != root) root = nextUnpainted[root];
```

## Complexity

| phase | time | space |
|---|---|---|
| reading | O(q) | O(q) |
| replay | O((n + q) alpha(n)) | O(n) |
| output | O(n) | O(1) |

Big O: time O((n + q) alpha(n)), space O(n + q).
