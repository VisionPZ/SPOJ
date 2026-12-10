# CFRAC2 — Continuous Fractions Again (SPOJ)

<https://www.spoj.com/problems/CFRAC2/>

## Problem

A continued fraction is drawn as ASCII art. Each level has a numerator on one line, a horizontal bar on the next line, and the denominator below the bar. The integer part of the level sits to the left of the `+` on the bar line. The task is to read one such drawing and print its value as an ordinary fraction `p / q`.

Input: repeated cases. Each case starts with `m n`, the number of rows and columns, followed by `m` lines of `n` characters. A line `0 0` ends the input.

Output: one line per case with `p q`, where `p > q > 0` and `p < 10^20`.

| Quantity | Bound |
|---|---|
| Numerator | `p < 10^20` |
| Time limit | 3000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
9 17
..........1......
2.+.-------------
............1....
....4.+.---------
..............1..
........1.+.-----
................1
............5.+.-
................1
5 10
......1...
1.+.------
.........1
....11.+.-
.........1
0 0
```

Sample output:

```text
75 34
13 12
```

## Idea

Parse the drawing as nested blocks, then evaluate from the bottom upward. A block is a numerator line, a bar line with an integer part, and a child block below it. The value of a block is `integer + numerator / childValue`.

The last row is a plain integer. Moving upward, each step combines the stored child fraction with one integer and one numerator. All values fit in a 128-bit integer, so no floating point is needed. Reading the picture is the only unusual part; the arithmetic is one multiply-add per level.

## Why It Works

1. The top row of a block is the numerator, centered over the bar below.
2. The next row contains the integer part before `+` and the bar after it.
3. The child block starts on the row after the bar.
4. A block's value is `a + numerator / child`, where `child` is already a fraction `p / q`.
5. That equals `(a * childNumerator + numerator * childDenominator) / childNumerator`.
6. The recursion stops at the final plain integer row.

| Symbol | Meaning |
|---|---|
| `diagramRows` | the ASCII lines of one case |
| `integerPart` | number before `+` on a bar line |
| `numeratorPart` | number on the line above the bar |
| `child` | fraction represented by the rows below the bar |

For the first sample case, the drawing is `2 + 1/(4 + 1/(1 + 1/(5 + 1)))`. Working upward: `5 + 1 = 6`, `1 + 1/6 = 7/6`, `4 + 6/7 = 34/7`, `2 + 7/34 = 75/34`. The answer is `75 34`.

## Code

The parser decides whether the next row is a bar or the terminal integer.

```cpp
Fraction parseExpression(int row) {
    if (row + 1 >= rowCount || !rowHasPlus(row + 1)) {
        Fraction terminal;
        terminal.numerator = digitsInRow(diagramRows[row]);
        terminal.denominator = 1;
        return terminal;
    }
    Wide integerPart = integerBeforePlus(diagramRows[row + 1]);
    Wide numeratorPart = digitsInRow(diagramRows[row]);
    Fraction child = parseExpression(row + 2);
    Fraction result;
    result.numerator = integerPart * child.numerator + numeratorPart * child.denominator;
    result.denominator = child.numerator;
    Wide divisor = greatestCommonDivisor(result.numerator, result.denominator);
    result.numerator /= divisor;
    result.denominator /= divisor;
    return result;
}
```

Digits are read from the whole numerator row, and the integer part is read before the `+`.

```cpp
Wide digitsInRow(const std::string &row) {
    Wide value = 0;
    for (size_t index = 0; index < row.size(); ++index) {
        char character = row[index];
        if (character >= '0' && character <= '9') {
            value = value * 10 + static_cast<Wide>(character - '0');
        }
    }
    return value;
}

Wide integerBeforePlus(const std::string &row) {
    Wide value = 0;
    for (size_t index = 0; index < row.size() && row[index] != '+'; ++index) {
        char character = row[index];
        if (character >= '0' && character <= '9') {
            value = value * 10 + static_cast<Wide>(character - '0');
        }
    }
    return value;
}
```

The writer prints a 128-bit value digit by digit into the output block.

```cpp
void writeWide(Wide value) {
    if (value == 0) {
        writeByte('0');
        return;
    }
    char digits[48];
    int digitCount = 0;
    while (value > 0) {
        digits[digitCount++] = static_cast<char>('0' + static_cast<int>(value % 10));
        value /= 10;
    }
    while (digitCount > 0) {
        writeByte(digits[--digitCount]);
    }
}
```

## Complexity

Let `k` be the number of fraction levels and `d` the number of digits in the largest value.

| Phase | Time | Space |
|---|---|---|
| Parse one drawing | `O(m n)` | `O(m n)` |
| One multiply-add per level | `O(k d)` | `O(d)` |
| One case | `O(m n + k d)` | `O(m n)` |

Total time is proportional to the drawing size plus big-integer arithmetic, and total space is the drawing buffer. Evaluating from the top would need a different denominator at every level and is harder to keep exact.
