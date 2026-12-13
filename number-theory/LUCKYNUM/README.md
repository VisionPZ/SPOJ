# LUCKYNUM - Lucky Numbers (SPOJ)

<https://www.spoj.com/problems/LUCKYNUM/>

## Problem

A lucky number here is a decimal number made of some 8s followed by some 6s, at least one digit long. Given X, find the smallest lucky number of at most 200 digits divisible by X, or -1 if none exists.

| item | bound |
|---|---|
| cases T | up to 20 |
| X | 2 to 9999 |
| digits of S | at most 200 |
| time limit | 1 s |

Sample:

```
4
6
8
43
5
```

Output:

```
6
8
86
-1
```

## Idea

Every lucky number has the shape `8^a 6^b` with `a + b = L` digits. Enumerate lengths `L` from 1 to 200, and inside each length the number of 8s `a` from 0 upward. Maintain the residues of `8^a`, `6^b` and `10^b` modulo X so each candidate costs one multiplication and one modulo. The first candidate with residue 0 is the answer, because the enumeration follows numeric order.

## Why It Works

1. Every lucky number is exactly `8...86...6`, so the pairs `(L, a)` cover the whole search space.
2. Shorter numbers are smaller; among equal lengths, a smaller `a` puts a 6 where the other number has an 8, so the first difference is smaller.
3. `S = 8^a * 10^b + 6^b` as integers, so `S mod X = (r8[a] * pow10[b] + r6[b]) mod X` is an exact residue test.
4. The enumeration is exhaustive up to 200 digits, so a miss means no lucky number of at most 200 digits is divisible by X.

| term | meaning |
|---|---|
| `eight[a]` | residue of the a-digit repunit times 8 |
| `six[b]` | residue of the b-digit all-6 number |
| `power[b]` | residue of `10^b` |

## Code

Residue tables for one X:

```cpp
    eight[0] = 0;
    six[0] = 0;
    power[0] = 1 % x;
    for (int index = 1; index <= 200; index++) {
      eight[index] = (eight[index - 1] * 10 + 8) % x;
      six[index] = (six[index - 1] * 10 + 6) % x;
      power[index] = (power[index - 1] * 10) % x;
    }
```

First divisible candidate in numeric order:

```cpp
    for (int length = 1; length <= 200 && !found; length++) {
      for (int eights = 0; eights <= length; eights++) {
        int sixes = length - eights;
        if ((eight[eights] * power[sixes] + six[sixes]) % x == 0) {
          std::string answer(eights, '8');
          answer.append(sixes, '6');
          std::printf("%s\n", answer.c_str());
          found = true;
          break;
        }
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one X | O(200^2) | O(200) |
| whole input | O(T * 200^2) | O(200) |

| measure | Big O |
|---|---|
| time | quadratic in the digit cap |
| space | linear in the digit cap |
