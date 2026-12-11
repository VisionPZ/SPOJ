# ENIGMATH - Play with math (SPOJ)

<https://www.spoj.com/problems/ENIGMATH/>

## Problem

For each pair (A, B) find the minimum positive integers x, y with
A*x - B*y = 0, i.e. A*x = B*y. A and B are at most 10^9, T at most 1000.

| item | bound |
|---|---|
| test cases T | 0 to 1000 |
| A, B | 1 to 10^9 |

Sample:

```
1
2 3
```

Output:

```
3 2
```

## Idea

Let g = gcd(A, B). The equation A*x = B*y forces x = B/g and y = A/g at its
smallest, because A/g and B/g are coprime.

## Why It Works

1. A*x = B*y means B divides A*x; after dividing by g, (B/g) divides
   (A/g)*x and gcd(A/g, B/g) = 1, so (B/g) divides x.
2. The smallest positive x is therefore B/g, and then y = A/g.
3. That pair satisfies A*(B/g) = B*(A/g), and no smaller positive x works.
4. g > 0 because A, B >= 1.

| term | meaning |
|---|---|
| `divisor` | gcd(A, B) |
| `x`, `y` | the printed pair |

## Code

```cpp
long long gcd(long long first, long long second) {
  while (second != 0) {
    long long remainder = first % second;
    first = second;
    second = remainder;
  }
  return first;
}
```

```cpp
    long long divisor = gcd(a, b);
    std::printf("%lld %lld\n", b / divisor, a / divisor);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log min(A, B)) | O(1) |
| all cases | O(T log 10^9) | O(1) |

| measure | Big O |
|---|---|
| time | O(T log 10^9) |
| space | O(1) |
