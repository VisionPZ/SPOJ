# LAGRANGE - Lagrange's Four-Square Theorem (SPOJ)

<https://www.spoj.com/problems/LAGRANGE/>

## Problem

For each positive integer n < 2^15 (at most 255 lines, terminated by a line with 0), count the representations of n as a sum of at most four positive squares, where the order of the squares does not matter.

| item | bound |
|---|---|
| lines | up to 255 numbers, then 0 |
| n | 1 to 32767 |
| terms per representation | 1 to 4 positive squares |

Sample:

```
1
25
2003
211
20007
0
```

Output:

```
1
3
48
7
738
```

## Idea

Every representation is a multiset of at most four positive squares. Precompute a table over 0 < n < 2^15 once: enumerate all non-decreasing tuples `a <= b <= c <= d` with `a*a + b*b + c*c + d*d < 2^15` and increment the table at each sum. Each query is then a single table lookup.

## Why It Works

1. Sorting the squares of any representation gives a non-decreasing tuple, so each multiset has exactly one sorted form.
2. The four nested loops start every inner index at the previous one, so they visit exactly the non-decreasing tuples and never the same multiset twice.
3. A tuple is visited only while its partial sum is below 2^15, so every increment lands inside the table.
4. The table therefore counts, for each n, exactly the multisets of 1 to 4 positive squares summing to n, which is the requested answer.

| term | meaning |
|---|---|
| `counts[n]` | number of representations of n |
| `sumC` | `a*a + b*b + c*c` |

## Code

```cpp
        for (int d = c; sumC + d * d < limit; d++) {
          counts[sumC + d * d]++;
        }
```

```cpp
  int n;
  while (std::scanf("%d", &n) == 1 && n > 0) {
    std::printf("%d\n", counts[n]);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(L^2) tuples, L = 2^15 | O(L) |
| one query | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(L^2 + T), T = input lines |
| space | O(L) |
