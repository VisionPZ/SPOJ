# PAIRINT — Pairs of Integers (SPOJ)

<https://www.spoj.com/problems/PAIRINT/>

## Problem

For a given N, list every pair (X, Y) such that X + Y = N and Y is X with exactly one digit struck out. X has at least two digits and starts with a non-zero digit. Y has one digit fewer and may start with zero, so `301 + 01 = 302` is a valid pair.

Input starts with the test count t, then one N per line. For each case, print the number of pairs, then the pairs sorted by X in the form `X + Y = N`.

| Item | Bound |
|---|---|
| test cases t | 1 ≤ t ≤ 20 |
| N | 10 ≤ N ≤ 10⁹ |
| digits of X | 2 to 10 |
| judge limits | 1 s, 1536 MB, 10000 B source |

The small t and the digit bound mean each case can be solved by examining a few hundred digit splits.

The sample:

```
2
302
11
```

```
5
251 + 51 = 302
275 + 27 = 302
276 + 26 = 302
281 + 21 = 302
301 + 01 = 302
1
10 + 1 = 11
```

## Idea

Deleting one digit from X is like removing one column from a long addition: the remaining columns still line up, so the missing column can be solved from the sum.

Write the first number as `X = H·10^(k+1) + d·10^k + T`, where `d` is the removed digit, `k` is the number of digits to its right, `T` is that suffix and `H` is the prefix. Then `Y = H·10^k + T`, and the sum becomes `N = (11H + d)·10^k + 2T`. For each `k` and `d`, dividing N by `10^k` gives at most two candidate values of `11H + d`, and each candidate yields H and T directly. That is about 200 candidates per case, each checked against the definition.

Trying every X from 10 to N instead costs O(N) per case, up to 10⁹ steps.

The takeaway: one digit split turns the search into constant work.

## Why It Works

1. Every X with the digit at position k removed has the form `H·10^(k+1) + d·10^k + T` with `0 ≤ T < 10^k`, and every such form is a valid digit string once H and d are not both zero.
2. Removing that digit gives `Y = H·10^k + T`.
3. Adding the two gives `N = (11H + d)·10^k + 2T`.
4. Since `0 ≤ 2T < 2·10^k`, the integer `11H + d` is either `N div 10^k` (when `2T = N mod 10^k`) or one less (when `2T = N mod 10^k + 10^k`).
5. For each candidate, `11H + d ≡ d (mod 11)`, so H exists exactly when the candidate minus d is a non-negative multiple of 11.
6. Every pair appears for its own k and d, so the enumeration is complete. Two removals can describe the same X when X repeats a digit, so pairs are deduplicated and sorted by X.

| Term | Meaning |
|---|---|
| `X` | the longer number, printed first |
| `Y` | X with one digit removed |
| `k` | digits to the right of the removed digit |
| `d` | the removed digit |
| `H` | prefix left of the removed digit |
| `T` | suffix right of the removed digit |

A script-traced run for N = 302 shows the five accepted splits:

```
k   d   q   r   branch   H   T   X     Y
0   5   302 0   r even   27  0   275   27
1   7   30  2   r+10^k   2   6   276   26
1   8   30  2   r even   2   1   281   21
2   2   3   2   r+10^k   0   51  251   51
2   3   3   2   r even   0   1   301   1
pairs: [(251, 51), (275, 27), (276, 26), (281, 21), (301, 1)]
```

The last pair prints Y as `01`, because Y keeps the digit count of X minus one.

## Code

**Candidate builder.** One split produces X and Y, then the definition is checked directly:

```cpp
void consider(long long prefix, int removedDigit, int suffixDigits, long long suffix,
              long long target) {
  long long first = prefix * powerOfTen[suffixDigits + 1]
                  + (long long)removedDigit * powerOfTen[suffixDigits] + suffix;
  long long second = prefix * powerOfTen[suffixDigits] + suffix;
  if (first < 10 || first + second != target) return;
  if (prefix == 0 && removedDigit == 0) return;
  addPair(first, second, digitCount(first) - 1);
}
```

The leading-zero check keeps X at two digits with a non-zero first digit.

**Digit split loop.** For each suffix length and removed digit, the two possible remainders give two candidate prefixes:

```cpp
  for (int suffixDigits = 0; suffixDigits <= 9; ++suffixDigits) {
    long long base = powerOfTen[suffixDigits];
    long long quotient = target / base;
    long long remainder = target % base;
    for (int removedDigit = 0; removedDigit <= 9; ++removedDigit) {
      if (remainder % 2 == 0) {
        long long prefixEleven = quotient - removedDigit;
        if (prefixEleven >= 0 && prefixEleven % 11 == 0) {
          consider(prefixEleven / 11, removedDigit, suffixDigits, remainder / 2, target);
        }
      }
      if (quotient >= 1) {
        long long doubledSuffix = remainder + base;
        if (doubledSuffix % 2 == 0) {
          long long prefixEleven = quotient - 1 - removedDigit;
          if (prefixEleven >= 0 && prefixEleven % 11 == 0) {
            consider(prefixEleven / 11, removedDigit, suffixDigits, doubledSuffix / 2, target);
          }
        }
      }
    }
  }
```

**Zero-padded second number.** Y is stored as text with exactly the digit count of X minus one:

```cpp
  char reversed[16];
  int length = 0;
  long long value = second;
  do {
    reversed[length++] = (char)('0' + value % 10);
    value /= 10;
  } while (value > 0);
  while (length < secondDigits) reversed[length++] = '0';
```

**Deduplicate, sort, print.** Insertion sort keeps the required ascending X order:

```cpp
  for (int index = 1; index < pairCount; ++index) {
    IntegerPair key = pairs[index];
    int position = index - 1;
    while (position >= 0 && pairs[position].first > key.first) {
      pairs[position + 1] = pairs[position];
      --position;
    }
    pairs[position + 1] = key;
  }
  printf("%d\n", pairCount);
  for (int index = 0; index < pairCount; ++index) {
    printf("%lld + %s = %lld\n", pairs[index].first, pairs[index].secondText, target);
  }
```

**Input loop.** One N per line, handled independently:

```cpp
  int testCount = 0;
  if (scanf("%d", &testCount) != 1) return 0;
  while (testCount-- > 0) {
    long long target = 0;
    if (scanf("%lld", &target) != 1) return 0;
    solveCase(target);
  }
```

## Complexity

Each case tries 10 suffix lengths and 10 removed digits, with two candidates each.

| Phase | Time | Space |
|---|---|---|
| read one N | O(1) | O(1) |
| candidate loop | 200 splits, O(1) each | O(1) |
| deduplicate | O(p²) for p pairs, p ≤ 200 | O(p) |
| sort and print | O(p² + output) | O(p) |
| total | O(t · digits) with a constant 200 | O(1) |

| Measure | Big O |
|---|---|
| Time | O(t · log N) |
| Space | O(1) |

Enumerating every X from 10 to N costs O(N) per case, while the digit split settles each case in a constant number of steps.
