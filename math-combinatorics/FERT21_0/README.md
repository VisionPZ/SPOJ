# FERT21_0 - Matches (SPOJ)

<https://www.spoj.com/problems/FERT21_0/>

## Problem

Two boxes each hold N matches. A box is chosen uniformly at random N times and one match is taken from it. Print the probability that at the end one box is empty, with all digits of the exact decimal value.

| item | bound |
|---|---|
| cases T | up to 1000 |
| N | 1 to 1000 |

Sample:

```
1
2
```

Output:

```
0.5
```

## Idea

A box can only be empty after N draws if all N draws came from that same box, since it started with exactly N matches. By symmetry the probability is `2 * (1/2)^N = 2^(1-N)`. For `N = 1` this is exactly 1. For `N >= 2`, `2^(1-N) = 5^(N-1) / 10^(N-1)`, so the exact decimal is `0.` followed by the digits of `5^(N-1)` left-padded with zeros to `N-1` fraction digits. The digits of the powers of five are built as decimal strings by repeated multiply-by-five up to the largest N in the input.

## Why It Works

1. One empty box after N draws means all N matches were removed from it, so every draw picked that box.
2. Each draw sequence has probability `(1/2)^N` and exactly two sequences (all left or all right) empty a box, giving `2^(1-N)`.
3. `1/2^k = 5^k / 10^k`, so dividing the exact integer `5^(N-1)` by `10^(N-1)` is a pure decimal shift with no rounding.
4. `5^k < 10^k`, so `5^(N-1)` has at most `N-1` digits and the zero padding is never negative; its last digit is 5, so no trailing zeros need trimming.
5. `N = 1` is the only case where the value is 1, printed as `1` without a decimal point.

| term | meaning |
|---|---|
| `n` | matches per box |
| `powers[k]` | decimal digits of `5^k` |

## Code

```cpp
  for (std::size_t index = digits.size(); index-- > 0;) {
    int value = (digits[index] - '0') * 5 + carry;
    result.push_back(static_cast<char>('0' + value % 10));
    carry = value / 10;
  }
```

```cpp
    const std::string& digits = powers[static_cast<std::size_t>(n - 1)];
    int padding = n - 1 - static_cast<int>(digits.size());
    output += "0.";
    output.append(static_cast<std::size_t>(padding), '0');
    output += digits;
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute powers | O(Nmax^2) digit operations | O(Nmax^2) digits |
| each case | O(N) output digits | O(1) extra |

| measure | Big O |
|---|---|
| time | O(Nmax^2 + total output) |
| space | O(Nmax^2) |
