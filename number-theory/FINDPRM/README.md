# FINDPRM - Find the Primes (SPOJ)

<https://www.spoj.com/problems/FINDPRM/>

## Problem

The ordinary sieve marks a number prime when it is the smallest unmarked number, then strikes its multiples. The modified sieve starts at n, marks it prime, strikes all its proper factors, then takes the greatest unmarked number and repeats downwards. Count the numbers in [2, n] that both sieves call prime. T up to 100000 queries, n up to 10000000.

| item | bound |
|---|---|
| test cases | 100000 |
| n | 2 to 10000000 |

Sample:

```
3
2
4
7
```

Output:

```
1
1
2
```

## Idea

In the descending sieve every x with x > n/2 is untouched, because its smallest proper multiple is 2x > n, so it is processed and marked prime. Every x <= n/2 is struck: let m = floor(n/x)*x be the largest multiple of x not exceeding n; m >= 2x > x and m > n/2, so m is processed and x is one of its proper factors. The modified sieve therefore calls exactly the numbers in (n/2, n] prime, and the answer is pi(n) - pi(floor(n/2)). One sieve up to the largest queried n builds a prefix count of primes, and each query is a single subtraction.

## Why It Works

1. A number in (n/2, n] has no proper multiple at most n, so no processed number can strike it; it is always marked prime.
2. For x <= n/2 the largest multiple m of x with m <= n satisfies m >= 2x > x and m > n/2, so m is marked prime and strikes x as a proper factor.
3. The ordinary sieve marks exactly the primes, so the intersection is the set of primes in (n/2, n], counted by pi(n) - pi(floor(n/2)).
4. A prefix sum over the composite table gives pi in O(1) per query after O(max n) preprocessing.

## Code

Sieve and prefix prime counts:

```cpp
  std::vector<char> composite(limit + 1, 0);
  for (int value = 2; value <= limit / value; value++) {
    if (composite[value] != 0) {
      continue;
    }
    for (long long multiple = 1LL * value * value; multiple <= limit;
         multiple += value) {
      composite[static_cast<std::size_t>(multiple)] = 1;
    }
  }
  std::vector<int> primeCount(limit + 1, 0);
  for (int value = 2; value <= limit; value++) {
    primeCount[value] =
        primeCount[value - 1] + (composite[value] == 0 ? 1 : 0);
  }
```

One subtraction per query:

```cpp
  for (int index = 0; index < testCount; index++) {
    const int n = queries[index];
    std::printf("%d\n", primeCount[n] - primeCount[n / 2]);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(limit log log limit) | O(limit) bytes |
| prefix counts | O(limit) | O(limit) ints |
| queries | O(T) | O(T) |

| measure | Big O |
|---|---|
| time | O(limit log log limit + T) |
| space | O(limit + T) |
