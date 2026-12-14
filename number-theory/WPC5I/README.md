# WPC5I - Martian (SPOJ)

<https://www.spoj.com/problems/WPC5I/>

## Problem

T test cases, each with m and n (1 <= m, n < 2^31). For every case find the smallest positive integer k such that n divides lcm(m, k) and m divides lcm(n, k).

| item | bound |
|---|---|
| cases T | up to 2000 |
| m, n | 1 to 2147483647 |

Sample:

```
1
3 4
```

Output:

```
12
```

## Idea

Work one prime at a time: a = v_p(m), b = v_p(n), c = v_p(k). The condition n | lcm(m, k) is b <= max(a, c); the condition m | lcm(n, k) is a <= max(b, c). If a > b the second forces c >= a, if b > a the first forces c >= b, and if a = b nothing is forced. So k = product over a != b of p^max(a,b).

With g = gcd(m, n), u = m/g, v = n/g, the primes with a != b are exactly those dividing u*v, and k = u*v*w where w is the part of g sitting on those primes. w is peeled off by repeating e = gcd(rest, u*v), w *= e, rest /= e.

## Why It Works

1. lcm(m, k) has p-exponent max(a, c), so n | lcm(m, k) is exactly b <= max(a, c), and symmetrically a <= max(b, c).
2. If a > b then max(b, c) >= a needs c >= a; if b > a then max(a, c) >= b needs c >= b; if a = b both hold with c = 0.
3. Therefore the smallest k has exponent max(a, b) when a != b and 0 when a = b.
4. g = gcd(m, n) = product of p^min(a,b), u*v = product over a != b of p^|a-b|, so multiplying u*v by the p^min(a,b) factors of g on primes of u*v gives exactly product over a != b of p^max(a,b).
5. gcd(rest, u*v) collects the current p-powers of rest over primes dividing u*v; dividing them out of rest repeats until none is left, so w is complete.

| term | meaning |
|---|---|
| `u = m/g` | m with the common part removed |
| `v = n/g` | n with the common part removed |
| `w` | part of g on primes where the exponents differ |

## Code

```cpp
long long gcd(long long a, long long b) {
  while (b != 0) {
    long long remainder = a % b;
    a = b;
    b = remainder;
  }
  return a;
}
```

```cpp
    long long g = gcd(m, n);
    long long u = m / g;
    long long v = n / g;
    long long uv = u * v;
    long long w = 1;
    long long rest = g;
    while (true) {
      long long e = gcd(rest, uv);
      if (e == 1) break;
      w *= e;
      rest /= e;
    }
    std::printf("%lld\n", u * v * w);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log^2(max(m,n))) | O(1) |
| all T cases | O(T log^2(max(m,n))) | O(1) |

Every value fits in a signed 64-bit integer because m, n < 2^31 and k divides lcm(m, n) < 2^62.
