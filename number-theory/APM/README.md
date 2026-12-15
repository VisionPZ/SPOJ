# APM - Abul and Prime Numbers (SPOJ)

<https://www.spoj.com/problems/APM/>

## Problem

Given a prime number N, decide whether N = X² - Y² for natural numbers X and Y, and print the pair X Y when it exists.

The input holds up to 100 cases, one prime per line. Each case prints `X Y` or `-1`.

| item | bound |
|---|---|
| cases T | up to 100 |
| prime N | 2 to 10^18 |

Sample:

```
3
2
3
5
```

Output:

```
-1
2 1
3 2
```

## Idea

X² - Y² factors as (X - Y)(X + Y), so the two factors must multiply to the prime N. A prime has only the factor pair 1 and N. For odd N that pair is odd+odd, which gives X = (N+1)/2 and Y = (N-1)/2. The only even prime, N = 2, has no such split, so it prints -1.

## Why It Works

1. `(X - Y)(X + Y) = X² - Y²`, so a solution splits N into two whole factors.
2. `X - Y` and `X + Y` share parity, because their sum `2X` is even.
3. N = 2 would need factors 1 and 2, which have different parity, so no pair exists.
4. For odd N the factors 1 and N are both odd, and `X = (N+1)/2`, `Y = (N-1)/2` are natural numbers.

| term | meaning |
|---|---|
| `primeValue` | the prime N of one case |
| `largerRoot` | X, the larger squared root |
| `smallerRoot` | Y, the smaller squared root |

Worked example with N = 5: the factors 1 and 5 give X = 3 and Y = 2, and 9 - 4 = 5.

## Code

The whole decision per case:

```cpp
    if (primeValue % 2 == 0) {
      std::printf("-1\n");
    } else {
      long long largerRoot = (primeValue + 1) / 2;
      long long smallerRoot = (primeValue - 1) / 2;
      std::printf("%lld %lld\n", largerRoot, smallerRoot);
    }
```

Reading one 64-bit case:

```cpp
  while (caseCount--) {
    long long primeValue;
    if (std::scanf("%lld", &primeValue) != 1) return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
