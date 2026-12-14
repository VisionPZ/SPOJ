# LEONARDO - Leonardo Notebook (SPOJ)

<https://www.spoj.com/problems/LEONARDO/>

## Problem

A substitution alphabet is a permutation of the 26 capital letters. For each of up to 500 permutations, decide whether it can be the result of applying some permutation twice to `ABC...XYZ`, printing `Yes` or `No` per line.

| item | bound |
|---|---|
| test cases T | up to 500 |
| letters per case | exactly 26 |
| time limit | 1 s |
| source limit | 50000 bytes |

Sample:

```
2
QWERTYUIOPASDFGHJKLZXCVBNM
ABCDEFGHIJKLMNOPQRSTUVWXYZ
```

Output:

```
No
Yes
```

## Idea

Decompose the permutation into cycles and count how many cycles of each length occur. Squaring a cycle of odd length `L` keeps it as one cycle, while squaring a cycle of even length `2k` splits it into two cycles of length `k`. Hence the permutation is a square exactly when every even cycle length appears an even number of times.

## Why It Works

1. A cycle of odd length `L` squared is a single `L`-cycle, because `2` is invertible modulo `L`.
2. A cycle of length `2k` squared splits into two cycles of length `k`, so every even-length cycle in the result comes in a pair.
3. Conversely, a pair of `k`-cycles can be interleaved into one `2k`-cycle whose square is exactly that pair, and each odd cycle is the square of another cycle of the same length.
4. Therefore a square root exists exactly when no even length has an odd cycle count.

| term | meaning |
|---|---|
| `image` | the permutation as indices 0..25 |
| `lengthCount` | number of cycles per length |

## Code

```cpp
    for (int start = 0; start < 26; start++) {
      if (seen[start]) continue;
      int length = 0;
      int current = start;
      while (!seen[current]) {
        seen[current] = true;
        current = image[current];
        length++;
      }
      lengthCount[length]++;
    }
```

```cpp
    bool square = true;
    for (int length = 2; length <= 26; length += 2) {
      if (lengthCount[length] % 2 != 0) square = false;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(26) | O(1) |
| all cases | O(26 T) | O(1) |
