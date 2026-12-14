# PRMQUER - Prime Query (SPOJ)

<https://www.spoj.com/problems/PRMQUER/>

## Problem

A sequence of N numbers supports three operations: add V to one element, replace every element of a range with a, and count how many elements of a range are prime and at most 10^7.

| item | bound |
|---|---|
| N | 1 to 100000 |
| Q | 1 to 100000 |
| V (add) | at most 1000 |
| initial A[i] | at most 10^8 |
| a (replace) | at most 10^7 |
| any value | never above 10^9 |

Sample:

```
5 10
1 2 3 4 5
A 3 1
Q 1 3
R 5 2 4
A 1 1
Q 1 1
Q 1 2
Q 1 4
A 3 5
Q 5 5
Q 1 5
```

Output:

```
2
1
2
4
0
4
```

## Idea

Primality up to 10^7 is precomputed once with a sieve in a bitset, so a value qualifies exactly when it is at least 2, at most 10^7 and not marked composite. A segment tree over the sequence keeps, for every node, how many of its elements qualify. Range replacement is a lazy assignment: a covered node stores the assigned value and its count becomes either the full segment length or zero. A point addition walks down to the leaf, pushing pending assignments on the way, updates the leaf value and recomputes counts on the way back. A range query sums the counts of the covered nodes.

## Why It Works

1. Every value ever tested is below 2^31, so the bitset index is valid after the range check, and the sieve marks exactly the composites up to 10^7.
2. A lazy assignment tag fully describes a covered segment: all its elements equal the tag, hence its count is `good(tag) ? length : 0`.
3. Pushing the tag before any partial descent keeps children consistent with their parent, so a later point addition sees the true current value at its leaf.
4. Point addition at a leaf either uses the pending tag or the stored leaf value, which are equal whenever a tag is present.
5. Counts are additive over children, so the query that sums whole covered nodes equals the number of qualifying elements in the requested range.

| term | meaning |
|---|---|
| `compositeFlag` | sieve bitset over 0 to 10^7 |
| `primeCount` | qualifying elements per segment |
| `assignTag` | pending range replacement, -1 when none |

## Code

```cpp
static bool good(int value) {
    return value >= 2 && value <= PRIME_LIMIT && !compositeFlag[value];
}
```

```cpp
static void apply(int node, int left, int right, int value) {
    assignTag[node] = value;
    primeCount[node] = good(value) ? right - left + 1 : 0;
}
```

```cpp
        int current = assignTag[node] >= 0 ? assignTag[node] : leafValue[left];
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(10^7 log log 10^7) | O(10^7 bits) |
| build | O(N) | O(N) |
| each A, R or Q | O(log N) | O(1) extra |

| measure | Big O |
|---|---|
| time | O(10^7 log log 10^7 + (N + Q) log N) |
| space | O(N + 10^7 / 8) |
