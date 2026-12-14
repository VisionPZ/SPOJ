# GCDSQF - GCD Square Free (SPOJ)

<https://www.spoj.com/problems/GCDSQF/>

## Problem

Two square-free numbers A and B arrive as bit strings. The i-th character from the left is 1 exactly when the i-th prime divides the number. Print gcd(A + B, lcm(A, B)) in the same encoding, `relatively prime` when it is 1, or decimal when it is not square-free.

The input holds T followed by T pairs of lines, one A and one B per pair. The strings may carry extra zeros. The answer keeps leading zeros that place a prime and drops trailing zeros.

| item | bound |
|---|---|
| cases T | up to 100 |
| length of A and B | up to 1000 characters |
| time limit | 0.100 s |
| memory limit | 1536 MB |
| source limit | 6000 B |

Sample input:

```
2
000111
101
11
011
```

Sample output:

```
relatively prime
01
```

## Idea

The answer is the shared part of the two strings: gcd(A + B, lcm(A, B)) equals gcd(A, B). Picture two guest lists: only names on both lists enter the result. A prime that divides A and B divides A + B and lcm(A, B). A prime that divides only one of them cannot divide A + B. The lcm is square-free, so no repeated prime can slip into the gcd either.

The program ANDs the two strings position by position, remembers the last position where both have a 1, and prints the AND up to that position. One comparison per character gives O(len A + len B) per case. Converting to decimal first is slower: products of hundreds of primes need big-integer arithmetic, while the string scan touches each character once.

## Why It Works

1. If a prime p divides both A and B, then p divides A + B and p divides lcm(A, B).
2. If p divides only A, then p does not divide A + B, because B is not a multiple of p.
3. Every prime of lcm(A, B) comes from A or B, so only the shared primes can divide both A + B and the lcm.
4. A and B are square-free, so each shared prime appears once and the gcd is their product, which is gcd(A, B).
5. Both strings place the same prime at the same position, so the AND of the strings lists exactly the shared primes.

| term | meaning |
|---|---|
| A, B | square-free numbers given as prime bit strings |
| position i | the i-th prime: 2, 3, 5, 7, 11, ... |
| AND | a 1 only where both strings have a 1 |

Worked example, produced by the same encoding:

| A | value | B | value | gcd | output |
|---|---|---|---|---|---|
| 101 | 10 | 111 | 30 | 10 | 101 |
| 1001 | 14 | 0101 | 21 | 7 | 0001 |
| 11 | 6 | 011 | 15 | 3 | 01 |

The first row: 10 + 30 = 40 and lcm(10, 30) = 30, so gcd(40, 30) = 10 = 2 × 5, printed as 101. The third row is the sample pair. A leading zero marks a missing prime, so 0001 means the fourth prime, 7. The result is always square-free, so the decimal branch of the statement never prints.

## Code

Reading one pair into fixed buffers; the width 1000 matches the stated bound:
```cpp
    if (std::scanf("%1000s", firstNumber) != 1) return 0;
    if (std::scanf("%1000s", secondNumber) != 1) return 0;
```
The width prevents overflow on a 1000-character token, and each read is checked.

The scan finds the last shared 1; a shorter string contributes 0 beyond its end:
```cpp
    int totalLength = firstLength > secondLength ? firstLength : secondLength;
    int lastCommon = -1;
    for (int index = 0; index < totalLength; index++) {
      char firstBit = index < firstLength ? firstNumber[index] : '0';
      char secondBit = index < secondLength ? secondNumber[index] : '0';
      if (firstBit == '1' && secondBit == '1') lastCommon = index;
    }
```
The loop stops at the longer string, and the missing tail of the shorter one counts as zero.

Printing repeats the AND up to that last shared position:
```cpp
    for (int index = 0; index <= lastCommon; index++) {
      char firstBit = index < firstLength ? firstNumber[index] : '0';
      char secondBit = index < secondLength ? secondNumber[index] : '0';
      std::putchar(firstBit == '1' && secondBit == '1' ? '1' : '0');
    }
```
The bound `lastCommon` drops trailing zeros, while index 0 keeps the position of prime 2.

## Complexity

| phase | time | space |
|---|---|---|
| read one pair | O(len A + len B) | O(1) |
| find last shared 1 | O(max(len A, len B)) | O(1) |
| print answer | O(answer length) | O(1) |
| whole input | O(total characters) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |

A decimal conversion needs big-integer arithmetic on products of up to 1000 primes; the string scan does one comparison per character.
