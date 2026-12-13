# QCJ2 - Balls in boxes (SPOJ)

<https://www.spoj.com/problems/QCJ2/>

## Problem

N numbered boxes stand in a line. Place N identical balls into them so that, for every k from 1 to N, the boxes B1..Bk together hold at most k balls. Several test cases follow, each a line with N (1 <= N <= 100), terminated by a line with 0. For each case print the number of placements modulo 761238923.

| item | bound |
|---|---|
| N | 1 to 100 |
| test cases | until the terminating 0 |
| answer | modulo 761238923 |

Sample:

```
1
2
0
```

Output:

```
1
2
```

## Idea

A placement is a sequence of box counts a1..aN with ai >= 0, a1+...+aN = N and prefix sums S_k = a1+...+ak <= k. These sequences are counted by the Catalan number C_N = binom(2N, N) / (N+1). Since N <= 100 the exact Catalan value needs about 190 bits, so the program computes it by prime factorization: for each prime p the exponent in binom(2N, N) is sum over powers p^j of floor(2N/p^j) - 2*floor(N/p^j), then the exponent of p in N+1 is subtracted. The factors are multiplied modulo 761238923 with 64-bit products.

## Why It Works

1. Every Dyck path of semilength N is uniquely written as U D^a1 U D^a2 ... U D^aN, because each up step starts a block followed by its run of down steps.
2. After block k the path has height k - S_k, so the path stays nonnegative exactly when S_k <= k for every k; the total down count is N exactly when a1+...+aN = N.
3. That bijection makes the count the Catalan number C_N, and C_N = binom(2N, N)/(N+1) is an integer.
4. Prime factorization avoids big-integer division: Legendre's formula gives the exponent of every prime in binom(2N, N), the exponents of N+1 are subtracted, and the remaining exponents are all nonnegative because the quotient is an integer.

| term | meaning |
|---|---|
| `S_k` | balls in the first k boxes |
| `exponent` | power of one prime in the Catalan number |

## Code

```cpp
      for (long long power = p; power <= 2 * n; power *= p) {
        exponent += (int)(2 * n / power) - 2 * (int)(n / power);
      }
```

```cpp
  int n;
  while (std::scanf("%d", &n) == 1 && n != 0) {
    std::printf("%lld\n", catalan[n]);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute N = 1..100 | O(N^2) | O(N) |
| each test case | O(1) plus output digits | O(1) |

| measure | Big O |
|---|---|
| time | O(N^2 + T) |
| space | O(N) |
