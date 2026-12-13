# TRYCOMP - Try to complete (SPOJ)

<https://www.spoj.com/problems/TRYCOMP/>

## Problem

A book of N words and Q query strings: for each query print the most frequent book word that has the query as a prefix, with the lexicographically smallest word on a tie, or `-1` when no word matches.

| item | bound |
|---|---|
| words N | 5×10^5 |
| queries Q | 10^5 |
| word length | 1 to 10 |
| alphabet | lowercase a-z |
| judge limits | 3 s, 1536 MB, source 50000 B |

Sample input:

```
10
apple
banana
orange
applet
banana
oriental
orange
oriental
applet
bangalore
8
ban
bang
app
or
oriental
apple
hobbits
oranges
```

Sample output:

```
banana 2
bangalore 1
applet 2
orange 2
oriental 2
applet 2
-1
-1
```

## Idea

Sort and deduplicate the words, then every word sharing a prefix is one contiguous slice of the sorted array, located by two binary searches: the lower bound of the prefix and the lower bound of the prefix with its last letter incremented. A segment tree over the sorted words stores in each node the pair (highest count, leftmost index holding it); a range query over the slice returns the winner, and sorted order turns "leftmost" into "lexicographically smallest". The alternative, walking a trie per query or scanning all words, costs O(N) per query.

## Why It Works

1. After sorting, equal words are adjacent, so one linear pass gives each distinct word its count.
2. A word starts with S exactly when S ≤ word < S with the last character incremented: the two lower bounds delimit precisely the prefix slice, and `{` is above every lowercase letter.
3. A segment tree node keeps the larger count of its children and, on equality, the smaller index; induction over the tree height makes every node hold the max count of its segment and its leftmost position.
4. The range query merges O(log U) nodes with the same rule, so it returns the max count in the slice and the smallest index achieving it, which is the lexicographically smallest most frequent word.
5. An empty slice means no word has the prefix, so the answer is `-1`.

## Code

```cpp
        const std::string prefix(buffer);
        std::string upper = prefix;
        upper.back() = static_cast<char>(upper.back() + 1);
        const int left = static_cast<int>(
            std::lower_bound(unique.begin(), unique.end(), prefix) - unique.begin());
        const int right = static_cast<int>(
            std::lower_bound(unique.begin(), unique.end(), upper) - unique.begin());
```

```cpp
        while (low < high) {
            if ((low & 1) != 0) {
                best = better(best, tree[static_cast<std::size_t>(low)]);
                ++low;
            }
            if ((high & 1) != 0) {
                --high;
                best = better(best, tree[static_cast<std::size_t>(high)]);
            }
            low /= 2;
            high /= 2;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort and dedupe | O(N log N) | O(N) |
| tree build | O(U) | O(U) |
| each query | O(log U) | O(1) |
| total | O(N log N + Q log U) | O(N) |

U is the number of distinct words; word comparisons touch at most 10 characters.
