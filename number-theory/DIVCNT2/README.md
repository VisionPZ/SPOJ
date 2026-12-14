# DIVCNT2 - Counting Divisors (square) (SPOJ)

<https://www.spoj.com/problems/DIVCNT2/>

## Problem

For T queries, each with N up to 10^12, compute S2(N) = sum over i = 1..N of σ0(i²), the divisor count of every square summed.

| item | bound |
|---|---|
| cases T | up to 10000 |
| N | 1 to 10^12 |
| source | 6144 bytes |
| time | 1 s to 20 s per file |

Sample:

```
5
1
2
3
10
100
```

Output:

```
1
4
7
48
1194
```

## Idea

Count divisor pairs of i² as (a, b) with ab = i². With g = gcd(a, b), a = gx and b = gy for coprime x, y, and xy = (i/g)² is a square, so a coprime product that is a square forces x = u² and y = v². Each pair is then a triple (g, u, v) with guv ≤ N and gcd(u, v) = 1, so S2(N) = sum over coprime u, v of floor(N/(uv)). Möbius inversion removes the coprimality: S2(N) = Σ_d μ(d) · T3(floor(N/d²)), where T3(m) counts triples abc ≤ m. Only d ≤ √N contribute. T3(m) = Σ_{a≤m} D(floor(m/a)) for the divisor prefix D, so quotient blocks turn each call into O(√m) table lookups. D is sieved to L = min(10^8, max N) and, above L, evaluated by the hyperbola formula 2·Σ_{a≤√x} floor(x/a) − floor(√x)² memoized at the quotient values.

## Why It Works

1. For ab = i² with g = gcd(a, b), the cofactors x = a/g and y = b/g are coprime and xy = (i/g)². A coprime product that is a square has both factors square, x = u² and y = v², and i = guv.
2. Conversely every (g, u, v) with gcd(u, v) = 1 and guv ≤ N gives one valid pair, so S2(N) = Σ_{gcd(u,v)=1} floor(N/(uv)).
3. Σ_{d | gcd(u,v)} μ(d) equals 1 exactly when u and v are coprime, so grouping by d gives Σ_d μ(d) · T3(floor(N/d²)).
4. T3(m) = Σ_{a≤m} D(floor(m/a)): pick a, then a pair (b, c) with bc ≤ m/a. Grouping equal quotients costs O(√m) D-lookups.
5. D(x) = 2·Σ_{a≤√x} floor(x/a) − floor(√x)² counts every product ab ≤ x from both orders and subtracts the diagonal once.

| term | meaning |
|---|---|
| `T3(m)` | number of triples (a, b, c) with abc ≤ m |
| `D(x)` | number of pairs (a, b) with ab ≤ x |

## Code

```cpp
static long long divisorPrefix(long long value) {
  if (value <= limit) return prefixDiv[value];
  int index = slot(value);
  if (memo[index] >= 0) return memo[index];
  long long root = isqrt(value);
  long long total = 0;
  for (long long divisor = 1; divisor <= root; divisor++) total += value / divisor;
  total = 2 * total - root * root;
  return memo[index] = total;
}
```

```cpp
static long long triplePrefix(long long value) {
  long long total = 0;
  for (long long left = 1, right; left <= value; left = right + 1) {
    long long quotient = value / left;
    right = value / quotient;
    total += quotient * (divisorPrefix(right) - divisorPrefix(left - 1));
  }
  return total;
}
```

```cpp
    for (long long divisor = 1; divisor * divisor <= queryN; divisor++) {
      int sign = mobius[divisor];
      if (sign != 0) answer += sign * triplePrefix(queryN / (divisor * divisor));
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve to L | O(L) | O(L) |
| one query | O(√N log N + N/√L) | O(√N) |

| measure | Big O |
|---|---|
| time | O(L + Σ N_i/√L) with L = min(10^8, max N) |
| space | O(L) |
