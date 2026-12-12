# IITKWPCO - Little Feluda and Numbers (SPOJ)

<https://www.spoj.com/problems/IITKWPCO/>

## Problem

Given n numbers, group them into disjoint collections of exactly two numbers where the smaller number is exactly half of the larger one. Report the maximum number of collections.

| item | bound |
|---|---|
| test cases T | up to 100 |
| n | up to 100 |
| values | 1 to 1000000 |

Sample:

```
2
2
1 2
3
1 2 4
```

Output:

```
1
1
```

## Idea

Count each value, then sweep the distinct values in ascending order. For a value x with c copies, pair min(c, copies of 2x) collections and subtract that amount from the count of 2x. Remaining copies of 2x are then paired with 4x when the sweep reaches them.

## Why It Works

1. A value can only be paired with its half or its double, so the values split into independent chains `x, 2x, 4x, ...`, each a path.
2. The smallest value of a chain has exactly one possible partner, its double, so some maximum matching saturates that edge as far as capacities allow: if a copy of 2x is matched to 4x while x is unmatched, swapping the pair to (x, 2x) keeps the count.
3. After fixing the smallest edge, the rest of the chain is the same problem one step shorter, so the ascending greedy is optimal by induction.
4. Each pair is counted once, when its smaller element is processed, so the total is the maximum number of collections.

## Code

Reading and counting:

```cpp
        std::map<int, int> frequency;
        for (int index = 0; index < count; ++index) {
            int value = 0;
            if (std::scanf("%d", &value) != 1) {
                return 0;
            }
            ++frequency[value];
        }
```

Greedy pairing:

```cpp
            int matched = std::min(entry->second, twice->second);
            pairs += matched;
            twice->second -= matched;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n log n) | O(n) |
| all T cases | O(T n log n) | O(n) |
