# ADAINDEX - Ada and Indexing (SPOJ)

<https://www.spoj.com/problems/ADAINDEX/>

## Problem

Given N words and Q queries, for each query print how many words have it as a prefix. Total lengths are at most 10^6 each.

| item | bound |
|---|---|
| words N, queries Q | large |
| total characters | 10^6 per list |
| alphabet | lowercase letters |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
12 6
bulldog
dog
dogged
doggedly
doggerel
dogma
dogmatic
dogmatism
dogs
catastroph
catastroph
doctor
cat
dog
dogg
do
doctrinography
dogge
```

Output:

```
2
8
3
9
0
3
```

## Idea

Sort the words. The words with prefix p are exactly those in the lexicographic range `[p, p + '{')` because `{` is greater than every lowercase letter, so two binary searches count them.

## Why It Works

1. A word starts with p exactly when it is at least p and less than every string that extends beyond p, whose smallest representative is p with the final character bumped to `{`.
2. Sorting makes that set a contiguous range.
3. The difference of the two lower bounds is its size.

| term | meaning |
|---|---|
| `words` | sorted word list |
| `query`, `upper` | range bounds |

## Code

```cpp
    const std::string query = buffer;
    const std::string upper = query + "{";
    std::printf("%d\n", static_cast<int>(
        std::lower_bound(words.begin(), words.end(), upper)
        - std::lower_bound(words.begin(), words.end(), query)));
```

## Complexity

| phase | time | space |
|---|---|---|
| sort | O(L log N) | O(L) |
| one query | O(|p| log N) | O(1) |

| measure | Big O |
|---|---|
| time | O((L + Q) log N) expected |
| space | O(L) |
