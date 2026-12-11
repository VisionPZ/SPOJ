# ARBITRAG - Arbitrage (SPOJ)

<https://www.spoj.com/problems/ARBITRAG/>

## Problem

A table lists exchange rates between currencies. For each test case decide whether some sequence of exchanges turns one unit of a currency into more than one unit of the same currency. The input ends with a currency count of 0, and test cases are separated by blank lines.

| item | bound |
|---|---|
| currencies n | 1 to 30 |
| exchange lines m | not bounded by the statement |
| rate | positive real number |
| time limit | 1 s |
| source limit | 50000 B |

Sample input:

```
3
USDollar
BritishPound
FrenchFranc

3
USDollar 0.5 BritishPound
BritishPound 10.0 FrenchFranc
FrenchFranc 0.21 USDollar

3
USDollar
BritishPound
FrenchFranc

6
USDollar 0.5 BritishPound
USDollar 4.9 FrenchFranc
BritishPound 10.0 FrenchFranc
BritishPound 1.99 USDollar
FrenchFranc 0.09 BritishPound
FrenchFranc 0.19 USDollar

0
```

Sample output:

```
Case 1: Yes
Case 2: No
```

## Idea

Treat each exchange line as an edge with a multiplicative weight: `best[from][to]` holds the largest factor that converts `from` into `to`. A max-product Floyd-Warshall closes the table, and a currency with `best[i][i] > 1` closes a profit cycle. This is the same as negative-cycle detection on `-log(rate)` without computing logarithms.

## Why It Works

1. An exchange sequence is a walk, and its factor is the product of the edge weights.
2. Arbitrage exists exactly when some closed walk has product greater than 1.
3. The max-product closure keeps the largest factor over all walks for every pair, so `best[i][i] > 1` is exactly a profitable closed walk at `i`.
4. Duplicate lines for one pair keep the largest rate, and a self-loop above 1 is found by the same test.
5. A tolerance of `1e-12` above 1 absorbs floating-point rounding on cycles whose exact product is 1.

| term | meaning |
|---|---|
| `best[from][to]` | largest conversion factor from currency `from` to currency `to` |
| `currencyCount` | number of currencies in the case |
| `caseIndex` | 1-based case number in the output |

## Code

```cpp
    for (int middle = 0; middle < currencyCount; middle++) {
      for (int from = 0; from < currencyCount; from++) {
        if (best[from][middle] <= 0.0L) continue;
        for (int to = 0; to < currencyCount; to++) {
          if (best[middle][to] <= 0.0L) continue;
          long double candidate = best[from][middle] * best[middle][to];
          if (candidate > best[from][to]) best[from][to] = candidate;
        }
      }
    }
```

```cpp
    bool possible = false;
    for (int index = 0; index < currencyCount; index++) {
      if (best[index][index] > 1.0L + 1e-12L) possible = true;
    }
    caseIndex++;
    std::printf("Case %d: %s\n", caseIndex, possible ? "Yes" : "No");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n^3 + m) | O(n^2) |

| measure | Big O |
|---|---|
| time | cubic in the currency count |
| space | quadratic in the currency count |
