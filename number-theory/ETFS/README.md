# ETFS - Euler Totient Function Sieve (SPOJ)

<https://www.spoj.com/problems/ETFS/>

## Problem

One line holds a and b (0 < a < b < 10^14, b - a < 10^5). Print phi(n) for every n from a to b inclusive, one value per line, where phi is Euler's totient: how many positive integers up to n are coprime to n.

| item | bound |
|---|---|
| a, b | 0 < a < b < 10^14 |
| span | b - a < 10^5 |

Sample input:

```
1 5
```

Output:

```
1
1
2
2
4
```

## Idea

Sieve the primes up to sqrt(b), then evaluate phi(n) = n · prod (1 - 1/p) directly on the short window [a, b]. Every phi starts as n itself, and for each prime p the multiples of p inside the window are exactly the elements divisible by p; each such element gets multiplied by (p-1)/p. A parallel `rest` array holds the still-unfactored part, so a final prime factor above sqrt(b) can be applied after the sieve.

## Why It Works

1. Any composite n ≤ b has a prime factor ≤ sqrt(b), so sieving primes only to sqrt(b) finds every prime factor of every window element.
2. The multiples of p in [a, b] start at ceil(a/p)·p and step by p, which visits exactly the window elements divisible by p once.
3. phi is always divisible by p at that moment because p divides the unfactored `rest`, so the update `phi / p * (p - 1)` is exact integer arithmetic; dividing p out of `rest` handles prime powers without applying p twice.
4. When the sieve ends, `rest` is either 1 or a single prime q > sqrt(b), and `phi / q * (q - 1)` finishes the product; n = 1 stays phi(1) = 1.

| term | meaning |
|---|---|
| `phi` | running totient product of each window element |
| `rest` | unfactored part of each window element |
| `limit` | floor(sqrt(b)) + 1, the sieve bound |

## Code

Sieve the primes and start the segmented pass:

```cpp
  const int limit = static_cast<int>(std::sqrt(static_cast<double>(b))) + 1;
  std::vector<char> composite(static_cast<std::size_t>(limit) + 1, 0);
  for (int p = 2; p <= limit; p++) {
    if (composite[p] != 0) {
      continue;
    }
    for (long long multiple = 1LL * p * p; multiple <= limit; multiple += p) {
      composite[static_cast<std::size_t>(multiple)] = 1;
    }
    const long long start = (a + p - 1) / p * p;
```

The totient update for every multiple:

```cpp
    for (long long value = start; value <= b; value += p) {
      const int index = static_cast<int>(value - a);
      phi[index] = phi[index] / p * (p - 1);
      while (rest[index] % p == 0) {
        rest[index] /= p;
      }
    }
```

The leftover prime and the output:

```cpp
  for (int i = 0; i < count; i++) {
    if (rest[i] > 1) {
      phi[i] = phi[i] / rest[i] * (rest[i] - 1);
    }
    std::printf("%lld\n", phi[i]);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| prime sieve | O(sqrt(b) log log b) | O(sqrt(b)) |
| segmented totients | O((b-a) log log b + sqrt(b)/log b) | O(b-a) |
| output | O((b-a) log b) digits | O(1) |

| measure | Big O |
|---|---|
| time | O(sqrt(b) log log b + (b-a) log log b) |
| space | O(sqrt(b) + (b-a)) |
