# GDCOFTI - Greatest Common Divisor Of Three Integers (SPOJ)

<https://www.spoj.com/problems/GDCOFTI/>

## Problem

Three non-negative integers below 2^64 arrive one per line; print their greatest common divisor.

| item | bound |
|---|---|
| values | fewer than 2^64 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
426
132
120
```

Output:

```
6
```

## Idea

Euclid's algorithm reduces a pair by remainders, and the answer for three numbers is `gcd(gcd(a, b), c)`.

## Why It Works

1. `gcd(a, b)` is the greatest common divisor of a and b, and every common divisor of a, b, c also divides `gcd(a, b)`.
2. Therefore `gcd(gcd(a, b), c)` is exactly the greatest common divisor of all three.
3. The remainder step preserves the divisor: `gcd(a, b) = gcd(b, a mod b)`.
4. Each remainder is strictly smaller than the previous divisor, so the loop terminates.
5. `gcd(0, 0) = 0` and `gcd(0, x) = x` need no special case; the loop handles zeros.

## Code

```cpp
static unsigned long long gcd(unsigned long long a, unsigned long long b) {
  while (b != 0) {
    unsigned long long remainder = a % b;
    a = b;
    b = remainder;
  }
  return a;
}
```

```cpp
  while (std::scanf("%llu %llu %llu", &first, &second, &third) == 3) {
    std::printf("%llu\n", gcd(gcd(first, second), third));
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one gcd | O(log min(a, b)) | O(1) |
| one triple | O(log values) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in the values |
| space | O(1) |
