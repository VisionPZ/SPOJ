# KPEQU — Equation (SPOJ)

<https://www.spoj.com/problems/KPEQU/>

## Problem

For each N, count the positive integer solutions (X, Y) of `1/N! = 1/X + 1/Y`. A line with 0 ends the input.

`(X + Y) / (X Y) = 1/N!` rearranges to `(X − N!)(Y − N!) = (N!)²`, so every positive divisor d of `(N!)²` gives one solution `X = N! + d`, `Y = N! + (N!)²/d`. The answer is the number of divisors of `(N!)²`, a huge integer.

| item | bound |
|---|---|
| N | 1 to 10 to the 4 |
| input lines | at most 30 |
| answer size | about 1000 digits at N = 10 to the 4 |
| judge limit | 0.236 s, 1536 MB, 50000 B source |

Sample:

```
1
2
0
```

Output:

```
1
3
```

## Idea

Count the divisors of a huge number without ever storing it as a machine integer. If `(N!)² = Π p^e`, the divisor count is `Π (e + 1)`. Each prime's exponent is twice the exponent of p in N!, which Legendre's sum `Σ floor(N / p^k)` gives directly.

The product has about a thousand digits, so the program keeps it as a vector of base 10 to the 9 limbs and multiplies by each small factor in turn. Writing the answer as a fixed-width integer would overflow after a few primes.

## Why It Works

1. `1/X + 1/Y = 1/N!` is equivalent to `(X − N!)(Y − N!) = (N!)²` after clearing denominators.
2. X and Y are positive exactly when both factors are positive divisors of `(N!)²`.
3. Each divisor d gives one pair, so the count equals the number of divisors.
4. If `(N!)² = Π p^e`, the divisor count is `Π (e + 1)`.
5. `e = 2 Σ_k floor(N / p^k)`, and only primes p ≤ N contribute.
6. Base 10 to the 9 limbs multiply by a small factor with one carry pass, so the exact product fits.

| term | meaning |
|---|---|
| `primes` | primes up to 10000 by sieve |
| `exponent` | Legendre sum for one prime |
| `factor` | `2·exponent + 1` |
| `limbs` | the answer in base 10 to the 9, least significant first |

A worked trace for N = 2:

| prime | exponent in 2! | factor | product |
|---|---|---|---|
| 2 | 1 | 3 | 3 |

## Code

**Prime sieve.** One pass up to the maximum N.

```cpp
  static bool composite[maxN + 1];
  std::vector<int> primes;
  for (int value = 2; value <= maxN; value++) {
    if (composite[value]) continue;
    primes.push_back(value);
    for (int multiple = value * value; multiple <= maxN; multiple += value) {
      composite[multiple] = true;
    }
  }
```

Only primes up to N matter, and the sieve is built once for all lines.

**Legendre exponent and big multiply.** Each prime contributes `2e + 1`.

```cpp
    for (int prime : primes) {
      if (prime > n) break;
      long long exponent = 0;
      long long power = prime;
      while (power <= n) {
        exponent += n / power;
        power *= prime;
      }
      const long long factor = 2 * exponent + 1;
      if (factor == 1) continue;
      long long carry = 0;
      for (size_t index = 0; index < limbs.size(); index++) {
        const long long current = static_cast<long long>(limbs[index]) * factor + carry;
        limbs[index] = static_cast<int>(current % limbBase);
        carry = current / limbBase;
      }
      while (carry > 0) {
        limbs.push_back(static_cast<int>(carry % limbBase));
        carry /= limbBase;
      }
    }
```

A limb times a five-digit factor plus a carry stays well inside 64 bits, so one pass per prime is exact.

**Output.** The top limb prints plainly and every other limb is zero-padded to nine digits.

```cpp
    std::printf("%d", limbs.back());
    for (int index = static_cast<int>(limbs.size()) - 2; index >= 0; index--) {
      std::printf("%09d", limbs[index]);
    }
    std::printf("\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve once | O(maxN log log maxN) | O(maxN) |
| one line | O(π(N) · digits) | O(digits) |
| all lines | O(lines · π(N) · digits) | O(digits) |

| measure | Big O |
|---|---|
| time | O(L · π(N) · D) with L lines and D digits |
| space | O(N + D) |

At N = 10 to the 4 the product has 1017 digits and π(N) = 1229, so one line costs a few million limb operations.
