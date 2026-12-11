# ANARC08B - Adding Sevens (SPOJ)

<https://www.spoj.com/problems/ANARC08B/>

## Problem

Each decimal digit is displayed on a seven-segment display whose lit segments form a 7-bit number, the display code, written with three decimal places. A line `A+B=` holds the concatenated display codes of two positive integers, and the input ends with `BYE`. For every line print `A+B=C` where C is the display code of the sum.

| item | bound |
|---|---|
| a, b | 0 < a, b < a + b < 10^9 |
| display code | 000 to 127, three decimal digits |
| test cases | until the line BYE |
| judge limit | 1 s, 1536 MB |

Sample:

```
010079010+010079=
106010+010=
BYE
```

Output:

```
010079010+010079=010106106
106010+010=106093
```

## Idea

Tabulate the ten display codes in digit order. Decode a code string by scanning it in groups of three characters, mapping each group to its digit and appending it to a decimal number. Add the two numbers, render the sum as ordinary decimal digits and encode every digit back through the table.

| digit | code | digit | code |
|---|---|---|---|
| 0 | 063 | 5 | 103 |
| 1 | 010 | 6 | 119 |
| 2 | 093 | 7 | 011 |
| 3 | 079 | 8 | 127 |
| 4 | 106 | 9 | 107 |

## Why It Works

1. Every display code has exactly three digits, so the code string splits uniquely into groups of three.
2. The ten codes are distinct, so each group maps to exactly one numeral.
3. Building the value as `value * 10 + digit` gives the integer the displays show, including leading zero displays.
4. Rendering the sum in decimal and encoding each digit reproduces the sum's display string with no leading zeros, which is the required right-justified form.

| term | meaning |
|---|---|
| `CODES` | display code of each digit 0 to 9 |
| `decode` | code string to integer |
| `print_encoded` | integer to code string |

## Code

```cpp
int code_to_digit(const char *group) {
    for (int digit = 0; digit < 10; ++digit) {
        if (std::strncmp(group, CODES[digit], 3) == 0) {
            return digit;
        }
    }
    return 0;
}
```

```cpp
        const long long total = decode(line) + decode(second);
        std::printf("%s+%s=", line, second);
        print_encoded(total);
        std::printf("\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(digits) | O(1) |
| all lines | O(total input length) | O(1) |
