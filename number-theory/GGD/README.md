# GGD - Mr Toothless and His GCD Operation (SPOJ)

<https://www.spoj.com/problems/GGD/>

## Problem

For each N, pick 1 ≤ a < b ≤ N that maximizes gcd(a, b), and among those pairs maximizes a + b. Print it as `Case k: a b`.

| item | bound |
|---|---|
| cases T | up to 100 |
| N | 2 to 10^6 |

Sample input:

```
1
2
```

Sample output:

```
Case 1: 1 2
```

## Idea

The largest possible gcd is `floor(N/2)`, because a < b are both multiples of g, so b ≥ 2g and b ≤ N. For N ≥ 4 the pair `(g, 2g)` with `g = floor(N/2)` attains it, and it is the only pair with gcd g inside [1, N]. Two cases are special: N=2 has only (1,2), and N=3 has no pair with gcd 2, so gcd 1 wins and the best sum is (2,3).

## Why It Works

1. If g = gcd(a, b) then g divides b, and b > a ≥ g, so b ≥ 2g, giving g ≤ N/2.
2. For N ≥ 4, g = floor(N/2) satisfies 2g ≤ N, so (g, 2g) is legal and has gcd g.
3. Any pair with gcd g is (xg, yg) with coprime x < y and y ≤ N/g < 3, so y = 2, x = 1: the pair is unique.
4. N=2 admits only (1,2); N=3 admits no pair with gcd 2, so the maximum gcd is 1 and (2,3) has the largest sum.

## Code

```cpp
    if (n == 3) {
      a = 2;
      b = 3;
    } else if (n % 2 == 0) {
      a = n / 2;
      b = n;
    } else {
      a = (n - 1) / 2;
      b = n - 1;
    }
```

```cpp
    std::printf("Case %d: %d %d\n", caseIndex, a, b);
```

## Complexity

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
