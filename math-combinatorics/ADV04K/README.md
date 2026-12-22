# ADV04K — Calculator (SPOJ)

<https://www.spoj.com/problems/ADV04K/>

## Problem

Each test case gives two binary strings of length at most 100 and one operator (`+`, `-`, or `*`).
The strings encode numbers in Petya's hidden positional base `b` with digits in `{0, 1}`.
Output the canonical `{0, 1}` representation of the result for up to 1,000 test cases.

## Idea

The sample equation `1 + 1 = 1100` forces `b^3 + b^2 = 2`.
Complex base `b = -1 + i` satisfies this relation and matches all five sample lines.
Its conjugate `-1 - i` gives the same arithmetic because complex conjugation fixes real `{0, 1}` coefficients.

The table below lists each sample expression evaluated in base `b = -1 + i`.

| Expression | Value in `Z[i]` | Canonical digits |
| :--- | :--- | :--- |
| `11 - 11` | `0` | `0` |
| `1 + 1` | `2` | `1100` |
| `1100 * 1100` | `4` | `111010000` |
| `1101 - 11` | `3 - i` | `111010110` |
| `111 * 1` | `-i` | `111` |

Every sample result matches the exact Gaussian integer value converted back into base `-1 + i`.

Rather than converting operands to Gaussian integers and needing 128-bit components, work directly with polynomial coefficients.
Store only the positions of `'1'` bits from the least significant end.
Add or subtract matching indices for `+` and `-`, or accumulate pairwise index sums `i + j` for `*`.

## Why It Works

Base `b = -1 + i` is a root of the quadratic `b^2 + 2b + 2 = 0`.
Rearranging gives the exact rewrite identity `2 = -2b - b^2`.
Any integer coefficient `value` decomposes as `value = bit + 2 * carry` with `bit` in `{0, 1}` and signed integer `carry`.

Replacing `value * b^idx` with `bit * b^idx - 2 * carry * b^(idx+1) - carry * b^(idx+2)` leaves the complex value unchanged.
Because `value and 1` yields `0` or `1` in two's complement, `value - bit` is always even.
Using signed integer division `div 2` handles positive and negative coefficients identically without right-shift bugs.

The carry recurrence satisfies `lambda^2 + lambda + 1/2 = 0`, whose roots have modulus `1 / sqrt(2) < 1`.
Its impulse response has absolute sum `10/3`, so every carry stays bounded even when multiplying two 100-bit all-ones strings.
Since input degree is at most 198, carries decay below 1 well before index 300.

Clearing `coeffs[idx] = 0` inside the normalization sweep erases all state before the next test case.
Scanning downward from the highest set bit suppresses leading zeros and prints `0` when no bit remains.

## Code

The normalization loop converts raw signed polynomial coefficients into canonical `{0, 1}` digits in one forward pass:

```nim
    var idx = 0
    var lastNonZero = -1
    while idx <= maxIndex:
      let value = int(coeffs[idx])
      coeffs[idx] = 0
      if value != 0:
        let bit = value and 1
        let carry = (value - bit) div 2
        if carry != 0:
          coeffs[idx + 1] -= int32(carry * 2)
          coeffs[idx + 2] -= int32(carry)
          if idx + 2 > maxIndex:
            maxIndex = idx + 2
        if bit != 0:
          lastNonZero = idx
          digits[idx] = '1'
        else:
          digits[idx] = '0'
      else:
        digits[idx] = '0'
      inc idx
```

Each iteration fixes one digit, propagates the signed carry two positions ahead, and resets the consumed slot to zero.

## Complexity

Let `L <= 100` be the maximum operand length and `T <= 1000` be the test case count.

- **Time:** `O(L)` per addition or subtraction and `O(L^2)` per multiplication, plus `O(L)` for carry normalization. Total runtime is `O(T * L^2)`.
- **Space:** `O(L)` fixed arrays for bit positions, signed coefficients, and output digits, plus buffered standard I/O.
