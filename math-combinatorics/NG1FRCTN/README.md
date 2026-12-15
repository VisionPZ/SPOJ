# NG1FRCTN - Fractions on Tree II (SPOJ)

<https://www.spoj.com/problems/NG1FRCTN/>

## Problem

The infinite binary tree of fractions: root 1/1, a node i/j has left child i/(i+j) and right child (i+j)/j, numbered level by level and left to right. Each input line holds a and b; print the lowest form of the product of the fractions at every node numbered a through b, and stop at 0 0.

| item | bound |
|---|---|
| cases T | up to 30000 |
| a, b | 1 to 10^10 |

Sample:

```
1 1
1 2
2 4
0 0
```

Output:

```
1/1
1/2
1/3
```

## Idea

The fraction at node n is `s(n)/s(n+1)`, where s is Stern's diatomic sequence with `s(0)=0`, `s(1)=1`, `s(2n)=s(n)` and `s(2n+1)=s(n)+s(n+1)`. The product over a..b telescopes to `s(a)/s(b+1)`, then one gcd reduces it. To evaluate s(n), walk the bits of n keeping the pair `(s(k), s(k+1))`: start at `(0,1)`, a 0 bit maps the pair to `(x, x+y)`, a 1 bit maps it to `(x+y, y)`.

## Why It Works

1. The tree is the Calkin-Wilf tree, whose breadth-first fractions are exactly the ratios `s(n)/s(n+1)`, checked against a direct tree enumeration.
2. The range product is `s(a)/s(a+1) * s(a+1)/s(a+2) * ... * s(b)/s(b+1)`, and every middle term cancels.
3. For a prefix k, the children are 2k and 2k+1, and `s(2k)=s(k)`, `s(2k+1)=s(k)+s(k+1)`, `s(2k+2)=s(k+1)`, so one bit updates the pair as above.
4. For n up to 10^10 (34 bits) the largest value is F(35) = 9227465, so 64-bit integers hold every intermediate exactly.

| term | meaning |
|---|---|
| `first`, `second` | pair `(s(k), s(k+1))` for the processed bit prefix |
| `numerator`, `denominator` | `s(a)` and `s(b+1)` before reduction |

## Code

```cpp
long long stern(long long n) {
    long long first = 0;
    long long second = 1;
    for (int bit = 62; bit >= 0; --bit) {
        if (((n >> bit) & 1LL) != 0) {
            first += second;
        } else {
            second += first;
        }
    }
    return first;
}
```

```cpp
        long long numerator = stern(a);
        long long denominator = stern(b + 1);
        long long divisor = gcd(numerator, denominator);
        std::printf("%lld/%lld\n", numerator / divisor, denominator / divisor);
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(log b), at most 63 bit steps | O(1) |
| all queries | O(T log b) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in b per query |
| space | O(1) |
