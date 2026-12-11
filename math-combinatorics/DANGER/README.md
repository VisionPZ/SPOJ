# DANGER — Josephus (Danger)

<https://www.spoj.com/problems/DANGER/>

## Problem

Every second person in a circle of n people leaves, starting with person 2. Input numbers have the form `xyez`: first digit x, second digit y, then z zeros (z up to 6), and the last line is `00e0`. Print the surviving position, 1-based.

| item | bound |
|---|---|
| n | below 10^8 |
| zeros z | 0 to 6 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
05e0
01e1
42e0
66e6
00e0
```

Output:

```
3
5
21
64891137
```

## Idea

For the step of 2, the survivor is `J(n) = 2*(n - 2^floor(log2 n)) + 1`: after removing the largest power of two, the position rotates to twice the remainder plus one.

| item | bound |
|---|---|
| n | below 10^8 |

## Why It Works

1. Removing people one by one with a step of two is the classic Josephus recurrence `J(n) = (J(n-1) + 2) mod n`, which has the closed form above.
2. `2^floor(log2 n)` is the largest power of two not exceeding n, computed by repeated doubling.
3. The token `xyez` is parsed as `(10x + y) * 10^z`, and `00e0` is zero, which ends the input.

| term | meaning |
|---|---|
| `persons` | n parsed from the token |
| `highest` | largest power of two at most n |

## Code

```cpp
    long long highest = 1;
    while (highest * 2 <= persons) highest *= 2;
    std::printf("%lld\n", 2 * (persons - highest) + 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log n) | O(1) |

| measure | Big O |
|---|---|
| time | O(log n) per case |
| space | O(1) |
