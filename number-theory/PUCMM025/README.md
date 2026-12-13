# PUCMM025 - Divisor Digits (SPOJ)

<https://www.spoj.com/problems/PUCMM025/>

## Problem

For every number read until EOF, print how many of its digits divide the number, counting all occurrences of such digits.

| item | bound |
|---|---|
| cases | until EOF, no count given |
| number | 1 to 10^240 (at most 241 digits) |
| time limit | 0.207 s |
| source limit | 50000 B |
| memory limit | 1536 MB |

Sample:

```
12345
661232
312
730000000
```

Output:

```
3
3
3
0
```

## Idea

The number does not fit in any integer type, so it stays a string and each digit is judged by the decimal divisibility rules: 1 always divides, 2 and 5 depend on the last digit, 4 on the last two, 8 on the last three, 3 and 9 on the digit sum, 6 on 2 and 3 together, and 7 on a modular scan. One pass collects the digit sum and the remainder modulo 7, the rule results are stored per digit, and a second pass counts the occurrences of every digit whose flag is set.

## Why It Works

1. Each rule is the standard decimal criterion: `10^k` is 0 modulo 2, 4, 5 and 8 at the matching suffix length, and 1 modulo 3 and 9, so only the suffix or the digit sum can change the remainder.
2. The remainder modulo 7 is accumulated as `(remainder * 10 + digit) % 7` over the whole string, which is exactly the value of the number modulo 7.
3. Digit 0 has flag false, so a zero is never counted as a divisor, matching the undefined division by zero.
4. The counting pass visits every character, so repeated digits are counted once per occurrence, and leading zeros do not change any flag.

## Code

```cpp
      digitSum += digit;
      remainderSeven = (remainderSeven * 10 + digit) % 7;
```

```cpp
      int digit = number[index] - '0';
      if (divides[digit]) count++;
```

## Complexity

| phase | time | space |
|---|---|---|
| one number | O(L) | O(1) |
| whole input | O(total digits) | O(1) |

`L` is the number of digits of one number.
