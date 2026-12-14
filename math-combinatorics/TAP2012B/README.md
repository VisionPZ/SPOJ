# TAP2012B - The ball (SPOJ)

<https://www.spoj.com/problems/TAP2012B/>

## Problem

Three kingdoms send `a >= b >= c >= 0` noblemen. Every pair from different kingdoms dances exactly once, so the ball has `a*b + a*c + b*c` dances. For each `N` (1 <= N <= 10^4) count the triples `(a, b, c)` with `a >= b >= c` and `a*b + a*c + b*c = N`, until a line with `-1`.

| item | bound |
|---|---|
| N | 1 to 10000 |
| test cases | terminated by -1 |

Sample:

```
20
1
9747
-1
```

Output:

```
5
1
57
```

## Idea

Precompute the answer for every `N` up to 10000 once, then answer each query by a table lookup.

A valid triple has `a >= b >= c`, so `N = a*b + a*c + b*c >= b*b` and therefore `b <= sqrt(N) <= 100`. Enumerate `b` from 0 to 100, `c` from 0 to `b`, and `a` from `b` upward while `a*(b+c) + b*c <= 10000`, incrementing the counter of that value. Each triple `(a, b, c)` is visited exactly once and adds one to `ways[a*b + a*c + b*c]`.

## Why It Works

1. Every legal triple satisfies `b*b <= a*b <= a*b + a*c + b*c = N`, so `b` never exceeds `sqrt(10000)`.
2. `c <= b` and `a >= b` are exactly the loop bounds, so no legal triple is skipped.
3. The loops fix `b` and `c` and increase `a`; distinct triples are visited once each because `(a, b, c)` determines its iteration.
4. A triple is counted for the sum `ab + ac + bc` it produces, so `ways[N]` ends as the number of legal triples for `N`.

| term | meaning |
|---|---|
| `ways[n]` | number of triples `a >= b >= c` with `ab + ac + bc = n` |
| `b`, `c` | the two smaller kingdom counts |

## Code

```cpp
  for (int b = 0; b * b <= limit; b++) {
    for (int c = 0; c <= b; c++) {
      if (b + c == 0) continue;
      for (int a = b; a * (b + c) + b * c <= limit; a++) {
        ways[a * (b + c) + b * c]++;
      }
    }
  }
```

```cpp
  while (std::scanf("%d", &n) == 1 && n != -1) {
    if (n >= 0 && n <= limit) std::printf("%d\n", ways[n]);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(L * sqrt(L)) | O(L) |
| one query | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(L * sqrt(L) + Q) |
| space | O(L) |

`L = 10000` is the largest N and `Q` is the number of queries.
