# ANARC05H - Grouping digits (SPOJ)

<https://www.spoj.com/problems/ANARC05H/>

## Problem

Group the digits of a string (length at most 25) into consecutive sub-groups so that every group except the last has a digit sum at most the next group's. Count the groupings for each line, ending at `bye`, and print `k. n`.

| item | bound |
|---|---|
| string length | at most 25 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
635
1117
9876
bye
```

Output:

```
1. 2
2. 7
3. 2
```

## Idea

Memoized search over `(position, previous group sum)`: try every end of the next group, and if its digit sum is at least the previous one, recurse. The last group has no successor constraint, so reaching the end counts one.

## Why It Works

1. Groups are consecutive, so choosing the end of the next group determines everything after it.
2. The only constraint passed forward is the previous sum.
3. Memoizing on position and sum avoids the exponential re-exploration.
4. Sums never exceed 225 (25 digits of 9), so the table is small.

| term | meaning |
|---|---|
| `position` | start of the next group |
| `previousSum` | sum of the group before it |
| `memo` | counted groupings per state |

## Code

```cpp
  long long total = 0;
  int groupSum = 0;
  for (int end = position; end < length; end++) {
    groupSum += digits[end] - '0';
    if (groupSum >= previousSum) total += countGroupings(end + 1, groupSum);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(length^2 times maxSum) | O(length times maxSum) |

| measure | Big O |
|---|---|
| time | O(L^2 S) per string, L at most 25 |
| space | O(L S) |
