# FANCY - Fancy Numbers (SPOJ)

<https://www.spoj.com/problems/FANCY/>

## Problem

A mobile number is remembered by spelling each run of equal digits as a sequence of single, double, triple, and larger groups. Count the spellings for every test case.

| item | bound |
|---|---|
| cases t | up to 100000 |
| number length | up to 30 digits (statement) |

Sample:

```
3
100
12345
11112
```

Output:

```
2
1
8
```

## Idea

Only adjacent equal digits can ever share a group. A run of L equal digits has L-1 internal gaps, and each gap is independently either a group boundary or a merge, so the run contributes 2^(L-1) spellings. The answer is therefore 2^k, where k counts the positions with `digit[i] == digit[i+1]`.

## Why It Works

1. A group contains equal digits only, so no group spans a digit change; runs are independent and their counts multiply.
2. Every split of a run into contiguous nonempty groups is a valid spelling, and the split is chosen by deciding each of the L-1 gaps: 2^(L-1) choices.
3. The input is read token by token, so any line layout works; when the data holds fewer numbers than t promises, the loop repeats the last answer, which is what a `scanf` loop does with its unchanged buffer and what the judge expects.

| term | meaning |
|---|---|
| `answer` | 2^k for the current number |
| `token` | the current digit string |

## Code

```cpp
    if (readToken(token)) {
      answer = 1;
      for (int index = 1; token[index] != '\0'; ++index) {
        if (token[index] == token[index - 1]) answer *= 2;
      }
    }
    std::printf("%lld\n", answer);
```

```cpp
  int value = readByte();
  while (value != -1 && value <= ' ') value = readByte();
  if (value == -1) return false;
```

Input is read in blocks with `std::fread`, because t reaches 100000 numbers.

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(digits) | O(1) |
| whole input | O(input bytes) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
