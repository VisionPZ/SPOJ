# DICT - Dictionary (SPOJ)

<https://www.spoj.com/problems/DICT/>

## Problem

Given a dictionary of N words (a repeated word counts once) and K query prefixes, print for every query, in lexicographic order, every dictionary word that has the query as a proper prefix, or `No match.` when there is none.

| item | bound |
|---|---|
| N | 1 to 25000 |
| K | 1 to 22000 |
| word length | 1 to 20 lowercase letters |

Sample:

```
5
set
lol
setter
setting
settings
2
set
happy
```

Output:

```
Case #1:
setter
setting
settings
Case #2:
No match.
```

## Idea

Sort the dictionary and remove duplicates, so every prefix occupies one contiguous block. For each query, `lower_bound` jumps to the first word not smaller than the prefix, then the block is walked forward while the prefix still matches; a word equal to the prefix is skipped because the prefix must be proper.

## Why It Works

1. In sorted order all words starting with a prefix form a single contiguous block.
2. `lower_bound` returns the first word not less than the prefix, so no matching word lies before it.
3. Walking forward while the word starts with the prefix visits exactly that block, and stops at its end.
4. The length check drops the prefix itself: the sample query `set` prints `setter`, `setting`, `settings` but not `set`.
5. `sort` + `unique` makes a repeated dictionary word appear once.
6. Output is accumulated in one buffer and flushed in blocks, so I/O stays cheap.

## Code

```cpp
  std::sort(words.begin(), words.end());
  words.erase(std::unique(words.begin(), words.end()), words.end());
```

```cpp
    std::vector<std::string>::const_iterator it =
        std::lower_bound(words.begin(), words.end(), prefix);
    while (it != words.end() && it->compare(0, prefix.size(), prefix) == 0) {
      if (it->size() > prefix.size()) {
        output += *it;
        output += '\n';
        matched = true;
      }
      ++it;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort and deduplicate | O(N log N) comparisons | O(N) words |
| one query | O(log N + matches) comparisons | O(1) |
| all queries | O(N log N + K log N + total output) | O(N + output buffer) |
