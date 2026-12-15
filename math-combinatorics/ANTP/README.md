# ANTP - Mr. Ant (SPOJ)

<https://www.spoj.com/problems/ANTP/>

## Problem

Three boxes each hold at least one marble and the total number of marbles must be between X and Y inclusive. For each query count the distributions, modulo 1000000007.

| item | bound |
|---|---|
| test cases T | 1 to 1000000 |
| X, Y | 1 to 1000000, X <= Y |

Sample:

```
1
4 5
```

Output:

```
9
```

## Idea

The boxes are distinguishable, so S marbles split into 3 positive boxes in C(S-1, 2) ways. Summing over S from X to Y collapses by the hockey-stick identity to C(Y, 3) - C(X-1, 3), computed modulo 1000000007 with the modular inverse of 6.

## Why It Works

1. With a + b + c = S and a, b, c >= 1, the ordered triples are the compositions of S into 3 positive parts, C(S-1, 2).
2. The hockey-stick identity sums them: `sum_{S=X}^{Y} C(S-1, 2) = C(Y, 3) - C(X-1, 3)`.
3. `C(n, 3) = n(n-1)(n-2)/6`, evaluated mod p as `n(n-1)(n-2) * 6^(-1)` because p = 1000000007 is prime.
4. `C(n, 3) = 0` for n < 3, so small X needs no separate branch.

## Code

```cpp
long long compositions(long long total) {
    if (total < 3) {
        return 0;
    }
    long long product = (total % MOD) * ((total - 1) % MOD) % MOD;
    product = product * ((total - 2) % MOD) % MOD;
    return product * INV6 % MOD;
}
```

```cpp
        const long long answer = (compositions(y) - compositions(x - 1) + MOD) % MOD;
        append_number(answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| per query | O(1) | O(1) |
| whole input | O(T) | O(1) |
