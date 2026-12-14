# NAJGC - Chocolate (SPOJ)

<https://www.spoj.com/problems/NAJGC/>

## Problem

Ben's bag holds `x1` kit-kat and `y1` Park chocolates; Gwen's holds `x2` and `y2`. Ben secretly moves one chocolate from his bag into Gwen's, then Gwen draws one chocolate from her bag. What is the probability that her chocolate matches his, as an irreducible fraction `a/b`?

| item | bound |
|---|---|
| cases T | up to 100 |
| x1, y1, x2, y2 | 0 to 1000000 |

Sample:

```
2
3 5 4 5
1 3 4 8
```

Output:

```
Case 1: 9/16
Case 2: 8/13
```

## Idea

Condition on Ben's hidden pick. If he takes a kit-kat, Gwen's bag becomes `x2+1` kit-kat and `y2` Park out of `x2+y2+1`; if he takes a Park, it becomes `x2` kit-kat and `y2+1` Park. So

`P = (x1*(x2+1) + y1*(y2+1)) / ((x1+y1)*(x2+y2+1))`.

Reduce by `gcd` and print; when the numerator is zero (Ben's bag is empty) print `0`.

## Why It Works

1. Ben draws kit-kat with probability `x1/(x1+y1)`, after which Gwen wins with probability `(x2+1)/(x2+y2+1)`.
2. Ben draws Park with probability `y1/(x1+y1)`, after which Gwen wins with probability `(y2+1)/(x2+y2+1)`.
3. Adding the two disjoint cases over the common denominator gives the formula above.
4. Dividing both terms by their gcd leaves the irreducible fraction, and a zero numerator is exactly the zero-probability case the statement wants printed as `0`.

| term | meaning |
|---|---|
| `wins` | favorable draw pairs |
| `total` | all draw pairs |

## Code

```cpp
    long long wins = x1 * (x2 + 1) + y1 * (y2 + 1);
    long long total = (x1 + y1) * (x2 + y2 + 1);
```

```cpp
    long long divisor = gcd(wins, total);
    std::printf("Case %d: %lld/%lld\n", index, wins / divisor, total / divisor);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log 10^12) for the gcd | O(1) |

| measure | Big O |
|---|---|
| time | O(T log V) |
| space | O(1) |
