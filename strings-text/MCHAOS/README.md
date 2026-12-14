# MCHAOS - Chaos (SPOJ)

<https://www.spoj.com/problems/MCHAOS/>

## Problem

Two distinct words A and B "don't like each other" when A is lexicographically before B, but B reversed is lexicographically before A reversed. Given N distinct words of at most 10 lowercase letters, count the pairs that don't like each other: the chaos degree.

| item | bound |
|---|---|
| N | 2 to 100000 |
| word length | 1 to 10 |
| answer | up to 4999950000, needs 64-bit |

Sample:

```
4
lova
novac
aron
sunce
```

Output:

```
3
```

## Idea

Sort the words. For a pair at positions i < j the first word is the smaller one, so the pair is chaotic exactly when the reversed word at j is smaller than the reversed word at i. Build the array of reversed words in sorted order and count its inversions with a Fenwick tree over compressed ranks.

## Why It Works

1. Sorting puts every unordered pair exactly once at positions i < j, with `word_i` < `word_j`.
2. For that pair, dislike means `reverse(word_j)` < `reverse(word_i)`, i.e. `keys[i] > keys[j]`.
3. Therefore the chaos degree is exactly the inversion count of `keys`.
4. The Fenwick prefix sum returns how many earlier keys are not greater than the current one.
5. Words are distinct and reversing is a bijection, so the keys are distinct too; `i - notGreater` counts exactly the earlier keys that are greater.

| term | meaning |
|---|---|
| `keys` | reversed words in sorted-word order |
| `notGreater` | earlier keys at most the current key |
| `inversions` | chaos degree |

## Code

```cpp
  std::sort(words.begin(), words.end());
  std::vector<std::string> keys(static_cast<size_t>(n));
```

```cpp
    for (int j = rank; j > 0; j -= j & -j) notGreater += tree[static_cast<size_t>(j)];
    inversions += i - notGreater;
```

```cpp
  std::printf("%lld\n", inversions);
```

## Complexity

| phase | time | space |
|---|---|---|
| sort words and keys | O(N log N) comparisons of short strings | O(N) strings |
| Fenwick inversion count | O(N log N) | O(N) |

Overall O(N log N) time and O(N) memory for word length at most 10.
