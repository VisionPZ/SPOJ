# ADST01 - Truncky numbers (SPOJ)

<https://www.spoj.com/problems/ADST01/>

## Problem

A number with k digits is truncky when its digit sum is 5k+1, any two digits differ by at most 1, and the digits are non-decreasing. Given n, print the sum of the first n truncky numbers modulo 10^9+7. T is at most 30 and n at most 10^17.

Sample:

```
1
2
```

Output:

```
62
```

## Idea

Sorted digits whose pairwise difference is at most 1 can only be some copies of d followed by some copies of d+1. A digit sum of 5k+1 then forces d=5: with m fives and k-m sixes, m=(d-4)k-1 and m<=k-1 give d=5, m=k-1. All-equal digits need d*k=5k+1, so only the one-digit 6 works. The truncky numbers are exactly 6, 56, 556, 5556, ...; the k-digit one is (5*10^k+4)/9, and summing k=1..n gives (5*(10^(n+1)-10)+36n)/81.

## Why It Works

1. Non-decreasing digits with maximum minus minimum at most 1 means the number is d...d(d+1)...(d+1), say m copies of d and k-m copies of d+1.
2. The digit sum is dk+(k-m)=5k+1, so m=(d-4)k-1; m>=1 needs d>=5 and m<=k-1 needs d<=5, hence d=5 and m=k-1.
3. With all digits equal the sum is dk=5k+1, impossible except k=1, d=6, which is the k=1 case of the same family.
4. So the first n truncky numbers are the k-digit 55...56 for k=1..n, each equal to (5*10^k+4)/9.
5. Summing the geometric series gives (5*(10^(n+1)-10)+36n)/81, an integer; modulo the prime 10^9+7 the division is multiplication by the inverse of 81.
6. n reaches 10^17, so 10^(n+1) is taken by binary exponentiation, and n itself is reduced modulo 10^9+7 before the 36n term.

| term | meaning |
|---|---|
| k | number of digits |
| T_k | k-th truncky number, (5*10^k+4)/9 |

## Code

```cpp
long long power(long long base, long long exponent) {
  long long result = 1;
  base %= MOD;
  while (exponent > 0) {
    if (exponent & 1) result = result * base % MOD;
```

```cpp
    long long pow10 = power(10, n + 1);
    long long term = (5 * ((pow10 - 10 + MOD) % MOD) + 36 * (n % MOD)) % MOD;
    std::printf("%lld\n", term * inverse81 % MOD);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(log n) | O(1) |
| whole input | O(T log N) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in n per case |
| space | O(1) |
