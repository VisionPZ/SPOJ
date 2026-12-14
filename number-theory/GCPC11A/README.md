# GCPC11A (SPOJ)

<https://www.spoj.com/problems/GCPC11A/>

## Problem

For each pair (n, k), find the largest i such that k^i divides n!.

| item | bound |
|---|---|
| test cases t | up to 100 |
| n | 2 to 10^18 |
| k | 2 to 10^12 |

Sample:

```
2
5 2
10 10
```

Output:

```
3
2
```

## Idea

Factor k = p1^a1 * ... * pm^am. For each prime pj let ej = v_pj(n!), the exponent of pj in n!, computed by Legendre's formula as the sum of floor(n / pj^q). Then the answer is min over j of floor(ej / aj).

## Why It Works

1. k^i = p1^(a1*i) * ... * pm^(am*i), so k^i divides n! exactly when aj*i <= ej for every j.
2. Each j gives the bound i <= floor(ej / aj), and the smallest of them satisfies all bounds at once, so it is the maximum.
3. Legendre's formula counts floor(n/p) multiples of p, floor(n/p^2) multiples of p^2, and so on, which sums the exponent of p in n! exactly.
4. The loop `m /= p; e += m;` evaluates that sum without ever forming p^q, so no power can overflow 64 bits.
5. Trial division only continues while d*d <= k, and the leftover k > 1 is then a prime factor, so the factorization is complete.

## Code

```cpp
            long long e = 0;
            for (long long m = n; m > 0;) {
                m /= d;
                e += m;
            }
            long long c = e / a;
            if (best < 0 || c < best) best = c;
```

```cpp
        if (k > 1) {
            long long e = 0;
            for (long long m = n; m > 0;) {
                m /= k;
                e += m;
            }
            if (best < 0 || e < best) best = e;
        }
```

```cpp
        printf("%lld\n", best < 0 ? 0 : best);
```

## Complexity

| phase | time | space |
|---|---|---|
| factor k | O(sqrt k) | O(1) |
| Legendre sums | O(log n) per prime factor | O(1) |
| whole input | O(t * (sqrt k + log n)) | O(1) |

| measure | Big O |
|---|---|
| time | O(t * (sqrt k + log n)) |
| space | O(1) |
