# MINNUM - Minimum Number (SPOJ)

<https://www.spoj.com/problems/MINNUM/>

## Problem

Each line holds a non-negative decimal integer N; the list ends with a line holding -1. For every N print the smallest count of digits whose digit sum equals N.

| item | bound |
|---|---|
| N | 0 to 10^31 |
| digits of N | at most 32 |

Sample:

```
11
1
-1
```

Output:

```
2
1
```

## Idea

A digit is at most 9, so k digits sum to at most 9k and k must be at least ceil(N/9). The bound is reachable: with k = ceil(N/9) write N = 9k - r for 0 <= r <= 8 and use k-1 digits 9 plus one digit 9-r, which lies in 1..9. For N = 0 the bound is 0 and the output is 0.

N does not fit in 64 bits, so it is read as a token, its decimal digits are kept, and ceil(N/9) is produced by long division: divide the digit string by 9, then add one to the quotient when the remainder is nonzero (the all-9 carry is handled explicitly).

## Why It Works

1. Any k-digit number has digit sum at most 9k, so fewer than ceil(N/9) digits cannot reach N.
2. The construction above reaches N with exactly ceil(N/9) digits for every N > 0, so the bound is tight.
3. Long division of the decimal string by 9 gives q = floor(N/9) and r = N mod 9; incrementing q when r > 0 yields exactly ceil(N/9).
4. For N = 0 the quotient is empty and remainder is 0, so the explicit zero fallback prints 0.

| term | meaning |
|---|---|
| `token` | the raw whitespace-separated token |
| `digits` | the decimal digits found in `token` |
| `remainder` | N mod 9 while scanning |
| `written` | digits stored in `quotient` |

## Code

```cpp
    if (std::strchr(token, '-') != nullptr) break;
    int length = 0;
    for (int index = 0; token[index] != '\0'; index++) {
      if (token[index] >= '0' && token[index] <= '9') digits[length++] = token[index];
    }
```

```cpp
    int remainder = 0;
    int written = 0;
    for (int index = first; index < length; index++) {
      int current = remainder * 10 + (digits[index] - '0');
      int digit = current / 9;
      remainder = current % 9;
      if (written > 0 || digit > 0) quotient[written++] = static_cast<char>('0' + digit);
    }
```

```cpp
    if (remainder > 0) {
      int position = written - 1;
      while (position >= 0 && quotient[position] == '9') {
        quotient[position] = '0';
        position--;
      }
      if (position >= 0) {
        quotient[position] = static_cast<char>(quotient[position] + 1);
      } else {
        std::memmove(quotient + 1, quotient, static_cast<size_t>(written));
        quotient[0] = '1';
        written++;
      }
    }
    if (written == 0) quotient[written++] = '0';
```

## Complexity

| phase | time | space |
|---|---|---|
| one number | O(D), D digits | O(1) |
| whole input | O(total digits) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1), fixed 256-byte buffers |
