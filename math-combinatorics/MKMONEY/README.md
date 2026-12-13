# MKMONEY - Compound interest (SPOJ)

<https://www.spoj.com/problems/MKMONEY/>

## Problem

An amount P is invested for a year at I percent annual interest, compounded C times at equal intervals. The bank credits only whole cents, so the interest of each period is truncated down to cents before it is added to the principal. For every case print the case number, the initial amount, the rate, the number of intervals and the final value.

| item | bound |
|---|---|
| P | up to $100,000.00 |
| I | 0 < I < 100, two decimals |
| C | 1 to 365 |
| terminator | `0.00 0.00 0` |

Sample input:

```
100.00 6.00 1
100.00 6.00 12
1000.00 6.00 12
0.00 0.00 0
```

Sample output:

```
Case 1. $100.00 at 6.00% APR compounded 1 times yields $106.00
Case 2. $100.00 at 6.00% APR compounded 12 times yields $106.12
Case 3. $1000.00 at 6.00% APR compounded 12 times yields $1061.63
```

## Idea

Work in integer cents and in hundredths of a percent. One period pays `amount * rate / (10000 * compounds)` cents, and integer division is exactly the truncation the bank performs.

## Why It Works

1. Interest below one cent is never paid, so each period adds the floor of the exact interest.
2. With money and rate both scaled by 100, the exact interest in cents is `amount * rate / (10000 * compounds)`.
3. All values are non-negative, so C++ integer division equals that floor.
4. The product stays below `3 * 10^11`, which fits comfortably in a 64-bit integer.

| term | meaning |
|---|---|
| `amount` | balance in cents |
| `rate` | annual rate in hundredths of a percent |
| `compounds` | periods per year |

## Code

```cpp
    long long amount = dollars * 100 + cents;
    long long rate = wholeRate * 100 + fractionRate;
```

```cpp
    for (int period = 0; period < compounds; period++) {
      amount += amount * rate / (10000LL * compounds);
    }
```

```cpp
    std::printf("Case %d. $%lld.%02lld at %lld.%02lld%% APR compounded %d "
                "times yields $%lld.%02lld\n",
                caseNumber, dollars, cents, wholeRate, fractionRate, compounds,
                amount / 100, amount % 100);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(C) | O(1) |
| whole input | O(sum of C over cases) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of compounding periods |
| space | O(1) |
