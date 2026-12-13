# MCUR98 - Self Numbers (SPOJ)

<https://www.spoj.com/problems/MCUR98/>

## Problem

For every positive integer n, d(n) = n + sum of the digits of n. A number with
no generator n such that d(n) equals it is a self number. Print all positive
self numbers below 1000000 in increasing order, one per line.

There is no input. The output is fixed: 97785 lines, from 1 up to 999989.

| item | value |
|---|---|
| limit | 1000000 (excluded) |
| self numbers below 100 | 13: 1, 3, 5, 7, 9, 20, 31, 42, 53, 64, 75, 86, 97 |
| lines printed | 97785 |
| time limit | 400 ms |
| source limit | 900 bytes |

## Idea

Mark every generated value on a one-million-slot table, then read the missing
values off the table.

One pass over n from 1 to 999999 computes d(n) with a digit loop and sets
`generated[d(n)]` when d(n) is below 1000000. A second pass prints every index
that is still unmarked. No input is parsed, because the statement defines none.

## Why It Works

1. d(n) > n for every n ≥ 1, so a generator of a value below 1000000 is itself
   below 1000000. The single pass over that range finds every mark.
2. An index is marked exactly when some n maps to it, so an unmarked index has
   no generator and is a self number.
3. The second pass visits indices in increasing order, which is the required
   output order.
4. The digit loop divides by 10 until zero, so it adds every decimal digit of n
   exactly once.

## Code

```cpp
  static bool generated[1000000];
  std::memset(generated, 0, sizeof generated);
```

```cpp
  for (int n = 1; n < 1000000; ++n) {
    int next = n;
    for (int digits = n; digits > 0; digits /= 10) next += digits % 10;
    if (next < 1000000) generated[next] = true;
  }
```

```cpp
  for (int n = 1; n < 1000000; ++n)
    if (!generated[n]) std::printf("%d\n", n);
```

## Complexity

| phase | time | space |
|---|---|---|
| marking | O(L log L) digit steps | O(L) bytes |
| printing | O(L) | O(L) bytes |

L = 1000000. Every n below L has at most six digits, so marking performs about
6·10^6 digit additions, and the table holds one byte per value below L.
