# PHONELST - Phone List (SPOJ)

<https://www.spoj.com/problems/PHONELST/>

## Problem

For each phone list decide whether it is consistent: no number may be a
prefix of another number. Up to 40 test cases, each with up to 10000 unique
numbers of at most ten digits.

| item | bound |
|---|---|
| test cases t | up to 40 |
| numbers per case n | up to 10000 |
| digits per number | up to 10 |

Sample:

```
2
3
911
97625999
91125426
5
113
12340
123440
12345
98346
```

Output:

```
NO
YES
```

## Idea

Sort the numbers lexicographically. In sorted order a prefix relation, if any,
must hold between two adjacent strings, so a single linear scan of the sorted
list decides consistency.

## Why It Works

1. If `a` is a prefix of `b` then `a < b` lexicographically and every string
   between them also starts with `a`.
2. Hence the immediate successor of `a` in sorted order is the first candidate,
   and checking each adjacent pair covers every pair.
3. Equal strings cannot occur because each number is unique.
4. `compare(0, prefix.size(), prefix) == 0` is exactly the prefix test.

| term | meaning |
|---|---|
| `phones` | the sorted number list of one case |
| `consistent` | no adjacent pair has a prefix relation |

## Code

```cpp
    std::sort(phones.begin(), phones.end());
    bool consistent = true;
    for (int index = 1; index < phoneCount; index++) {
      if (phones[index].compare(0, phones[index - 1].size(),
                                phones[index - 1]) == 0) {
        consistent = false;
        break;
      }
    }
```

```cpp
    for (int index = 0; index < phoneCount; index++) {
      char buffer[16];
      if (std::scanf("%15s", buffer) != 1) return 0;
      phones[index] = buffer;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n log n * 10) | O(n * 10) |
| all cases | O(t n log n * 10) | O(n * 10) |

| measure | Big O |
|---|---|
| time | O(t n log n) string comparisons |
| space | O(n) numbers |
