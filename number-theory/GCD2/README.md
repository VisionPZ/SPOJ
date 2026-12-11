# GCD2 - GCD2 (SPOJ)

<https://www.spoj.com/problems/GCD2/>

## Problem

Compute gcd(A, B) where A fits in a small integer (0 to 40000) and B is a
decimal number with up to 250 digits. Source limit is 1000 bytes.

| item | bound |
|---|---|
| pairs per file | first input line |
| A | 0 to 40000 |
| B | A to less than 10^250 |

Sample:

```
2
2 6
10 11
```

Output:

```
2
1
```

## Idea

Read B as a string and reduce it modulo A digit by digit, then run Euclid on
(A, B mod A). The special case A == 0 returns B itself, printed as read.

## Why It Works

1. gcd(A, B) = gcd(A, B mod A), and B mod A can be computed from the decimal
   digits with remainder = (remainder*10 + digit) mod A.
2. Euclid on two machine integers finishes the job.
3. gcd(0, B) = B, and B can exceed 64 bits, so the A == 0 branch prints the
   decimal string directly.
4. Leading zeros are trimmed in that branch so the value is printed canonically.

| term | meaning |
|---|---|
| `small` | A |
| `big` | B as a character string |

## Code

```cpp
    int remainder = 0;
    for (int index = 0; big[index] != '\0'; index++) {
      remainder = (remainder * 10 + (big[index] - '0')) % small;
    }
```

```cpp
    if (small == 0) {
      int start = 0;
      while (big[start] != '\0' && big[start + 1] != '\0' && big[start] == '0')
        start++;
      std::printf("%s\n", big + start);
      continue;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(digits of B + log A) | O(digits of B) |
| all pairs | O(total digits) | O(250) |

| measure | Big O |
|---|---|
| time | linear in the digits of B |
| space | O(250) |
