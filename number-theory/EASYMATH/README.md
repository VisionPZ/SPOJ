# EASYMATH - Easy Math (SPOJ)

<https://www.spoj.com/problems/EASYMATH/>

## Problem

Given `n m a d`, count the integers in `[n, m]` that are divisible by none of `a`, `a+d`, `a+2d`, `a+3d`, `a+4d`.

| item | bound |
|---|---|
| cases T | 2 to 100 |
| n, m | 1 to 2^32, n <= m |
| a, d | 1 to 2^32 |

Sample:

```
3
1 10 2 2
20 100 3 3
100 1000 4 5
```

Output:

```
5
54
543
```

## Idea

Five divisors define the forbidden set, so the answer is the range size minus the size of their union. Inclusion-exclusion over the 31 non-empty subsets gives the union: add the multiples of each odd-sized subset's LCM and subtract the even-sized ones.

## Why It Works

1. A number is excluded exactly when it is a multiple of at least one of the five divisors.
2. Multiples of a subset's LCM in `[n, m]` number `m/L - (n-1)/L`, and the alternating sum over subsets is exactly the union by inclusion-exclusion.
3. LCMs can exceed 64 bits, but any LCM above `m` contributes zero multiples, so the product is abandoned as soon as it passes `m`.
4. All counts stay below `2^33`, so 64-bit signed arithmetic is exact.

| term | meaning |
|---|---|
| `divisors[k]` | `a + k*d` |
| `lcm` | least common multiple of a subset |
| `bits` | subset size, which decides the sign |

## Code

```cpp
static u64 gcd_u64(u64 a, u64 b) {
    while (b != 0) {
        u64 r = a % b;
        a = b;
        b = r;
    }
    return a;
}
```

```cpp
                u64 factor = divisors[k] / gcd_u64(lcm, divisors[k]);
                if (lcm > m / factor) {
                    beyond = true;
                    break;
                }
                lcm *= factor;
```

```cpp
            u64 multiples = m / lcm - (n - 1) / lcm;
            if ((bits & 1) == 1) {
                answer -= static_cast<i64>(multiples);
            } else {
                answer += static_cast<i64>(multiples);
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(31 * 5) | O(1) |
| whole input | O(T * 155) | O(1) |

| measure | Big O |
|---|---|
| time | constant per case |
| space | O(1) |
