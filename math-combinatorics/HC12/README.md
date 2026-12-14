# HC12 - Card Game (SPOJ)

<https://www.spoj.com/problems/HC12/>

## Problem

For every subset of size K of an array of N distinct integers, take its maximal element; report the sum of those maxima modulo 1 000 000 007, as `Case #i: value` for each test case.

| item | bound |
|---|---|
| cases T | up to 25 |
| N | up to 10000 |
| K | 1 to N |
| a[i] | 0 to 2 000 000 000 |

Sample:

```
5
4 3
3 6 2 8
5 2
10 20 30 40 50
6 4
0 1 2 3 5 8
2 2
1069 1122
10 5
10386 10257 10432 10087 10381 10035 10167 10206 10347 10088
```

Output:

```
Case #1: 30
Case #2: 400
Case #3: 103
Case #4: 1122
Case #5: 2621483
```

## Idea

Sort the array ascending. The element at index `i` is the maximum of exactly `C(i, K-1)` subsets of size K: the subset must contain it and choose its other `K-1` members among the `i` smaller elements. Sum `a[i] * C(i, K-1)` over `i >= K-1`. Binomials come from factorials and inverse factorials modulo 1 000 000 007.

## Why It Works

1. Every K-subset has exactly one maximal element.
2. After sorting, the maximum sits at index `i` exactly when the subset contains `a[i]` and `K-1` elements from the `i` entries before it, giving `C(i, K-1)` subsets.
3. Summing `a[i] * C(i, K-1)` over all `i` therefore counts each subset once, by its own maximum.
4. `a[i]` can exceed the modulus, so it is reduced before multiplication; the binomials are exact modulo a prime via Fermat's inverse.

## Code

```cpp
    std::sort(numbers.begin(), numbers.end());
    long long total = 0;
    for (int index = hand - 1; index < count; index++) {
      long long ways = factorial[index] * inverseFactorial[hand - 1] % MOD *
                       inverseFactorial[index - (hand - 1)] % MOD;
      total = (total + numbers[index] % MOD * ways) % MOD;
    }
```

```cpp
  inverseFactorial[MAX_N] = powMod(factorial[MAX_N], MOD - 2);
  for (int value = MAX_N; value > 0; value--) {
    inverseFactorial[value - 1] = inverseFactorial[value] * value % MOD;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log N) | O(N) |
| whole input | O(sum N log N) | O(10000) |

| measure | Big O |
|---|---|
| time | O(N log N) per case |
| space | O(N) |
