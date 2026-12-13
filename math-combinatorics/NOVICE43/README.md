## Problem

SPOJ NOVICE43: for each N (1 ≤ N ≤ 11) count the words of length N over the
alphabet such that whenever a letter appears, every smaller letter has already
appeared at least once. The statement's hint names Bell numbers.

## Idea

The rule fixes the order in which letters are first used: the first letter must
be `a`, the next new letter must be `b`, then `c`, and so on. So a valid word is
exactly a labelling of the N positions where positions carrying the same letter
form a block, and blocks are named `a`, `b`, `c`, ... in order of their smallest
position. That is a bijection with set partitions of N elements, hence the answer
is the Bell number B(N).

The Bell numbers come from Stirling numbers of the second kind,
S(n,k) = S(n-1,k-1) + k·S(n-1,k), with B(n) = Σ S(n,k).

## Why It Works

- The first letter has no smaller letter, so it can only be `a`.
- A new letter can only be the smallest one not yet used, so first occurrences
  are exactly `a`, `b`, `c`, ... in order.
- Grouping positions by letter gives blocks ordered by first occurrence, which
  is the same as ordering by smallest position; every set partition maps back
  to one valid word by naming blocks in that order.
- The Stirling table is built once for all queries, so each test case is a
  table lookup.

## Code

```cpp
    unsigned long long stir[max_n + 1][max_n + 1] = {};
    stir[0][0] = 1;
    for (int n = 1; n <= max_n; ++n) {
        for (int k = 1; k <= n; ++k) {
            stir[n][k] = stir[n - 1][k - 1] +
                         static_cast<unsigned long long>(k) * stir[n - 1][k];
        }
    }
```

```cpp
        if (n < 0 || n > max_n) {
            printf("0\n");
        } else {
            printf("%llu\n", bell[n]);
        }
```

## Complexity

Precomputation is O(M²) time and O(M²) memory with M = 25, and every test case
is answered in O(1).
