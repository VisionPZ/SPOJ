# FACEFRND - Friends of Friends (SPOJ)

<https://www.spoj.com/problems/FACEFRND/>

## Problem

Bob has N friends, each with a 4-digit ID and a list of M friends. Count the
people who are friends of Bob's friends but not Bob's own friends.

| item | bound |
|---|---|
| N | up to 100 |
| M per friend | up to 100 |

Sample:

```
3
2334 5 1256 4323 7687 3244 5678
1256 2 2334 7687
4323 5 2334 5678 6547 9766 9543
```

Output:

```
6
```

## Idea

Collect Bob's direct friends in one set, then scan every friend list and insert
each listed ID that is not direct into a second set. The answer is the size of
the second set.

## Why It Works

1. A person is a friend of a friend exactly when some direct friend lists them.
2. The direct set removes Bob's own friends, as the statement requires.
3. A set removes duplicates when the same person appears in several lists.
4. IDs are unique per user, so set membership is exact.

| term | meaning |
|---|---|
| `direct` | Bob's own friends |
| `friendsOfFriends` | candidates found in the lists |

## Code

```cpp
  std::set<int> friendsOfFriends;
  for (const std::vector<int> &list : lists) {
    for (int id : list) {
      if (direct.count(id) == 0) friendsOfFriends.insert(id);
    }
  }
  std::printf("%d\n", (int)friendsOfFriends.size());
```

```cpp
    if (std::scanf("%d %d", &id, &count) != 2) return 0;
    direct.insert(id);
    lists[index].resize(count);
```

## Complexity

| phase | time | space |
|---|---|---|
| reading | O(total IDs) | O(total IDs) |
| counting | O(total IDs log total IDs) | O(total IDs) |

| measure | Big O |
|---|---|
| time | O(F log F), F = total listed IDs |
| space | O(F) |
