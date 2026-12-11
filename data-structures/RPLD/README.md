# RPLD - Database corruption check (SPOJ)

<https://www.spoj.com/problems/RPLD/>

## Problem

A database lists R records `(student, subject)`. A file is corrupted if one student appears with the same subject more than once. For each scenario print `Scenario #i: possible` or `impossible`.

| item | bound |
|---|---|
| cases T | several |
| students N | up to 10000 |
| records R | up to 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
2 4
1 6102
1 6103
2 6102
2 6103
2 4
1 6102
1 6102
2 6102
2 6103
```

Output:

```
Scenario #1: possible
Scenario #2: impossible
```

## Idea

Encode each pair as `student * 10000 + subject`, sort the codes, and look for adjacent equal values.

## Why It Works

1. The encoding is injective because the subject is below 10000.
2. A duplicate pair becomes two equal adjacent values after sorting.
3. No two different pairs share a code, so the check is exact.

| term | meaning |
|---|---|
| `keys` | encoded pairs |
| `duplicated` | whether any pair repeats |

## Code

```cpp
    std::sort(keys.begin(), keys.end());
    bool duplicated = false;
    for (int index = 1; index < recordCount; index++) {
      if (keys[index] == keys[index - 1]) {
        duplicated = true;
        break;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one scenario | O(R log R) | O(R) |

| measure | Big O |
|---|---|
| time | O(R log R) per scenario |
| space | O(R) |
