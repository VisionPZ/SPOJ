# HPPROF - Help Professor (SPOJ)

<https://www.spoj.com/problems/HPPROF/>

## Problem

A string of digits shorter than 20 characters is a list of exam marks with the spaces lost. Marks are valid when they lie between 0 and 20 and have no leading zeros (`0`, `7`, `20` are valid; `01`, `003`, `21` are not). Count the ways to insert spaces so that every resulting mark is valid.

| item | bound |
|---|---|
| string length | less than 20 |
| mark | 0 to 20, no leading zeros |
| answer width | at most Fibonacci(20) = 6765 |

Sample:

```
12
```

Output:

```
2
```

## Idea

Let `ways[i]` be the number of valid splits of the first `i` digits, with `ways[0] = 1`. From position `i` a one-digit mark is always valid (a single digit is 0 to 9), and a two-digit mark is valid exactly when the first digit is not `0` and the pair is at most 20. So `ways[i+1] += ways[i]` always, and `ways[i+2] += ways[i]` for a legal pair.

## Why It Works

1. Every split of a prefix ends with either a one-digit or a two-digit mark, so the two transitions cover all splits exactly once.
2. A single digit is always a legal mark, including `0`.
3. A two-digit mark is legal iff its first digit is nonzero (no leading zero) and its value is at most 20.
4. By induction `ways[i]` equals the number of legal splits of the first `i` digits, so `ways[length]` is the answer.

## Code

```cpp
  long long ways[32] = {0};
  ways[0] = 1;
```

```cpp
    if (index + 1 < length && text[index] != '0') {
      int value = (text[index] - '0') * 10 + (text[index + 1] - '0');
      if (value <= 20) ways[index + 2] += ways[index];
    }
```

```cpp
  std::printf("%lld\n", ways[length]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(n) | O(n) |

`n` is the string length, at most 19, so both are effectively constant.
