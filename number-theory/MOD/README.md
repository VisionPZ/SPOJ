# MOD - Power Modulo Inverted (SPOJ)

<https://www.spoj.com/problems/MOD/>

## Problem

For each line of `x z k`, find the smallest `y >= 0` with `x^y mod z = k mod z`, or print `No Solution`. The input is about 600 lines terminated by `0 0 0`.

| item | bound |
|---|---|
| x, z, k | 1 to 1000000000 |
| test cases | about 600 |

Sample:

```
5 58 33
2 4 3
0 0 0
```

Output:

```
9
No Solution
```

## Idea

This is a discrete logarithm where the modulus need not be prime and `x` need not be invertible, so plain baby-step giant-step does not apply yet. First check `y = 0..64` directly. Then strip the common factors: while `g = gcd(x, z) > 1`, a solution needs `g | k`; divide the congruence by `g` and multiply by the inverse of `x/g` modulo `z/g`. What remains is `x^t = b (mod m)` with `gcd(x, m) = 1`, solved by baby-step giant-step: `n = ceil(sqrt(m))`, store `x^j` for `j < n`, then walk `b * (x^-n)^i` for `i < n`. The answer is `removed + i*n + j`.

## Why It Works

1. Each stripping step is an equivalence for every `y > removed`: `x^y = k` becomes `x^(y-removed) = target (mod mod)` after dividing by `g` and multiplying by the inverse of `x/g`, and `x/g` is invertible modulo `mod/g`.
2. With `gcd(x, m) = 1`, every `t` in `[0, m)` splits as `i*n + j` with `i, j < n`, so the first collision between a stored baby step `x^j` and a giant step `target * (x^-n)^i` is exactly `x^(i*n+j) = target`.
3. All moduli are at most `10^9`, so every intermediate product is below `10^18`, well inside a signed 64-bit integer.
4. Minimality: answers up to 64 are checked against the original congruence first, stripping takes at most `log2(z) <= 30` steps, and the giant steps run with increasing `i` while the table keeps the smallest `j`, so the first hit is the smallest exponent.

| term | meaning |
|---|---|
| `mod` | modulus after stripping shared factors |
| `target` | right-hand side after stripping shared factors |
| `removed` | number of stripped factors |
| `n` | `ceil(sqrt(mod))` |
| `cachedStep` | `x^-n mod mod` |

## Code

```cpp
    while (true) {
      i64 g = gcd(x % mod, mod);
      if (g == 1) break;
      if (target % g != 0) return -1;
      target /= g;
      mod /= g;
      target = target * inverse((x / g) % mod, mod) % mod;
      ++removed;
    }
```

```cpp
      table.init(static_cast<std::size_t>(n));
      i64 power = 1 % mod;
      for (i64 j = 0; j < n; ++j) {
        table.put(power, static_cast<int>(j));
        power = power * base % mod;
      }
```

```cpp
  while (true) {
    i64 x, z, k;
    if (std::scanf("%lld %lld %lld", &x, &z, &k) != 3) return 0;
    if (x == 0 && z == 0 && k == 0) return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(sqrt(z) + log z) | O(sqrt(z)) |
| all cases | O(T sqrt(z)) | O(sqrt(z)) |

| measure | Big O |
|---|---|
| time | square root of the modulus, at most 31623 baby steps per case |
| space | one open-addressing table of at most 65536 slots |
