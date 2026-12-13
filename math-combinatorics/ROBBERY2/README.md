# ROBBERY2 - Robbery 2 (SPOJ)

<https://www.spoj.com/problems/ROBBERY2/>

## Problem

k bandits split n gold coins in escalating round-robin turns: the most
respected takes 1 coin, the next 2, ..., the least respected k, then the most
respected k+1, and so on, until the next bandit in line takes whatever coins
remain. Print the total taken by each bandit.

| item | bound |
|---|---|
| cases t | up to 500 |
| coins n | 10^6 to 10^15 |
| bandits k | 2 to 100 |

Sample:

```
3
1000000 2
1234567 3
123456789 4
```

Output:

```
499849 500151
411602 411887 411078
30869901 30858368 30862296 30866224
```

## Idea

Turn t takes exactly t coins, so after m turns `T(m) = m(m+1)/2` coins are
gone. Find the largest m with `T(m) <= n` by binary search; the leftover
`r = n - T(m)` goes to bandit `(m mod k) + 1`, the next one in line.

Bandit i takes `i, i+k, i+2k, ...`, so it has `c = (m - i) / k + 1` turns when
`i <= m` (zero otherwise), worth `c*i + k*c*(c-1)/2`.

## Why It Works

1. By maximality of m, `T(m+1) = T(m) + m + 1 > n`, so the remainder `r` is
   smaller than the next turn amount and the next bandit takes all of it.
2. Each bandit's turn amounts form an arithmetic progression with difference
   k, and its sum is exactly `c*i + k*c*(c-1)/2`.
3. The m full turns plus the remainder partition every coin, so the reported
   amounts add up to n.
4. With `n <= 10^15` we get `m <= 44721360`, and `m*(m+1)` fits in a signed
   64-bit integer, so the binary search is exact.

| term | meaning |
|---|---|
| `turns` | m, number of fully paid turns |
| `remainder` | coins left after m turns |
| `count` | turns credited to one bandit |

## Code

```cpp
    while (low < high) {
      long long middle = low + (high - low + 1) / 2;
      if (middle * (middle + 1) / 2 <= coins) {
        low = middle;
      } else {
        high = middle - 1;
      }
    }
```

```cpp
      long long amount = count * index + static_cast<long long>(bandits) * count * (count - 1) / 2;
      if (index == lastBandit) {
        amount += remainder;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(k + log n) | O(1) |
| all cases | O(t (k + log n)) | O(1) |

| measure | Big O |
|---|---|
| time | O(t (k + log n)) |
| space | O(1) |
