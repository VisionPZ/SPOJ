# KIT - Krypt in Time (SPOJ)

<https://www.spoj.com/problems/KIT/>

## Problem

The input starts with a number-pad: its size N, then N shift values between 0 and 25. The rest of the input is a series of lowercase words, each encrypted with the next pad numbers, until the token -1. Each letter is shifted forward by the next pad value, wrapping from z back to a. The pad cursor keeps advancing across word boundaries, and it restarts at the first pad entry after the last one.

| item | bound |
|---|---|
| pad size N | up to 100 |
| pad values | 0 to 25 |
| time limit | 3000 ms |
| source limit | 50000 B |
| memory limit | 1536 MB |

Sample:

```
10
1 2 3 4 5 4 3 2 1 0
aa aaa
zzzzz
-1
```

Output:

```
bc
def
dcbaz
```

## Idea

Read N and then exactly N pad values. Then stream whitespace-separated tokens: every token other than -1 is a word, and each of its letters consumes the next pad value, the cursor advancing once per letter and wrapping modulo N. Shift `letter - 'a'` by that value modulo 26 and map back to a letter.

## Why It Works

1. Tokenizing on spaces, tabs, line breaks and CR characters treats every input layout the same, so words and -1 are recognized regardless of line structure.
2. Reading exactly N integers after the size isolates the pad from the words.
3. One cursor incremented per encrypted letter preserves the pad order across word boundaries, matching the sample where the three words consume the ten pad values in sequence.
4. Since N is at most 100 while the message length is unbounded, the cursor wraps with `cursor % N`, which reuses the pad cyclically and is the identity when the message is no longer than the pad.
5. `(code + shift) % 26` is the alphabet wrap from z to a, and shift is in 0..25, so the result is always a lowercase letter.
6. The loop stops at the -1 token or at end of file, so a missing sentinel still encrypts every word that was read.

| term | meaning |
|---|---|
| `padSize` | number of shifts in the pad |
| `pad` | the N shift values |
| `cursor` | index of the next pad entry |
| `word` | current whitespace-delimited token |

## Code

Pad reading, each `scanf` return checked:

```cpp
    int padSize = 0;
    if (std::scanf("%d", &padSize) != 1) {
        return 0;
    }
    std::vector<int> pad;
    if (padSize > 0) {
        pad.resize(static_cast<std::size_t>(padSize));
    }
    for (int index = 0; index < padSize; ++index) {
        if (std::scanf("%d", &pad[static_cast<std::size_t>(index)]) != 1) {
            return 0;
        }
    }
```

Token streaming with `getchar`:

```cpp
    std::size_t cursor = 0;
    std::string word;
    int next = std::getchar();
    while (next != EOF) {
        if (next == ' ' || next == '\n' || next == '\r' || next == '\t') {
            next = std::getchar();
            continue;
        }
        word.clear();
        while (next != EOF && next != ' ' && next != '\n' && next != '\r' && next != '\t') {
            word.push_back(static_cast<char>(next));
            next = std::getchar();
        }
        if (word == "-1") {
            break;
        }
```

Encryption of one word:

```cpp
        for (char &letter : word) {
            int shift = 0;
            if (!pad.empty()) {
                shift = pad[cursor % pad.size()];
                ++cursor;
            }
            letter = static_cast<char>('a' + (letter - 'a' + shift) % 26);
        }
        std::printf("%s\n", word.c_str());
```

## Complexity

| phase | time | space |
|---|---|---|
| pad read | O(N) | O(N) |
| token stream | O(L) for L letters | O(W) for the longest word |
| shift per letter | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(N + L) |
| space | O(N + W) |
