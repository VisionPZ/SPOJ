# SUBSEQ - Counting Subsequences (SPOJ)

<https://www.spoj.com/problems/SUBSEQ/>

## Problem

Given T sequences of arbitrary integers, count for each sequence its continuous subsequences whose sum is exactly 47.

| item | bound |
|---|---|
| input file | at most 4MB |
| elements | arbitrary integers, positives and negatives |
| answer | up to N*(N+1)/2, needs 64 bits |

Sample:

```
2

13
2 7 1 8 2 8 1 8 2 8 4 5 9

7
2 47 10047 47 1047 47 47
```

Output:

```
3
4
```

## Idea

Walk the sequence once and keep a running prefix sum. A subsequence ending at the current position sums to 47 exactly when some earlier prefix equals the current prefix minus 47, so a frequency table of seen prefixes turns every element into one lookup and one increment.

## Why It Works

1. The sum of positions `l..r` is `prefix[r] - prefix[l-1]`, where `prefix[-1]` is 0.
2. That sum is 47 exactly when `prefix[l-1] = prefix[r] - 47`.
3. If the table holds the number of earlier prefixes with that value, adding it counts every interesting subsequence ending at `r`.
4. Each subsequence has a unique right end, so summing over all positions counts each one once.
5. Inserting the current prefix after the lookup keeps `l <= r`.

| term | meaning |
|---|---|
| `prefix` | sum of all elements up to the current index |
| `counts` | how many times each prefix value has occurred |
| `answer` | number of subsequences summing to 47 |

## Code

```cpp
    counter.reset(static_cast<std::size_t>(length) + 2);
    counter.slot(0) = 1;
```

```cpp
      prefix += value;
      answer += counter.get(prefix - 47);
      counter.slot(prefix) += 1;
```

The table is open addressing with a mixed 64-bit hash, so clustered prefix values cannot degrade it into linear probing chains:

```cpp
  static std::size_t hash_of(long long value) {
    unsigned long long bits = static_cast<unsigned long long>(value);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case of N elements | O(N) expected | O(N) |
| all cases | O(total elements) expected | O(max N) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | linear in the largest case |
