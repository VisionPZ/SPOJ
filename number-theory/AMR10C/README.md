## Problem

For each `N` (2 ≤ N ≤ 10^6, T ≤ 10^4 cases) split `N` into the fewest factors greater than 1 that are all square-free, and print that count. Sample: `6` gives `1`, `8` gives `3`.

## Idea

Write `N = p1^e1 * p2^e2 * ...`. A square-free factor contains each prime at most once, so prime `p` with exponent `e` needs `e` separate factors. The answer is therefore `max(e1, e2, ...)`, and it is attainable: with `k = max(e)` factors, spread the `e` copies of each prime over `k` distinct factors.

A smallest-prime-factor sieve up to 10^6 lets each `N` be peeled prime by prime, counting exponents.

## Why It Works

1. Any factorisation into square-free factors needs at least `e` factors for a prime with exponent `e`, since each factor holds that prime at most once. So the count is at least `max(e)`.
2. With `k = max(e)` factors, assign the copies of every prime to `k` different factors. Each factor then holds every prime at most once, so all `k` factors are square-free, and their product is `N`.
3. The lower bound and the construction meet, so the minimum is exactly `max(e)`.

Example: `8 = 2^3` has `max(e) = 3`, realised as `2 * 2 * 2`. `720720 = 2^4 * 3^2 * 5 * 7 * 11 * 13` has `max(e) = 4`.

## Code

Sieve of smallest prime factors:

```cpp
  for (int prime = 2; prime * prime <= limit; prime++) {
    if (smallestPrimeFactor[prime] != prime) continue;
    for (int multiple = prime * prime; multiple <= limit; multiple += prime) {
      if (smallestPrimeFactor[multiple] == multiple) smallestPrimeFactor[multiple] = prime;
    }
  }
```

Maximum exponent of one value:

```cpp
int maxExponent(int value) {
  int best = 0;
  while (value > 1) {
    int prime = smallestPrimeFactor[value];
    int exponent = 0;
    while (value % prime == 0) {
      value /= prime;
      exponent++;
    }
    if (exponent > best) best = exponent;
  }
  return best;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve to 10^6 | O(M log log M) | O(M) |
| one case | O(log N) | O(1) |
| all cases | O(M log log M + T log N) | O(M) |

Big O: time O(M log log M + T log N) with M = 10^6, space O(M).
