# LPRISON — The Lucky Prisoner (SPOJ)

<https://www.spoj.com/problems/LPRISON/>

## Problem

A prison holds K prisoners, numbered 1 to K, all handcuffed. Officers unlock everyone once, then toggle the cuffs of every prisoner whose number is divisible by 2, then by 3, and so on. Print the fraction of prisoners who end up free.

Input starts with the number of cases T, then one line per case holding K. Blank lines can appear anywhere and carry no data. Output is one line per case: the probability as a decimal with exactly 500 digits after the point.

| Item | Bound |
|---|---|
| Cases T | 1 to 100 |
| Prisoners K | 1 to 10^1000 |
| Digits after the point | exactly 500 |
| Judge limit | 1.584 s to 4.578 s, 1536 MB, 1024 B source |

The 1000-digit K drives the design: no machine integer holds it, so the program needs arbitrary-precision arithmetic.

The sample input:

```
2
5
100
```

The sample output:

```
0.40000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
0.10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
```

## Idea

Think of each handcuff as a light switch that gets flipped once for every divisor of the prisoner's number.

The aha moment: divisors come in pairs, d and K/d, so almost every prisoner is flipped an even number of times. Only perfect squares have an unpaired middle divisor, so exactly floor(sqrt K) prisoners walk free. The probability is floor(sqrt K)/K.

Precision is the hard part, not counting. K has up to 1001 digits and the answer needs 500 correct digits, while a double holds about 16. The program keeps K as a Python big integer, takes its integer square root with Newton's method, divides root times 10^500 by K once, and rounds the last digit from the remainder.

Cost per case: about ten big-number divisions on at most 1001 digits. Simulating the handcuffs one by one would cost 10^1000 steps.

Takeaway: pair the divisors, then spend the precision budget on one exact division.

## Why It Works

1. The first pass unlocks every prisoner, so prisoner n is flipped once per divisor of n, and then once more for each divisor at least 2.
2. A divisor d below sqrt(n) pairs with n/d above it, so those flips cancel in pairs.
3. The pair collapses only when d = n/d, which happens exactly when n is a perfect square.
4. So the number of free prisoners is the count of squares up to K, which is floor(sqrt K).
5. The printed number is floor(sqrt K)/K, shown with 500 decimals and rounded.
6. Rounding looks at twice the remainder: when 2 times the remainder reaches K, the next digit is 5 or more and the last digit goes up.

The main terms:

| Term | Meaning |
|---|---|
| `prisoners` | K, one token of up to 1001 digits |
| `root` | floor(sqrt K) |
| `SCALE` | 10^500, one digit more than the printed fraction |
| `scaled` | the 500 printed digits read as one integer |
| `remainder` | what is left after dividing root times SCALE by K |
| `text` | scaled padded to 501 characters, then split at the point |

A tie happens when the exact value continues with 5 followed by zeros: the remainder is then exactly half of K, and the code rounds up.

A script trace for K=7 and K=5:

```
K=7
  root      = 2
  scaled    = 2857142857...1428  (500 digits)
  remainder = 4
  2*4 = 8 >= 7 -> round up: ...1428 -> ...1429
  printed   = 0.2857142857...1429
K=5
  root      = 2
  scaled    = 4000000000...0000  (500 digits)
  remainder = 0
  2*0 = 0 < 5 -> keep: ...0000
  printed   = 0.4000000000...0000
```

For K=7 the remainder 4 is more than half of 7, so the final digit 8 becomes 9. For K=5 the division is exact and the output is 0.4 followed by zeros.

## Code

**Integer square root.** Newton's method halves the error each step once it is close.

```python
def integer_root(value):
    root = 1 << ((value.bit_length() + 1) // 2)
    while True:
        guess = (root + value // root) // 2
        if guess >= root:
            return root
        root = guess
```

The seed is a power of two near sqrt(K), so about ten iterations finish. The loop stops when the next guess stops shrinking, which is exactly floor(sqrt K).

**Exact quotient and rounding.** One division produces all 500 digits.

```python
    scaled, remainder = divmod(root * SCALE, prisoners)
    if 2 * remainder >= prisoners:
        scaled += 1
```

`divmod` returns the quotient and the remainder in one pass. The test doubles the remainder, so no floating point touches the answer.

**Formatting.** Pad to 501 characters and split before the last 500.

```python
    text = str(scaled).rjust(501, "0")
    lines.append(text[:-500] + "." + text[-500:])
```

For K=1 the quotient is 10^500 and the split prints 1 followed by 500 zeros.

## Complexity

Here d is the digit count of K, at most 1001, and T is the case count.

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Square root | O(d^2 log d) digit work | O(d digits) |
| Division | O(d^2) digit work | O(d digits) |
| Output | O(T * 500) | O(T * 500) |

| Measure | Big O |
|---|---|
| Time | O(T * d^2 log d) |
| Space | O(d + T * 500) |

Simulating every handcuff costs O(K) steps, which is 10^1000 for the largest K. The exact approach costs a few big-number operations per case.
