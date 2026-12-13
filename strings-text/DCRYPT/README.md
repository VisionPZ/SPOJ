# DCRYPT - Decrypt (SPOJ)

<https://www.spoj.com/problems/DCRYPT/>

## Problem

Each test case gives a key K and an encrypted message S over `a-z`, `A-Z` and `.` (an encrypted space). Letters are shifted forward by K inside their own case, and the case is flipped when K is at least 26.

| item | bound |
|---|---|
| cases T | up to 20 |
| key | 0 to 51 |
| message length | up to 100000 |

Sample:

```
1
2
dsz.dsf
```

Output:

```
fub fuh
```

## Idea

Reduce the key to `shift = K % 26` and a flag `invert = K >= 26`. One pass over the message: `.` becomes a space, a letter moves `shift` positions inside its case, and `invert` swaps the case afterwards.

## Why It Works

1. Shifting by K and shifting by `K % 26` land on the same letter, because the alphabet has 26 letters.
2. Keeping the case for K below 26 and flipping it for K at least 26 is exactly the two rules of the statement.
3. The transformation is per character, so test cases are independent and one buffer can be rewritten in place.

| term | meaning |
|---|---|
| `shift` | K modulo 26 |
| `invert` | whether the case is flipped |

## Code

```cpp
    int shift = key % 26;
    bool invert = key >= 26;
```

```cpp
      char shifted = static_cast<char>(base + (current - base + shift) % 26);
```

## Complexity

| phase | time | space |
|---|---|---|
| one message | O(n) | O(1) extra |
| whole input | O(total length) | O(max message) buffer |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(max message) for the buffer |
