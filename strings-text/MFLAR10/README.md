# MFLAR10 - Flowers Flourish from France (SPOJ)

<https://www.spoj.com/problems/MFLAR10/>

## Problem

A sentence is a tautogram when every word starts with the same letter, ignoring case. For each line print Y or N, ending at a line with `*`.

| item | bound |
|---|---|
| words per sentence | at most 50 |
| word length | at most 20 letters |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
Flowers Flourish from France
Sam Simmonds speaks softly
Peter pIckEd pePPers
truly tautograms triumph
this is NOT a tautogram
*
```

Output:

```
Y
Y
Y
Y
N
```

## Idea

Scan the words of the line, remember the lowercased first letter of the first word, and compare it with the first letter of every later word.

## Why It Works

1. Splitting on spaces gives exactly the words of the sentence.
2. Lowercasing both letters makes the comparison case-insensitive as required.
3. All words must match the first, which is the definition of a tautogram.

| term | meaning |
|---|---|
| `target` | first letter, lowercased |
| `firstWord` | whether target is set |

## Code

```cpp
    while (position < length) {
      while (position < length && line[position] == ' ') position++;
      if (position == length) break;
      const char letter = static_cast<char>(std::tolower(static_cast<unsigned char>(line[position])));
      if (firstWord) {
        target = letter;
        firstWord = false;
      } else if (letter != target) {
        tautogram = false;
        break;
      }
      while (position < length && line[position] != ' ') position++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(characters) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(1) |
