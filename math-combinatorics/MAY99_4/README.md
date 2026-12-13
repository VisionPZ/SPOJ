# MAY99_4 - Rachu and muffins (SPOJ)

<https://www.spoj.com/problems/MAY99_4/>

## Problem

Count the ways to distribute `n` identical muffins among `r` friends so that every friend gets at least one muffin, and print the count modulo 10000007, or `-1` when the distribution is impossible.

| item | bound |
|---|---|
| muffins n | 1 to 100 |
| friends r | 1 to 100 |
| modulus | 10000007 |

Sample:

```
2 1
```

Output:

```
1
```

## Idea

Hand one muffin to every friend first; that leaves `n - r` muffins to split freely among the same `r` friends. Splitting `k` identical items into `r` labeled bins is stars and bars, `C(k + r - 1, r - 1)`, and with `k = n - r` this is exactly `C(n - 1, r - 1)`.

## Why It Works

1. Every valid distribution is a vector of positive counts `(a1 .. ar)` with `a1 + ... + ar = n`.
2. Subtracting 1 from each count gives a vector of non-negative counts summing to `n - r`, a bijection.
3. Non-negative vectors of length `r` with sum `k` are in bijection with binary strings of `k` stars and `r - 1` bars, so there are `C(k + r - 1, r - 1)` of them.
4. When `n < r` no friend can receive a muffin, hence `-1`.
5. The modulus is composite, so the table is built by the additive Pascal recurrence, which needs no division.

| term | meaning |
|---|---|
| `choose[n][k]` | `C(n, k) mod 10000007` |

## Code

```cpp
  if (friends <= 0 || muffins < friends) {
    std::printf("-1\n");
    return 0;
  }
```

```cpp
      choose[n][k] = (choose[n - 1][k - 1] + choose[n - 1][k]) % mod;
```

```cpp
  std::printf("%d\n", choose[muffins - 1][friends - 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| Pascal table | O(100^2) | O(100^2) |
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | constant per case after a fixed 100 by 100 table |
| space | O(1) fixed table |
