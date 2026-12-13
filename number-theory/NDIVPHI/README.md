# NDIVPHI - N Divisible Phi (SPOJ)

<https://www.spoj.com/problems/NDIVPHI/>

## Problem

For twenty values `N <= 10^40`, print the smallest `m <= N` that maximizes `m / phi(m)`, where `phi` is Euler's totient function.

| item | bound |
|---|---|
| values | exactly twenty, read until EOF |
| N | up to `10^40` (41 digits) |
| answer | at most 39 digits |

Sample:

```
10
```

Output:

```
6
```

## Idea

`m / phi(m) = prod_{p | m} p / (p - 1)` depends only on the set of distinct primes dividing `m`, and that ratio decreases as primes grow. So the optimum is always a prefix product of primes, and among `m` with the same prime set the smallest one is exactly that product. The answer is therefore the largest primorial `2 * 3 * 5 * ...` that does not exceed `N`. Primorials up to `10^40` are built in decimal big-integer form, and each `N` is matched by comparing decimal strings.

| term | meaning |
|---|---|
| `primorials` | `1, 2, 6, 30, 210, ...` up to the first value above `10^40` |
| `m / phi(m)` | product of `p / (p - 1)` over distinct prime factors |

## Why It Works

1. `phi(m) = m * prod_{p | m} (1 - 1/p)`, so `m / phi(m) = prod_{p | m} p / (p - 1)`.
2. Every `m` has the same ratio as its radical `rad(m) <= m`, so the smallest maximizer is squarefree and equal to the product of its prime set.
3. For a set of `k` primes, its product is at least the product of the first `k` primes and its ratio is at most theirs, with equality only for that prefix; hence only prime prefixes can win.
4. The largest prefix product `<= N` is the smallest `m` with the maximum ratio, and length-then-lexicographic comparison of normalized decimal strings is exact numeric comparison.

## Code

```cpp
static bool not_greater(const std::string& left, const std::string& right) {
    if (left.size() != right.size()) {
        return left.size() < right.size();
    }
    return left <= right;
}
```

```cpp
        const std::string* best = &primorials.front();
        for (const std::string& candidate : primorials) {
            if (not_greater(candidate, n)) {
                best = &candidate;
            } else {
                break;
            }
        }
        std::printf("%s\n", best->c_str());
```

## Complexity

| phase | time | space |
|---|---|---|
| primorial precomputation | O(P * D) | O(P * D) |
| each value | O(P * D) | O(D) |

| measure | Big O |
|---|---|
| time | O(P * D) per value, with `P = 26` primorials and `D = 41` digits |
| space | O(P * D) |
