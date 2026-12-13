# HMBY - Hablu's Notes (SPOJ)

<https://www.spoj.com/problems/HMBY/>

## Problem

Hablu holds A $2 notes, B $4 notes, C $8 notes, D $16 notes and E $32 notes. Any note above $2 can be broken into two notes of half its value. Decide whether he can pay exactly w.

| item | bound |
|---|---|
| A+B+C+D+E | up to 10^9 |
| w | up to 10^7 |

Sample:

```
1 2 3 4 5 2
```

Output:

```
YES
```

## Idea

Every note is a power of two times 2, so every payable amount is even. Breaking is free and unlimited, so the notes can be refined all the way down to $2 notes: the total value V = 2A+4B+8C+16D+32E is the only resource. Any even w with w <= V is payable, and nothing else is.

## Why It Works

1. Each note has an even value, so an odd w can never be paid.
2. Breaking never changes the total value, so w > V is impossible.
3. Break every note down to $2: V/2 notes of $2 cover every even amount up to V, so w <= V is sufficient.
4. Hence the answer is YES exactly when w is even and w <= V.

| term | meaning |
|---|---|
| `total` | V, the value of all notes |
| `w` | price to pay |

## Code

```cpp
    long long total = 2 * a + 4 * b + 8 * c + 16 * d + 32 * e;
```

```cpp
    std::printf("%s\n", w % 2 == 0 && w <= total ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | constant |
| space | O(1) |
