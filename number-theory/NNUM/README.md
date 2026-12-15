# NNUM - N Num (SPOJ)

<https://www.spoj.com/problems/NNUM/>

## Problem

Count the positive N-digit Narcissistic numbers: numbers that equal the sum of their own digits each raised to the power N. For example 8208 = 8^4 + 2^4 + 0^4 + 8^4.

| item | bound |
|---|---|
| N | 1 to 8 |
| time limit | 0.1 s |

Sample: input `1`, output `9`.

## Idea

The power sum of a number depends only on its multiset of digits. So enumerate every non-increasing digit sequence of length N, which represents each multiset exactly once, and carry the running sum S = Σ d^N down the recursion. Keep a multiset when S has exactly N digits and the digit multiset of S equals the chosen one.

## Why It Works

1. Every N-digit number has exactly one non-increasing arrangement of its digits, so the enumeration visits every digit multiset once.
2. For a fixed multiset S is fixed; a number built from that multiset is Narcissistic exactly when it equals S.
3. S is a single number, so each multiset contributes at most one hit and nothing is counted twice.
4. S must lie in [10^(N-1), 10^N), which makes it N-digit; comparing the digit tally of S with the multiset is then necessary and sufficient.

| term | meaning |
|---|---|
| `sum` | running power sum S of the chosen digits |
| `tally` | count of each digit in the current multiset |
| `lowerBound`, `upperBound` | 10^(N-1) and 10^N |

## Code

The multiset recursion with the running power sum:

```cpp
int enumerateMultisets(int position, int maximum, long long sum) {
  if (position == length) {
    if (sum < lowerBound || sum >= upperBound) {
      return 0;
    }
    return sameDigits(sum) ? 1 : 0;
  }
  int total = 0;
  for (int digit = maximum; digit >= 0; --digit) {
    chosen[position] = digit;
    ++tally[digit];
    total += enumerateMultisets(position + 1, digit, sum + digitPower[digit]);
    --tally[digit];
  }
  return total;
}
```

The digit check that accepts S only when its digits are the chosen multiset:

```cpp
bool sameDigits(long long value) {
  int seen[10] = {0};
  for (int index = 0; index < length; ++index) {
    ++seen[value % 10];
    value /= 10;
  }
  if (value != 0) {
    return false;
  }
  for (int digit = 0; digit < 10; ++digit) {
    if (seen[digit] != tally[digit]) {
      return false;
    }
  }
  return true;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one N | O(C(N+9,9) · N) | O(N) |

| measure | Big O |
|---|---|
| time | at most 24310 multisets for N = 8 |
| space | O(1) |
