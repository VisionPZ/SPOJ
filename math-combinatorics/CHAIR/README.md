# CHAIR - Chairs (SPOJ)

<https://www.spoj.com/problems/CHAIR/>

## Problem

N chairs are placed in a circle. Count the ways to choose K chairs so that no two chosen chairs are adjacent, modulo 1,000,000,003.

| item | bound |
|---|---|
| N | 4 to 1000 |
| K | 1 to N |

Sample:

```
4
2
```

Output:

```
2
```

## Idea

Cut the circle at chair 0 and split on whether chair 0 is chosen.

| case | remaining shape | count |
|---|---|---|
| chair 0 not chosen | line of N-1 chairs, choose K | C(N-K, K) |
| chair 0 chosen | line of N-2 chairs, choose K-1 | C(N-K-1, K-1) |

The answer is the sum of the two binomials. The modulus 1,000,000,003 is composite (23 x 43,478,261), so no modular inverse is used; the binomial table is built with Pascal's identity, which needs only addition.

## Why It Works

1. Every valid selection either contains chair 0 or does not; the two cases are disjoint and cover everything.
2. On a line of M chairs, the number of J-subsets with no two adjacent is C(M-J+1, J): after each chosen chair except the last, glue one empty chair, leaving M-J+1 positions for J choices.
3. With chair 0 excluded, the circle opens into a line of N-1 chairs, giving C((N-1)-K+1, K) = C(N-K, K).
4. With chair 0 chosen, chairs 1 and N-1 are forbidden, so K-1 chairs are chosen from the line of N-2, giving C((N-2)-(K-1)+1, K-1) = C(N-K-1, K-1).
5. Pascal's rule C(a, b) = C(a-1, b-1) + C(a-1, b) is pure addition, so it is valid modulo any modulus, prime or not.

## Code

```cpp
int binom(int a, int b) {
    if (b < 0 || a < 0 || b > a || a > LIMIT) {
        return 0;
    }
    return choose[a][b];
}
```

```cpp
            choose[row][column] =
                (int)(((long long)choose[row - 1][column - 1] + choose[row - 1][column]) % MOD);
```

```cpp
        long long answer = (binom(n - k, k) + (long long)binom(n - k - 1, k - 1)) % MOD;
```

## Complexity

| phase | time | space |
|---|---|---|
| Pascal table | O(N^2) | O(N^2) |
| one query | O(1) | O(1) |

With N <= 1000 the table is 10^6 additions.
