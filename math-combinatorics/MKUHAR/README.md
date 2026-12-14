# MKUHAR - Kitchen (SPOJ)

<https://www.spoj.com/problems/MKUHAR/>

## Problem

N ingredients, a budget of M dollars, and for each ingredient the amount X needed per serving, the stock Y already in the kitchen, and two package types (size and price) at the store. Buy packages to make the largest possible number of servings.

| item | bound |
|---|---|
| N | 1 to 100 |
| M | 1 to 100000 |
| X | 10 to 100 |
| Y | 1 to 100 |
| SM, PM | 1 <= SM < 100, 10 <= PM < 100 |
| SV, PV | SM < SV <= 100, PM < PV <= 100 |

Sample:

```
2 100
10 8 10 10 13 11
12 20 6 10 17 24
```

Output:

```
5
```

## Idea

For a fixed number of servings K, each ingredient needs `K*X - Y` more units (zero if already enough). Buying the cheapest way to reach that amount is independent per ingredient, so the total cost is a sum of N independent minima. The total cost never decreases as K grows, so binary search over K: double an upper bound until it is too expensive, then halve the interval.

The per-ingredient minimum uses the better value package (lower price per unit) as the filler. Any solution holding at least `size_of_filler / gcd` copies of the other package can swap that bundle for the same number of units in filler packages at no greater cost, so an optimum exists with fewer copies of the worse package; enumerate those and round the remainder up with the filler.

## Why It Works

1. Servings are feasible exactly when the summed minimum cost is at most M, and that cost is non-decreasing in K, so the feasible set is a prefix `[0, answer]` and binary search finds its end.
2. For one ingredient, `need` units are covered by any combination of packages; the exchange of `sv/g` worse packages for `sm/g` filler packages preserves units and cannot raise the price because the filler has the lower price per unit.
3. Hence some optimal purchase has fewer than `sm/g` worse packages, and enumerating those with a rounded-up filler count reaches every optimum.
4. Costs use 64-bit integers: the largest realistic total is far below `2^63`, and the solution stops summing once the budget is exceeded.

## Code

```cpp
  int limit = firstSize / greatestCommonDivisor(firstSize, secondSize);
  long long best = -1;
  for (int other = 0; other < limit; other++) {
    long long rest = need - (long long)other * secondSize;
    long long count = rest <= 0 ? 0 : (rest + firstSize - 1) / firstSize;
    long long cost = (long long)other * secondPrice + count * firstPrice;
    if (best < 0 || cost < best) best = cost;
  }
```

```cpp
    while (totalCost(high) <= budget) {
      low = high;
      high *= 2;
    }
    while (low + 1 < high) {
      long long middle = low + (high - low) / 2;
      if (totalCost(middle) <= budget) {
        low = middle;
      } else {
        high = middle;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| cost of one K | O(N * 100) | O(1) |
| binary search | O(log answer) checks | O(1) |

| measure | Big O |
|---|---|
| time | O(N * 100 * log answer) |
| space | O(N) |
