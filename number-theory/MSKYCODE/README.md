# MSKYCODE - Sky Code (SPOJ)

<https://www.spoj.com/problems/MSKYCODE/>

## Problem

Several test cases follow each other until end of input. Each case gives N star IDs, and the task is to count the 4-element subsets whose only common divisor is 1.

| item | bound |
|---|---|
| N | 1 to 10000 |
| ID value | 1 to 10000 |

Sample:

```
4
2 3 4 5
4
2 4 6 8
7
2 3 4 5 7 6 8
```

Output:

```
1
0
34
```

## Idea

Let `cnt[d]` be how many IDs are divisible by `d`. A 4-subset has all elements divisible by `d` in `C(cnt[d], 4)` ways, so Möbius inversion gives the number of subsets with gcd exactly 1:

`answer = sum over d of mu[d] * C(cnt[d], 4)`

The Möbius values are sieved once up to 10000, and each test case fills a frequency table from which every `cnt[d]` is a sum over multiples.

## Why It Works

1. `[gcd(x1..x4) = 1]` equals `sum of mu[d]` over every `d` dividing all four values.
2. Summing that identity over all 4-subsets counts a subset with gcd `g` exactly `sum of mu[d]` over `d | g`, which is 1 when `g = 1` and 0 otherwise.
3. For a fixed `d`, the 4-subsets with `d` dividing all elements are exactly the 4-subsets of the `cnt[d]` divisible IDs, hence `C(cnt[d], 4)`.
4. Terms with `mu[d] = 0` contribute nothing, and `C(cnt, 4) = 0` for `cnt < 4`, so the sum is exact in 64 bits since `C(10000, 4) < 2^63`.

## Code

```cpp
static long long chooseFour(long long count) {
  if (count < 4) return 0;
  return count * (count - 1) * (count - 2) * (count - 3) / 24;
}
```

```cpp
    for (int divisor = 1; divisor <= largest; divisor++) {
      if (mu[divisor] == 0) continue;
      long long divisible = 0;
      for (int multiple = divisor; multiple <= largest; multiple += divisor) {
        divisible += frequency[multiple];
      }
      answer += static_cast<long long>(mu[divisor]) * chooseFour(divisible);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| Möbius sieve | O(V log log V) | O(V) |
| one test case | O(N + V log V) | O(V) |

V is the largest ID (at most 10000).
