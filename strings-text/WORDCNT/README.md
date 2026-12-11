# WORDCNT - Word Counting (SPOJ)

<https://www.spoj.com/problems/WORDCNT/>

## Problem

For each dataset line (up to 20 datasets, fewer than 1000 words of at most 20 letters) find the length of the longest consecutive run of words that all have the same number of characters.

| item | bound |
|---|---|
| datasets | up to 20 |
| words per line | below 1000 |
| word length | at most 20 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
a aa bb cc def ghi
a a a a a bb bb bb bb c c
```

Output:

```
3
5
```

## Idea

Scan the line word by word, track the length of each word and the length of the current run of equal lengths, and keep the maximum.

## Why It Works

1. A word is a maximal run of non-space characters, so splitting on whitespace yields exactly the words.
2. The run counter resets when the length changes and grows when it stays, which is exactly the definition.
3. Keeping the maximum over all runs gives P.

| term | meaning |
|---|---|
| `currentRun` | words in the current equal-length run |
| `previousLength` | length of the last word |
| `best` | answer so far |

## Code

```cpp
      if (currentLength > 0) {
        if (currentLength == previousLength) {
          currentRun++;
        } else {
          currentRun = 1;
          previousLength = currentLength;
        }
        if (currentRun > best) best = currentRun;
        currentLength = 0;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one dataset | O(characters) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
