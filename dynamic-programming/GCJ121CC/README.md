# GCJ121CC - Box Factory (SPOJ)

<https://www.spoj.com/problems/GCJ121CC/>

## Problem

A factory has two assembly lines. The first produces runs of `a_i` boxes of type `A_i`, and the second produces runs of `b_j` toys of type `B_j`. You pick one box from the front of the first line and one toy from the front of the second line. You may throw away the box, throw away the toy, or pair them if their types match. Find the maximum number of boxed toys for each test case.

| item | bound |
| --- | --- |
| test cases T | 1 to 100 |
| run counts N, M | 1 to 100 |
| run lengths a_i, b_j | 1 to 10^16 |
| item types A_i, B_j | 1 to 100 |
| judge limit | 1s-2s, 1536 MB, 50000 B source |

Sample:

```text
4
3 3
10 1 20 2 25 3
10 2 30 3 20 1
3 5
10 1 6 2 10 1
5 1 3 2 10 1 3 2 5 1
3 5
10 1 6 2 10 1
5 1 6 2 10 1 6 2 5 1
1 1
5000000 10
5000000 100
```

Output:

```text
Case #1: 35
Case #2: 20
Case #3: 21
Case #4: 0
```

## Idea

Merge consecutive runs of the same type on each line, then compute `dp[i][j]`: the best number of matches from box runs `i..n-1` and toy runs `j..m-1`.

When `ta[i] != tb[j]`, we must skip either run `i` or run `j`. When `ta[i] == tb[j] = t`, a single maximal block of type `t` matches can span multiple runs of type `t` from both lines (discarding any intervening runs of other types). Walk forward through the type-`t` runs in both lines with two pointers and update `dp[i][j]` with `min(sa, sb) + dp[posA + 1][posB + 1]`.

## Why It Works

1. Partition any optimal matching into maximal contiguous segments where every pair has the same type. Adjacent segments have different types, so they cannot share a box run or a toy run.
2. Within a segment of type `t` spanning box runs `u_0..u_x` and toy runs `v_0..v_y`, the maximum matches are `min(sum_A, sum_B)`, and the remaining suffix starts at `(u_x + 1, v_y + 1)`.
3. If `prefix_A[x - 1] >= prefix_B[y]`, dropping `u_x` keeps the same match count while moving to a strictly smaller next index, which cannot hurt `dp`. The symmetric case holds for `v_y`. Therefore only pairs visited by advancing the smaller side can be optimal.
4. When `sa == sb`, continuing the same type-`t` segment is already covered by `dp[posA[x] + 1][posB[y] + 1]`, so the loop stops immediately.
5. Total boxes and toys are at most `100 * 10^16 = 10^18`, which fits safely in signed 64-bit integers.

## Code

```cpp
      if (tb[j] == t) {
        int xa = ia;
        int xb = occB[j];
        i64 baseB = pb[xb];
        while (xa < na && xb < nb) {
          i64 sa = pa[xa + 1] - baseA;
          i64 sb = pb[xb + 1] - baseB;
          i64 take = (sa < sb) ? sa : sb;
          i64 cand = take + dp[psa[xa] + 1][psb[xb] + 1];
          if (cand > best) best = cand;
          if (sa < sb) {
            ++xa;
          } else if (sb < sa) {
            ++xb;
          } else {
            break;
          }
        }
      }
```

## Complexity

| measure | bound |
| --- | --- |
| time per case | O(N M (N + M)) worst case, tighter with type indexing and early break |
| space | O(N M + MAX_T * (N + M)) static arrays |
