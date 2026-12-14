# JZPGYZ - Sevenk Love Oimaster (SPOJ)

<https://www.spoj.com/problems/JZPGYZ/>

## Problem

Given `n` strings and `q` questions, for every question count how many of the `n` strings contain it as a substring.

| item | bound |
|---|---|
| n | 10000 |
| q | 60000 |
| total length of the n strings | 100000 |
| total length of the q question strings | 360000 |

Sample:

```
3 3
hi,I'mChuYuXun..YouaresohandsomethatIfallinlovewithyou
butIloveSevenk..you'dbettergoaway
55555555555
ChuYuXun
you
55555555
```

Output:

```
1
2
1
```

## Idea

Concatenate the `n` strings, putting a distinct separator larger than every character between consecutive strings and a zero sentinel at the end, then build the suffix array of the concatenation. A query matches a contiguous block of suffixes: from the lower bound of the query pattern to the lower bound of the query pattern followed by a value larger than every separator. Inside that block a document appears once per occurrence, so the answer is the number of distinct document ids in the block. All blocks are answered offline with a Fenwick tree that keeps only the last suffix-array position of each document.

## Why It Works

1. Separators are larger than any byte a query can contain, so no match can cross from one string into the next.
2. Suffixes that start with the query form the contiguous block `[lb(P), lb(P + M))`, where `M` exceeds every value in the concatenation.
3. Every occurrence of the query inside a document contributes a suffix in that block, so the block contains exactly the documents that contain the query.
4. Keeping only the last position of each document in the Fenwick tree makes a range count equal the number of distinct documents in it, which is the number of strings containing the query.

## Code

```cpp
        const int left = lowerBound(pattern);
        const int right = lowerBound(upperPattern);
        if (left < right) {
            pending.push_back(PendingQuery{right, left, i});
        }
```

```cpp
        while (scanned < item.right) {
            const int document = documentOfOrder[scanned];
            if (document >= 0) {
                if (lastPosition[document] >= 0) {
                    tree.add(lastPosition[document], -1);
                }
                tree.add(scanned, 1);
                lastPosition[document] = scanned;
            }
            ++scanned;
        }
```

## Complexity

| term | meaning |
|---|---|
| `L` | concatenated text length plus separators and sentinel, at most 110001 |
| `Q` | number of queries |
| `K` | total length of all queries |

| phase | time | space |
|---|---|---|
| suffix array | O(L log L) | O(L) |
| query bounds | O(K log L) | O(Q) |
| offline counting | O((L + Q) log L) | O(L + Q) |
