# ITRIX12E - R Numbers (SPOJ)

<https://www.spoj.com/problems/ITRIX12E/>

## Problem

An R-number has no digit 0 and every two adjacent digits sum to a prime. Count the R-numbers of length at most N, summed over all lengths, modulo 1000000007. A single digit R-number must itself be prime, so lengths start with 4 (2, 3, 5, 7).

| item | bound |
|---|---|
| cases T | unbounded in the statement |
| N | up to 10^9 |
| modulus | 1000000007 |
| source limit | 50000 bytes |

Sample:

```
2
1
2
```

Output:

```
4
33
```

## Idea

Track counts by last digit. There are 9 states (digits 1..9) and a 9x9 transfer matrix `T` with `T[a][b] = 1` exactly when `a+b` is prime. The length-1 vector is all ones, but only the four prime digits are reported for length 1, so the answer at N=1 is 4 and the running total after length 2 starts at 4+29=33.

To sum over all lengths, add a tenth state that accumulates the total: its row holds the column sums of `T` and a 1 on the diagonal. Then the answer for N is the accumulator after applying the 10x10 matrix `N-2` times to the length-2 state `(T*1, 33)`.

Matrix powers are precomputed and grouped into four byte-sized tables, so each query applies at most four matrix-vector products.

## Why It Works

1. Every R-number of length k+1 is an R-number of length k with one allowed digit appended, so counts by last digit evolve by `T`.
2. The accumulator column adds `sum(T*v)` at each step, which is exactly the number of R-numbers of the next length.
3. Single digit numbers are special: only prime digits count, giving 4, while the length-2 rows use all digits 1..9, giving 29 pairs and total 33; both match the sample.
4. Since `N <= 10^9 < 2^32`, four byte chunks cover every exponent, and each chunk table holds all 256 powers of one bit-block.

| term | meaning |
|---|---|
| `base` | the 10x10 transition matrix |
| `state` | last-digit counts plus the running total |
| `chunk[k][c]` | `base` to the power `c * 256^k` |

## Code

```cpp
    for (int i = 0; i < 9; ++i) {
        for (int j = 0; j < 9; ++j) {
            if (prime[i + 1 + j + 1]) base.a[i][j] = 1;
        }
    }
    for (int j = 0; j < 9; ++j) {
        long long s = 0;
        for (int i = 0; i < 9; ++i) s += base.a[i][j];
        base.a[9][j] = s;
    }
    base.a[9][9] = 1;
```

```cpp
            long long next[10];
            for (int i = 0; i < 10; ++i) {
                unsigned long long s = 0;
                for (int j = 0; j < 10; ++j) {
                    s += static_cast<unsigned long long>(chunk[k][c].a[i][j]) *
                         static_cast<unsigned long long>(state[j]);
                }
                next[i] = static_cast<long long>(s % static_cast<unsigned long long>(MOD));
            }
            memcpy(state, next, sizeof(state));
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(30 * 10^3 + 4 * 256 * 10^3) | O(4 * 256 * 10^2) |
| one query | O(4 * 10^2) | O(10) |

| measure | Big O |
|---|---|
| time | O(log N) matrix work per case with 10x10 matrices |
| space | O(10^2) matrices plus the 4x256 table |
