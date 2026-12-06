# DEADFR — Dead Fraction (SPOJ)

<https://www.spoj.com/problems/DEADFR/>

## Problem

A calculator display shows a decimal that starts with `0.`, then between one and eighteen digits, then `...`. The digits after the point may contain a non-repeating prefix and a repeating suffix. The task is to recover the simplest ordinary fraction that produces the displayed digits, where simplest means the smallest denominator.

Input: repeated lines of the form `0.dddd...`, one case per line. A line containing only `0` ends the input.

Output: one line per case with the fraction `numerator/denominator`.

| Quantity | Bound |
|---|---|
| Digits after the point | `1` to `18` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
0.2...
0.20...
0.474612399...
0
```

Sample output:

```text
2/9
1/5
1186531/2500000
```

## Idea

Try every possible split between the non-repeating prefix and the repeating suffix. For a split after `p` digits, the value is `(integerValue - prefixValue) / (10^n - 10^p)`. Reduce each candidate and keep the one with the smallest denominator.

The formula is the decimal-repetition rule. The full digit string minus its prefix leaves the repeating part shifted into the integer positions, and the denominator has one `9` for every repeating digit followed by one `0` for every prefix digit. Iterating all `n` splits costs at most eighteen steps.

The naive way expands decimals with floating point and guesses, which loses exactness and cannot compare denominators reliably.

## Why It Works

1. Let `n` be the number of displayed digits and `p` the prefix length.
2. The repeating block has length `n - p`.
3. The exact value is `prefix / 10^p + repeat / (10^p * (10^(n-p) - 1))`.
4. Multiplying the numerator and denominator by `10^p` gives `(full - prefix) / (10^n - 10^p)`.
5. Reducing by the greatest common divisor gives the unique fraction for that split.
6. Taking the smallest reduced denominator over all splits matches the statement's definition of simplest.

| Symbol | Meaning |
|---|---|
| `fullValue` | the whole digit string as an integer |
| `prefixValue` | the digits before the split as an integer |
| `digitCount` | number of digits after the point |
| `splitIndex` | prefix length for the current candidate |

For `0.20...`, split `0` gives `20/99`, while split `1` gives `(20 - 2) / (100 - 10) = 18/90 = 1/5`. The denominator `5` wins. For `0.474612399...`, the best split repeats the final `99`, giving `469866276/990000000 = 1186531/2500000`.

## Code

The split loop builds the candidate numerator and denominator directly.

```cpp
        for (int splitIndex = 0; splitIndex < digitCount; ++splitIndex) {
            if (splitIndex > 0) {
                prefixValue = prefixValue * 10 + static_cast<unsigned long long>(line[start + 1 + splitIndex] - '0');
            }
            unsigned long long numerator = fullValue - prefixValue;
            unsigned long long denominator = powerOfTen[digitCount] - powerOfTen[splitIndex];
            unsigned long long divisor = greatestCommonDivisor(numerator, denominator);
            numerator /= divisor;
            denominator /= divisor;
            if (bestDenominator == 0 || denominator < bestDenominator) {
                bestDenominator = denominator;
                bestNumerator = numerator;
            }
        }
```

The powers of ten are precomputed once, up to eighteen digits.

```cpp
    unsigned long long powerOfTen[maxDigits + 1];
    powerOfTen[0] = 1;
    for (int exponent = 1; exponent <= maxDigits; ++exponent) {
        powerOfTen[exponent] = powerOfTen[exponent - 1] * 10;
    }
```

The greatest common divisor uses the Euclidean algorithm.

```cpp
unsigned long long greatestCommonDivisor(unsigned long long leftValue, unsigned long long rightValue) {
    while (rightValue != 0) {
        unsigned long long remainder = leftValue % rightValue;
        leftValue = rightValue;
        rightValue = remainder;
    }
    return leftValue;
}
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Powers of ten | `O(18)` | `O(18)` |
| One case | `O(18^2)` | `O(1)` |
| `k` cases | `O(k * 18^2)` | `O(1)` |

Total time is `O(k * 18^2)` and total space is constant. A floating-point expansion cannot distinguish these exact fractions and adds rounding error.
