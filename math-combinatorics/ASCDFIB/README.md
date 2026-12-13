# ASCDFIB - Ascending Fibonacci Numbers (SPOJ)

<https://www.spoj.com/problems/ASCDFIB/>

## Problem

The modified Fibonacci sequence is `f(1) = 0`, `f(2) = 1`, and `f(n) = (f(n-1) + f(n-2)) % 100000`. For each of up to 100 test cases with `A <= 100000` and `B <= 1000000`, print the terms `f(A)` through `f(A+B)` in non-decreasing order, at most the first 100 of them.

| item | bound |
|---|---|
| cases T | up to 100 |
| A | up to 100000 |
| B | up to 1000000 |
| modulus | 100000 |

Sample:

```
3
1 3
3 3
100 1
```

Output:

```
Case 1: 0 1 1 2
Case 2: 1 2 3 5
Case 3: 15075 69026
```

## Idea

Every term lies in `[0, 100000)`, so the answer is a counting sort: tally how often each residue occurs in `f(A)..f(A+B)`, then walk the tally upward and emit the first 100 values. The sequence modulo `100000` is periodic with length `150000`, so a range of `B+1` terms is a number of whole periods plus one remainder slice; the whole-period tallies are precomputed once and multiplied, and only the remainder slice is walked.

## Why It Works

1. `f(n+150000) = f(n)` for every `n`, because the pair `(f(n), f(n+1))` returns to `(0, 1)` after one Pisano period of `100000`.
2. Splitting `B+1 = full * 150000 + rest` gives the multiset of the range as `full` copies of the period multiset plus the `rest`-term slice starting at `A`.
3. Values are indices into a `100000`-entry tally, so no comparison sort is needed and equal values are emitted in order by walking the tally upward.
4. Only 100 values are ever printed, so the scan stops as soon as 100 have been emitted; the tally is exact, so no smaller value can be missed.

| term | meaning |
|---|---|
| `PERIOD_LENGTH` | 150000, the Pisano period modulo 100000 |
| `period_count` | occurrences of each residue in one period |
| `rest` | terms left after the whole periods |

## Code

```cpp
    for (int i = 2; i < PERIOD_LENGTH; ++i) {
        period[i] = (period[i - 1] + period[i - 2]) % MOD;
    }
```

```cpp
        for (int i = 0; i < rest; ++i) {
            ++counts[period[index]];
            ++index;
            if (index == PERIOD_LENGTH) {
                index = 0;
            }
        }
```

```cpp
        for (int value = 0; value < MOD && printed < OUTPUT_LIMIT; ++value) {
            while (counts[value] > 0 && printed < OUTPUT_LIMIT) {
                printf(" %d", value);
                --counts[value];
                ++printed;
            }
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute period | O(150000) | O(150000 + 100000) |
| one case | O(100000 + rest) | O(100000) |
| rest | at most 150000 | |

| measure | Big O |
|---|---|
| time | O((T + 1) * 150000) |
| space | O(250000) |
