# HOMO - Homogeneous or Heterogeneous (SPOJ)

<https://www.spoj.com/problems/HOMO/>

## Problem

A list starts empty and receives up to 100000 operations `insert k` (append) or `delete k` (remove the first occurrence, if any). After each operation say whether the list is homogeneous (some value appears at least twice), heterogeneous (at least two distinct values), both or neither.

| item | bound |
|---|---|
| operations n | up to 100000 |
| k | -10^9 to 10^9 |

Sample:

```
11
insert 1
insert 2
insert 1
insert 4
delete 1
delete 3
delete 2
delete 1
insert 4
delete 4
delete 4
```

Output:

```
neither
hetero
both
both
hetero
hetero
hetero
neither
homo
neither
neither
```

## Idea

Only multiplicities matter: deleting the first occurrence of k is the same as decrementing its count. Keep a hash map of counts, the number of distinct values and the number of values with count at least two, and derive the four verdicts from those two numbers.

| item | bound |
|---|---|
| verdict | from distinct and repeated counts |

## Why It Works

1. The list is homogeneous exactly when some count is at least two.
2. The list is heterogeneous exactly when at least two distinct values are present.
3. Deletion order does not matter for these properties, so a count map is enough.
4. Each operation updates the two counters in O(1).

| term | meaning |
|---|---|
| `distinct` | values with positive count |
| `repeated` | values with count at least two |

## Code

```cpp
    if (operation[0] == 'i') {
      if (count == 0) distinct++;
      if (count == 1) repeated++;
      count++;
    } else if (count > 0) {
      count--;
      if (count == 0) distinct--;
      if (count == 1) repeated--;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one operation | O(1) expected | O(1) |
| all operations | O(n) expected | O(distinct) |

| measure | Big O |
|---|---|
| time | O(n) expected |
| space | O(n) |
