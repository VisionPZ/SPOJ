# PRATA - Roti Prata (SPOJ)

<https://www.spoj.com/problems/PRATA/>

## Problem

P pratas (P <= 1000) must be cooked by L cooks (L <= 50); a cook of rank R
spends R minutes on the first prata, 2R on the second, 3R on the third, and so
on. Find the minimum time that finishes the order.

| item | bound |
|---|---|
| pratas P | up to 1000 |
| cooks L | up to 50 |
| rank R | 1 to 8 |

Sample:

```
3
10
4 1 2 3 4
8
1 1
8
8 1 1 1 1 1 1 1 1
```

Output:

```
12
36
1
```

## Idea

For a fixed time T, a cook of rank R finishes the largest k with
R*k*(k+1)/2 <= T, so the number of pratas finished in T is the sum of those k
over all cooks. That count is monotone in T, so binary search the smallest T
whose count reaches P.

## Why It Works

1. A cook's k-th prata ends at R*(1+2+...+k) = R*k*(k+1)/2 minutes, so the
   count per cook is a nondecreasing step function of T.
2. The sum of nondecreasing functions is nondecreasing, so feasibility is a
   single threshold and binary search finds it.
3. The upper bound is `minRank * P*(P+1)/2`, the time one fastest cook needs for
   all P pratas, so the answer is always inside the search range.
4. For a given T, doing as many pratas as possible per cook is optimal because
   cooks do not interact.

| term | meaning |
|---|---|
| `minutes` | candidate time in the outer binary search |
| `middle` | prata count of one cook in the inner binary search |

## Code

```cpp
    long long low = 0;
    long long high = 2000;
    while (low < high) {
      long long middle = (low + high + 1) / 2;
      if (rank * middle * (middle + 1) / 2 <= minutes) {
        low = middle;
      } else {
        high = middle - 1;
      }
    }
    total += low;
```

```cpp
    while (low < high) {
      long long middle = (low + high) / 2;
      if (prataCountIn(middle, cookCount) >= prataCount) {
        high = middle;
      } else {
        low = middle + 1;
      }
    }
    std::printf("%lld\n", low);
```

## Complexity

| phase | time | space |
|---|---|---|
| one feasibility check | O(L log P) | O(1) |
| one test case | O(L log P log(R P^2)) | O(L) |

| measure | Big O |
|---|---|
| time | O(L log P log(R P^2)) per case |
| space | O(L) |
