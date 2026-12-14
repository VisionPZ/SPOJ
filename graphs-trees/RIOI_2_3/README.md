# RIOI_2_3 - Path of the righteous man (SPOJ)

<https://www.spoj.com/problems/RIOI_2_3/>

## Problem

An N×N grid holds a boss number in every cell. Brett walks from (sx, sy) to (ex, ey) moving up, down, left or right. Entering a cell of a boss he has not met yet costs one apology, and after that every cell of the same boss is free. Minimise the number of apologies.

| item | bound |
|---|---|
| N | up to 50 |
| boss numbers | 0 to 9 |
| test cases t | not stated in the statement |
| time limit | 1 s |

Sample:

```
3
5
0 1 0 2 3
0 2 0 3 1
0 5 0 0 0
0 5 7 8 0
0 0 0 0 0
0 0
0 4
...
```

Output:

```
3
1
2
```

## Idea

There are only ten bosses, so the set of bosses already met is a 10-bit mask. A path's apology count is exactly the number of bits in its mask, which is why the start cell counts: Brett stands on it and apologises to its boss immediately.

Instead of searching over (cell, mask) pairs, enumerate masks by increasing popcount and ask a cheaper question: with only the bosses of this mask allowed, is (ex, ey) reachable from (sx, sy)? The first mask that connects the two cells gives the answer, and it always contains the bosses of both endpoints. Connectivity is monotone in the mask, so the first hit is optimal.

## Why It Works

1. Every path has a mask equal to the set of bosses on it, and its cost is the popcount of that mask.
2. If a mask connects start and end, some path uses only bosses of that mask, so its cost is at most the popcount.
3. If a path of cost k exists, the mask of its bosses has popcount k and connects the endpoints, so no smaller connecting mask can be missed.
4. Masks are tested in increasing popcount, hence the first connecting mask has exactly the optimal popcount.
5. The endpoint bosses must be in any connecting mask, so fixing those two bits removes only impossible masks.
6. Reachability is a plain flood fill over the at most 2500 cells, with a timestamp instead of clearing a visited array.

| term | meaning |
|---|---|
| `mask` | set of bosses allowed on the path |
| `fixed` | mask bits of the start and end bosses |
| `popcount` | number of apologies of the mask |

## Code

```cpp
    int fixed = (1 << label[start]) | (1 << label[finish]);
```

```cpp
      for (int mask = fixed; mask < 1024; mask = (mask + 1) | fixed) {
```

```cpp
        while (head < tail && !reached) {
          int cell = queue[head++];
          int count = degree[cell];
          for (int index = 0; index < count; index++) {
            int next = adjacency[cell][index];
            if (seen[next] == mark) continue;
            if (((mask >> label[next]) & 1) == 0) continue;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(2^10 · N²) | O(N²) |
| whole input | O(t · 2^10 · N²) | O(N²) |

| measure | Big O |
|---|---|
| time | at most 256 flood fills of 2500 cells per case |
| space | the grid, its adjacency and one queue |
