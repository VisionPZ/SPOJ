# NEG2 — The Moronic Cowmpouter (SPOJ)

<https://www.spoj.com/problems/NEG2/>

## Problem

Convert a single integer to its base −2 representation using only the digits
0 and 1, with no sign bit.

Input: one integer `n` between −2 000 000 000 and 2 000 000 000.
Output: its base −2 representation as a string of 0s and 1s, no leading zeros
(except `0` itself).

| item | bound |
|---|---|
| `n` | −2 000 000 000 ≤ n ≤ 2 000 000 000 |
| judge limits | 0.367 s, 1536 MB, 50 000 B |

Sample in, sample out:

```
2
```

```
110
```

`110` means `1 * (−2)^2 + 1 * (−2)^1 + 0 * (−2)^0 = 4 − 2 = 2`.

## Idea

Divide by −2 repeatedly and adjust when the remainder turns negative. Standard
integer division in C++ rounds toward zero, so `n % -2` can be −1, which is
not a valid digit. Adding 2 to the remainder and incrementing the quotient by
1 keeps the equation balanced without changing the represented value. The loop
runs at most 33 steps because each division halves the absolute value.

## Why It Works

1. Every integer `n` can be written as `q * (−2) + r` where `r` is 0 or 1.
   The remainder `r` is the digit for the current position, while `q` is the
   value for the next position to the left.
2. C++ division by a negative divisor with a negative dividend can produce a
   negative remainder. The identity `q * (−2) + r = (q + 1) * (−2) + (r + 2)`
   converts any remainder to 0 or 1 without changing `n`.

| term | meaning |
|---|---|
| `n % -2` | remainder of the current division step, can be −1 |
| `n / -2` | quotient passed to the next step |
| `remainder < 0` | triggers the fix that keeps digits in {0, 1} |
| `remainder += 2` | brings the remainder into 0…1 |
| `n += 1` | compensates so the total value stays the same |

Worked example for `n = 3`:

```
n   n % -2   adjust   digit   n / -2   adjust   n
3    1        —        1       -1       —       -1
-1   1        —        1        0       —        0
```

Digits (least to most): `1, 1`. Reverse: `111`.
`1 * (−2)^2 + 1 * (−2)^1 + 1 = 4 − 2 + 1 = 3`.

Worked example for `n = −3`:

```
n   n % -2   adjust     digit   n / -2   adjust   n
-3  -1       +2 → 1     1        1       +1 → 2   2
 2   0       —          0       -1       —       -1
-1  -1       +2 → 1     1        0       +1 → 1   1
 1   1       —          1        0       —        0
```

Digits: `1, 0, 1, 1`. Reverse: `1101`.
`1 * (−8) + 1 * 4 + 0 * (−2) + 1 * 1 = −8 + 4 + 0 + 1 = −3`.

## Code

**Digit loop.** Extracts one binary digit per iteration, least significant
first.

```cpp
    while (value != 0) {
      int remainder = value % -2;
      value = value / -2;
      if (remainder < 0) {
        remainder += 2;
        value += 1;
      }
      outputBuffer[outputLength++] = char('0' + remainder);
    }
```

The adjustment `value += 1` is the carry. The loop runs at most 33 times.

**Reversal.** Digits are collected backwards, so the buffer is reversed in
place before output.

```cpp
    int i = 0;
    int j = outputLength - 1;
    while (i < j) {
      char swapValue = outputBuffer[i];
      outputBuffer[i] = outputBuffer[j];
      outputBuffer[j] = swapValue;
      i += 1;
      j -= 1;
    }
```

**Output.** A trailing newline is appended, and the buffer is written in one
`fwrite` call.

```cpp
  outputBuffer[outputLength++] = '\n';
  fwrite(outputBuffer, 1, size_t(outputLength), stdout);
```

## Complexity

| phase | time | space |
|---|---|---|
| input | one `fscanf` of a 10-digit token | − |
| conversion | at most 33 loop iterations | 64 bytes stack |
| reversal | at most 16 swaps | − |
| output | one `fwrite` of at most 34 bytes | − |
| total | O(log &#124;n&#124;) | O(log &#124;n&#124;) |

| measure | Big O |
|---|---|
| time | O(log &#124;n&#124;) |
| space | O(log &#124;n&#124;) |

Base 2 conversion also runs in O(log n) time but uses a sign bit for negative
numbers. Base −2 packs both signs into the same number of bits because the
place values alternate sign, effectively doubling the range per position.