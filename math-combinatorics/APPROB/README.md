# APPROB - Getting an AP (SPOJ)

<https://www.spoj.com/problems/APPROB/>

## Problem

Three boxes hold n, 2n and 3n chits numbered from 1. One chit is drawn from each box; the probability that the three drawn numbers form an arithmetic progression must be printed as an irreducible fraction p/q.

| item | bound |
|---|---|
| cases T | up to 100000 |
| n | 1 to 100000 |

Sample:

```
2
1
2
```

Output:

```
1/3
1/8
```

## Idea

The triple (a, b, c) is an arithmetic progression exactly when a + c = 2b. Every pair (a, c) with a in [1, n], c in [1, 3n] and a + c even fixes one valid b, so counting pairs by parity gives the favorable count: 3n²/2 for even n and (3n²+1)/2 for odd n, out of 6n³ total triples.

## Why It Works

1. b = (a+c)/2 and 2 ≤ a+c ≤ 4n place b inside [1, 2n], so every even pair is a legal draw and no triple is missed or counted twice.
2. For even n the count 3n²/2 over 6n³ reduces to 1/(4n).
3. For odd n the count is (3n²+1)/2; 3n²+1 is coprime to n and congruent to 4 mod 8, so gcd(3n²+1, 12n³) = 4 and the fraction is (3n²+1)/4 over 3n³.
4. n=1 gives 1/3 and n=2 gives 1/8, matching the sample.

## Code

```cpp
    if (n % 2 == 0) {
      std::printf("1/%d\n", 4 * n);
    } else {
      long long numerator = (3LL * n * n + 1) / 4;
      long long denominator = 3LL * n * n * n;
      std::printf("%lld/%lld\n", numerator, denominator);
    }
```

```cpp
  while (caseCount--) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| per test case | O(1) | O(1) |
| whole input | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | linear in T |
| space | O(1) |
