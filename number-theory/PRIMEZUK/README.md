# PRIMEZUK - The Prime conjecture (SPOJ)

<https://www.spoj.com/problems/PRIMEZUK/>

## Problem

Multiply n distinct primes and add 1. For each case, report the largest prime factor of that number: the number itself when it is prime.

Input: T cases. Each case is one line with n, then one line with n space-separated primes.

Output: one line per case, `Case #x: y`, where y is the largest prime factor of the product plus 1.

| item | bound |
|---|---|
| cases T | at most 10 |
| primes per case n | at most 9 |
| product plus 1 | fits in 32 bits |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
2
3
2 3 5
4
2 7 5 11
```

Output:

```
Case #1: 31
Case #2: 257
```

## Idea

Cross small factors off the number the way you cross names off a list: whatever survives is the answer.

The program uses trial division. It divides m by 2, then by each odd number up to the square root of what remains, and remembers the last divisor that worked. The cost per case is at most about 33000 divisions. Testing every integer below m instead would take billions of steps for a 32-bit m.

## Why It Works

1. The product of the listed primes is `product`, and `m = product + 1`.
2. A prime m has no divisor below its square root, so the loop finds nothing and the final leftover is m.
3. Each successful divisor is removed completely, so later divisors cannot share it.
4. When the loop ends, the leftover is 1 or a prime larger than every removed factor.
5. m fits in 32 bits, so the loop stops after at most 65536 steps on the divisor.

| term | meaning |
|---|---|
| `product` | product of the listed primes |
| `m` | `product + 1` |
| `largest` | largest prime factor found so far |
| `value` | what remains of m after removed factors |

Worked example for the second sample case, 2 7 5 11:

```
product = 2 * 5 * 7 * 11 = 770
m       = 770 + 1 = 771
771 / 3 = 257
257 is prime, so the answer is 257
```

For the first sample case, `2 * 3 * 5 + 1 = 31`, and 31 is prime, so the answer is 31.

## Code

Reduce m to its prime factors and keep the last one.

```cpp
unsigned long long largestPrimeFactor(unsigned long long value) {
  unsigned long long largest = 1;
  if (value % 2 == 0) {
    largest = 2;
    while (value % 2 == 0) value /= 2;
  }
  for (unsigned long long divisor = 3; divisor * divisor <= value; divisor += 2) {
    if (value % divisor == 0) {
      largest = divisor;
      while (value % divisor == 0) value /= divisor;
    }
  }
  if (value > 1) largest = value;
  return largest;
}
```

The loop bound is the reduced value, so no divisor above its square root is tried.
Removing a factor completely keeps the leftover prime-or-one at the end.
The final leftover is the largest prime factor, which covers the prime case with no extra branch.
Cost: at most 32768 odd divisors per case.

Read each case and build the product in 64 bits.

```cpp
    if (std::scanf("%d", &primeCount) != 1) return 0;
    unsigned long long product = 1;
    for (int index = 0; index < primeCount; index++) {
      unsigned long long prime;
      if (std::scanf("%llu", &prime) != 1) return 0;
      product *= prime;
    }
```

The product is 64-bit even though m fits in 32 bits, so the multiply cannot wrap.
Every `scanf` result is checked, so truncated input exits cleanly.

Print the answer with the 1-based case number.

```cpp
    std::printf("Case #%d: %llu\n", caseIndex, largestPrimeFactor(product + 1));
```

`caseIndex` starts at 1, matching `Case #1`.
The printed value is m itself when m is prime.

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(sqrt(m)) | O(1) |
| all cases | O(T * sqrt(m)) | O(1) |

| measure | Big O |
|---|---|
| time | O(T * sqrt(m)), at most 65536 trial divisors per case |
| space | O(1), a few 64-bit scalars |

The naive alternative divides by every integer below m, which is O(m) and reaches billions of steps.
