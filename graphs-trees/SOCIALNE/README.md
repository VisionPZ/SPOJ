# SOCIALNE - Social Network (SPOJ)

<https://www.spoj.com/problems/SOCIALNE/>

## Problem

Given an M x M `Y`/`N` friendship matrix (M up to 50, T up to 1000), count for each person the *possible friends*: people who are not direct friends but share at least one common friend. Print the 0-based ID with the most possible friends and that count; ties go to the lowest ID.

| item | bound |
|---|---|
| cases T | up to 1000 |
| persons M | up to 50 |

Sample:

```
3
NYN
YNY
NYN
NYYY
YNNY
YNNN
YYNN
NNYNNNN
NNYNNNN
YYNYNNN
NNYNYNN
NNNYNYY
NNNNYNN
NNNNYNN
```

Output:

```
0 1
2 2
3 4
```

## Idea

Store each person's friends as a 64-bit mask. For person i, union the friend masks of i's friends: that union is every person sharing a common friend with i. Remove i's direct friends and i itself, and popcount the rest. Scan IDs upward and keep the first maximum.

## Why It Works

1. j shares a common friend with i exactly when some friend k of i also has j as a friend, so j lies in the union of the adjacency masks of i's friends.
2. A possible friend is neither a direct friend of i nor i itself, so those bits are cleared after the union.
3. The popcount of the cleared mask is the exact number of possible friends of i.
4. Replacing the best only on a strictly larger count keeps the lowest ID among ties, which is the required tie-break.

| term | meaning |
|---|---|
| `adjacency[person]` | bit j set when person j is a direct friend |
| `candidates` | people sharing a common friend with `person` |

## Code

```cpp
            for (int friendId = 0; friendId < people; ++friendId) {
                if ((adjacency[person] >> friendId) & 1ULL) {
                    candidates |= adjacency[friendId];
                }
            }
            candidates &= ~adjacency[person];
            candidates &= ~(1ULL << person);
            int possible = __builtin_popcountll(candidates);
```

```cpp
            if (possible > bestCount) {
                bestCount = possible;
                bestPerson = person;
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(M^2) | O(M) |
| all cases | O(T * M^2) | O(M) |

Each mask is one 64-bit word because M is at most 50.
