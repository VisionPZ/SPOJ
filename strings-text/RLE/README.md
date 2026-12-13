# RLE - Run length encoding (SPOJ)

<https://www.spoj.com/problems/RLE/>

## Problem

Encode each input line: every maximal run of a character becomes `count!char`, but only when that is shorter than the run itself. Lines are read until EOF, each holding one string with no spaces.

| item | bound |
|---|---|
| string length | at most 100000 |
| lines | until EOF |
| source limit | 50000 bytes |
| time limit | 1s-2s |

Sample:

```
aabbbbbccccc
aaaabbbbbbbbbbbbbbbccccc
```

Output:

```
aa5!b5!c
4!a15!b5!c
```

## Idea

Scan each line once and count every maximal run. A run of `count` copies of a character is replaced by `count!char` exactly when that text is strictly shorter than the run, which is the statement's compression rule; a run of 3 has the same length either way and stays literal.

## Why It Works

1. Maximal runs partition the line, so encoding each run independently rebuilds the whole line.
2. A run of n characters has length n; its encoded form has length `digits(n) + 2`.
3. The statement keeps the literal run unless encoding compresses it, so the test is `digits(n) + 2 < n`: true for n >= 4, false for n <= 3 (equal at n = 3).
4. The decision for one run never affects another, so the single left-to-right pass makes the exact choice for every run.
5. `getline` keeps every character of the string; only the carriage return of a CRLF line is dropped, so tabs, punctuation and `!` itself survive unchanged.

## Code

```cpp
      std::size_t end = index;
      while (end < line.size() && line[end] == line[index]) ++end;
      const std::size_t count = end - index;
```

```cpp
      const std::string run =
          std::to_string(count) + "!" + std::string(1, line[index]);
      if (run.size() < count) {
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(\|s\|) | O(\|s\|) for the output buffer |
| whole input | O(total input length) | O(longest line) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | linear in the longest line |
