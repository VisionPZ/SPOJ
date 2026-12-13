# IITKWPCA - Niceness of a string (SPOJ)

<https://www.spoj.com/problems/IITKWPCA/>

## Problem

For each test case, split the line into maximal runs of non-space characters (the set G), reverse every word, and output how many distinct reversed words there are.

| item | bound |
|---|---|
| test cases T | 1 to 100 |
| line length | 1 to 10^4, letters a-z, A-Z and spaces only |

Sample:

```
4
now do it now
now      do it now
I am  good boy
am am
```

Output:

```
3
3
4
1
```

## Idea

Read the whole input once, then walk it line by line: split each line on whitespace, sort the words and drop duplicates; the remaining count is the answer. Reversal never has to be performed: reversing is a bijection, so the set of reversed words has exactly the same number of distinct elements as the set of original words.

## Why It Works

1. Splitting on runs of spaces yields exactly the set G from the statement; repeated, leading and trailing spaces produce no extra words.
2. Reversal is injective: `rev(x) = rev(y)` implies `x = y`, so it maps distinct words to distinct reversed words and never merges two different ones.
3. Hence the number of distinct reversed words equals the number of distinct words, and the answer is `|{w : w in G}|` without reversing anything.
4. Comparison is case-sensitive on the raw bytes, so `A` and `a` remain different words, as the statement's alphabet allows both.
5. Sorting followed by `std::unique` removes equal neighbours, which after sorting is every duplicate, so the vector size is the distinct count.
6. `std::isspace` treats spaces, tabs, `\r` and `\n` alike, so CRLF input and stray separators parse the same way.

## Code

```cpp
  while ((got = std::fread(buffer, 1, sizeof(buffer), stdin)) > 0)
    input.append(buffer, got);
```

```cpp
    while (scan < end) {
      while (scan < end && std::isspace(static_cast<unsigned char>(input[scan])))
        scan++;
      std::size_t start = scan;
      while (scan < end && !std::isspace(static_cast<unsigned char>(input[scan])))
        scan++;
      if (scan > start) tokens.push_back(input.substr(start, scan - start));
    }
```

```cpp
    std::sort(tokens.begin(), tokens.end());
    tokens.erase(std::unique(tokens.begin(), tokens.end()), tokens.end());
```

## Complexity

For one line of length L holding n words: O(L) scanning plus O(n log n) comparisons for the sort, and O(L) space for the words. Over all T lines: O(total input length + sum n log n) time and O(longest line) space.
